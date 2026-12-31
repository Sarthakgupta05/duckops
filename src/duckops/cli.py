import argparse
import json
from pathlib import Path

from .client import ProduckClient
from .config import Settings
from .workflow import run_release_triage


def main() -> None:
    parser = argparse.ArgumentParser(prog="duckops")
    parser.add_argument("--owner", default="octocat")
    parser.add_argument("--repo", default="Hello-World")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--out", default="artifacts/triage_report.md")
    args = parser.parse_args()

    settings = Settings.from_env()
    client = ProduckClient(settings)
    report = run_release_triage(client, args.owner, args.repo, dry_run=args.dry_run)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(report.to_markdown(), encoding="utf-8")

    Path("artifacts/triage_trace.json").write_text(
        json.dumps([t.__dict__ for t in report.traces], indent=2),
        encoding="utf-8",
    )
    print(report.to_markdown())


if __name__ == "__main__":
    main()
