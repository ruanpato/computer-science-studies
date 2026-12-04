-- Each hour beside the same hour one week before, on a series with a row for every hour: without the gap filling, the
-- 168th row before would not be the 168th hour before.
WITH hourly AS (
    SELECT time_bucket_gapfill('1 hour', instant) AS hour, avg(megawatts) AS megawatts
    FROM load_reading
    WHERE region_code = %(region)s
        AND instant >= %(first)s
        AND instant <= %(last)s
    GROUP BY hour
)
SELECT
    hour,
    megawatts,
    lag(megawatts, 168) OVER by_hour AS week_before,
    100 * (megawatts / lag(megawatts, 168) OVER by_hour - 1) AS change_percent
FROM hourly
WINDOW by_hour AS (ORDER BY hour)
ORDER BY hour;
