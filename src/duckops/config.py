from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    produck_api_key: str
    base_url: str = "https://agentic.tryproduck.com/api/v1"
    mcp_url: str = "https://agentic.tryproduck.com/mcp"
    timeout_s: int = 30
    max_retries: int = 3

    @classmethod
    def from_env(cls) -> "Settings":
        key = os.getenv("PRODUCK_API_KEY", "").strip()
        if not key:
            raise RuntimeError("Missing PRODUCK_API_KEY in environment")
        return cls(produck_api_key=key)
