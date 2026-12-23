"""Shared OpenF1 API client: retries, timeouts, rate limiting, raw backups."""
import json
import logging
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

from src.database.connection import RAW_DIR

log = logging.getLogger("f1.etl")

BASE_URL = "https://api.openf1.org/v1"
MIN_INTERVAL = 1.1  # seconds between requests (free-tier friendly)
_last_request = 0.0


def _throttle() -> None:
    global _last_request
    wait = MIN_INTERVAL - (time.monotonic() - _last_request)
    if wait > 0:
        time.sleep(wait)
    _last_request = time.monotonic()


def fetch(endpoint: str, params: dict | None = None, retries: int = 4) -> list[dict]:
    """GET an OpenF1 endpoint with retries. Returns parsed JSON list."""
    url = f"{BASE_URL}/{endpoint.lstrip('/')}"
    params = dict(params or {})
    last_err = None
    for attempt in range(retries):
        _throttle()
        try:
            resp = requests.get(url, params=params, timeout=60)
            if resp.status_code == 429:
                retry_after = float(resp.headers.get("Retry-After", 5 * (attempt + 1)))
                log.warning("Rate limited on %s; sleeping %.1fs", endpoint, retry_after)
                time.sleep(retry_after)
                continue
            if resp.status_code == 404:
                log.info("No data for %s params=%s (404)", endpoint, params)
                return []
            resp.raise_for_status()
            data = resp.json()
            if isinstance(data, dict):  # e.g. {"detail": "No results found."}
                if "detail" in data and "No results" in str(data["detail"]):
                    return []
                raise ValueError(f"Unexpected payload: {data}")
            _backup(endpoint, params, data)
            return data
        except (requests.RequestException, ValueError) as exc:
            last_err = exc
            backoff = 2 ** attempt
            log.warning("Attempt %d for %s failed: %s (retry in %ds)",
                        attempt + 1, endpoint, exc, backoff)
            time.sleep(backoff)
    raise RuntimeError(f"Endpoint {endpoint} params={params} failed after {retries} tries: {last_err}")


def _backup(endpoint: str, params: dict, data: list) -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    safe_params = "_".join(f"{k}={v}" for k, v in sorted(params.items())) or "all"
    safe_endpoint = endpoint.replace("/", "_")
    path = RAW_DIR / f"{stamp}_{safe_endpoint}_{safe_params}.json"
    try:
        path.write_text(json.dumps({"endpoint": endpoint, "params": params,
                                    "fetched_at": stamp, "count": len(data),
                                    "data": data}), encoding="utf-8")
    except OSError as exc:
        log.warning("Raw backup failed for %s: %s", path, exc)
