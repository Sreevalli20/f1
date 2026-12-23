# Entity-Relationship Diagram — F1 Analytics DB

```mermaid
erDiagram
    meetings ||--o{ sessions : "meeting_key"
    meetings ||--o{ drivers : "meeting_key"
    meetings ||--o{ race_results : "meeting_key"
    meetings ||--o{ pit_stops : "meeting_key"
    meetings ||--o{ stints : "meeting_key"
    meetings ||--o{ race_weather : "meeting_key"

    sessions ||--o{ drivers : "session_key"
    sessions ||--o{ race_results : "session_key"
    sessions ||--o{ pit_stops : "session_key"
    sessions ||--o{ stints : "session_key"
    sessions ||--o{ race_weather : "session_key"

    teams ||--o{ drivers : "team_name"

    meetings {
        int meeting_key PK
        text meeting_name
        text location
        text country_name
        text circuit_short_name
        text date_start
        int year
    }
    sessions {
        int session_key PK
        text session_type
        text session_name
        text date_start
        text date_end
        int meeting_key FK
        int year
    }
    teams {
        int team_key PK
        text team_name UK
        text team_colour
    }
    drivers {
        int driver_id PK
        int session_key FK
        int meeting_key FK
        int driver_number
        text full_name
        text team_name FK
        text team_colour
    }
    race_results {
        int result_id PK
        int session_key FK
        int driver_number
        int position
        int number_of_laps
        real points
        int dnf
        int dns
        int dsq
        real gap_to_leader
    }
    pit_stops {
        int pit_id PK
        int session_key FK
        int driver_number
        text pit_date
        int lap_number
        real lane_duration
        real stop_duration
        real pit_duration
    }
    stints {
        int stint_id PK
        int session_key FK
        int driver_number
        int stint_number
        int lap_start
        int lap_end
        text compound
    }
    race_weather {
        int weather_id PK
        int session_key FK
        text sample_date
        real air_temperature
        real track_temperature
        real humidity
        real rainfall
        real wind_speed
    }
```

## Key relationships

- A **meeting** (Grand Prix weekend) has many **sessions** (practice, qualifying, race, sprint).
- A **session** has many **drivers**, **race_results**, **pit_stops**, **stints** and **race_weather** samples.
- Driver identity within a session = `(session_key, driver_number)` — the same
  `driver_number` may map to different drivers across sessions, and a driver may
  change `team_name` between sessions (mid-season transfers are preserved).
- `teams` is a lookup keyed by `team_name`; `team_colour` stores the official
  OpenF1/F1 hex colour.
