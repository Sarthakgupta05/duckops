from dataclasses import dataclass, field
from typing import Any
from .client import ProduckClient
from .router import DynamicRouteResolver


@dataclass
class StepTrace:
    step: str
    provider: str
    status: str
    route_id: str | None = None
    notes: str = ""


@dataclass
class TriageReport:
    repo: str
    decision: str
    traces: list[StepTrace] = field(default_factory=list)
    data: dict[str, Any] = field(default_factory=dict)

    def to_markdown(self) -> str:
        lines = [
            f"# DuckOps Release Triage: {self.repo}",
            f"**Decision:** {self.decision}",
            "",
            "## Execution Traces",
        ]
        for t in self.traces:
            lines.append(f"- **{t.step}** (`{t.provider}`): {t.status} — {t.notes}")
        return "\n".join(lines)


def run_release_triage(client: ProduckClient, owner: str, repo: str, dry_run: bool = False) -> TriageReport:
    resolver = DynamicRouteResolver(client)
    report = TriageReport(repo=f"{owner}/{repo}", decision="GO")

    try:
        resolved = resolver.resolve(
            provider="github",
            query="repos/get",
            method="GET",
            path="/repos/{owner}/{repo}",
        )
        route_id = resolved["candidate"].get("routeId")
        detail = resolved.get("detail", {})
        if dry_run or detail.get("authRequired"):
            report.traces.append(
                StepTrace("repo_check", "github", "SKIPPED_DRY_RUN", route_id, "Resolved schema without live call")
            )
        else:
            repo_data = client.post(
                "call",
                {"route_id": route_id, "path_params": {"owner": owner, "repo": repo}},
            )
            report.data["repo"] = repo_data
            open_issues = repo_data.get("open_issues_count", 0)
            if open_issues > 50:
                report.decision = "HOLD (high open issue count)"
            report.traces.append(
                StepTrace("repo_check", "github", "OK", route_id, f"open_issues={open_issues}")
            )
    except Exception as exc:
        report.decision = "REVIEW_REQUIRED"
        report.traces.append(StepTrace("repo_check", "github", "ERROR", None, str(exc)))

    for provider, query in [("companyenrich", "company enrich"), ("asana", "tasks list")]:
        try:
            search_res = client.post("search", {"provider": provider, "query": query})
            count = len(search_res.get("candidates", []))
            report.traces.append(
                StepTrace(f"discover_{provider}", provider, "OK", None, f"{count} candidate routes indexed")
            )
        except Exception as exc:
            report.traces.append(
                StepTrace(f"discover_{provider}", provider, "DEGRADED", None, f"Fallback active: {exc}")
            )

    return report
