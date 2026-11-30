"""The charts, as SVG files written at run time with matplotlib: prior, likelihood and posterior; the
intervals side by side; and the coverage of each method against p."""

from pathlib import Path

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt

from beta_binomial.beta import Beta, update
from beta_binomial.coverage import METHODS, coverage_curve
from beta_binomial.intervals import (
    clopper_pearson,
    equal_tailed,
    highest_density,
    wald,
    wilson,
)


def _grid(points: int = 801) -> list[float]:
    return [i / (points - 1) for i in range(points)]


def density_chart(prior: Beta, successes: int, trials: int, path: Path) -> Path:
    """The prior, the likelihood scaled to a density (a Beta(x + 1, n - x + 1)) and the posterior."""
    posterior = update(prior, successes, trials)
    likelihood = Beta(successes + 1, trials - successes + 1)
    xs = _grid()[1:-1]
    figure, axes = plt.subplots(figsize=(7, 4))
    for name, beta, style in (
        (f"prior Beta({prior.a:g}, {prior.b:g})", prior, ":"),
        (f"likelihood of {successes} in {trials}, scaled", likelihood, "--"),
        (f"posterior Beta({posterior.a:g}, {posterior.b:g})", posterior, "-"),
    ):
        axes.plot(xs, [beta.pdf(x) for x in xs], style, label=name)
    axes.set_xlabel("probability of success p")
    axes.set_ylabel("density")
    axes.legend()
    figure.tight_layout()
    figure.savefig(path)
    plt.close(figure)
    return path


def interval_chart(
    prior: Beta, successes: int, trials: int, level: float, path: Path
) -> Path:
    """Each interval as a horizontal segment, with the posterior mean and p̂ = x / n marked."""
    posterior = update(prior, successes, trials)
    intervals = [equal_tailed(posterior, level)]
    if not (posterior.a < 1 and posterior.b < 1):
        intervals.append(highest_density(posterior, level))
    intervals += [
        wald(successes, trials, level),
        wilson(successes, trials, level),
        clopper_pearson(successes, trials, level),
    ]
    figure, axes = plt.subplots(figsize=(7, 3.2))
    for row, interval in enumerate(intervals):
        axes.plot([interval.lower, interval.upper], [row, row], linewidth=4)
    axes.axvline(successes / trials, color="grey", linestyle="--", label="x / n")
    axes.axvline(posterior.mean, color="black", linestyle=":", label="posterior mean")
    axes.set_yticks(range(len(intervals)), [interval.name for interval in intervals])
    axes.set_ylim(len(intervals) - 0.5, -1.6)
    axes.set_xlabel(
        f"{level:.0%} intervals for {successes} successes in {trials} trials"
    )
    axes.legend(loc="upper center", ncol=2, fontsize="small")
    figure.tight_layout()
    figure.savefig(path)
    plt.close(figure)
    return path


def coverage_chart(trials: int, level: float, path: Path) -> Path:
    """The exact coverage of each method for p from 0.01 to 0.99."""
    ps = [i / 100 for i in range(1, 100)]
    rows = coverage_curve(trials, ps, level, draws=1, seed=0)
    figure, axes = plt.subplots(figsize=(7, 4))
    for name in METHODS:
        axes.plot(ps, [row.exact[name] for row in rows], label=name, linewidth=1)
    axes.axhline(level, color="black", linestyle=":", label=f"{level:.0%}")
    axes.set_ylim(0.5, 1.0)
    axes.set_xlabel("true p")
    axes.set_ylabel(f"exact coverage for n = {trials}")
    axes.legend(loc="lower center", ncol=3, fontsize="small")
    figure.tight_layout()
    figure.savefig(path)
    plt.close(figure)
    return path


def write_plots(
    prior: Beta,
    successes: int,
    trials: int,
    level: float,
    coverage_trials: int,
    folder: str,
) -> list[Path]:
    out = Path(folder)
    out.mkdir(parents=True, exist_ok=True)
    plt.rcParams["svg.hashsalt"] = "beta-binomial"
    plt.rcParams["svg.fonttype"] = "none"
    return [
        density_chart(prior, successes, trials, out / "prior-likelihood-posterior.svg"),
        interval_chart(prior, successes, trials, level, out / "intervals.svg"),
        coverage_chart(coverage_trials, level, out / "coverage.svg"),
    ]
