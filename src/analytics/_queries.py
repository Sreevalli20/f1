"""Load named SQL queries from sql/analytics/*.sql files."""
import re
from functools import lru_cache
from pathlib import Path

SQL_DIR = Path(__file__).resolve().parents[2] / "sql" / "analytics"
MARKER = re.compile(r"^--\s*@([A-Za-z0-9_]+)\s*$", re.MULTILINE)


@lru_cache(maxsize=1)
def load_queries() -> dict[str, str]:
    queries = {}
    for path in sorted(SQL_DIR.glob("*.sql")):
        text = path.read_text(encoding="utf-8")
        matches = list(MARKER.finditer(text))
        for i, m in enumerate(matches):
            start = m.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            body = text[start:end].strip()
            # strip leading comment lines of the query block itself
            lines = [ln for ln in body.splitlines()]
            while lines and (lines[0].strip().startswith("--") or not lines[0].strip()):
                lines.pop(0)
            queries[m.group(1)] = "\n".join(lines).strip().rstrip(";")
    return queries


def get_query(name: str) -> str:
    q = load_queries()
    if name not in q:
        raise KeyError(f"Unknown analytics query: {name}")
    return q[name]


def query_names() -> list[str]:
    return sorted(load_queries())
