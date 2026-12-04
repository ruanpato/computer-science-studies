-- The mean load of each hour of the clock on the wall, on working days and at the weekend.
SELECT
    extract(hour FROM instant AT TIME ZONE 'America/Sao_Paulo')::integer AS hour,
    avg(megawatts) FILTER (WHERE extract(isodow FROM instant AT TIME ZONE 'America/Sao_Paulo') <= 5) AS working_day,
    avg(megawatts) FILTER (WHERE extract(isodow FROM instant AT TIME ZONE 'America/Sao_Paulo') > 5) AS weekend
FROM load_reading
WHERE region_code = %(region)s
GROUP BY hour
ORDER BY hour;
