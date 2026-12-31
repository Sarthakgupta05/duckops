from typing import Any
from .client import ProduckClient


class DynamicRouteResolver:
    def __init__(self, client: ProduckClient) -> None:
        self.client = client

    def resolve(self, provider: str, query: str, method: str, path: str) -> dict[str, Any]:
        res = self.client.post("search", {"provider": provider, "query": query})
        candidates = res.get("candidates", [])
        for route in candidates:
            if route.get("method", "").upper() == method.upper() and route.get("path") == path:
                route_id = route.get("routeId")
                detail = self.client.get(f"routes/{route_id}") if route_id else {}
                return {"candidate": route, "detail": detail}
        raise LookupError(f"No route matched {provider} {method} {path} for query={query!r}")
