-- The continuous aggregate, which holds the same rows as daily_buckets.sql after a refresh.
SELECT day, mean_megawatts, lowest_megawatts, highest_megawatts, readings
FROM daily_load
WHERE region_code = %(region)s
ORDER BY day;
