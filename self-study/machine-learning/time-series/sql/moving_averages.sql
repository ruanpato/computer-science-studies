-- The mean of the last 24 hours and of the last 7 days, at each reading. The frame is a RANGE of time, so a gap makes
-- it hold fewer readings. ROWS would count 24 readings, and after a gap they reach further back than a day.
SELECT
    instant,
    megawatts,
    avg(megawatts) OVER day_before AS day_mean,
    count(*) OVER day_before AS day_readings,
    avg(megawatts) OVER week_before AS week_mean,
    avg(megawatts) OVER (ORDER BY instant ROWS BETWEEN 23 PRECEDING AND CURRENT ROW) AS mean_of_24_rows
FROM load_reading
WHERE region_code = %(region)s
WINDOW
    day_before AS (ORDER BY instant RANGE BETWEEN INTERVAL '23 hours' PRECEDING AND CURRENT ROW),
    week_before AS (ORDER BY instant RANGE BETWEEN INTERVAL '167 hours' PRECEDING AND CURRENT ROW)
ORDER BY instant;
