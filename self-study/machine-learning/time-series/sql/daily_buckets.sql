-- One row per day of the clock on the wall. With the time zone, time_bucket makes days of 23 and 25 hours when the
-- clock changes; without it, every day would have 24 hours and start at midnight in UTC.
SELECT
    time_bucket('1 day', instant, 'America/Sao_Paulo') AS day,
    avg(megawatts) AS mean_megawatts,
    min(megawatts) AS lowest_megawatts,
    max(megawatts) AS highest_megawatts,
    count(*) AS readings
FROM load_reading
WHERE region_code = %(region)s
GROUP BY day
ORDER BY day;
