# F1 Pit Wall

A premium Formula 1 race-strategy and motorsport-intelligence web application
built on **real historical data** from the [OpenF1 API](https://api.openf1.org)
— no API keys, no fabricated statistics, no simulated telemetry.

![stack](https://img.shields.io/badge/react-18-61DAFB) ![fastapi](https://img.shields.io/badge/fastapi-0.115+-009688) ![data](https://img.shields.io/badge/data-OpenF1%202025-success)

## Architecture

- **Frontend:** React 18, Vite, TypeScript, Tailwind CSS, shadcn-style UI
  primitives, Lucide icons, Plotly.js, Framer Motion.
- **Backend:** FastAPI + SQLAlchemy serving both `/api/*` and the compiled React
  application from one web service.
- **Database:** existing verified SQLite database at `database/f1_analytics.db`,
  accessed read-only for analytics.
- **Analytics:** existing named SQL queries in `sql/analytics/` and existing ETL
  modules in `src/etl/` are reused unchanged.

## Application pages

| Route | Contents |
|---|---|
| `#/` | Season KPIs, race winners, constructor & driver championships, race calendar |
| `#/races` | Race selector, classification, tyre-stint timeline, pit stops, session weather |
| `#/drivers` | Driver search/filter, profiles, team transitions, race-by-race results, trends |
| `#/teams` | Constructor comparison, head-to-head mode, pit rankings, driver rosters |
| `#/strategy` | Stop-strategy analysis, tyre compounds, longest stints, fastest stops |
| `#/live` | Session calendar/status and latest verified classification; live telemetry unavailable without OpenF1 auth |
| `#/weather` | Track/air temps, rain detection, temperature bands, weather–pit correlation |

## API

The backend exposes the required endpoints under `/api`, including:

- `/api/health`
- `/api/season/overview`, `/api/season/calendar`, `/api/season/standings`
- `/api/races`, `/api/races/{session_key}`, `/results`, `/pit-stops`, `/stints`, `/weather`
- `/api/drivers`, `/api/drivers/{driver_number}`
- `/api/teams`, `/api/teams/comparison`
- `/api/strategy/overview`, `/api/strategy/leaderboards`
- `/api/weather/overview`
- `/api/live/status`

Interactive API documentation is available at `/api/docs` when the service is
running.

## Quick start

### Backend only

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn backend.main:app --reload --port 8000
```

If the database is missing, build it once from the verified ETL pipeline:

```bash
python -m src.etl.run_pipeline --year 2025
```

### Frontend development

```bash
cd frontend
npm install
npm run dev
```

The Vite dev server proxies `/api` to `http://127.0.0.1:8000`.

### Production build

```bash
cd frontend
npm run build
cd ..
python -m uvicorn backend.main:app --host 0.0.0.0 --port 10000
```

FastAPI serves `frontend/dist` automatically when it exists.

## Render deployment

`render.yaml` defines a single Docker web service:

- Docker multi-stage build: Node builds the React app, Python runs FastAPI.
- SQLite database is bundled in the image and opened read-only.
- Health check: `GET /api/health`.
- No paid API keys, database credentials, or environment secrets are required for
  historical analytics.
- Live telemetry remains explicitly unavailable unless an authenticated OpenF1
  plan is configured; the app never fabricates live data.

Deploy by pushing `main` to GitHub and creating the service from `render.yaml`
or the Dockerfile directly.

## Database

SQLite schema is in `sql/schema.sql` (mirrored at `database/schema.sql`):

- `meetings`, `sessions` — calendar & event metadata
- `teams`, `drivers` — per-session roster incl. team + team colour
- `race_results` — classification
- `pit_stops`, `stints` — pit timing & tyre stints
- `race_weather` — weather samples per session
- `etl_runs` — extraction audit log

Every table carries `raw_json` preserving the original source record.

## Data source & methodology

- Source: `https://api.openf1.org/v1/` historical endpoints.
- Scope: 2025 non-cancelled `Race` sessions.
- The browser never calls OpenF1 directly; all UI data comes from the API and
  database.
- Strategy classification: `stint_count − 1`, falling back to pit records;
  missing data is `UNKNOWN`, not assumed zero-stop.
- Driver identity is by `full_name`; team attribution is per session, preserving
  mid-season constructor changes.

## Testing

```bash
python -m pytest -q
cd frontend && npm run build
```

Tests cover schema/constraints, ETL idempotency, all 26 named analytics queries,
real-database integrity, and API endpoint smoke tests.

## Known limitations

- Only the verified 2025 race sessions are included.
- `pit.stop_duration`/`lane_duration` can be null in the source; the UI shows `—`.
- Some sessions may legitimately lack pit or weather records.
- Driver identity is by `full_name` because OpenF1 has no persistent driver ID.
- Live timing requires an authenticated OpenF1 subscription and is intentionally
  not simulated.

## Documentation

- `reports/VALIDATION_2025.md` — dataset validation report
- `docs/ER_DIAGRAM.md` — database ER diagram
- `docs/DATA_SOURCES.md` — endpoint documentation & caveats
