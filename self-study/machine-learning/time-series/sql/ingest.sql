-- Moves the rows of the temporary table `incoming` to the hypertable. A row that is already there with the same value
-- stays as it is, and one with another value is corrected, so the same file can be loaded again.
INSERT INTO load_reading AS kept (region_code, instant, megawatts)
SELECT region_code, instant, megawatts
FROM incoming
ON CONFLICT (region_code, instant) DO UPDATE
SET megawatts = excluded.megawatts
WHERE kept.megawatts IS DISTINCT FROM excluded.megawatts;
