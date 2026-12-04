-- The tables of the hourly load, the hypertable and the continuous aggregate. It runs in a new database.
CREATE EXTENSION IF NOT EXISTS timescaledb;

-- A region whose load is measured, with the clock that its people follow.
CREATE TABLE region (
    region_code text PRIMARY KEY,
    region_name text NOT NULL,
    time_zone text NOT NULL
);

-- One row per region and hour. `instant` is the start of the hour, in UTC inside and in any zone when shown.
-- An hour without a reading has no row.
CREATE TABLE load_reading (
    region_code text NOT NULL REFERENCES region,
    instant timestamptz NOT NULL,
    megawatts double precision NOT NULL,
    PRIMARY KEY (region_code, instant)
);

-- The table becomes a hypertable: TimescaleDB keeps it as one table per 90 days, a chunk, and a query with a
-- condition on `instant` reads only the chunks that it needs.
SELECT create_hypertable('load_reading', by_range('instant', INTERVAL '90 days'));

-- The day of each region, kept ready. The days are those of the clock of Brasilia, of 23, 24 or 25 hours.
CREATE MATERIALIZED VIEW daily_load
WITH (timescaledb.continuous, timescaledb.materialized_only = true) AS
SELECT
    region_code,
    time_bucket('1 day', instant, 'America/Sao_Paulo') AS day,
    avg(megawatts) AS mean_megawatts,
    min(megawatts) AS lowest_megawatts,
    max(megawatts) AS highest_megawatts,
    count(*) AS readings
FROM load_reading
GROUP BY region_code, day
WITH NO DATA;
