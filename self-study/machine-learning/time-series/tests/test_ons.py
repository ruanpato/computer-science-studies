"""The load curve of ONS: the clock of its files on invented rows, and, when they were fetched, the files themselves."""

import tempfile
import unittest
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

from timeseries import database, ons, windows
from timeseries.backtest import Plan, backtest
from timeseries.models import LagRegression, Naive, SeasonalNaive
from timeseries.sources import SOURCES

HEADER = ";".join(ons.COLUMNS)
DATABASE = "test_time_series_ons"


def rows(*lines: str) -> list[tuple[str, datetime, float]]:
    return ons.parse("\n".join([HEADER, *lines]))


class Clock(unittest.TestCase):
    def test_the_same_hour_of_the_wall_is_two_instants_of_the_year(self):
        found = rows("S;SUL;2018-01-10 12:00:00;9.5", "S;SUL;2018-07-10 12:00:00;8.5")
        self.assertEqual(
            found,
            [
                ("S", datetime(2018, 1, 10, 14, tzinfo=UTC), 9.5),
                ("S", datetime(2018, 7, 10, 15, tzinfo=UTC), 8.5),
            ],
        )

    def test_the_midnight_that_did_not_happen_is_dropped_with_or_without_a_zero(self):
        found = rows(
            "N;NORTE;2018-11-03 23:00:00;3.0",
            "N;NORTE;2018-11-04 00:00:00;",
            "N;NORTE;2018-11-04 01:00:00;2.0",
            "S;SUL;2018-11-04 00:00:00;0E-8",
        )
        self.assertEqual([value for _, _, value in found], [3.0, 2.0])
        # An hour and no more separates 23:00 and 01:00.
        self.assertEqual((found[1][1] - found[0][1]).total_seconds(), 3600)

    def test_the_hour_that_happened_twice_is_the_first_one_and_leaves_a_gap(self):
        found = rows("N;NORTE;2018-02-17 23:00:00;3.0", "N;NORTE;2018-02-18 00:00:00;2.0")
        self.assertEqual(found[0][1], datetime(2018, 2, 18, 1, tzinfo=UTC))
        self.assertEqual((found[1][1] - found[0][1]).total_seconds(), 7200)


class Refused(unittest.TestCase):
    def test_another_file_is_refused_with_the_line_that_shows_it(self):
        with self.assertRaisesRegex(ValueError, "not with the columns of the load curve"):
            ons.parse("date;goats\n2018-01-01;7\n")
        with self.assertRaisesRegex(ValueError, "line 3 is not a reading"):
            rows("N;NORTE;2018-11-03 23:00:00;3.0", "VS;VILA SOSSEGO;2018-11-03 23:00:00;3.0")

    def test_without_the_files_the_message_says_how_to_fetch_them_and_a_changed_one_is_not_read(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "datasets.toml").write_bytes((ons.ROOT / "datasets.toml").read_bytes())
            with self.assertRaisesRegex(
                ons.MissingDatasetError, "tools/fetch_dataset.py ons-load-curve-2016"
            ):
                ons.files(root)
            place = root / "data" / "ons-load-curve-2016"
            place.mkdir(parents=True)
            (place / "CURVA_CARGA_2016.csv").write_text(HEADER, encoding="utf-8")
            with self.assertRaisesRegex(ons.MissingDatasetError, "another SHA-256"):
                ons.files(root)


def fetched() -> bool:
    try:
        ons.files()
    except ons.MissingDatasetError:
        return False
    return True


@unittest.skipUnless(fetched(), "the load curve of ONS was not fetched")
class PublicSeries(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.connection = database.create(DATABASE)
        cls.addClassCleanup(database.drop, DATABASE)
        cls.addClassCleanup(cls.connection.close)
        cls.loaded = database.ingest(cls.connection, SOURCES["ons"].regions, ons.read())
        database.refresh(cls.connection)

    def test_the_only_hours_without_a_reading_are_the_four_that_happened_twice(self):
        self.assertEqual(self.loaded, database.Loaded(140_244, 0, 0))
        for region in ons.NAMES:
            gaps = database.query(self.connection, "gaps.sql", region=region)
            self.assertEqual(gaps["hours"].tolist(), [1, 1, 1, 1])
            self.assertEqual(
                [instant.tz_convert(windows.ZONE).strftime("%Y-%m-%d %H:%M") for instant in gaps.index],
                ["2016-02-20 23:00", "2017-02-18 23:00", "2018-02-17 23:00", "2019-02-16 23:00"],
            )

    def test_every_query_gives_what_pandas_gives(self):
        for region in ons.NAMES:
            for found in windows.compare(self.connection, region):
                with self.subTest(region=region, query=found.window.file):
                    self.assertLess(found.gap, 1e-12)

    def test_the_value_of_the_hour_that_happened_twice_is_that_of_the_first_time(self):
        # From 23:00 to the next reading two hours pass, so the load falls far more than on the other Saturdays.
        for region in ("SE", "S", "NE"):
            readings = database.readings(self.connection, region).tz_convert(windows.ZONE)
            wall = readings.index
            saturdays = readings[(wall.day_of_week == 5) & (wall.hour == 23) & np.isin(wall.month, (1, 2, 3))]
            after = readings.shift(-1).reindex(saturdays.index)
            falls = 1 - after / saturdays
            changed = np.isin(
                saturdays.index.strftime("%Y-%m-%d"), ["2016-02-20", "2017-02-18", "2018-02-17", "2019-02-16"]
            )
            self.assertEqual(changed.sum(), 4)
            self.assertGreater(falls[changed].mean(), 1.5 * falls[~changed].mean())

    def test_the_regression_beats_both_naive_forecasts_in_every_subsystem(self):
        for region in ons.NAMES:
            series = database.hourly_series(self.connection, region).megawatts
            naive, seasonal, lags = backtest(series, [Naive(), SeasonalNaive(), LagRegression()], Plan())
            with self.subTest(region=region):
                self.assertLess(lags.mae, 0.95 * seasonal.mae)
                self.assertLess(seasonal.mae, 0.6 * naive.mae)


if __name__ == "__main__":
    unittest.main()
