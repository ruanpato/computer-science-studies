-- The runs of missing hours: each reading beside the one before it, where more than an hour separates them.
SELECT
    previous + INTERVAL '1 hour' AS first_missing,
    instant - INTERVAL '1 hour' AS last_missing,
    (extract(epoch FROM instant - previous) / 3600)::integer - 1 AS hours
FROM (
    SELECT instant, lag(instant) OVER (ORDER BY instant) AS previous
    FROM load_reading
    WHERE region_code = %(region)s
) AS pairs
WHERE instant - previous > INTERVAL '1 hour'
ORDER BY first_missing;
