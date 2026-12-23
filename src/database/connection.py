"""Database path resolution and engine helpers."""
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = Path(os.environ.get("F1_DB_PATH", PROJECT_ROOT / "database" / "f1_analytics.db"))
SCHEMA_PATH = PROJECT_ROOT / "sql" / "schema.sql"
RAW_DIR = PROJECT_ROOT / "data" / "raw"


def get_engine(readonly: bool = False):
    from sqlalchemy import create_engine

    url = f"sqlite:///{DB_PATH.as_posix()}"
    if readonly:
        url = f"sqlite:///file:{DB_PATH.as_posix()}?mode=ro&uri=true"
    connect_args = {"check_same_thread": False}
    if readonly:
        connect_args["uri"] = True
    return create_engine(url, connect_args=connect_args)


def ensure_schema(engine) -> None:
    from sqlalchemy import text

    sql = SCHEMA_PATH.read_text(encoding="utf-8")
    with engine.begin() as conn:
        for stmt in sql.split(";"):
            stmt = stmt.strip()
            if stmt:
                conn.execute(text(stmt))


def database_exists() -> bool:
    return DB_PATH.exists() and DB_PATH.stat().st_size > 0


def init_db() -> Path:
    """Create database file and schema if needed."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    engine = get_engine()
    ensure_schema(engine)
    return DB_PATH


if __name__ == "__main__":
    print(init_db())
