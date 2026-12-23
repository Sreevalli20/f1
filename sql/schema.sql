-- F1 Pit Wall Explorer — SQLite schema (2025 season)
-- Source: https://api.openf1.org/v1/  (historical data, no auth required)

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS meetings (
    meeting_key        INTEGER PRIMARY KEY,
    meeting_name       TEXT,
    meeting_official_name TEXT,
    location           TEXT,
    country_key        INTEGER,
    country_code       TEXT,
    country_name       TEXT,
    circuit_key        INTEGER,
    circuit_short_name TEXT,
    circuit_type       TEXT,
    gmt_offset         TEXT,
    date_start         TEXT,
    date_end           TEXT,
    year               INTEGER,
    is_cancelled       INTEGER,
    raw_json           TEXT
);

CREATE TABLE IF NOT EXISTS sessions (
    session_key   INTEGER PRIMARY KEY,
    session_type  TEXT,
    session_name  TEXT,
    date_start    TEXT,
    date_end      TEXT,
    meeting_key   INTEGER NOT NULL REFERENCES meetings(meeting_key),
    circuit_key   INTEGER,
    circuit_short_name TEXT,
    country_key   INTEGER,
    country_code  TEXT,
    country_name  TEXT,
    location      TEXT,
    gmt_offset    TEXT,
    year          INTEGER,
    is_cancelled  INTEGER,
    raw_json      TEXT
);
CREATE INDEX IF NOT EXISTS idx_sessions_meeting ON sessions(meeting_key);
CREATE INDEX IF NOT EXISTS idx_sessions_year ON sessions(year);
CREATE INDEX IF NOT EXISTS idx_sessions_type ON sessions(session_type);

CREATE TABLE IF NOT EXISTS teams (
    team_key    INTEGER PRIMARY KEY AUTOINCREMENT,
    team_name   TEXT NOT NULL UNIQUE,
    team_colour TEXT
);

CREATE TABLE IF NOT EXISTS drivers (
    driver_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    session_key    INTEGER NOT NULL REFERENCES sessions(session_key),
    meeting_key    INTEGER NOT NULL REFERENCES meetings(meeting_key),
    driver_number  INTEGER NOT NULL,
    broadcast_name TEXT,
    full_name      TEXT,
    name_acronym   TEXT,
    first_name     TEXT,
    last_name      TEXT,
    team_name      TEXT REFERENCES teams(team_name),
    team_colour    TEXT,
    country_code   TEXT,
    headshot_url   TEXT,
    raw_json       TEXT,
    UNIQUE (session_key, driver_number)
);
CREATE INDEX IF NOT EXISTS idx_drivers_session ON drivers(session_key);
CREATE INDEX IF NOT EXISTS idx_drivers_number ON drivers(driver_number);
CREATE INDEX IF NOT EXISTS idx_drivers_team ON drivers(team_name);
CREATE INDEX IF NOT EXISTS idx_drivers_name ON drivers(full_name);

CREATE TABLE IF NOT EXISTS race_results (
    result_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    session_key    INTEGER NOT NULL REFERENCES sessions(session_key),
    meeting_key    INTEGER NOT NULL REFERENCES meetings(meeting_key),
    driver_number  INTEGER NOT NULL,
    position       INTEGER,
    number_of_laps INTEGER,
    points         REAL,
    dnf            INTEGER,
    dns            INTEGER,
    dsq            INTEGER,
    duration       REAL,
    gap_to_leader  REAL,
    raw_json       TEXT,
    UNIQUE (session_key, driver_number)
);
CREATE INDEX IF NOT EXISTS idx_results_session ON race_results(session_key);
CREATE INDEX IF NOT EXISTS idx_results_position ON race_results(position);
CREATE INDEX IF NOT EXISTS idx_results_driver ON race_results(driver_number);
CREATE INDEX IF NOT EXISTS idx_results_meeting ON race_results(meeting_key);

CREATE TABLE IF NOT EXISTS pit_stops (
    pit_id          INTEGER PRIMARY KEY AUTOINCREMENT,
    session_key     INTEGER NOT NULL REFERENCES sessions(session_key),
    meeting_key     INTEGER NOT NULL REFERENCES meetings(meeting_key),
    driver_number   INTEGER NOT NULL,
    pit_date        TEXT,
    lap_number      INTEGER,
    lane_duration   REAL,
    stop_duration   REAL,
    pit_duration    REAL,
    raw_json        TEXT,
    UNIQUE (session_key, driver_number, pit_date, lap_number)
);
CREATE INDEX IF NOT EXISTS idx_pit_session ON pit_stops(session_key);
CREATE INDEX IF NOT EXISTS idx_pit_driver ON pit_stops(driver_number);
CREATE INDEX IF NOT EXISTS idx_pit_meeting ON pit_stops(meeting_key);

CREATE TABLE IF NOT EXISTS stints (
    stint_id           INTEGER PRIMARY KEY AUTOINCREMENT,
    session_key        INTEGER NOT NULL REFERENCES sessions(session_key),
    meeting_key        INTEGER NOT NULL REFERENCES meetings(meeting_key),
    driver_number      INTEGER NOT NULL,
    stint_number       INTEGER NOT NULL,
    lap_start          INTEGER,
    lap_end            INTEGER,
    compound           TEXT,
    tyre_age_at_start  INTEGER,
    raw_json           TEXT,
    UNIQUE (session_key, driver_number, stint_number)
);
CREATE INDEX IF NOT EXISTS idx_stints_session ON stints(session_key);
CREATE INDEX IF NOT EXISTS idx_stints_driver ON stints(driver_number);
CREATE INDEX IF NOT EXISTS idx_stints_compound ON stints(compound);
CREATE INDEX IF NOT EXISTS idx_stints_meeting ON stints(meeting_key);

CREATE TABLE IF NOT EXISTS race_weather (
    weather_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    session_key       INTEGER NOT NULL REFERENCES sessions(session_key),
    meeting_key       INTEGER NOT NULL REFERENCES meetings(meeting_key),
    sample_date       TEXT,
    wind_direction    REAL,
    air_temperature   REAL,
    humidity          REAL,
    pressure          REAL,
    rainfall          REAL,
    wind_speed        REAL,
    track_temperature REAL,
    raw_json          TEXT,
    UNIQUE (session_key, sample_date)
);
CREATE INDEX IF NOT EXISTS idx_weather_session ON race_weather(session_key);
CREATE INDEX IF NOT EXISTS idx_weather_meeting ON race_weather(meeting_key);

-- ETL run log
CREATE TABLE IF NOT EXISTS etl_runs (
    run_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    endpoint     TEXT NOT NULL,
    params       TEXT,
    records      INTEGER,
    status       TEXT,
    message      TEXT,
    started_at   TEXT,
    finished_at  TEXT
);
