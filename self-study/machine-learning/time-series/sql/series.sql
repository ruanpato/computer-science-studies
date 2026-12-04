-- The hourly series that the models read, without gaps. A missing hour takes the value of one week before, and if that
-- one is missing too, the last reading: both come from the past. The second column says which hours were filled.
WITH hourly AS (
    SELECT
        time_bucket_gapfill('1 hour', instant) AS hour,
        avg(megawatts) AS megawatts,
        locf(avg(megawatts)) AS carried
    FROM load_reading
    WHERE region_code = %(region)s
        AND instant >= %(first)s
        AND instant <= %(last)s
    GROUP BY hour
)
SELECT
    hour,
    coalesce(megawatts, lag(megawatts, 168) OVER by_hour, carried) AS megawatts,
    megawatts IS NULL AS filled
FROM hourly
WINDOW by_hour AS (ORDER BY hour)
ORDER BY hour;
