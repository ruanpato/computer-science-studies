"""The charts: SVG files written at run time with matplotlib, and the Mermaid ones of the concept note."""

import math
from pathlib import Path
from typing import TYPE_CHECKING

from randomised import bloom, miller_rabin, report
from randomised.chance import FAILURE, binomial_interval

if TYPE_CHECKING:
    from matplotlib.axes import Axes
    from matplotlib.figure import Figure

BLUE, ORANGE, GREEN = "#2a78d6", "#eb6834", "#1baf7a"
INK, QUIET, LIGHT = "#0b0b0b", "#52514e", "#e4e3df"
DIGITS = (4, 6, 8, 10, 12)
SIZES = (2, 4, 6, 8, 10, 12)


def clean(axes: "Axes", title: str) -> None:
    axes.spines[["top", "right"]].set_visible(False)
    axes.spines[["left", "bottom"]].set_color(QUIET)
    axes.tick_params(colors=QUIET)
    axes.grid(True, color=LIGHT, linewidth=0.8)
    axes.set_axisbelow(True)
    axes.set_title(title, loc="left", fontsize="medium")


def spread_chart(axes: "Axes", seed: int) -> None:
    """The comparisons of 20,000 sorts of 50 items, with their exact law."""
    width = 10
    bins = [one for one in report.spread_bins(50, 20_000, seed, width) if one[2] > 1e-5]
    starts = [start for start, _, _ in bins]
    shares = [share for _, share, _ in bins]
    axes.bar(starts, shares, width, align="edge", color=BLUE, alpha=0.55, label="sorts")
    middles = [start + width / 2 for start in starts]
    exact = [law for _, _, law in bins]
    axes.plot(middles, exact, "o-", color=ORANGE, markersize=4, label="exact law")
    axes.set(xlabel="comparisons to sort 50 items", ylabel="share of the sorts")
    axes.legend(frameon=False)
    clean(axes, "Quicksort with a random pivot")


def liars_chart(axes: "Axes", seed: int) -> None:
    """The share of the bases that deceive the test, for every odd composite below 10,000."""
    numbers = [n for n in range(9, 10_000, 2) if not miller_rabin.is_prime(n)]
    shares = [100 * miller_rabin.strong_liars(n) / (n - 1) for n in numbers]
    axes.plot(numbers, shares, ".", color=BLUE, markersize=3)
    axes.axhline(25, color=ORANGE, linestyle="--", label="the bound, 25%")
    axes.set(xlabel="odd composite", ylabel="bases that are deceived (%)", ylim=(0, 27))
    axes.legend(frameon=False, loc="upper right", bbox_to_anchor=(1, 0.93))
    clean(axes, "The liars of Miller-Rabin")


def race_chart(axes: "Axes", seed: int) -> None:
    """What it costs to be sure of a prime, against its length."""
    digits = range(3, 13)
    rows = report.race_rows(digits, seed)
    divisions = [row[1] for row in rows]
    products = [row[2] for row in rows]
    axes.semilogy(digits, divisions, "o-", color=ORANGE, label="divisions")
    axes.semilogy(digits, products, "o-", color=BLUE, label="products of 20 rounds")
    axes.set(xlabel="digits of the prime", ylabel="operations")
    axes.legend(frameon=False)
    clean(axes, "Trial division and Miller-Rabin")


def bloom_chart(axes: "Axes", seed: int) -> None:
    """The false positives of filters with 1,000 keys, against the bits that each key takes."""
    sizes = range(1, 17)
    rows = report.bloom_checks(1000, sizes, 50_000, "double")
    for hashes, colour in ((2, GREEN), (4, ORANGE)):
        rates = [bloom.false_positive_rate(1000 * c, 1000, hashes) for c in sizes]
        axes.semilogy(sizes, rates, "--", color=colour, label=f"k = {hashes}, formula")
    best = [formula for _, _, formula in rows]
    axes.semilogy(sizes, best, color=INK, linewidth=1, label="best k, formula")
    measured = [check.measured for check, _, _ in rows]
    axes.semilogy(sizes, measured, "o", color=BLUE, label="best k, measured")
    low = [max(check.low, 1e-5) for check, _, _ in rows]
    high = [check.high for check, _, _ in rows]
    axes.fill_between(sizes, low, high, color=LIGHT, label="allowed")
    axes.set(xlabel="bits per key", ylabel="false positives")
    axes.legend(frameon=False)
    clean(axes, "Bloom filters with 1,000 keys")


def reservoir_chart(axes: "Axes", seed: int) -> None:
    """How often each place of a queue of 20 is in the sample of 5."""
    runs = 20_000
    places = range(1, 21)
    low, high = binomial_interval(runs, 0.25, FAILURE / 20)
    axes.axhspan(low, high, color=LIGHT, label="allowed")
    axes.axhline(runs / 4, color=INK, linewidth=1, label="expected")
    for name, colour in (("R", BLUE), ("L", ORANGE)):
        counts = report.reservoir_counts(name, 20, 5, runs, seed)
        axes.plot(places, counts, "o", color=colour, label=f"algorithm {name}")
    axes.set(
        xlabel="place in the queue", ylabel="times in the sample", ylim=(4400, 5800)
    )
    axes.legend(frameon=False, ncols=2)
    clean(axes, "Reservoir sampling, 5 of 20")


CHARTS = {
    "quicksort": spread_chart,
    "liars": liars_chart,
    "race": race_chart,
    "bloom": bloom_chart,
    "reservoir": reservoir_chart,
}


def write_plots(folder: Path, seed: int) -> list[Path]:
    import matplotlib

    matplotlib.use("svg")
    matplotlib.rcParams["svg.hashsalt"] = "randomised"
    import matplotlib.pyplot as plt

    folder.mkdir(parents=True, exist_ok=True)
    written = []
    for name, draw in CHARTS.items():
        figure: Figure
        figure, axes = plt.subplots(figsize=(7, 4.2))
        draw(axes, seed)
        figure.tight_layout()
        path = folder / f"{name}.svg"
        figure.savefig(path, metadata={"Date": None})
        plt.close(figure)
        written.append(path)
    return written


def xychart(
    title: str, x: list[str], x_title: str, y_title: str, lines: list[list[str]]
) -> str:
    labels = ", ".join(f'"{label}"' for label in x)
    return "\n".join(
        [
            "xychart-beta",
            f'    title "{title}"',
            f'    x-axis "{x_title}" [{labels}]',
            f'    y-axis "{y_title}"',
            *(f"    line [{', '.join(line)}]" for line in lines),
        ]
    )


def mermaid(seed: int) -> dict[str, str]:
    """The three charts of the concept note."""
    bins = [one for one in report.spread_bins(30, 20_000, seed, 8) if one[2] > 5e-4]
    rows = report.race_rows(DIGITS, seed)
    checks = report.bloom_checks(1000, SIZES, 50_000, "double")
    return {
        "spread": xychart(
            "20,000 sorts of 30 items",
            [str(start) for start, _, _ in bins],
            "comparisons, from",
            "% of the sorts",
            [
                [f"{100 * share:.2f}" for _, share, _ in bins],
                [f"{100 * exact:.2f}" for _, _, exact in bins],
            ],
        ),
        "race": xychart(
            "Operations to be sure of a prime",
            [str(length) for length in DIGITS],
            "digits of the prime",
            "log10 of the operations",
            [
                [f"{math.log10(row[1]):.2f}" for row in rows],
                [f"{math.log10(row[2]):.2f}" for row in rows],
            ],
        ),
        "bloom": xychart(
            "False positives with the best k",
            [str(size) for size in SIZES],
            "bits per key",
            "% of the strangers",
            [
                [f"{100 * check.measured:.2f}" for check, _, _ in checks],
                [f"{100 * formula:.2f}" for _, _, formula in checks],
            ],
        ),
    }
