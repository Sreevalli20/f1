"""API smoke tests against the real analytics database."""
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.main import app

DB = Path(__file__).resolve().parents[1] / "database" / "f1_analytics.db"
pytestmark = pytest.mark.skipif(not DB.exists(), reason="database not built")

client = TestClient(app)


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["database"] == "available"
    assert payload["table_counts"]["race_results"] > 0
    assert payload["live_telemetry"] is False


@pytest.mark.parametrize(
    "path",
    [
        "/api/season/overview?year=2025",
        "/api/season/calendar?year=2025",
        "/api/season/standings?year=2025",
        "/api/races?year=2025",
        "/api/races/9693",
        "/api/races/9693/results",
        "/api/races/9693/pit-stops",
        "/api/races/9693/stints",
        "/api/races/9693/weather",
        "/api/drivers?year=2025",
        "/api/drivers/1?year=2025",
        "/api/teams?year=2025",
        "/api/teams/comparison?year=2025&team_a=Ferrari&team_b=McLaren",
        "/api/strategy/overview?year=2025",
        "/api/strategy/leaderboards?year=2025",
        "/api/weather/overview?year=2025",
        "/api/live/status",
    ],
)
def test_required_endpoints_return_data(path):
    response = client.get(path)
    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload is not None


def test_live_status_reports_missing_authorization():
    response = client.get("/api/live/status")
    assert response.status_code == 200
    payload = response.json()
    assert payload["live_available"] is False
    assert payload["authorization"] in {"missing", "present"}
    assert "telemetry" in payload["message"].lower() or "timing" in payload["message"].lower()


def test_missing_race_returns_404():
    response = client.get("/api/races/999999999")
    assert response.status_code == 404
