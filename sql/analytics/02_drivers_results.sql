-- Drivers and Results analytics queries

-- @driver_season_summary
-- Per-driver season totals. Driver identity = full_name; team history handled
-- via drivers table per session.
SELECT
    d.full_name AS driver,
    d.name_acronym AS acronym,
    COUNT(DISTINCT rr.session_key) AS races,
    SUM(CASE WHEN rr.position = 1 THEN 1 ELSE 0 END) AS wins,
    SUM(CASE WHEN rr.position <= 3 THEN 1 ELSE 0 END) AS podiums,
    SUM(CASE WHEN rr.dnf = 1 THEN 1 ELSE 0 END) AS dnfs,
    SUM(CASE WHEN rr.position IS NOT NULL THEN rr.points ELSE 0 END) AS points,
    ROUND(AVG(CASE WHEN rr.position IS NOT NULL THEN rr.position END), 2) AS avg_position,
    SUM(CASE WHEN rr.points > 0 THEN 1 ELSE 0 END) AS points_finishes
FROM race_results rr
JOIN sessions s ON s.session_key = rr.session_key
JOIN drivers d ON d.session_key = rr.session_key AND d.driver_number = rr.driver_number
WHERE s.year = :year AND s.session_type='Race' AND s.session_name='Race' AND COALESCE(s.is_cancelled,0)=0
GROUP BY d.full_name
ORDER BY points DESC;

-- @driver_race_results
-- Race-by-race results for one driver (matched by full_name).
SELECT
    s.session_key, m.meeting_name, m.location, s.circuit_short_name AS circuit,
    substr(s.date_start,1,10) AS race_date,
    d.team_name, d.team_colour,
    rr.position, rr.points, rr.number_of_laps, rr.gap_to_leader,
    rr.dnf, rr.dns, rr.dsq
FROM race_results rr
JOIN sessions s ON s.session_key = rr.session_key
JOIN meetings m ON m.meeting_key = s.meeting_key
JOIN drivers d ON d.session_key = rr.session_key AND d.driver_number = rr.driver_number
WHERE s.year = :year AND s.session_type='Race' AND s.session_name='Race' AND COALESCE(s.is_cancelled,0)=0 AND d.full_name = :driver_name
ORDER BY s.date_start;

-- @driver_team_transitions
-- Team changes for drivers across the season.
WITH seq AS (
    SELECT full_name, team_name,
           LAG(team_name) OVER (PARTITION BY full_name ORDER BY s.date_start) AS prev_team,
           s.date_start
    FROM drivers d JOIN sessions s ON s.session_key = d.session_key
    WHERE s.year = :year AND s.session_type='Race' AND s.session_name='Race' AND COALESCE(s.is_cancelled,0)=0
)
SELECT full_name AS driver, team_name AS new_team, prev_team AS previous_team,
       substr(date_start,1,10) AS changed_from_race
FROM seq
WHERE prev_team IS NOT NULL AND prev_team != team_name
ORDER BY date_start;

-- @driver_points_by_race
-- Points scored per race per driver (for position/points trend charts).
SELECT d.full_name AS driver, s.date_start, rr.points, rr.position
FROM race_results rr
JOIN sessions s ON s.session_key = rr.session_key
JOIN drivers d ON d.session_key = rr.session_key AND d.driver_number = rr.driver_number
WHERE s.year = :year AND s.session_type='Race' AND s.session_name='Race' AND COALESCE(s.is_cancelled,0)=0
ORDER BY d.full_name, s.date_start;

-- @drivers_by_team
-- Driver roster per constructor with race counts.
SELECT d.team_name, d.team_colour, d.full_name AS driver,
       COUNT(DISTINCT rr.session_key) AS races,
       SUM(rr.points) AS points
FROM drivers d
LEFT JOIN race_results rr ON rr.session_key = d.session_key
    AND rr.driver_number = d.driver_number
JOIN sessions s ON s.session_key = d.session_key
WHERE s.year = :year AND s.session_type = 'Race' AND s.session_name = 'Race' AND COALESCE(s.is_cancelled,0)=0
GROUP BY d.full_name, d.team_name
ORDER BY d.team_name, points DESC;

-- @championship_standings
-- Season standings by points (ties broken by wins then podiums).
SELECT driver, acronym, races, wins, podiums, dnfs, points,
       avg_position, points_finishes,
       RANK() OVER (ORDER BY points DESC, wins DESC, podiums DESC) AS championship_position
FROM (
    SELECT
        d.full_name AS driver, d.name_acronym AS acronym,
        COUNT(DISTINCT rr.session_key) AS races,
        SUM(CASE WHEN rr.position = 1 THEN 1 ELSE 0 END) AS wins,
        SUM(CASE WHEN rr.position <= 3 THEN 1 ELSE 0 END) AS podiums,
        SUM(CASE WHEN rr.dnf = 1 THEN 1 ELSE 0 END) AS dnfs,
        SUM(COALESCE(rr.points,0)) AS points,
        ROUND(AVG(CASE WHEN rr.position IS NOT NULL THEN rr.position END),2) AS avg_position,
        SUM(CASE WHEN rr.points > 0 THEN 1 ELSE 0 END) AS points_finishes
    FROM race_results rr
    JOIN sessions s ON s.session_key = rr.session_key
    JOIN drivers d ON d.session_key = rr.session_key AND d.driver_number = rr.driver_number
    WHERE s.year = :year AND s.session_type='Race' AND s.session_name='Race' AND COALESCE(s.is_cancelled,0)=0
    GROUP BY d.full_name, d.name_acronym
)
ORDER BY championship_position;

-- @top_finishers
-- Drivers ranked by number of race wins.
SELECT d.full_name AS driver, COUNT(*) AS wins
FROM race_results rr
JOIN sessions s ON s.session_key = rr.session_key
JOIN drivers d ON d.session_key = rr.session_key AND d.driver_number = rr.driver_number
WHERE s.year = :year AND s.session_type='Race' AND s.session_name='Race' AND COALESCE(s.is_cancelled,0)=0 AND rr.position = 1
GROUP BY d.full_name
ORDER BY wins DESC, driver;
