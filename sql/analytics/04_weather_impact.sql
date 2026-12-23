-- Weather Impact analytics queries

-- @weather_summary_by_race
-- Aggregated weather stats per race session.
SELECT s.session_key, m.meeting_name, s.circuit_short_name AS circuit,
       substr(s.date_start,1,10) AS race_date,
       COUNT(w.weather_id) AS samples,
       ROUND(AVG(w.air_temperature),1) AS avg_air_temp,
       ROUND(AVG(w.track_temperature),1) AS avg_track_temp,
       ROUND(MAX(w.track_temperature),1) AS max_track_temp,
       ROUND(AVG(w.humidity),1) AS avg_humidity,
       ROUND(AVG(w.rainfall),2) AS avg_rainfall,
       MAX(CASE WHEN w.rainfall > 0 THEN 1 ELSE 0 END) AS had_rain
FROM sessions s
JOIN meetings m ON m.meeting_key = s.meeting_key
LEFT JOIN race_weather w ON w.session_key = s.session_key
WHERE s.year = :year AND s.session_type = 'Race' AND s.session_name = 'Race' AND COALESCE(s.is_cancelled,0)=0
GROUP BY s.session_key
ORDER BY s.date_start;

-- @rainy_vs_dry_pit_stops
-- Average pit duration in races with rain vs dry races.
WITH race_rain AS (
    SELECT s.session_key,
           MAX(CASE WHEN w.rainfall > 0 THEN 1 ELSE 0 END) AS had_rain
    FROM sessions s
    LEFT JOIN race_weather w ON w.session_key = s.session_key
    WHERE s.year = :year AND s.session_type = 'Race' AND s.session_name = 'Race' AND COALESCE(s.is_cancelled,0)=0
    GROUP BY s.session_key
)
SELECT CASE WHEN rr.had_rain = 1 THEN 'RAIN' ELSE 'DRY' END AS condition,
       COUNT(p.pit_id) AS stops,
       ROUND(AVG(p.pit_duration),3) AS avg_pit_duration,
       ROUND(MIN(p.pit_duration),3) AS fastest_stop
FROM pit_stops p
JOIN race_rain rr ON rr.session_key = p.session_key
JOIN sessions s ON s.session_key = p.session_key
WHERE s.session_type = 'Race' AND s.session_name = 'Race' AND COALESCE(s.is_cancelled,0)=0
  AND p.pit_duration IS NOT NULL
GROUP BY condition;

-- @track_temp_bands
-- Pit-stop performance bucketed by average track temperature.
WITH race_temp AS (
    SELECT s.session_key,
           CASE
               WHEN AVG(w.track_temperature) < 25 THEN '<25C'
               WHEN AVG(w.track_temperature) < 35 THEN '25-35C'
               WHEN AVG(w.track_temperature) < 45 THEN '35-45C'
               ELSE '45C+'
           END AS temp_band
    FROM sessions s
    JOIN race_weather w ON w.session_key = s.session_key
    WHERE s.year = :year AND s.session_type = 'Race' AND s.session_name = 'Race' AND COALESCE(s.is_cancelled,0)=0
      AND w.track_temperature IS NOT NULL
    GROUP BY s.session_key
)
SELECT rt.temp_band,
       COUNT(p.pit_id) AS stops,
       ROUND(AVG(p.pit_duration),3) AS avg_pit_duration
FROM pit_stops p
JOIN race_temp rt ON rt.session_key = p.session_key
JOIN sessions s ON s.session_key = p.session_key
WHERE s.session_type = 'Race' AND s.session_name = 'Race' AND COALESCE(s.is_cancelled,0)=0
  AND p.pit_duration IS NOT NULL
GROUP BY rt.temp_band
ORDER BY rt.temp_band;

-- @weather_pit_correlation
-- Per-race: avg track temp vs avg pit duration (correlation inputs).
SELECT s.session_key, m.meeting_name,
       ROUND(AVG(w.track_temperature),1) AS avg_track_temp,
       ROUND(AVG(w.air_temperature),1) AS avg_air_temp,
       ROUND(AVG(w.humidity),1) AS avg_humidity,
       MAX(CASE WHEN w.rainfall > 0 THEN 1 ELSE 0 END) AS had_rain,
       ROUND(AVG(p.pit_duration),3) AS avg_pit_duration,
       COUNT(p.pit_id) AS pit_stops
FROM sessions s
JOIN meetings m ON m.meeting_key = s.meeting_key
LEFT JOIN race_weather w ON w.session_key = s.session_key
LEFT JOIN pit_stops p ON p.session_key = s.session_key
WHERE s.year = :year AND s.session_type = 'Race' AND s.session_name = 'Race' AND COALESCE(s.is_cancelled,0)=0
GROUP BY s.session_key
ORDER BY s.date_start;

-- @weather_coverage
-- Which race sessions lack weather data entirely.
SELECT s.session_key, m.meeting_name, s.circuit_short_name AS circuit,
       substr(s.date_start,1,10) AS race_date
FROM sessions s
JOIN meetings m ON m.meeting_key = s.meeting_key
WHERE s.year = :year AND s.session_type = 'Race' AND s.session_name = 'Race' AND COALESCE(s.is_cancelled,0)=0
  AND NOT EXISTS (SELECT 1 FROM race_weather w WHERE w.session_key = s.session_key)
ORDER BY s.date_start;
