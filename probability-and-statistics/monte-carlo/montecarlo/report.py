"""What the commands print: tables, histograms and drawings as lines of ASCII text."""

import math
from collections.abc import Sequence

import numpy as np

from markov.compare import LIMIT, Comparison
from markov.render import Style, bars, comparison_table, number, table
from montecarlo import bootstrap, estimate, intervals, limit, testing
from montecarlo.distributions import Distribution, Exponential, Normal, Poisson
from montecarlo.special import normal_cdf

SHADES = " .:-=+*#%@"


def shape(one: Distribution) -> str:
    """The name of a distribution with its parameters."""
    if isinstance(one, Poisson):
        return f"Poisson with mean {one.mean:g}"
    if isinstance(one, Normal):
        return f"normal with mean {one.mean:g} and standard deviation {one.sd:g}"
    if isinstance(one, Exponential):
        return f"exponential with rate {one.rate:g}, so its mean is {one.mean:g}"
    return one.name


# Draws against formulas


def moments(one: Distribution, draws: np.ndarray) -> list[Comparison]:
    """The average and the variance of the draws, with the standard errors that the first four moments give."""
    n = len(draws)
    of_mean = math.sqrt(one.variance / n)
    of_variance = one.variance * math.sqrt(one.fourth / n - (n - 3) / (n * (n - 1)))
    return [
        Comparison("mean", one.mean, float(draws.mean()), of_mean),
        Comparison("variance", one.variance, float(draws.var(ddof=1)), of_variance),
    ]


def largest_gap(one: Distribution, draws: np.ndarray) -> float:
    """The largest gap between the share of the draws up to x and P(X <= x), over every x."""
    values, counts = np.unique(draws, return_counts=True)
    after = np.cumsum(counts) / len(draws)
    theory = one.cdf(values)
    if one.discrete:
        return float(np.abs(after - theory).max())
    before = after - counts / len(draws)
    return float(np.maximum(np.abs(after - theory), np.abs(before - theory)).max())


def gap_limit(count: int) -> float:
    """A gap that good draws pass 7 times in a million, like 4.5 standard errors: P(gap sqrt(n) > x) is about 2 e^(-2 x^2),
    and less than that for a discrete distribution."""
    return math.sqrt(-math.log(6.8e-6 / 2) / 2 / count)


def histogram(
    one: Distribution, draws: np.ndarray, pieces: int = 20
) -> tuple[list[str], np.ndarray, np.ndarray]:
    """The label of each bin, the share of the draws in it, and the probability that the formula gives."""
    if one.discrete:
        top = int(one.mean + 3.5 * math.sqrt(one.variance) + 1)
        low = max(0, int(one.mean - 3.5 * math.sqrt(one.variance)))
        width = max(1, math.ceil((top - low + 1) / 25))
        edges = np.arange(low, top + width + 1, width) - 0.5
        firsts = (edges[:-1] + 0.5).astype(int)
        labels = [f"{k}" if width == 1 else f"{k}-{k + width - 1}" for k in firsts]
    else:
        spread = math.sqrt(one.variance)
        low = 0.0 if one.name == "exponential" else one.mean - 3.5 * spread
        edges = np.linspace(
            low, one.mean + (5 if low == 0 else 3.5) * spread, pieces + 1
        )
        labels = [f"{left:.4g}" for left in edges[:-1]]
    counts, _ = np.histogram(draws, edges)
    return labels, counts / len(draws), np.diff(one.cdf(edges))


def draw_report(one: Distribution, draws: np.ndarray, style: Style) -> list[str]:
    labels, measured, theory = histogram(one, draws)
    gap, most = largest_gap(one, draws), gap_limit(len(draws))
    verdict = (
        f"largest gap between the distribution functions: {gap:.4f}, limit {most:.4f}"
    )
    return [
        style.bold(f"{len(draws):,} draws, {shape(one)}"),
        "'#' is the share of the draws, and '|' is what the formula says",
        *bars(labels, measured.tolist(), theory.tolist()),
        "",
        *comparison_table(moments(one, draws), style),
        style.green(verdict) if gap <= most else style.red(verdict),
    ]


# The central limit theorem


def strip(z: np.ndarray, width: int = 64) -> str:
    """The histogram of standardised values from -4 to 4, as shades. The darkest one is the peak of the normal curve."""
    edges = np.linspace(-4, 4, width + 1)
    counts, _ = np.histogram(z, edges)
    return shades(counts / len(z), width)


def shades(shares: np.ndarray, width: int) -> str:
    peak = 8 / width / math.sqrt(2 * math.pi)
    levels = np.ceil(shares / peak * (len(SHADES) - 1) - 1e-9).astype(int)
    return "".join(SHADES[min(level, len(SHADES) - 1)] for level in levels.tolist())


def normal_strip(width: int = 64) -> str:
    return shades(np.diff(normal_cdf(np.linspace(-4, 4, width + 1))), width)


def limit_report(
    name: str, sizes: Sequence[int], repeats: int, seed: int, style: Style
) -> list[str]:
    one, about = limit.source(name)
    rows = limit.study(one, sizes, repeats, np.random.default_rng(seed))
    lines = [
        style.bold(f"{repeats:,} means of n draws each, from {name}"),
        f"one draw: {about}",
        "",
    ]
    if not math.isfinite(one.variance):
        cells = [
            (f"{r.size:,}", f"{limit.quartile_width(r.means):.3f}", number(r.spread))
            for r in rows
        ]
        header = ("n", "middle half", "std. dev.")
        return [
            *lines,
            *table(header, cells, style),
            style.red(
                "The means are as spread as one draw, however many are averaged: without a variance there is no theorem."
            ),
        ]
    for row in rows:
        z = limit.standardised(row.means, one, row.size)
        lines.append(f"{row.size:>6,} |{strip(z)}|")
    lines += [f"normal |{normal_strip()}|", f"{'-4':>8}{'0':>33}{'4':>32}", ""]
    cells = [
        (
            f"{r.size:,}",
            f"{r.spread:.4f}",
            f"{r.expected_spread:.4f}",
            f"{r.lopsided:.3f}",
            f"{r.expected_lopsided:.3f}",
            f"{r.distance:.4f}",
            f"{r.expected_distance:.4f}" if math.isfinite(r.expected_distance) else "-",
        )
        for r in rows
    ]
    header = ("n", "std. dev.", "expected", "skewness", "expected")
    return [*lines, *table((*header, "distance", "exact"), cells, style)]


# Monte Carlo estimates


def tray(points: int, rng: np.random.Generator, rows: int = 12) -> list[str]:
    """The bitten pastel and the points of one run: '#' on it, and '.' beside it."""
    x = 2 * estimate.RADIUS * rng.random(points) - estimate.RADIUS
    y = estimate.RADIUS * rng.random(points)
    hit = estimate.on_the_pastel(x, y)
    columns = rows * 4
    canvas = [[" "] * columns for _ in range(rows)]
    across = ((x + estimate.RADIUS) / (2 * estimate.RADIUS) * columns).astype(int)
    down = rows - 1 - (y / estimate.RADIUS * rows).astype(int)
    for column, row, good in zip(across, down, hit, strict=True):
        canvas[row][column] = "#" if good else "."
    edge = "+" + "-" * columns + "+"
    return [edge, *(f"|{''.join(row)}|" for row in canvas), edge]


def estimate_report(
    name: str, counts: Sequence[int], runs: int, seed: int, style: Style
) -> list[str]:
    one = estimate.problem(name)
    rng = np.random.default_rng(seed)
    path = estimate.running(one, max(counts), rng)
    errors = estimate.errors(one, counts, runs, rng)
    rows = [
        (
            f"{e.points:,}",
            f"{path[e.points - 1]:.5f}",
            number(e.measured),
            number(e.expected),
            f"{e.measured / e.expected:.2f}",
        )
        for e in errors
    ]
    header = ("points", "one run", f"error of {runs} runs", "sigma / sqrt n", "ratio")
    lines = [style.bold(one.about), f"exact: {one.exact:.6f}", ""]
    if name == "pastel":
        lines += [*tray(1200, np.random.default_rng(seed)), ""]
    return [*lines, *table(header, rows, style)]


def race_report(points: int, runs: int, seed: int, style: Style) -> list[str]:
    found = estimate.race(points, runs, np.random.default_rng(seed))
    base = found["plain"][1]
    rows = [
        (
            name,
            number(measured),
            number(expected),
            f"{(base / expected) ** 2:,.0f}",
        )
        for name, (measured, expected) in found.items()
    ]
    header = ("way", f"error of {runs:,} runs", "expected", "plain points worth one")
    title = (
        f"The integral of e^x from 0 to 1, with {points} evaluations spent in four ways"
    )
    return [style.bold(title), *table(header, rows, style)]


# Confidence intervals


def percent(share: float) -> str:
    return f"{100 * share:.2f}%" if math.isfinite(share) else "-"


def coverage_rows(
    label: str, found: Sequence[intervals.Coverage], level: float
) -> list[tuple[str, ...]]:
    """One row for each recipe. A recipe whose coverage is clearly below the level is marked."""
    rows = []
    for one in found:
        true = (
            one.exact if math.isfinite(one.exact) else one.covered + LIMIT * one.error
        )
        rows.append(
            (
                label,
                one.name,
                percent(one.covered) + ("!" if true < level - 0.005 else " "),
                percent(one.exact),
                percent(one.error),
                number(one.width),
            )
        )
    return rows


COVERAGE_HEADER = ("sample", "recipe", "covered ", "exact", "std. error", "width")


def mean_report(
    one: Distribution,
    sizes: Sequence[int],
    level: float,
    repeats: int,
    seed: int,
    style: Style,
) -> list[str]:
    rng = np.random.default_rng(seed)
    rows = []
    for size in sizes:
        found = intervals.mean_coverage(one, size, level, repeats, rng)
        rows += coverage_rows(f"n = {size}", found, level)
    return [
        style.bold(f"{level:.0%} intervals for a mean; the data are {shape(one)}"),
        f"{repeats:,} samples of each size; '!' marks a coverage more than half a point below",
        *table(COVERAGE_HEADER, rows, style),
    ]


def proportion_report(
    cases: Sequence[tuple[int, float]],
    level: float,
    repeats: int,
    seed: int,
    style: Style,
) -> list[str]:
    rng = np.random.default_rng(seed)
    rows = []
    for trials, p in cases:
        found = intervals.proportion_coverage(trials, p, level, repeats, rng)
        rows += coverage_rows(f"n = {trials}, p = {p:g}", found, level)
    return [
        style.bold(f"{level:.0%} intervals for a proportion"),
        f"{repeats:,} samples of each kind; '!' marks a coverage more than half a point below",
        *table(COVERAGE_HEADER, rows, style),
    ]


def fan_report(
    one: Distribution, size: int, count: int, level: float, seed: int, style: Style
) -> list[str]:
    """Some samples, one line each, with the t interval of each one and a column for the truth."""
    data = one.sample((count, size), np.random.default_rng(seed))
    lower, upper = intervals.mean_t(data, 0.0, level)
    held = intervals.holds((lower, upper), one.mean)
    low, high = float(min(lower.min(), one.mean)), float(max(upper.max(), one.mean))
    width = 60

    def column(value: float) -> int:
        return round((value - low) / (high - low) * width)

    lines = [
        style.bold(f"{count} samples of {size}, {shape(one)}, and their t intervals")
    ]
    for left, right, good in zip(lower, upper, held, strict=True):
        cells = [" "] * (width + 1)
        cells[column(left) : column(right) + 1] = "-" * (
            column(right) - column(left) + 1
        )
        cells[column((left + right) / 2)] = "o"
        cells[column(one.mean)] = "|"
        line = "".join(cells).rstrip()
        lines.append(line if good else style.red(f"{line:<{width + 1}}  missed"))
    missed = int((~held).sum())
    expected = count * (1 - level)
    return [*lines, f"{missed} of {count} missed; {expected:g} are expected on average"]


def bootstrap_report(
    one: Distribution,
    sizes: Sequence[int],
    level: float,
    repeats: int,
    copies: int,
    seed: int,
    style: Style,
) -> list[str]:
    rng = np.random.default_rng(seed)
    rows = []
    for size in sizes:
        found = bootstrap.bootstrap_coverage(one, size, level, repeats, copies, rng)
        rows += coverage_rows(f"n = {size}", found, level)
    header = [cell for cell in COVERAGE_HEADER if cell != "exact"]
    return [
        style.bold(f"{level:.0%} intervals for a mean; the data are {shape(one)}"),
        f"{repeats:,} samples of each size, with {copies:,} copies of each one",
        *table(header, [(*row[:3], *row[4:]) for row in rows], style),
    ]


# Tests


def sample_report(
    data: np.ndarray,
    claim: float,
    sigma: float | None,
    level: float,
    sides: str,
    style: Style,
) -> list[str]:
    """A sample that somebody brings: its interval, and the tests of a claim about its mean."""
    centre, error = intervals.centre_and_half(data)
    lower, upper = intervals.mean_t(data, 0.0, level)
    spread = float(error) * math.sqrt(len(data))
    words = {"two": "is not", "less": "is below", "greater": "is above"}[sides]
    lines = [
        style.bold(
            f"{len(data)} values, mean {centre:.6g}, standard deviation {spread:.6g}"
        ),
        f"t interval at {level:.0%}: {lower:.6g} to {upper:.6g}",
    ]
    tests = [("t", testing.t_test(data, claim, sides))]
    if sigma is not None:
        low, high = intervals.mean_known_sigma(data, sigma, level)
        lines.append(
            f"z interval at {level:.0%}: {low:.6g} to {high:.6g}, with sigma {sigma:g}"
        )
        tests.append(("z", testing.z_test(data, claim, sigma, sides)))
    rows = [
        (name, f"{one.statistic:.4f}", number(one.p_value), one.p_value <= 1 - level)
        for name, one in tests
    ]
    lines += ["", f"claim: the mean is {claim:g}; alternative: it {words} {claim:g}"]
    cells = [(n, s, p, "reject" if bad else "do not reject") for n, s, p, bad in rows]
    return [
        *lines,
        *table(("test", "statistic", "p-value", f"at {1 - level:.2g}"), cells, style),
    ]


def errors_report(
    one: Distribution,
    sizes: Sequence[int],
    alpha: float,
    repeats: int,
    seed: int,
    style: Style,
) -> list[str]:
    """The type I error: the claim is true, and every rejection is a mistake."""
    rng = np.random.default_rng(seed)
    rows = []
    for size in sizes:
        for found in testing.rejections(one, 0.0, size, alpha, repeats, rng):
            rows.append(
                (
                    f"n = {size}",
                    found.name,
                    percent(found.share),
                    percent(found.expected),
                    percent(found.error),
                )
            )
    title = (
        f"How often a true claim is rejected at {alpha:g}; the data are {shape(one)}"
    )
    header = ("sample", "test", "rejected", "expected", "std. error")
    return [
        style.bold(title),
        f"{repeats:,} samples of each size",
        *table(header, rows, style),
    ]


def power_report(
    shifts: Sequence[float],
    sizes: Sequence[int],
    alpha: float,
    repeats: int,
    seed: int,
    style: Style,
) -> list[str]:
    """How often a false claim is rejected, by the t test, beside the formula of the z test and of the t test."""
    rng = np.random.default_rng(seed)
    rows = []
    for size in sizes:
        for shift in shifts:
            z, _, t = testing.rejections(Normal(), shift, size, alpha, repeats, rng)
            rows.append(
                (
                    str(size),
                    f"{shift:g}",
                    percent(z.share),
                    percent(z.expected),
                    percent(t.share),
                    percent(t.expected),
                )
            )
    header = ("n", "shift", "z test", "expected", "t test", "expected")
    lines = [
        style.bold(f"How often a false claim is rejected at {alpha:g}, normal data"),
        f"the shift is in standard deviations; {repeats:,} samples of each kind",
        *table(header, rows, style),
        "",
    ]
    for shift in shifts:
        if shift:
            size = testing.needed_size(shift, 0.8, alpha)
            lines.append(
                f"to see a shift of {shift:g} with power 80%, a z test needs n = {size}"
            )
    return lines


def peeking_report(
    looks: int, group: int, alpha: float, repeats: int, seed: int, style: Style
) -> list[str]:
    """The type I error of a test that is done again and again while the data arrive."""
    sizes = [group * k for k in range(1, looks + 1)]
    measured = testing.peeking(sizes, alpha, repeats, np.random.default_rng(seed))
    exact = testing.exact_peeking(looks, alpha)
    rows = [
        (str(k + 1), str(sizes[k]), percent(measured[k]), percent(exact[k]))
        for k in range(looks)
    ]
    title = f"A true claim, tested at {alpha:g} after every {group} values, until it is rejected"
    return [
        style.bold(title),
        *table(("looks", "values", "rejected by now", "exact"), rows, style),
    ]


def p_value_report(size: int, repeats: int, seed: int, style: Style) -> list[str]:
    """The p-values of a true claim, in twenty pieces: each one should have 5% of them."""
    values = testing.null_p_values(size, repeats, np.random.default_rng(seed))
    counts, edges = np.histogram(values, np.linspace(0, 1, 21))
    labels = [f"{left:.2f}" for left in edges[:-1]]
    shares = (counts / repeats).tolist()
    return [
        style.bold(f"{repeats:,} p-values of the z test when the claim is true"),
        *bars(labels, shares, [0.05] * 20),
    ]


# Charts in Mermaid, for the concept notes


def xychart(
    title: str,
    across: str,
    labels: Sequence[str],
    up: str,
    series: Sequence[tuple[str, Sequence[float]]],
    digits: int = 3,
) -> str:
    """A chart with bars and lines. Each series is ("bar" or "line", its values)."""
    names = ", ".join(f'"{label}"' for label in labels)
    lines = [
        "xychart-beta",
        f'    title "{title}"',
        f'    x-axis "{across}" [{names}]',
        f'    y-axis "{up}"',
    ]
    for kind, values in series:
        lines.append(f"    {kind} [{', '.join(f'{v:.{digits}f}' for v in values)}]")
    return "\n".join(lines)


def charts(seed: int) -> dict[str, str]:
    """The four charts of the notes: draws and formula, the error of an estimate, a coverage that fails, and the power."""
    k = np.arange(10)
    draws = Poisson(3.2).sample(20_000, np.random.default_rng(seed))
    shares = [float((draws == value).mean()) for value in k]
    counts = (100, 1000, 10_000, 100_000)
    rng = np.random.default_rng(seed)
    errors = estimate.errors(estimate.problem("pi"), counts, 40, rng)
    ps = (0.01, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5)
    covered = [
        [intervals.exact_proportion_coverage(name, 20, p, 0.95) for p in ps]
        for name in ("Wilson", "Wald")
    ]
    shifts = [k / 10 for k in range(16)]
    power = [[testing.t_power(n, one, 0.05) for one in shifts] for n in (30, 10, 5)]
    return {
        "poisson": xychart(
            "20,000 Poisson numbers with mean 3.2",
            "k",
            [str(value) for value in k],
            "share of the draws, and formula",
            [("bar", shares), ("line", Poisson(3.2).pdf(k).tolist())],
        ),
        "error": xychart(
            "pi from darts, 40 runs",
            "darts",
            [str(count) for count in counts],
            "log10 of the error",
            [
                ("bar", [math.log10(e.measured) for e in errors]),
                ("line", [math.log10(e.expected) for e in errors]),
            ],
            2,
        ),
        "coverage": xychart(
            "Coverage of 95% intervals, 20 trials",
            "true proportion",
            [f"{p:g}" for p in ps],
            "coverage",
            [("line", one) for one in covered],
        ),
        "power": xychart(
            "Power of the t test at 5%",
            "distance from the claim, in standard deviations",
            [f"{one:g}" for one in shifts],
            "share of rejections",
            [("line", one) for one in power],
        ),
    }
