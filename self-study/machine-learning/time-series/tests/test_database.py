"""The database: a load that can be repeated, the queries beside pandas, the days of the local clock and the aggregate."""

import unittest
from datetime import UTC, datetime, timedelta

import numpy as np
import pandas as pd

from timeseries import database, synthetic, windows

DATABASE = "test_time_series_unit"
PLACE = database.Region("XX", "Nowhere in Particular", "America/Sao_Paulo")


def hours(first: datetime, values: list[float | None]) -> list[tuple[str, datetime, float]]:
    """One reading per hour; None is an hour without a reading."""
    return [
        ("XX", first + timedelta(hours=hour), value) for hour, value in enumerate(values) if value is not None
    ]


class WithDatabase(unittest.TestCase):
    """Each test starts from an empty database of its own."""

    def setUp(self):
        self.connection = database.create(DATABASE)
        self.addCleanup(database.drop, DATABASE)
        self.addCleanup(self.connection.close)

    def load(self, rows):
        return database.ingest(self.connection, [PLACE], rows)

    def query(self, file):
        first, last = database.span(self.connection, "XX")
        return database.query(self.connection, file, region="XX", first=first, last=last)


class Loading(WithDatabase):
    def test_loading_again_adds_nothing_and_a_correction_changes_one_row(self):
        rows = hours(datetime(2018, 1, 1, tzinfo=UTC), [1.0, 2.0, 3.0])
        self.assertEqual(self.load(rows), database.Loaded(3, 0, 0))
        self.assertEqual(self.load(rows), database.Loaded(0, 0, 3))
        self.assertEqual(
            self.load([*rows[:2], ("XX", rows[2][1], 9.0), ("XX", rows[2][1] + timedelta(hours=1), 4.0)]),
            database.Loaded(1, 1, 2),
        )
        self.assertEqual(database.readings(self.connection, "XX").tolist(), [1.0, 2.0, 9.0, 4.0])

    def test_a_load_that_fails_in_the_middle_leaves_nothing_behind(self):
        rows = hours(datetime(2018, 1, 1, tzinfo=UTC), [1.0, 2.0])
        with self.assertRaises(database.psycopg2.Error):
            self.load([*rows, ("YY", rows[0][1], 5.0)])  # no region YY
        self.assertEqual(database.regions(self.connection), [])
        self.assertEqual(self.load(rows), database.Loaded(2, 0, 0))

    def test_a_query_of_one_week_reads_one_chunk_or_two_of_the_ten(self):
        first = datetime(2017, 1, 1, tzinfo=UTC)
        self.load(hours(first, [1.0] * (24 * 850)))
        self.assertGreaterEqual(database.chunks(self.connection), 10)
        start = first + timedelta(days=400)
        self.assertLessEqual(database.chunks_read(self.connection, "XX", start, start + timedelta(days=7)), 2)

    def test_a_database_of_another_work_is_never_created_or_dropped(self):
        for name in ("study", "store_model", "postgres"):
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "not a database of this work"):
                database.drop(name)


class Windows(WithDatabase):
    def test_every_query_gives_what_pandas_gives_with_gaps_and_changes_of_the_clock(self):
        regions = [database.Region(v.code, v.name, str(synthetic.ZONE)) for v in synthetic.VILLAGES]
        rows = [row for village in synthetic.VILLAGES for row in synthetic.readings(village)]
        database.ingest(self.connection, regions, rows)
        database.refresh(self.connection)
        for region in regions:
            for found in windows.compare(self.connection, region.code):
                with self.subTest(region=region.code, query=found.window.file):
                    self.assertGreater(found.rows, 1)
                    self.assertLess(found.gap, 1e-12)

    def test_every_query_gives_what_pandas_gives_on_random_gaps(self):
        rng = np.random.default_rng(17)
        for turn in range(5):
            first = datetime(2018, 10, 20, tzinfo=UTC) + timedelta(hours=int(rng.integers(0, 400)))
            values = [
                None if missing else float(value)
                for missing, value in zip(
                    rng.random(900) < 0.1 * turn, rng.normal(50.0, 9.0, 900), strict=True
                )
            ]
            # Two runs far longer than a day, the second over a week, where the filling has no week before.
            values[100:130] = [None] * 30
            values[400:640] = [None] * 240
            values[0] = values[-1] = 50.0
            with self.connection.cursor() as cursor:
                cursor.execute("TRUNCATE load_reading")
            self.load(hours(first, values))
            # A refresh reaches only whole buckets inside its window, so it takes in a margin.
            database.refresh(self.connection)
            for found in windows.compare(self.connection, "XX"):
                with self.subTest(turn=turn, query=found.window.file):
                    self.assertLess(found.gap, 1e-12)

    def test_a_difference_is_seen_when_there_is_one(self):
        left = pd.DataFrame({"a": [1.0, 2.0, np.nan]})
        self.assertEqual(windows.difference(left, left.copy()), 0.0)
        self.assertAlmostEqual(windows.difference(left, pd.DataFrame({"a": [1.0, 2.5, np.nan]})), 0.2)
        self.assertEqual(windows.difference(left, pd.DataFrame({"a": [1.0, 2.0, 3.0]})), np.inf)
        self.assertEqual(windows.difference(left, left.head(2)), np.inf)
        self.assertEqual(windows.difference(left, left.set_index(left.index + 1)), np.inf)

    def test_after_a_gap_a_frame_of_rows_reaches_further_back_than_a_day(self):
        self.load(hours(datetime(2018, 1, 1, tzinfo=UTC), [10.0] * 24 + [None] * 24 + [50.0]))
        last = self.query("moving_averages.sql").iloc[-1]
        self.assertEqual((last["day_mean"], last["day_readings"]), (50.0, 1))
        self.assertAlmostEqual(last["mean_of_24_rows"], (23 * 10 + 50) / 24)

    def test_the_day_of_the_local_clock_has_23_hours_when_the_daylight_saving_time_starts(self):
        # In November 2018 the clock went from midnight to one in the morning of the 4th, a Sunday.
        self.load(hours(datetime(2018, 11, 3, 3, tzinfo=UTC), [1.0] * 71))
        days = self.query("daily_buckets.sql")
        self.assertEqual(days["readings"].tolist(), [24, 23, 24])
        self.assertEqual(
            [day.tz_convert(windows.ZONE).strftime("%d %H:%M") for day in days.index],
            ["03 00:00", "04 01:00", "05 00:00"],
        )


class Filling(WithDatabase):
    def test_a_gap_takes_the_week_before_and_without_one_the_last_reading(self):
        values: list[float | None] = [float(hour) for hour in range(200)]
        values[5] = values[173] = values[180] = None
        self.load(hours(datetime(2018, 3, 1, tzinfo=UTC), values))
        series = database.hourly_series(self.connection, "XX")
        self.assertEqual(len(series.megawatts), 200)
        self.assertEqual(np.flatnonzero(series.filled).tolist(), [5, 173, 180])
        self.assertEqual(series.megawatts[5], 4.0)  # the first week has no week before
        self.assertEqual(series.megawatts[173], 172.0)  # the week before is a gap too
        self.assertEqual(series.megawatts[180], 12.0)

    def test_the_filling_does_not_use_the_future_and_the_interpolation_does(self):
        first = datetime(2018, 3, 1, tzinfo=UTC)
        values: list[float | None] = [1.0] * 190 + [None] * 4 + [1.0] * 6
        self.load(hours(first, values))
        series, lines = database.hourly_series(self.connection, "XX"), self.query("gap_filling.sql")
        self.load([("XX", first + timedelta(hours=hour), 100.0) for hour in range(194, 200)])
        later, other = database.hourly_series(self.connection, "XX"), self.query("gap_filling.sql")
        np.testing.assert_array_equal(series.megawatts[:194], later.megawatts[:194])
        self.assertFalse(np.array_equal(lines["interpolated"][:194], other["interpolated"][:194]))


class Aggregate(WithDatabase):
    def test_the_continuous_aggregate_is_the_query_after_a_refresh_and_not_before(self):
        rows = hours(datetime(2018, 2, 10, 2, tzinfo=UTC), [float(hour % 31) for hour in range(24 * 20)])
        self.load(rows)
        self.assertEqual(len(self.query("daily_load.sql")), 0)
        database.refresh(self.connection)
        pd.testing.assert_frame_equal(self.query("daily_load.sql"), self.query("daily_buckets.sql"))
        self.load([("XX", rows[100][1], 1000.0)])
        self.assertEqual(self.query("daily_load.sql")["highest_megawatts"].max(), 30.0)
        database.refresh(self.connection)
        self.assertEqual(self.query("daily_load.sql")["highest_megawatts"].max(), 1000.0)


if __name__ == "__main__":
    unittest.main()
