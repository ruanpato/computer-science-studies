-- What the rows of `incoming` are to the hypertable: new, corrections or repetitions.
SELECT
    count(*) FILTER (WHERE kept.instant IS NULL) AS new_rows,
    count(*) FILTER (WHERE kept.megawatts <> incoming.megawatts) AS corrected_rows,
    count(*) FILTER (WHERE kept.megawatts = incoming.megawatts) AS repeated_rows
FROM incoming
LEFT JOIN load_reading AS kept USING (region_code, instant);
