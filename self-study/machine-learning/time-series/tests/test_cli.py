"""The terminal interface from end to end, on a database of its own."""

import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from timeseries import cli, database, plots
from timeseries.backtest import Plan

DATABASE = "test_time_series_cli"


def run(*arguments: str) -> tuple[int, str]:
    out = io.StringIO()
    with mock.patch.dict(os.environ, {"TIME_SERIES_DATABASE": DATABASE}):
        return cli.main(list(arguments), out), out.getvalue()


class Interface(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database.drop(DATABASE)
        cls.before = run("info")
        cls.loaded = run("load")

    @classmethod
    def tearDownClass(cls):
        database.drop(DATABASE)

    def test_before_the_load_the_message_says_what_to_do(self):
        status, text = self.before
        self.assertEqual(status, 3)
        self.assertIn("run the command load first", text)

    def test_the_first_load_creates_the_database_and_the_second_changes_nothing(self):
        self.assertEqual(self.loaded[0], 0)
        self.assertIn("synthetic: 34,987 new rows, 0 corrected, 0 already there", self.loaded[1])
        status, text = run("load")
        self.assertEqual(status, 0)
        self.assertIn("synthetic: 0 new rows, 0 corrected, 34,987 already there", text)

    def test_a_query_is_shown_with_its_first_rows(self):
        status, text = run("query", "gaps", "--limit", "2")
        self.assertEqual(status, 0)
        self.assertIn("lag(instant) OVER", text)
        self.assertIn("4 rows, 2 shown.", text)

    def test_windows_compares_the_eight_queries(self):
        status, text = run("windows", "--region", "BP")
        self.assertEqual(status, 0)
        self.assertEqual(sum(".sql" in line for line in text.splitlines()[2:]), 8)

    def test_decompose_shows_both_decompositions(self):
        status, text = run("decompose", "--weeks", "3")
        self.assertEqual(status, 0)
        self.assertIn("trend + day + week + remainder", text)
        self.assertIn("trend + week + year + remainder", text)

    def test_backtest_names_the_models_that_lose_to_the_seasonal_naive(self):
        status, text = run("backtest", "--origins", "3", "--horizon", "12")
        self.assertEqual(status, 0)
        self.assertIn("12 hours ahead from 3 origins", text)
        self.assertRegex(text, r"By MAE, .*worse than .*naive")

    def test_choose_marks_the_lowest_error_of_each_kind(self):
        with mock.patch.object(cli, "CHOICE_ORIGINS", 2):
            status, text = run("choose", "--region", "VS", "BP")
        self.assertEqual(status, 0)
        rows = [line for line in text.splitlines() if line.startswith(("ARIMA", "lags"))]
        self.assertEqual(len(rows), 9)
        for kind in ("ARIMA", "lags"):
            means = {
                row: float(row.split()[-2 if "lowest" in row else -1]) for row in rows if row.startswith(kind)
            }
            marked = [row for row in means if row.endswith("lowest")]
            self.assertEqual(len(marked), 1)
            self.assertEqual(means[marked[0]], min(means.values()))

    def test_forecast_of_a_hidden_day_and_of_one_that_did_not_happen(self):
        status, text = run("forecast", "--model", "arima")
        self.assertEqual(status, 0)
        self.assertEqual(sum(line.startswith("2019-06-30") for line in text.splitlines()), 24)
        status, text = run("forecast", "--back", "0", "--level", "0.8")
        self.assertEqual(status, 0)
        self.assertIn("2019-07-01 23:00", text)

    def test_the_public_series_without_its_files_leaves_the_database_as_it_is(self):
        with mock.patch.object(cli.ons, "files", side_effect=cli.ons.MissingDatasetError("fetch it first")):
            status, text = run("load", "--dataset", "ons", "--fresh")
        self.assertEqual((status, text), (3, "fetch it first.\n"))
        self.assertIn(" 0 new rows, 0 corrected, 34,987", run("load")[1])

    def test_wrong_requests_say_what_is_wrong(self):
        for arguments, status, message in (
            (("windows", "--region", "ZZ"), 3, "the regions loaded are: BP, VS"),
            (("decompose", "--weeks", "1"), 2, "2 weeks or more, not 1"),
            (("backtest", "--origins", "5000"), 2, "this plan needs"),
            (("forecast", "--back", "-1"), 2, "--back goes from 0 to"),
            (("forecast", "--level", "95"), 2, "between 0 and 1, not 95"),
            (("query", "gaps", "--limit", "0"), 2, "--limit must be 1 or more"),
        ):
            with self.subTest(arguments=arguments):
                found, text = run(*arguments)
                self.assertEqual(found, status)
                self.assertIn(message, text)

    def test_an_unknown_command_is_refused(self):
        with self.assertRaises(SystemExit) as stopped, contextlib.redirect_stderr(io.StringIO()):
            run("prophesy")
        self.assertEqual(stopped.exception.code, 2)

    def test_a_server_that_is_not_there_gives_a_message_and_no_trace(self):
        with mock.patch.dict(os.environ, {"PGHOST": "127.0.0.1", "PGPORT": "1"}):
            status, text = run("info")
        self.assertEqual(status, 3)
        self.assertIn("The database did not answer", text)

    def test_the_four_charts_are_written(self):
        connection = database.connect(DATABASE)
        self.addCleanup(connection.close)
        series = database.hourly_series(connection, "VS")
        with tempfile.TemporaryDirectory() as folder:
            written = plots.write_plots(series, "VS", folder, Plan(origins=2))
            self.assertEqual(
                [path.name for path in written],
                ["hourly-parts-VS.svg", "daily-parts-VS.svg", "last-day-VS.svg", "error-by-step-VS.svg"],
            )
            for path in written:
                self.assertIn("<svg", Path(path).read_text(encoding="utf-8")[:2000])


if __name__ == "__main__":
    unittest.main()
