-- Pit Stops and Tyre Strategy analytics queries

-- @pit_summary_by_session
-- Pit-stop counts and average durations per race.
SELECT s.session_key, m.meeting_name, s.circuit_short_name AS circuit,
       COUNT(p.pit_id) AS total_stops,
       ROUND(AVG(p.pit_duration), 3) AS avg_pit_duration,
       MIN(p.pit_duration) AS fastest_stop,
       COUNT(DISTINCT p.driver_number) AS drivers_pitting
FROM sessions s
JOIN meetings m ON m.meeting_key = s.meeting_key
LEFT JOIN pit_stops p ON p.session_key = s.session_key
WHERE s.year = :year AND s.session_type = 'Race' AND s.session_name = 'Race' AND COALESCE(s.is_cancelled,0)=0
GROUP BY s.session_key
ORDER BY s.date_start;

-- @fastest_pit_stops
-- Fastest recorded pit stops of the season (stationary time preferred).
SELECT p.session_key, m.meeting_name, s.circuit_short_name AS circuit,
       d.full_name AS driver, d.team_name, p.lap_number,
       p.lane_duration, p.stop_duration, p.pit_duration, p.pit_date
FROM pit_stops p
JOIN sessions s ON s.session_key = p.session_key
JOIN meetings m ON m.meeting_key = s.meeting_key
LEFT JOIN drivers d ON d.session_key = p.session_key AND d.driver_number = p.driver_number
WHERE s.year = :year AND p.pit_duration IS NOT NULL
ORDER BY p.pit_duration ASC
LIMIT :limit;

-- @pit_stops_by_driver
-- Pit-stop stats per driver for a given session.
SELECT d.full_name AS driver, d.team_name, d.team_colour,
       COUNT(p.pit_id) AS stops,
       ROUND(AVG(p.pit_duration),3) AS avg_duration,
       MIN(p.pit_duration) AS best_duration,
       MAX(p.pit_duration) AS worst_duration
FROM drivers d
LEFT JOIN pit_stops p ON p.session_key = d.session_key AND p.driver_number = d.driver_number
JOIN sessions s ON s.session_key = d.session_key
WHERE s.year = :year AND s.session_key = :session_key
  AND s.session_type = 'Race' AND s.session_name = 'Race' AND COALESCE(s.is_cancelled,0)=0
GROUP BY d.driver_number
ORDER BY avg_duration;

-- @tyre_compound_usage
-- Compound usage counts across the season.
SELECT st.compound, COUNT(*) AS stints,
       ROUND(AVG(st.lap_end - st.lap_start + 1),1) AS avg_stint_laps
FROM stints st
JOIN sessions s ON s.session_key = st.session_key
WHERE s.year = :year AND s.session_type = 'Race' AND s.session_name = 'Race' AND COALESCE(s.is_cancelled,0)=0
  AND st.compound IS NOT NULL
GROUP BY st.compound
ORDER BY stints DESC;

-- @stint_lengths
-- Longest stints of the season.
SELECT st.session_key, m.meeting_name, s.circuit_short_name AS circuit,
       d.full_name AS driver, d.team_name, st.compound, st.stint_number,
       st.lap_start, st.lap_end, (st.lap_end - st.lap_start + 1) AS stint_laps
FROM stints st
JOIN sessions s ON s.session_key = st.session_key
JOIN meetings m ON m.meeting_key = s.meeting_key
LEFT JOIN drivers d ON d.session_key = st.session_key AND d.driver_number = st.driver_number
WHERE s.year = :year AND s.session_type = 'Race' AND s.session_name = 'Race' AND COALESCE(s.is_cancelled,0)=0
  AND st.lap_start IS NOT NULL AND st.lap_end IS NOT NULL
ORDER BY stint_laps DESC
LIMIT :limit;

-- @strategy_per_driver
-- Stop-count strategy classification per driver per race.
-- Stop count derives from stint count (stints - 1) when stint data exists,
-- falling back to pit-stop record counts. Drivers with neither are 'UNKNOWN'.
WITH stint_counts AS (
    SELECT session_key, driver_number, COUNT(*) AS stint_total
    FROM stints GROUP BY session_key, driver_number
),
stop_counts AS (
    SELECT rr.session_key, rr.driver_number,
           COALESCE(sc.stint_total - 1,
                    (SELECT COUNT(*) FROM pit_stops p
                     WHERE p.session_key = rr.session_key
                       AND p.driver_number = rr.driver_number)) AS stops
    FROM race_results rr
    LEFT JOIN stint_counts sc ON sc.session_key = rr.session_key
        AND sc.driver_number = rr.driver_number
)
SELECT s.session_key, m.meeting_name, d.full_name AS driver, d.team_name,
       sc.stops,
       CASE
           WHEN sc.stops IS NULL THEN 'UNKNOWN'
           WHEN sc.stops = 0 THEN 'ZERO_STOP'
           WHEN sc.stops = 1 THEN 'ONE_STOP'
           WHEN sc.stops = 2 THEN 'TWO_STOP'
           WHEN sc.stops = 3 THEN 'THREE_STOP'
           ELSE 'FOUR_PLUS_STOP'
       END AS strategy,
       rr.position, rr.points, rr.dnf, rr.dsq
FROM stop_counts sc
JOIN race_results rr ON rr.session_key = sc.session_key
    AND rr.driver_number = sc.driver_number
JOIN sessions s ON s.session_key = sc.session_key
JOIN meetings m ON m.meeting_key = s.meeting_key
JOIN drivers d ON d.session_key = sc.session_key AND d.driver_number = sc.driver_number
WHERE s.year = :year AND s.session_type = 'Race' AND s.session_name = 'Race' AND COALESCE(s.is_cancelled,0)=0;

-- @avg_position_by_strategy
-- Average finishing position grouped by pit-stop strategy.
SELECT strategy,
       COUNT(*) AS runs,
       ROUND(AVG(CASE WHEN position IS NOT NULL THEN position END), 2) AS avg_position,
       SUM(CASE WHEN position = 1 THEN 1 ELSE 0 END) AS wins,
       SUM(points) AS total_points
FROM (
    SELECT *, CASE
        WHEN stops IS NULL THEN 'UNKNOWN'
        WHEN stops = 0 THEN 'ZERO_STOP'
        WHEN stops = 1 THEN 'ONE_STOP'
        WHEN stops = 2 THEN 'TWO_STOP'
        WHEN stops = 3 THEN 'THREE_STOP'
        ELSE 'FOUR_PLUS_STOP'
    END AS strategy
    FROM (
        SELECT rr.session_key, rr.driver_number, rr.position, rr.points,
               COALESCE((SELECT COUNT(*) FROM stints st
                         WHERE st.session_key = rr.session_key
                           AND st.driver_number = rr.driver_number) - 1,
                        (SELECT COUNT(*) FROM pit_stops p
                         WHERE p.session_key = rr.session_key
                           AND p.driver_number = rr.driver_number)) AS stops
        FROM race_results rr
        JOIN sessions s ON s.session_key = rr.session_key
        WHERE s.year = :year AND s.session_type = 'Race' AND s.session_name = 'Race' AND COALESCE(s.is_cancelled,0)=0
    )
)
GROUP BY strategy
ORDER BY avg_position;

-- @team_pit_rankings
-- Constructor pit-stop performance ranking.
SELECT d.team_name, d.team_colour,
       COUNT(p.pit_id) AS total_stops,
       ROUND(AVG(p.pit_duration), 3) AS avg_pit_duration,
       MIN(p.pit_duration) AS fastest_stop,
       COUNT(DISTINCT p.driver_number || '-' || p.session_key) AS driver_races
FROM pit_stops p
JOIN sessions s ON s.session_key = p.session_key
JOIN drivers d ON d.session_key = p.session_key AND d.driver_number = p.driver_number
WHERE s.year = :year AND s.session_type = 'Race' AND s.session_name = 'Race' AND COALESCE(s.is_cancelled,0)=0
  AND p.pit_duration IS NOT NULL
GROUP BY d.team_name
ORDER BY avg_pit_duration ASC;

-- @winning_start_tyres
-- Starting compound (first stint) of race winners.
SELECT d.full_name AS driver, m.meeting_name, st.compound AS starting_compound
FROM race_results rr
JOIN sessions s ON s.session_key = rr.session_key
JOIN meetings m ON m.meeting_key = s.meeting_key
JOIN drivers d ON d.session_key = rr.session_key AND d.driver_number = rr.driver_number
JOIN stints st ON st.session_key = rr.session_key
    AND st.driver_number = rr.driver_number AND st.stint_number = 1
WHERE s.year = :year AND s.session_type = 'Race' AND s.session_name = 'Race' AND COALESCE(s.is_cancelled,0)=0
  AND rr.position = 1
ORDER BY s.date_start;

-- @strategy_by_race
-- Strategy distribution for a single race.
SELECT strategy, COUNT(*) AS drivers
FROM (
    SELECT CASE
        WHEN stops IS NULL THEN 'UNKNOWN'
        WHEN stops = 0 THEN 'ZERO_STOP'
        WHEN stops = 1 THEN 'ONE_STOP'
        WHEN stops = 2 THEN 'TWO_STOP'
        WHEN stops = 3 THEN 'THREE_STOP'
        ELSE 'FOUR_PLUS_STOP'
    END AS strategy
    FROM (
        SELECT rr.driver_number,
               COALESCE((SELECT COUNT(*) FROM stints st
                         WHERE st.session_key = rr.session_key
                           AND st.driver_number = rr.driver_number) - 1,
                        (SELECT COUNT(*) FROM pit_stops p
                         WHERE p.session_key = rr.session_key
                           AND p.driver_number = rr.driver_number)) AS stops
        FROM race_results rr
        WHERE rr.session_key = :session_key
    )
)
GROUP BY strategy
ORDER BY drivers DESC;
