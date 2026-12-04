"""A scripted session, on a database of its own, where each scene is checked. It stops with exit status 1 at the first check
that fails; the scene on the public series is skipped, with a message, when its files were not fetched."""

from datetime import timedelta
from typing import TextIO

import numpy as np
import pandas as pd

from timeseries import analysis, cli, database, ons, synthetic, windows
from timeseries.backtest import Plan, backtest
from timeseries.models import DAY, WEEK, LagRegression, SeasonalArima, all_models
from timeseries.sources import SOURCES

DATABASE = "time_series_demo"


class Failed(Exception):
    """A check of the demonstration did not pass."""


def play(out: TextIO, style) -> int:
    connection = database.create(DATABASE)
    try:
        Scenes(connection, out, style).play()
    except Failed:
        return 1
    finally:
        connection.close()
        database.drop(DATABASE)
    print("The demo is over, and its database was dropped.", file=out)
    return 0


class Scenes:
    def __init__(self, connection, out: TextIO, style) -> None:
        self.connection, self.out, self.style = connection, out, style
        self.number = 0

    def title(self, text: str) -> None:
        self.number += 1
        print(self.style.bold(f"== Scene {self.number}. {text}"), file=self.out)

    def say(self, *lines: str) -> None:
        for line in lines:
            print(f"   {line}".rstrip(), file=self.out)

    def check(self, passed: bool, text: str) -> None:
        painted = self.style.green(f"   checked: {text}") if passed else self.style.red(f"   FAILED: {text}")
        print(f"{painted}\n", file=self.out)
        if not passed:
            raise Failed

    def play(self) -> None:
        self.load()
        self.gap()
        self.clock()
        self.queries()
        self.correction()
        self.parts()
        self.future()
        self.models()
        self.public()

    def load(self) -> None:
        self.title("Two villages and a goat")
        self.say(
            "Vila Sossego and Brejo do Pinguim measure their electricity every hour. The readings go to a",
            "hypertable, and the same file is loaded twice, as happens when nobody remembers if it was.",
            "",
        )
        first = cli.load_source(self.connection, "synthetic")[0]
        second = cli.load_source(self.connection, "synthetic")[0]
        self.say(first, second, "")
        self.say(*cli.info_lines(self.connection, self.style))
        rows = sum(len(database.readings(self.connection, village.code)) for village in synthetic.VILLAGES)
        self.check(
            rows == len(SOURCES["synthetic"].read()) and " 0 new rows, 0 corrected" in second,
            "the second load added nothing and changed nothing",
        )

    def gap(self) -> None:
        self.title("What a moving average does after a gap")
        found = database.query(self.connection, "gaps.sql", region="VS")
        worst = found.loc[found["hours"].idxmax()]
        after = worst["last_missing"] + timedelta(hours=1)
        self.say(
            f"On {cli.local(found['hours'].idxmax(), '%d %B %Y')} a goat ate the cable of the meter, and"
            f" {worst['hours']} hours have no reading. The first one",
            "after them, with the mean of the last 24 hours by time and by count of rows:",
            "",
        )
        row = database.query(self.connection, "moving_averages.sql", region="VS").loc[after]
        self.say(
            f"measured {row['megawatts']:.1f} MW",
            f"RANGE of 24 hours   {row['day_mean']:.1f} MW, from {row['day_readings']:.0f} reading",
            f"ROWS, 24 of them    {row['mean_of_24_rows']:.1f} MW, from readings up to {30 + 23} hours old",
        )
        self.check(
            row["day_readings"] == 1 and row["day_mean"] == row["megawatts"] != row["mean_of_24_rows"],
            "only the frame by time knows that the day before is missing",
        )

    def clock(self) -> None:
        self.title("Days of 23 and of 25 hours")
        days = database.query(self.connection, "daily_buckets.sql", region="BP")
        odd = days[(days["readings"] == 23) | (days["readings"] == 25)]
        self.say("time_bucket with a time zone follows the clock on the wall, which changed four times:", "")
        for day, row in odd.iterrows():
            self.say(f"{cli.local(day, '%Y-%m-%d, %A'):<22} {row['readings']:.0f} readings")
        self.check(
            sorted(odd["readings"]) == [23, 23, 25, 25],
            "each start of the daylight saving time took an hour away, and each end gave it back",
        )

    def queries(self) -> None:
        self.title("The database against pandas")
        self.say("Eight queries in SQL, and the same calculations in Python from the same rows:", "")
        found = windows.compare(self.connection, "VS")
        self.say(*cli.window_lines(found, "VS", self.style))
        self.check(all(one.gap <= cli.AGREEMENT for one in found), "the same rows, and the same numbers")

    def correction(self) -> None:
        self.title("A corrected reading, and the aggregate that did not hear about it")
        first, _ = database.span(self.connection, "VS")
        instant = first + timedelta(days=100)
        day = pd.Timestamp(instant).tz_convert(windows.ZONE).normalize()
        before = self.day(day)
        village = SOURCES["synthetic"].regions[0]
        done = database.ingest(self.connection, [village], [("VS", instant, 9999.0)])
        stale = self.day(day)
        database.refresh(self.connection, day.to_pydatetime(), (day + pd.Timedelta(days=1)).to_pydatetime())
        fresh = self.day(day)
        self.say(
            f"The reading of {cli.local(instant)} becomes 9999 MW ({done.corrected} corrected). The highest load",
            "of that day, from the continuous aggregate:",
            "",
            f"before the correction   {before:,.1f} MW",
            f"after it                {stale:,.1f} MW",
            f"after a refresh         {fresh:,.1f} MW",
        )
        cli.load_source(self.connection, "synthetic")
        self.check(
            stale == before and fresh == 9999.0 and self.day(day) == before,
            "the aggregate keeps what it calculated until it is refreshed; loading the file again undid it all",
        )

    def day(self, day: pd.Timestamp) -> float:
        rows = database.query(self.connection, "daily_load.sql", region="VS")
        return float(rows.loc[day, "highest_megawatts"])

    def parts(self) -> None:
        self.title("Taking the load apart, when the parts are known")
        series = database.hourly_series(self.connection, "VS")
        days, daily = analysis.daily_parts(series)
        village = synthetic.VILLAGES[0]
        growth = analysis.yearly_growth(daily)
        # How much of the yearly cycle is a wave with its top in the middle of January.
        wave = np.cos(2 * np.pi * ((days - days[0]) / pd.Timedelta(days=365.25) - 0.54))
        reach = float(np.polyfit(wave, daily.seasonal[1], 1)[0])
        self.say(
            "The series was made from a trend, three cycles and noise. The decomposition sees only their sum:",
            "",
            f"{'':<30}{'made with':>12}{'found':>10}",
            f"{'growth, MW a year':<30}{village.growth:>12.1f}{growth:>10.1f}",
            f"{'summer above the mean, MW':<30}{village.summer:>12.1f}{reach:>10.1f}",
        )
        self.check(
            abs(growth - village.growth) < 2 and abs(reach - village.summer) < 3,
            "the growth is within 2 MW a year, and the summer within 3 MW",
        )

    def future(self) -> None:
        self.title("Nobody looks at the future")
        series = database.hourly_series(self.connection, "VS").megawatts
        plan = Plan(origins=3)
        changed = series.copy()
        changed[plan.positions(len(series))[0] :] += 1000.0
        models = all_models()
        honest = [result.mean[0] for result in backtest(series, models, plan)]
        blind = [result.mean[0] for result in backtest(changed, models, plan)]
        self.say(
            "Every value from the first origin on gets 1000 MW more, and the models forecast that origin again.",
            "Not one digit of what they say may change.",
        )
        self.check(
            all(np.array_equal(a, b) for a, b in zip(honest, blind, strict=True)),
            f"the {len(models)} models said the same",
        )

    def models(self) -> None:
        self.title("Is any of it better than copying last week?")
        self.say(
            "The last weeks of Vila Sossego, one day ahead, against the two forecasts that cost nothing:", ""
        )
        series = database.hourly_series(self.connection, "VS")
        plan = Plan(origins=15, refit=5)
        results = backtest(series.megawatts, all_models(), plan)
        self.say(*cli.backtest_lines(results, "VS", plan, series.instants, self.style))
        by_name = {result.name: result for result in results}
        self.check(
            by_name["seasonal naive"].mae < by_name["naive"].mae
            and by_name[LagRegression().name].mae < by_name["naive"].mae,
            f"the week before ({WEEK} hours) says far more of the next {DAY} hours than the last hour does",
        )

    def public(self) -> None:
        self.title("The same, on the electricity of a country")
        try:
            ons.files()
        except ons.MissingDatasetError as error:
            self.say(f"Skipped: {error}.", "")
            return
        self.say(
            "The load of the southeast of Brazil, from ONS: 2016 to 2019, hour by hour. Here nobody knows the parts,",
            "and there are holidays, heat waves and Christmas.",
            "",
        )
        self.say(cli.load_source(self.connection, "ons")[0], "")
        series = database.hourly_series(self.connection, "SE")
        plan = Plan(origins=15, refit=5)
        results = backtest(series.megawatts, all_models(), plan)
        self.say(*cli.backtest_lines(results, "SE", plan, series.instants, self.style))
        by_name = {result.name: result for result in results}
        copied = by_name["seasonal naive"].mae
        self.check(
            by_name[SeasonalArima().name].mae < copied and by_name[LagRegression().name].mae < copied,
            "the ARIMA and the regression are nearer than the week before",
        )
