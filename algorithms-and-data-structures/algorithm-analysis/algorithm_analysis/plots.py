"""The charts, as SVG files: the measurements as marks and the predictions as lines."""

from collections.abc import Callable
from pathlib import Path

import matplotlib

matplotlib.use("svg")

import matplotlib.pyplot as plt

from algorithm_analysis import amortized, growth, measurements
from algorithm_analysis import recurrences as r

BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
INK, MUTED, SURFACE = "#0b0b0b", "#52514e", "#fcfcfb"
LOOK = {
    "axes.axisbelow": True,
    "axes.edgecolor": "#c3c2b7",
    "axes.facecolor": SURFACE,
    "axes.grid": True,
    "axes.labelcolor": MUTED,
    "axes.spines.right": False,
    "axes.spines.top": False,
    "axes.titlecolor": INK,
    "axes.titlelocation": "left",
    "axes.titlesize": 10,
    "figure.facecolor": SURFACE,
    "font.size": 9,
    "grid.color": "#e1e0d9",
    "grid.linewidth": 0.7,
    "legend.frameon": False,
    "lines.linewidth": 1.8,
    "lines.markersize": 6,
    "svg.hashsalt": "algorithm-analysis",
    "xtick.color": MUTED,
    "ytick.color": MUTED,
}

Series = measurements.Series


def _measured(
    axes: plt.Axes, series: Series, colour: str, marker: str, divide: bool
) -> None:
    values = [value / n if divide else value for n, value in series.points]
    axes.plot(
        series.sizes,
        values,
        marker,
        color=colour,
        mec=SURFACE,
        mew=0.8,
        label=f"measured, {series.input}",
        zorder=3,
    )


def _predicted(
    axes: plt.Axes,
    sizes: tuple[int, ...],
    value: Callable[[int], float],
    label: str,
    colour: str,
    look: str = "-",
) -> None:
    axes.plot(sizes, [value(n) for n in sizes], look, color=colour, label=label)


def _doublings(axes: plt.Axes, sizes: tuple[int, ...]) -> None:
    axes.set_xscale("log", base=2)
    axes.set_xticks(sizes[::2])
    axes.set_xlabel("items")


def sorts_chart(measured: measurements.Measurements) -> plt.Figure:
    """The comparisons divided by n: a line in lg n for n lg n."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(10.4, 4.6), sharey=True)
    merge, quick = measured["merge random"], measured["quick random"]
    sizes = merge.sizes
    _predicted(
        left,
        sizes,
        lambda n: r.merge_worst_solved(n) / n,
        "worst case, $\\lg n - 1 + 1/n$",
        MUTED,
        "--",
    )
    _predicted(
        left, sizes, lambda n: r.merge_average(n) / n, "average, the recurrence", BLUE
    )
    _measured(left, merge, BLUE, "o", divide=True)
    _predicted(
        left, sizes, lambda n: r.merge_best(n) / n, "best case, $(\\lg n)/2$", ORANGE
    )
    _measured(left, measured["merge sorted"], ORANGE, "s", divide=True)
    left.set(title="Merge sort", ylabel="comparisons per item")

    averages = {n: r.quick_average_solved(n) / n for n in quick.sizes}
    deviations = {n: r.quick_deviation_solved(n) / n for n in quick.sizes}
    right.fill_between(
        quick.sizes,
        [averages[n] - 2 * deviations[n] for n in quick.sizes],
        [averages[n] + 2 * deviations[n] for n in quick.sizes],
        color=AQUA,
        alpha=0.15,
        lw=0,
        label="two standard deviations",
    )
    _predicted(
        right,
        quick.sizes,
        averages.__getitem__,
        "average, $2(n+1)H_n/n - 4$",
        AQUA,
    )
    _measured(right, quick, AQUA, "^", divide=True)
    right.set(title="Quick sort, last item as the pivot")
    for axes in (left, right):
        _doublings(axes, sizes)
        axes.legend(loc="upper left")
    return figure


def quadratic_chart(measured: measurements.Measurements) -> plt.Figure:
    """The same quick sort on items in random order and on sorted ones, on log-log axes."""
    figure, axes = plt.subplots(figsize=(7.2, 4.6))
    worst, average = measured["quick sorted"], measured["quick random"]
    _predicted(axes, worst.sizes, r.quick_worst_solved, "$n(n-1)/2$", ORANGE)
    _measured(axes, worst, ORANGE, "s", divide=False)
    _predicted(axes, average.sizes, r.quick_average_solved, "$2(n+1)H_n - 4n$", AQUA)
    _measured(axes, average, AQUA, "^", divide=False)
    _doublings(axes, average.sizes)
    axes.set(title="Quick sort: the worst case and the average", yscale="log")
    axes.set_ylabel("comparisons")
    axes.legend(loc="upper left")
    return figure


def search_chart(measured: measurements.Measurements) -> plt.Figure:
    """The comparisons of one binary search, out of the ones of the binary insertion sort."""
    figure, axes = plt.subplots(figsize=(7.2, 4.6))
    searches = measurements.per_search(measured["binary-insertion random"])
    sizes = searches.sizes
    _predicted(
        axes,
        sizes,
        r.search_worst_solved,
        "worst case, $\\lfloor\\lg n\\rfloor + 1$",
        MUTED,
        "--",
    )
    _predicted(
        axes,
        sizes,
        r.search_best_solved,
        "best case, $\\lfloor\\lg(n+1)\\rfloor$",
        MUTED,
        ":",
    )
    _measured(axes, searches, BLUE, "o", divide=False)
    _doublings(axes, sizes)
    axes.set_xticks(sizes)
    axes.set(
        title="Binary search: the average of the searches among n to 2n - 1 items",
        ylabel="comparisons per search",
    )
    axes.legend(loc="upper left")
    return figure


def fit_chart(times: measurements.Measurements) -> plt.Figure:
    """The time divided by the growth of the best fit: flat where the fit is good."""
    figure, axes = plt.subplots(figsize=(7.2, 4.6))
    for name, colour, marker in (
        ("merge random", BLUE, "o"),
        ("insertion random", ORANGE, "s"),
        ("list-insertion random", AQUA, "^"),
    ):
        series = times[name]
        best = growth.fits(series.points)[0]
        curve = growth.CANDIDATES[best.growth]
        values = [value / (best.constant * curve(n)) for n, value in series.points]
        axes.plot(
            series.sizes,
            values,
            f"{marker}-",
            color=colour,
            label=f"{series.algorithm}: {best.growth}, spread {100 * best.spread:.0f}%",
        )
    axes.axhline(1, color=MUTED, lw=1, ls="--")
    _doublings(axes, times["merge random"].sizes)
    axes.set(
        title="Measured time over the best fit, on random items",
        ylabel="measured / fitted",
        ylim=(0, None),
    )
    axes.legend(loc="lower right")
    return figure


def array_chart() -> plt.Figure:
    """The appends of a dynamic array: the cost of each one, and the cost of one on average as the array grows."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(10.4, 4.6))
    steps = amortized.appends(66)
    numbers = [step.number for step in steps]
    left.bar(
        numbers, [step.cost for step in steps], color=BLUE, width=0.8, label="cost"
    )
    left.plot(
        numbers,
        [step.potential for step in steps],
        color=ORANGE,
        label="potential, 2 size - capacity",
    )
    left.axhline(
        amortized.CHARGE, color=MUTED, lw=1.2, ls="--", label="amortised cost, 3"
    )
    left.set(title="The capacity doubles", xlabel="append", ylabel="writes")
    left.legend(loc="upper left")
    counts = [2**k + 1 for k in range(4, 14)]
    for label, total, colour, marker in (
        ("capacity + 64", lambda n: amortized.step_total_solved(n, 64), ORANGE, "s"),
        ("capacity x 2", amortized.total_solved, BLUE, "o"),
    ):
        right.plot(
            counts,
            [total(n) / n for n in counts],
            f"{marker}-",
            color=colour,
            label=label,
        )
    right.axhline(amortized.CHARGE, color=MUTED, lw=1.2, ls="--")
    right.set(title="Doubling, or adding places", xlabel="appends", yscale="log")
    right.set(ylabel="writes per append, up to there")
    right.set_xscale("log", base=2)
    right.legend(loc="upper left")
    return figure


def draw(csv: Path, folder: Path) -> list[Path]:
    """Every chart, with the measurements of the file."""
    measured = measurements.read(csv)
    times = measurements.read(csv, "time")
    charts = {
        "sorts": lambda: sorts_chart(measured),
        "quick-sort": lambda: quadratic_chart(measured),
        "binary-search": lambda: search_chart(measured),
        "time-fit": lambda: fit_chart(times),
        "dynamic-array": array_chart,
    }
    paths = []
    with plt.rc_context(LOOK):
        for name, chart in charts.items():
            figure = chart()
            folder.mkdir(parents=True, exist_ok=True)
            figure.tight_layout()
            paths.append(folder / f"{name}.svg")
            figure.savefig(paths[-1], metadata={"Date": None})
            plt.close(figure)
    return paths
