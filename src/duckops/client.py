import json
import time
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .config import Settings


class ProduckClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.settings.produck_api_key}",
            "Content-Type": "application/json",
        }

    def post(self, endpoint: str, payload: dict[str, Any]) -> dict[str, Any]:
        url = f"{self.settings.base_url.rstrip('/')}/{endpoint.lstrip('/')}"
        body = json.dumps(payload).encode("utf-8")
        delay = 0.5

        for attempt in range(self.settings.max_retries):
            req = Request(url, data=body, headers=self._headers(), method="POST")
            try:
                with urlopen(req, timeout=self.settings.timeout_s) as resp:
                    return json.loads(resp.read().decode("utf-8"))
            except HTTPError as exc:
                if exc.code in (429, 500, 502, 503, 504) and attempt < self.settings.max_retries - 1:
                    time.sleep(delay)
                    delay *= 2
                    continue
                raise RuntimeError(f"Produck HTTP {exc.code} on {endpoint}") from exc
            except URLError as exc:
                if attempt < self.settings.max_retries - 1:
                    time.sleep(delay)
                    delay *= 2
                    continue
                raise RuntimeError(f"Produck network error on {endpoint}: {exc.reason}") from exc

        raise RuntimeError(f"Exhausted retries for {endpoint}")

    def get(self, endpoint: str) -> dict[str, Any]:
        url = f"{self.settings.base_url.rstrip('/')}/{endpoint.lstrip('/')}"
        req = Request(url, headers=self._headers(), method="GET")
        with urlopen(req, timeout=self.settings.timeout_s) as resp:
            return json.loads(resp.read().decode("utf-8"))
