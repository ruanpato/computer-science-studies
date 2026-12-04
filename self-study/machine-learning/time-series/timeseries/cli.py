"""The terminal interface: python -m timeseries load | info | query | windows | decompose | backtest | choose |
forecast | plot | demo."""

import argparse
import os
import sys
import textwrap
from collections.abc import Sequence
from typing import TextIO

import pandas as pd
import psycopg2

from timeseries import analysis, database, ons, windows
from timeseries.backtest import LEVELS, Plan, Result, backtest
from timeseries.forecast import Forecast
from timeseries.models import DAY, all_models, candidates
from timeseries.sources import SOURCES

AGREEMENT = 1e-9
# As many as fit before the first origin of backtest in the two years of the villages.
CHOICE_ORIGINS = 40


class Style:
    """ANSI colours, or none with --no-color, the NO_COLOR variable or an output that is not a terminal."""

    def __init__(self, enabled: bool) -> None:
        self.enabled = enabled

    def _paint(self, code: str, text: str) -> str:
        return f"\033[{code}m{text}\033[0m" if self.enabled else text

    def bold(self, text: str) -> str:
        return self._paint("1", text)

    def green(self, text: str) -> str:
        return self._paint("32", text)

    def red(self, text: str) -> str:
        return self._paint("31", text)

    def dim(self, text: str) -> str:
        return self._paint("2", text)


def local(instant, form: str = "%Y-%m-%d %H:%M") -> str:
    return pd.Timestamp(instant).tz_convert(windows.ZONE).strftime(form)


def load_source(connection, name: str) -> list[str]:
    """Reads a source, puts its rows in the database and refreshes the continuous aggregate."""
    source = SOURCES[name]
    done = database.ingest(connection, source.regions, source.read())
    database.refresh(connection)
    return [f"{name}: {done.new:,} new rows, {done.corrected:,} corrected, {done.repeated:,} already there"]


def info_lines(connection, style: Style) -> list[str]:
    lines = [
        style.bold(
            f"{'region':<8}{'name':<26}{'readings':>9}  {'first hour':<18}{'last hour':<18}{'missing':>7}"
        )
    ]
    for region in database.regions(connection):
        first, last = database.span(connection, region.code)
        count = len(database.readings(connection, region.code))
        missing = int((last - first).total_seconds() // 3600) + 1 - count
        lines.append(
            f"{region.code:<8}{region.name:<26}{count:>9,}  {local(first):<18}{local(last):<18}{missing:>7}"
        )
    lines += ["", f"load_reading is a hypertable of {database.chunks(connection)} chunks, of 90 days each."]
    lines += [f"Hours are in the clock of {windows.ZONE}."]
    return lines


def query_lines(connection, name: str, region: str, limit: int, style: Style) -> list[str]:
    file = f"{name}.sql"
    first, last = database.span(connection, region)
    frame = database.query(connection, file, region=region, first=first, last=last)
    shown = frame.head(limit).reset_index()
    for column in shown.columns:
        if isinstance(shown[column].dtype, pd.DatetimeTZDtype):
            shown[column] = [local(instant) for instant in shown[column]]
    lines = [style.dim(line) for line in database.text(file).splitlines()]
    lines += ["", *shown.to_string(index=False, float_format=lambda value: f"{value:.2f}").splitlines()]
    lines += ["", f"{len(frame):,} rows, {min(limit, len(frame))} shown."]
    return lines


def window_lines(found: Sequence[windows.Comparison], region: str, style: Style) -> list[str]:
    lines = [
        style.bold(f"{region}: each query of sql/ beside the same calculation in pandas"),
        style.bold(f"{'query':<24}{'what it shows':<46}{'rows':>8}{'difference':>12}"),
    ]
    for one in found:
        gap = f"{one.gap:>12.1e}"
        lines.append(
            f"{one.window.file:<24}{one.window.shows:<46}{one.rows:>8,}"
            + (style.green(gap) if one.gap <= AGREEMENT else style.red(gap))
        )
    return [*lines, "", "difference: the largest one, over the largest value of its column."]


def decomposition_lines(connection, region: str, weeks: int, robust: bool, style: Style) -> list[str]:
    series = database.hourly_series(connection, region)
    hourly = analysis.hourly_parts(series, weeks, robust)
    last_week = hourly.seasonal[0][-168:]
    clock = series.instants[-168:].tz_convert(windows.ZONE).hour
    profile = pd.Series(last_week).groupby(clock).mean()
    lines = [
        style.bold(f"{region}, hour by hour, the last {weeks} weeks: trend + day + week + remainder"),
        f"  strength of the day {hourly.strength(0):.3f}, of the week {hourly.strength(1):.3f};"
        + f" remainder of {hourly.remainder.std():,.1f} MW (standard deviation)",
        "",
        style.bold("  hour    the daily cycle of the last week, in MW"),
    ]
    lines += bars(profile)
    days, daily = (None, None)
    if len(analysis.daily_means(series)) >= 2 * analysis.YEAR:
        days, daily = analysis.daily_parts(series, robust)
    if daily is None:
        return [*lines, "", "The yearly cycle needs two years, and this series is shorter."]
    year = pd.Series(daily.seasonal[1], index=days)[-analysis.YEAR :]
    months = year.groupby(year.index.month).mean()
    lines += [
        "",
        style.bold(f"{region}, day by day, {len(days):,} days: trend + week + year + remainder"),
        f"  strength of the week {daily.strength(0):.3f}, of the year {daily.strength(1):.3f};"
        + f" the trend goes from {daily.trend[0]:,.0f} to {daily.trend[-1]:,.0f} MW,"
        + f" {analysis.yearly_growth(daily):+,.1f} MW a year",
        "",
        style.bold("  month   the yearly cycle of the last year, in MW"),
    ]
    return lines + bars(months)


def bars(values: pd.Series, reach: int = 24) -> list[str]:
    """A bar to the left or to the right of zero for each value."""
    largest = float(values.abs().max()) or 1.0
    lines = []
    for label, value in values.items():
        length = round(abs(value) / largest * reach)
        left, right = ("#" * length, "") if value < 0 else ("", "#" * length)
        lines.append(f"  {label:>4}{value:>12,.1f}  {left:>{reach}}|{right}".rstrip())
    return lines


def backtest_lines(results: Sequence[Result], region: str, plan: Plan, instants, style: Style) -> list[str]:
    origins = results[0].origins
    naive = next(result for result in results if result.name == "seasonal naive")
    lines = [
        style.bold(
            f"{region}: {plan.horizon} hours ahead from {len(origins)} origins, {local(instants[origins[0]])}"
            f" to {local(instants[origins[-1]])}"
        ),
        f"each history has {plan.window:,} hours; the models learn again every {plan.refit} origins",
        "",
        style.bold(
            f"{'model':<28}{'MAE':>10}{'RMSE':>10}{'MASE':>7}{'wins':>8}"
            + "".join(f"{f'in {level:.0%}':>9}{'width':>9}" for level in LEVELS)
        ),
    ]
    for result in results:
        wins = "-" if result is naive else f"{result.wins_over(naive)}/{len(origins)}"
        row = f"{result.name:<28}{result.mae:>10,.1f}{result.rmse:>10,.1f}{result.mase:>7.3f}{wins:>8}"
        for level in LEVELS:
            row += f"{result.coverage(level):>9.1%}{result.width(level):>9,.0f}"
        if result is not naive:
            row = style.green(row) if result.mae < naive.mae else style.red(row)
        lines.append(row)
    lines += [
        "",
        "MAE, RMSE and width in MW. MASE: the error over that of the seasonal naive inside each history.",
        "wins: the origins where the MAE is below that of the seasonal naive. in 80%, in 95%: the hours that fell",
        "inside the interval of that level, which should be 80% and 95% of them, and its mean width.",
        "",
        *textwrap.wrap(verdict(results, naive), 108, break_on_hyphens=False),
    ]
    return lines


def choice_lines(found: dict[str, list[Result]], plan: Plan, style: Style) -> list[str]:
    """The MASE of each candidate in each region, and their mean; the lowest mean of each kind is marked."""
    names = [result.name for result in next(iter(found.values()))]
    table = {name: [results[place].mase for results in found.values()] for place, name in enumerate(names)}
    means = {name: sum(values) / len(values) for name, values in table.items()}
    best = {
        min((name for name in names if name.startswith(kind)), key=means.__getitem__)
        for kind in ("ARIMA", "lags")
    }
    lines = [
        style.bold(
            f"MASE of {plan.horizon} hours ahead from {plan.origins} origins, all of them before those of backtest"
        ),
        style.bold(f"{'candidate':<54}" + "".join(f"{region:>8}" for region in found) + f"{'mean':>8}"),
    ]
    for name in names:
        row = f"{name:<54}" + "".join(f"{value:>8.3f}" for value in table[name]) + f"{means[name]:>8.3f}"
        lines.append(style.green(f"{row}  lowest") if name in best else row)
    return lines


def verdict(results: Sequence[Result], naive: Result) -> str:
    better = [result for result in results if result.mae < naive.mae]
    worse = [result for result in results if result.mae > naive.mae]
    parts = []
    if better:
        parts.append("better than the seasonal naive: " + ", ".join(result.name for result in better))
    if worse:
        parts.append("worse than it: " if better else "worse than the seasonal naive: ")
        parts[-1] += ", ".join(result.name for result in worse)
    return "By MAE, " + "; ".join(parts) + "."


def forecast_lines(series: database.HourlySeries, region: str, model, back: int, level: float, style: Style):
    plan = Plan()
    end = len(series.megawatts) - back
    if back < 0 or end < plan.window:
        raise ValueError(f"--back goes from 0 to {len(series.megawatts) - plan.window}, not {back}")
    history = series.megawatts[end - plan.window : end].copy()
    said: Forecast = model.forecast(model.fit(history), history, DAY)
    low, high = said.interval(level)
    actual = series.megawatts[end : end + DAY]
    start = series.instants[end - 1] + pd.Timedelta(hours=1)
    lines = [
        style.bold(f"{region}, {model.name}: the {DAY} hours from {local(start)}, interval of {level:.0%}"),
        style.bold(f"{'hour':<18}{'forecast':>10}{'from':>10}{'to':>10}{'measured':>10}{'error':>9}"),
    ]
    for step in range(DAY):
        row = f"{local(start + pd.Timedelta(hours=step)):<18}"
        row += f"{said.mean[step]:>10,.1f}{low[step]:>10,.1f}{high[step]:>10,.1f}"
        if step < len(actual):
            row += f"{actual[step]:>10,.1f}{said.mean[step] - actual[step]:>+9,.1f}"
            row += "" if low[step] <= actual[step] <= high[step] else style.red("  outside")
        lines.append(row)
    return lines


MODELS = {
    "naive": 0,
    "seasonal-naive": 1,
    "holt-winters": 2,
    "holt-winters-library": 3,
    "arima": 4,
    "regression": 5,
}


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m timeseries",
        description="An hourly series in TimescaleDB: window queries, decomposition and forecasts.",
    )
    parser.add_argument("--no-color", action="store_true", help="plain output (also the NO_COLOR variable)")
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")

    load = commands.add_parser(
        "load", help="create the database, or add to it; loading again changes nothing"
    )
    load.add_argument("--dataset", default="synthetic", choices=list(SOURCES), help="default synthetic")
    load.add_argument("--fresh", action="store_true", help="drop the database first")

    commands.add_parser("info", help="the regions, their readings and the chunks")

    def with_region(command: argparse.ArgumentParser) -> None:
        command.add_argument(
            "--region", default="VS", help="the code of a region that was loaded, default VS"
        )

    query = commands.add_parser("query", help="print a query of sql/ and its first rows")
    names = [window.file.removesuffix(".sql") for window in windows.WINDOWS]
    query.add_argument("name", choices=names, metavar="name", help=", ".join(names))
    with_region(query)
    query.add_argument("--limit", type=int, default=8, help="how many rows to show, default 8")

    with_region(commands.add_parser("windows", help="every query beside the same calculation in pandas"))

    decompose = commands.add_parser("decompose", help="trend, cycles and remainder, by hours and by days")
    with_region(decompose)
    decompose.add_argument("--weeks", type=int, default=8, help="the weeks of the hourly part, default 8")
    decompose.add_argument("--robust", action="store_true", help="give less weight to unusual hours")

    plan = Plan()
    test = commands.add_parser("backtest", help="every model from a rolling origin, beside the naive ones")
    with_region(test)
    test.add_argument("--origins", type=int, default=plan.origins, help=f"default {plan.origins}")
    test.add_argument(
        "--step", type=int, default=plan.step, help=f"hours between two origins, default {plan.step}"
    )
    test.add_argument("--horizon", type=int, default=plan.horizon, help=f"hours, default {plan.horizon}")

    choose = commands.add_parser("choose", help="orders and lags compared, before the stretch of backtest")
    choose.add_argument("--region", nargs="+", default=["VS"], help="one code or more, default VS")

    forecast = commands.add_parser("forecast", help="one day by one model, hour by hour")
    with_region(forecast)
    forecast.add_argument("--model", default="regression", choices=list(MODELS), help="default regression")
    forecast.add_argument(
        "--back", type=int, default=DAY, help="hours at the end to hide; 0 forecasts the unknown; default 24"
    )
    forecast.add_argument("--level", type=float, default=0.95, help="of the interval, default 0.95")

    plot = commands.add_parser("plot", help="write the SVG charts, with matplotlib")
    with_region(plot)
    plot.add_argument("--out", default="build/plots", help="default build/plots")

    commands.add_parser("demo", help="a scripted session that checks each step")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    try:
        return dispatch(args, out, style)
    except (database.NotLoadedError, ons.MissingDatasetError) as error:
        print(f"{error}.", file=out)
        return 3
    except ValueError as error:
        print(f"{error}.", file=out)
        return 2
    except psycopg2.OperationalError as error:
        print(f"The database did not answer: {str(error).strip().splitlines()[0]}", file=out)
        print("Start the service with ./run, or set PGHOST, PGUSER, PGPASSWORD and PGDATABASE.", file=out)
        return 3


def dispatch(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    if args.command == "demo":
        from timeseries.demo import play

        return play(out, style)
    name = database.name()
    if args.command == "load":
        if args.dataset == "ons":
            ons.files()  # before the database is touched
        connection = database.create(name) if args.fresh else database.open_or_create(name)
    else:
        connection = database.open_loaded(name)
    try:
        if args.command == "load":
            lines = load_source(connection, args.dataset) + ["", *info_lines(connection, style)]
        elif args.command == "info":
            lines = info_lines(connection, style)
        elif args.command == "query":
            if args.limit < 1:
                raise ValueError(f"--limit must be 1 or more, not {args.limit}")
            lines = query_lines(connection, args.name, args.region, args.limit, style)
        elif args.command == "windows":
            found = windows.compare(connection, args.region)
            lines = window_lines(found, args.region, style)
            if any(one.gap > AGREEMENT for one in found):
                print("\n".join(lines), file=out)
                return 1
        elif args.command == "decompose":
            lines = decomposition_lines(connection, args.region, args.weeks, args.robust, style)
        elif args.command == "backtest":
            series = database.hourly_series(connection, args.region)
            plan = Plan(origins=args.origins, step=args.step, horizon=args.horizon)
            results = backtest(series.megawatts, all_models(), plan)
            lines = backtest_lines(results, args.region, plan, series.instants, style)
        elif args.command == "choose":
            plan = Plan(origins=CHOICE_ORIGINS)
            found = {}
            for region in args.region:
                megawatts = database.hourly_series(connection, region).megawatts
                found[region] = backtest(megawatts[: Plan().positions(len(megawatts))[0]], candidates(), plan)
            lines = choice_lines(found, plan, style)
        elif args.command == "forecast":
            series = database.hourly_series(connection, args.region)
            model = all_models()[MODELS[args.model]]
            lines = forecast_lines(series, args.region, model, args.back, args.level, style)
        else:
            from timeseries.plots import write_plots

            written = write_plots(database.hourly_series(connection, args.region), args.region, args.out)
            lines = [f"wrote {path}" for path in written]
    finally:
        connection.close()
    print("\n".join(lines), file=out)
    return 0
