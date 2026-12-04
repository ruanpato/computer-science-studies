-- Every hour from the first reading to the last. Where there is no reading, `carried` repeats the one before the gap and
-- `interpolated` draws a line to the one after it: it uses the future, and no forecast may start from it.
SELECT
    time_bucket_gapfill('1 hour', instant) AS hour,
    avg(megawatts) AS megawatts,
    locf(avg(megawatts)) AS carried,
    interpolate(avg(megawatts)) AS interpolated
FROM load_reading
WHERE region_code = %(region)s
    AND instant >= %(first)s
    AND instant <= %(last)s
GROUP BY hour
ORDER BY hour;
