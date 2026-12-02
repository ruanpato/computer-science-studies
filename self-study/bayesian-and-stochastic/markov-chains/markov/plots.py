"""The charts, as SVG files written at run time with matplotlib. Lines are exact and dots are simulated."""

from pathlib import Path

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from markov import poisson, ruin, stationary, walks
from markov.chain import concentrated, load_chain

COLOURS = ("#2a78d6", "#eb6834", "#1baf7a", "#eda100")
INK, QUIET, LIGHT = "#0b0b0b", "#52514e", "#e4e3df"
DOT = {"linestyle": "none", "marker": "o", "markersize": 5, "markeredgecolor": "white"}


def canvas(width: float = 7, height: float = 4, columns: int = 1) -> tuple:
    figure, axes = plt.subplots(1, columns, figsize=(width, height))
    for one in np.atleast_1d(axes):
        one.spines[["top", "right"]].set_visible(False)
        one.spines[["left", "bottom"]].set_color(QUIET)
        one.tick_params(colors=QUIET)
        one.grid(True, color=LIGHT, linewidth=0.8)
        one.set_axisbelow(True)
    return figure, axes


def label_end(axes: Axes, x: float, y: float, text: str) -> None:
    axes.annotate(
        text, (x, y), xytext=(5, 0), textcoords="offset points", va="center",
        color=INK, fontsize="small",
    )  # fmt: skip


def save(figure: Figure, path: Path) -> Path:
    figure.tight_layout()
    figure.savefig(path, metadata={"Date": None})
    plt.close(figure)
    return path


def convergence_chart(path: Path) -> Path:
    """The distance from the stationary distribution, one line for each first state of the cat."""
    chain = load_chain("cat")
    pi = stationary.by_linear_solve(chain.transition)
    times = np.arange(13)
    figure, axes = canvas()
    for i, (state, colour) in enumerate(zip(chain.states, COLOURS, strict=True)):
        start = concentrated(len(chain), i)
        distances = [
            stationary.total_variation(chain.after(int(t), start), pi) for t in times
        ]
        wide = 6 if i == 0 else 2  # the lines of nap and box are almost the same
        axes.plot(
            times, distances, color=colour, linewidth=wide, marker="o", label=state
        )
    rate = stationary.second_modulus(chain.transition)
    axes.plot(
        times,
        rate**times,
        color=QUIET,
        linestyle=":",
        label=f"{rate:.3f} to the power t",
    )
    axes.set_yscale("log")
    axes.set_xlabel("steps")
    axes.set_ylabel("total variation distance")
    axes.set_title("How fast the cat forgets where the day began")
    axes.legend(title="first state", fontsize="small", frameon=False)
    return save(figure, path)


def ruin_chart(path: Path, rng: np.random.Generator) -> Path:
    """The probability of ruin against the first purse, for a bad, a fair and a good game."""
    goal, games = 20, 2000
    coins = np.arange(goal + 1)
    figure, axes = canvas()
    for p, colour in zip((0.45, 0.5, 0.55), COLOURS, strict=False):
        exact = [ruin.ruin_probability(p, int(i), goal) for i in coins]
        axes.plot(coins, exact, color=colour, linewidth=2, label=f"p = {p}")
        some = coins[2:-1:2]
        shares = [ruin.play(p, int(i), goal, games, rng)[0].mean() for i in some]
        axes.plot(some, shares, color=colour, **DOT)
        axes.annotate(
            f"p = {p}", (10, exact[10]), xytext=(6, 6), textcoords="offset points",
            color=INK, fontsize="small",
        )  # fmt: skip
    axes.set_xlabel(f"coins at the start, with {goal} as the goal")
    axes.set_ylabel("P(ruin)")
    axes.set_xticks(range(0, goal + 1, 4))
    axes.set_title(f"The gambler's ruin; each dot is {games:,} games")
    axes.legend(title="chance of a bet", fontsize="small", frameon=False)
    return save(figure, path)


def returns_chart(path: Path, rng: np.random.Generator) -> Path:
    """The share of walks that came back to the origin, against the number of steps, in 1, 2 and 3 dimensions."""
    steps, count = 1000, 2000
    figure, axes = canvas()
    times = 2 * np.arange(1, steps // 2 + 1)
    picked = np.array([2, 4, 10, 30, 100, 300, 1000])
    for dimension, colour in zip((1, 2, 3), COLOURS, strict=False):
        at_origin = walks.origin_probabilities(dimension, steps // 2)
        back = walks.first_return_probabilities(at_origin).cumsum()[1:]
        name = f"{dimension} dimension{'s' if dimension > 1 else ''}"
        axes.plot(times, back, color=colour, linewidth=2, label=name)
        first, _ = walks.simulate(dimension, steps, count, rng)
        shares = [((first > 0) & (first <= t)).mean() for t in picked]
        axes.plot(picked, shares, color=colour, **DOT)
        label_end(axes, steps, back[-1], name)
    axes.set_xscale("log")
    axes.set_ylim(0, 1.05)
    axes.margins(x=0.12)
    axes.set_xlabel("steps")
    axes.set_ylabel("share of walks back at the origin")
    axes.set_title(f"Do random walks come back? The dots are {count:,} walks")
    axes.legend(fontsize="small", frameon=False)
    return save(figure, path)


def walk_chart(path: Path, rng: np.random.Generator) -> Path:
    """One walk on the plane, with its first and last place and how often it came back."""
    places = walks.trajectory(2, 3000, rng)
    returns = int((~places[1:].any(axis=1)).sum())
    figure, axes = canvas(5.5, 5.5)
    axes.plot(places[:, 0], places[:, 1], color=COLOURS[0], linewidth=1, alpha=0.7)
    for place, text in ((places[0], "origin"), (places[-1], "last step")):
        axes.plot(*place, marker="o", markersize=9, color=INK, markeredgecolor="white")
        axes.annotate(
            text, place, xytext=(8, 8), textcoords="offset points", color=INK,
            bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.8, "pad": 1},
        )  # fmt: skip
    axes.set_aspect("equal")
    axes.set_title(f"3,000 steps on a grid, back at the origin: {returns}")
    return save(figure, path)


def poisson_chart(path: Path, rng: np.random.Generator) -> Path:
    """The counts of the windows and the gaps between arrivals, beside their distributions."""
    rate, duration = 4.0, 1000.0
    times = poisson.arrivals(rate, duration, rng)
    seen = np.bincount(poisson.counts(times, duration, 1.0))
    gaps = np.diff(times, prepend=0.0)
    figure, (left, right) = canvas(9, 3.8, 2)
    k = np.arange(len(seen))
    left.bar(k, seen / seen.sum(), width=0.8, color=COLOURS[0], label="simulated")
    left.plot(
        k,
        poisson.poisson_pmf(rate, len(seen) - 1),
        color=COLOURS[1],
        label="Poisson",
        **DOT,
    )
    left.set_xticks(k[::2])
    left.set_xlabel("arrivals in an hour")
    left.set_ylabel("share of the hours")
    right.hist(
        gaps, bins=30, density=True, color=COLOURS[0], rwidth=0.9, label="simulated"
    )
    x = np.linspace(0, gaps.max(), 200)
    right.plot(
        x, rate * np.exp(-rate * x), color=COLOURS[1], linewidth=2, label="exponential"
    )
    right.set_xlabel("hours between arrivals")
    right.set_ylabel("density")
    for axes in (left, right):
        axes.legend(fontsize="small", frameon=False)
    figure.suptitle(f"{rate:g} arrivals an hour for {duration:g} hours")
    return save(figure, path)


def write_plots(folder: str, seed: int) -> list[Path]:
    out = Path(folder)
    out.mkdir(parents=True, exist_ok=True)
    plt.rcParams["svg.hashsalt"] = "markov-chains"
    plt.rcParams["svg.fonttype"] = "none"
    streams = np.random.default_rng(seed).spawn(4)
    return [
        convergence_chart(out / "convergence.svg"),
        ruin_chart(out / "ruin.svg", streams[0]),
        returns_chart(out / "returns.svg", streams[1]),
        walk_chart(out / "walk.svg", streams[2]),
        poisson_chart(out / "poisson.svg", streams[3]),
    ]
