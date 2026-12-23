"""FastAPI application for F1 Pit Wall."""
import logging
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from backend import services
from backend.config import get_settings
from src.utils.logging_config import setup_logging

setup_logging()
settings = get_settings()
logging.getLogger().setLevel(settings.log_level)
logger = logging.getLogger("f1.api")

ROOT = Path(__file__).resolve().parents[1]
DIST_DIR = ROOT / "frontend" / "dist"

app = FastAPI(
    title="F1 Pit Wall API",
    description="Formula 1 2025 intelligence API backed by verified OpenF1 records.",
    version="1.0.0",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
)


@app.exception_handler(FileNotFoundError)
async def database_missing(_: Request, exc: FileNotFoundError):
    return JSONResponse(status_code=503, content={"detail": str(exc)})


@app.exception_handler(KeyError)
async def not_found(_: Request, exc: KeyError):
    return JSONResponse(status_code=404, content={"detail": str(exc.args[0])})


@app.exception_handler(ValueError)
async def bad_value(_: Request, exc: ValueError):
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.exception_handler(Exception)
async def unhandled(_: Request, exc: Exception):
    logger.exception("Unhandled API error")
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.get("/api/health")
def health():
    return services.health_payload()


@app.get("/api/season/overview")
def season_overview(year: int = Query(2025, ge=2000, le=2100)):
    return services.season_overview(year)


@app.get("/api/season/calendar")
def season_calendar(year: int = Query(2025, ge=2000, le=2100)):
    return services.season_calendar(year)


@app.get("/api/season/standings")
def season_standings(year: int = Query(2025, ge=2000, le=2100)):
    return services.season_standings(year)


@app.get("/api/races")
def races(year: int = Query(2025, ge=2000, le=2100), q: str | None = Query(None)):
    return services.races(year, q)


@app.get("/api/races/{session_key}")
def race_detail(session_key: int):
    return services.race_detail(session_key)


@app.get("/api/races/{session_key}/results")
def race_results(session_key: int):
    return services.race_results(session_key)


@app.get("/api/races/{session_key}/pit-stops")
def race_pit_stops(session_key: int):
    return services.race_pit_stops(session_key)


@app.get("/api/races/{session_key}/stints")
def race_stints(session_key: int):
    return services.race_stints(session_key)


@app.get("/api/races/{session_key}/weather")
def race_weather(session_key: int):
    return services.race_weather(session_key)


@app.get("/api/drivers")
def drivers(
    year: int = Query(2025, ge=2000, le=2100),
    q: str | None = Query(None),
    team: str | None = Query(None),
):
    return services.drivers(year, q, team)


@app.get("/api/drivers/{driver_number}")
def driver_detail(
    driver_number: int,
    year: int = Query(2025, ge=2000, le=2100),
):
    return services.driver_detail(driver_number, year)


@app.get("/api/teams")
def teams(year: int = Query(2025, ge=2000, le=2100)):
    return services.teams(year)


@app.get("/api/teams/comparison")
def team_comparison(
    year: int = Query(2025, ge=2000, le=2100),
    team_a: str | None = Query(None),
    team_b: str | None = Query(None),
):
    return services.team_comparison(year, team_a, team_b)


@app.get("/api/strategy/overview")
def strategy_overview(
    year: int = Query(2025, ge=2000, le=2100),
    session_key: int | None = Query(None),
):
    return services.strategy_overview(year, session_key)


@app.get("/api/strategy/leaderboards")
def strategy_leaderboards(year: int = Query(2025, ge=2000, le=2100)):
    return services.strategy_leaderboards(year)


@app.get("/api/weather/overview")
def weather_overview(
    year: int = Query(2025, ge=2000, le=2100),
    session_key: int | None = Query(None),
):
    return services.weather_overview(year, session_key)


@app.get("/api/live/status")
def live_status():
    return services.live_status_payload()


if DIST_DIR.exists():
    app.mount("/", StaticFiles(directory=DIST_DIR, html=True), name="frontend")
