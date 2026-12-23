# F1 Pit Wall Explorer

A professional Formula 1 race-strategy and motorsport-intelligence application
built on **real historical data** from the [OpenF1 API](https://api.openf1.org)
— no API keys, no fabricated statistics, no simulated telemetry.

![stack](https://img.shields.io/badge/streamlit-1.40+-red) ![python](https://img.shields.io/badge/python-3.11+-blue) ![data](https://img.shields.io/badge/data-OpenF1%202025-success)

## What it does

Seven analytics pages over the complete **2025 Formula 1 season**:

| Page | Contents |
|---|---|
| Season Dashboard | Season KPIs, race winners, constructor & driver championships, race calendar |
| Race Explorer | Classification, tyre-stint timeline, pit stops, session weather per Grand Prix |
| Driver Intelligence | Driver profiles, team history (incl. mid-season moves), race-by-race results, position trends |
| Team Performance | Constructor comparison, pit-stop rankings, driver rosters |
| Strategy Lab | One-stop vs two-stop vs three-stop analysis, tyre compounds, longest stints, winning start tyres |
| Live Race Centre | Session calendar with verified status; **live telemetry unavailable** without OpenF1 auth — nothing is faked |
| Weather Intelligence | Track/air temps, rain detection, pit-stop vs weather correlation |

## Data source & collection

- **Source:** `https://api.openf1.org/v1/` public historical endpoints:
  `meetings`, `sessions`, `drivers`, `session_result`, `pit`, `stints`, `weather`.
- **Scope:** year 2025, non-cancelled `Race` sessions only (testing excluded).
- **ETL:** `src/etl/` — per-session fetch with retries, timeout, 429 backoff,
  ~1.1 s request pacing, raw JSON backups in `data/raw/`, idempotent upserts.
- Every UI statistic is computed by SQL in `sql/analytics/` (26 named queries:
  calendar/sessions, drivers/results, pit/strategy, weather) — never hardcoded.

## Quick start (local)

```bash
python -m venv .venv && .venv\Scripts\activate   # Windows
pip install -r requirements.txt
python -m src.etl.run_pipeline --year 2025      # builds database/f1_analytics.db
streamlit run app.py
```

Open http://localhost:8501 — the app reads `database/f1_analytics.db` in
read-only mode and makes **no API calls** while rendering.

## Deployment (Streamlit Community Cloud)

1. Push this repository to GitHub.
2. In Streamlit Community Cloud: **New app → select repo → main branch →
   `app.py`**. Root `requirements.txt` is picked up automatically.
3. Ensure `database/f1_analytics.db` is committed (it is the production DB).
4. No secrets or credentials are required.

The app degrades gracefully if the DB file is missing (shows setup
instructions instead of crashing).

## Database

SQLite, schema in `sql/schema.sql` (mirrored at `database/schema.sql`):

- `meetings`, `sessions` — calendar & event metadata
- `teams`, `drivers` — per-session roster incl. team + team colour
- `race_results` — classification (position, laps, gap, points, DNF/DNS/DSQ)
- `pit_stops`, `stints` — pit timing & tyre stints
- `race_weather` — ~60 s weather samples per session
- `etl_runs` — extraction audit log

Every table carries `raw_json` preserving the original source record.
Indexes on `session_key`, `meeting_key`, `driver_number`, `team_name`,
`position`, `compound`. Unique constraints enforce idempotent reloads.

See `docs/ER_DIAGRAM.md` for the entity-relationship diagram.

## Analytics methodology

- **Strategy classification:** stops per driver per race = `stint_count − 1`
  (preferred) else pit-record count; `UNKNOWN` when neither exists. A missing
  pit record is never treated as a zero-stop race.
- **Team attribution:** drivers are joined per `(session_key, driver_number)`,
  so mid-season constructor changes are handled correctly.
- **Gap to leader:** raw OpenF1 seconds; lapped cars show `+LAP`.
- **Weather:** session-level aggregates over all samples; races without
  weather rows are explicitly listed as unavailable.

## Live data

OpenF1 historical endpoints need no auth. **Live timing requires an
authenticated OpenF1 plan** — set `OPENF1_API_KEY` only if you extend the app;
this deployment intentionally shows a "LIVE TELEMETRY UNAVAILABLE" state and
never fabricates positions or telemetry.

## Testing

```bash
pytest tests/
```

- `test_database.py` — schema, constraints, indexes (in-memory fixture)
- `test_etl.py` — idempotent upserts, transforms (synthetic fixtures)
- `test_analytics.py` — all 26 named queries exist and execute
- `test_data_integrity.py` — real-DB checks: no duplicates, FK integrity,
  every race session has results

## Known limitations

- Only 2025 race sessions are ingested (per product scope).
- `pit.stop_duration`/`lane_duration` are sometimes null in the source; UI
  shows `—` rather than estimating.
- One session may legitimately have no pit data (404) — handled as empty.
- Weather coverage depends on source availability; missing races are listed.
- Driver identity is by `full_name` (OpenF1 has no persistent driver ID).

## Documentation

- `reports/VALIDATION_2025.md` — dataset validation report
- `docs/ER_DIAGRAM.md` — database ER diagram
- `docs/DATA_SOURCES.md` — endpoint documentation & caveats
