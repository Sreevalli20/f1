# Data Sources

All data comes from the public OpenF1 API: `https://api.openf1.org/v1/`

| Endpoint | Used for | Auth |
|---|---|---|
| `meetings?year=` | Grand Prix calendar | none |
| `sessions?year=` | Session types & times | none |
| `drivers?session_key=` | Driver roster per session | none |
| `session_result?session_key=` | Classification | none |
| `pit?session_key=` | Pit-stop timing | none |
| `stints?session_key=` | Tyre stints | none |
| `weather?session_key=` | Weather samples | none |

Notes:

- Detail endpoints do not support `?year=` — the ETL iterates race sessions.
- A 404 from a detail endpoint means "no data for this session" (treated as empty).
- 429 responses are retried with `Retry-After`/exponential backoff; requests are
  paced at ~1 request/1.1 s.
- Raw JSON responses are archived under `data/raw/` on every fetch.
- Live timing endpoints require an authenticated OpenF1 plan and are not used.
