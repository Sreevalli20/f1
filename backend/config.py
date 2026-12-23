"""Production configuration for the F1 Pit Wall API."""
import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    database_path: Path
    host: str
    port: int
    log_level: str
    openf1_api_key_configured: bool


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    root = Path(__file__).resolve().parents[1]
    return Settings(
        database_path=Path(os.environ.get("F1_DB_PATH", root / "database" / "f1_analytics.db")),
        host=os.environ.get("HOST", "0.0.0.0"),
        port=int(os.environ.get("PORT", "10000")),
        log_level=os.environ.get("LOG_LEVEL", "INFO").upper(),
        openf1_api_key_configured=bool(
            os.environ.get("OPENF1_API_KEY") or os.environ.get("OPENF1_AUTH_TOKEN")
        ),
    )
