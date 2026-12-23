-- Calendar and Sessions analytics queries
-- Marker format: -- @name <query_name> followed by SQL until next marker.

-- @race_calendar
-- Race calendar for the season with days between races (LAG window function).
SELECT
    s.session_key,
    m.meeting_key,
    m.meeting_name,
    m.location,
    m.country_name,
    m.country_code,
    s.circuit_short_name AS circuit,
    substr(s.date_start, 1, 10) AS race_date,
    s.date_start,
    (SELECT COUNT(*) FROM race_results rr WHERE rr.session_key = s.session_key) AS classified_entries,
    JULIANDAY(substr(s.date_start,1,10))
        - JULIANDAY(LAG(substr(s.date_start,1,10)) OVER (ORDER BY s.date_start)) AS days_since_previous
FROM sessions s
JOIN meetings m ON m.meeting_key = s.meeting_key
WHERE s.year = :year
  AND s.session_type = 'Race' AND s.session_name = 'Race'
  AND COALESCE(s.is_cancelled, 0) = 0
ORDER BY s.date_start;

-- @session_type_summary
-- Count of sessions by type for the season.
SELECT session_type, COUNT(*) AS session_count
FROM sessions
WHERE year = :year
GROUP BY session_type
ORDER BY session_count DESC;

-- @meetings_list
-- All meetings (Grands Prix + testing) for the season.
SELECT meeting_key, meeting_name, meeting_official_name, location,
       country_name, circuit_short_name AS circuit,
       substr(date_start,1,10) AS date_start, substr(date_end,1,10) AS date_end
FROM meetings
WHERE year = :year
ORDER BY date_start;

-- @race_sessions_with_results
-- Race sessions that have classification data, with entry counts.
SELECT s.session_key, m.meeting_name, s.circuit_short_name AS circuit,
       substr(s.date_start,1,10) AS race_date,
       COUNT(rr.result_id) AS entries,
       SUM(CASE WHEN rr.dnf = 1 THEN 1 ELSE 0 END) AS dnfs
FROM sessions s
JOIN meetings m ON m.meeting_key = s.meeting_key
LEFT JOIN race_results rr ON rr.session_key = s.session_key
WHERE s.year = :year AND s.session_type = 'Race' AND s.session_name = 'Race' AND COALESCE(s.is_cancelled,0)=0
GROUP BY s.session_key
ORDER BY s.date_start;

-- @circuit_race_counts
-- How many race sessions each circuit hosted.
SELECT m.circuit_short_name AS circuit, m.location, COUNT(*) AS races
FROM sessions s JOIN meetings m ON m.meeting_key = s.meeting_key
WHERE s.year = :year AND s.session_type = 'Race' AND s.session_name = 'Race' AND COALESCE(s.is_cancelled,0)=0
GROUP BY m.circuit_key
ORDER BY races DESC;

-- @season_bounds
-- First and last race dates for the season.
SELECT MIN(substr(date_start,1,10)) AS first_race, MAX(substr(date_start,1,10)) AS last_race,
       COUNT(*) AS race_count
FROM sessions
WHERE year = :year AND session_type = 'Race' AND session_name = 'Race' AND COALESCE(is_cancelled,0)=0;
