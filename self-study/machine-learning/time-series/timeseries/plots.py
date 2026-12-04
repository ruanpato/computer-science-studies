"""The charts, as SVG files written with matplotlib: the two decompositions, one day forecast by each model, and the
error of each step ahead."""

from pathlib import Path

import matplotlib

matplotlib.use("svg")

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np

from timeseries import analysis
from timeseries.backtest import Plan, Result, backtest
from timeseries.database import HourlySeries
from timeseries.decomposition import Decomposition
from timeseries.models import DAY, all_models
from timeseries.windows import ZONE

INK, SECOND_INK, GRID = "#191919", "#666666", "#e7e7e7"
# One colour per model, wherever it appears; the two naive ones are the background of the others.
COLOURS = {
    "naive": "#b0b0b0",
    "seasonal naive": "#666666",
    "Holt-Winters (from scratch)": "#257de0",
    "ARIMA (statsmodels)": "#f47230",
    "regression on lags": "#00b894",
}


def _plain(ax) -> None:
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=SECOND_INK, labelsize=8, length=0)
    for side, spine in ax.spines.items():
        spine.set_visible(side == "bottom")
        spine.set_color(GRID)


def _dates(ax) -> None:
    locator = mdates.AutoDateLocator(tz=ZONE, minticks=4, maxticks=9)
    ax.xaxis.set_major_locator(locator)
    ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator, tz=ZONE))


def _save(fig, path: Path) -> Path:
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path


def parts_chart(instants, parts: Decomposition, names: list[str], title: str, path: Path) -> Path:
    """One panel per part, each with its own scale; the panels share the time."""
    rows = [parts.observed, parts.trend, *parts.seasonal, parts.remainder]
    fig, axes = plt.subplots(
        len(rows), 1, figsize=(9, 1.45 * len(rows)), sharex=True, constrained_layout=True
    )
    for ax, values, name in zip(axes, rows, ["measured", "trend", *names, "remainder"], strict=True):
        ax.plot(instants, values, color="#257de0", linewidth=0.9 if len(values) > 400 else 1.6)
        ax.set_title(name, loc="left", fontsize=9, color=INK)
        _plain(ax)
    _dates(axes[-1])
    fig.suptitle(f"{title}, in MW", x=0.01, ha="left", fontsize=11, color=INK)
    return _save(fig, path)


def day_chart(series: HourlySeries, results: list[Result], region: str, path: Path) -> Path:
    """The last origin: what each model said with its 95% interval, over what was measured."""
    shown = [result for result in results if result.name in COLOURS and result.name != "naive"]
    fig, axes = plt.subplots(2, 2, figsize=(9, 5.6), sharex=True, sharey=True, constrained_layout=True)
    for ax, result in zip(axes.flat, shown, strict=True):
        instants = series.instants[result.origins[-1] : result.origins[-1] + result.mean.shape[1]]
        mean, deviation = result.mean[-1], result.deviation[-1]
        colour = COLOURS[result.name]
        ax.fill_between(
            instants, mean - 1.96 * deviation, mean + 1.96 * deviation, color=colour, alpha=0.18, linewidth=0
        )
        ax.plot(
            instants, result.actual[-1], color=INK, linewidth=1.4, linestyle=(0, (3, 2)), label="measured"
        )
        ax.plot(instants, mean, color=colour, linewidth=2, label="forecast, and its 95% interval")
        ax.set_title(result.name, loc="left", fontsize=9, color=INK)
        _plain(ax)
        _dates(ax)
    axes[0, 0].legend(fontsize=8, frameon=False, labelcolor=SECOND_INK)
    fig.suptitle(
        f"{region}: the last day, forecast at its start, in MW", x=0.01, ha="left", fontsize=11, color=INK
    )
    return _save(fig, path)


def steps_chart(results: list[Result], region: str, path: Path) -> Path:
    """The mean absolute error of each step ahead. The naive one is cut when it leaves the scale of the others."""
    fig, ax = plt.subplots(figsize=(9, 4.4), constrained_layout=True)
    shown = [result for result in results if result.name in COLOURS]
    ceiling = 1.15 * max(result.by_step().max() for result in shown if result.name != "naive")
    for result in shown:
        errors = result.by_step()
        steps = np.arange(1, len(errors) + 1)
        ax.plot(steps, errors, color=COLOURS[result.name], linewidth=2, label=result.name)
    ax.set_ylim(0, ceiling)
    ax.set_xticks(range(0, len(results[0].by_step()) + 1, 4))
    ax.set_xlabel("hours ahead", fontsize=9, color=SECOND_INK)
    ax.legend(fontsize=8, frameon=False, labelcolor=SECOND_INK, loc="upper left", bbox_to_anchor=(1.0, 1.0))
    _plain(ax)
    origins = len(results[0].origins)
    ax.set_title(
        f"{region}: mean absolute error over {origins} origins, in MW", loc="left", fontsize=11, color=INK
    )
    return _save(fig, path)


def write_plots(series: HourlySeries, region: str, folder: str, plan: Plan | None = None) -> list[Path]:
    out = Path(folder)
    out.mkdir(parents=True, exist_ok=True)
    weeks = 4
    written = [
        parts_chart(
            series.instants[-weeks * 7 * DAY :],
            analysis.hourly_parts(series, weeks),
            ["day", "week"],
            f"{region}, hour by hour, the last {weeks} weeks",
            out / f"hourly-parts-{region}.svg",
        )
    ]
    if len(analysis.daily_means(series)) >= 2 * analysis.YEAR:
        days, parts = analysis.daily_parts(series)
        written.append(
            parts_chart(
                days,
                parts,
                ["week", "year"],
                f"{region}, day by day",
                out / f"daily-parts-{region}.svg",
            )
        )
    models = [model for model in all_models() if model.name in COLOURS]
    results = backtest(series.megawatts, models, plan or Plan())
    written.append(day_chart(series, results, region, out / f"last-day-{region}.svg"))
    written.append(steps_chart(results, region, out / f"error-by-step-{region}.svg"))
    return written
