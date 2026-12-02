"""The charts as SVG files, and the iterations of k-means and of EM as two animated GIF files, with matplotlib."""

from pathlib import Path

import matplotlib

matplotlib.use("svg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Ellipse

from clusters import experiments
from clusters.data import Groups, load
from clusters.kmeans import KMeans, assign, lloyd, random_centres
from clusters.mixture import GaussianMixture, Mixture, em, expectation, maximisation
from clusters.pca import PCA

BLUE, ORANGE, AQUA, PURPLE, GOLD = "#2a78d6", "#eb6834", "#1baf7a", "#8a5cd6", "#b88a00"
COLOURS = (BLUE, ORANGE, AQUA, PURPLE, GOLD)
MARKERS = ("o", "^", "s", "D", "v")
INK, MUTED, GRID, SURFACE = "#0b0b0b", "#52514e", "#e1e0d9", "#fcfcfb"
LOOK = {
    "axes.axisbelow": True,
    "axes.edgecolor": "#c3c2b7",
    "axes.facecolor": SURFACE,
    "axes.grid": True,
    "axes.labelcolor": MUTED,
    "axes.spines.right": False,
    "axes.spines.top": False,
    "axes.titlecolor": INK,
    "axes.titlesize": 10,
    "figure.facecolor": SURFACE,
    "font.size": 9,
    "grid.color": GRID,
    "grid.linewidth": 0.7,
    "legend.frameon": False,
    "lines.linewidth": 2.0,
    "lines.markersize": 5,
    "svg.hashsalt": "clustering-and-mixtures",
    "xtick.color": MUTED,
    "ytick.color": MUTED,
}


def _save(fig, path: Path) -> None:
    fig.tight_layout()
    fig.savefig(path, metadata={"Date": None})
    plt.close(fig)


def draw_groups(ax, data: Groups, labels: np.ndarray, centres: np.ndarray) -> None:
    for k, centre in enumerate(centres):
        look = {"color": COLOURS[k % 5], "marker": MARKERS[k % 5]}
        ax.scatter(*data.X[labels == k].T, s=12, alpha=0.65, linewidths=0, **look)
        ax.scatter(*centre, s=130, edgecolors=INK, linewidths=1.2, zorder=4, **look)
    ax.set(xlabel=data.feature_names[0], ylabel=data.feature_names[1], aspect="equal")


def draw_mixture(ax, mixture: Mixture) -> list:
    """The ellipses at one and two standard deviations of each component."""
    drawn = []
    for k in range(mixture.k):
        values, axes = np.linalg.eigh(mixture.covariances[k])
        angle = float(np.degrees(np.arctan2(axes[1, 1], axes[0, 1])))
        for deviations in (1, 2):
            width, height = 2 * deviations * np.sqrt(values[::-1])
            drawn.append(
                ax.add_patch(
                    Ellipse(
                        mixture.means[k],
                        width,
                        height,
                        angle=angle,
                        fill=False,
                        edgecolor=COLOURS[k % 5],
                        linewidth=1.8 if deviations == 1 else 1.0,
                    )
                )
            )
    return drawn


def clusters_chart(path: Path, seed: int) -> None:
    """k-means on round groups and on long ones, and the mixture on the long ones, with its contours."""
    bees, socks = load("bees"), load("socks")
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2))
    round_groups = KMeans(5, seed=seed).fit(bees.X)
    draw_groups(axes[0], bees, round_groups.labels_, round_groups.centres_)
    axes[0].set(title="k-means finds the five hives")
    long_groups = KMeans(3, seed=seed).fit(socks.X)
    draw_groups(axes[1], socks, long_groups.labels_, long_groups.centres_)
    axes[1].set(title="k-means cuts the long clouds of socks")
    model = GaussianMixture(3, seed=seed).fit(socks.X)
    draw_groups(axes[2], socks, model.predict(socks.X), model.mixture_.means)
    low, high = socks.X.min(axis=0) - 0.5, socks.X.max(axis=0) + 0.5
    x, y = np.linspace(low[0], high[0], 150), np.linspace(low[1], high[1], 110)
    points = np.column_stack([np.tile(x, len(y)), np.repeat(y, len(x))])
    density = model.mixture_.log_density(points).reshape(len(y), len(x))
    axes[2].contour(
        x,
        y,
        density,
        levels=density.max() - np.arange(6, 0, -1),
        colors=MUTED,
        linestyles="solid",
        linewidths=0.8,
    )
    axes[2].set(title="a mixture follows them (contours of its density)")
    _save(fig, path)


def choice_chart(path: Path, seed: int) -> None:
    """The three criteria against the number of groups, for the bees, the socks and the fog."""
    fig, axes = plt.subplots(3, 3, figsize=(11, 7.5), sharex=True)
    for column, name in enumerate(("bees", "socks", "fog")):
        found = experiments.choose(load(name).X, seed=seed)
        bic_k, shape = found.by_bic
        for row, (values, chosen, label) in enumerate(
            (
                (found.inertias, found.by_elbow, "inertia"),
                (found.silhouettes, found.by_silhouette, "silhouette"),
                (found.bics[shape], bic_k, f"BIC ({shape})"),
            )
        ):
            ax = axes[row, column]
            ax.plot(found.ks, values, color=BLUE, marker="o")
            ax.scatter(
                chosen,
                values[chosen - 1],
                s=110,
                facecolors="none",
                edgecolors=ORANGE,
                linewidths=2,
                zorder=4,
            )
            ax.set(ylabel=label)
        axes[0, column].set(title=name)
        axes[2, column].set(xlabel="k (circle: the choice)")
    _save(fig, path)


def components_chart(path: Path, seed: int) -> None:
    """The digits on their first two principal components, and the variance that the components explain."""
    data = load("digits")
    pca = PCA(40).fit(data.X)
    Z = pca.transform(data.X)
    fig, axes = plt.subplots(1, 2, figsize=(12, 5), width_ratios=(1.4, 1))
    for d in range(10):
        at = Z[data.y == d]
        axes[0].scatter(
            at[:, 0],
            at[:, 1],
            s=26,
            marker=f"${d}$",
            color=COLOURS[d % 5],
            alpha=0.6,
            linewidths=0,
        )
    axes[0].set(
        title="1797 digits on two components, each one drawn as what it is",
        xlabel=f"component 1 ({pca.ratio_[0]:.1%} of the variance)",
        ylabel=f"component 2 ({pca.ratio_[1]:.1%})",
    )
    at = np.arange(1, 41)
    axes[1].bar(at, pca.ratio_, color=BLUE, width=0.8, label="each component")
    axes[1].plot(at, np.cumsum(pca.ratio_), color=ORANGE, label="together")
    axes[1].set(
        title="Explained share of the variance",
        xlabel="principal component",
        ylim=(0, 1.02),
    )
    axes[1].legend(loc="center right", fontsize=8)
    _save(fig, path)


def likelihood_chart(path: Path, seed: int) -> None:
    """ln p(X) along the iterations of EM, from ten random starts."""
    socks = load("socks")
    rng = np.random.default_rng(seed)
    fig, ax = plt.subplots(figsize=(7, 4))
    for i in range(10):
        labels = assign(socks.X, random_centres(socks.X, 3, rng))[0]
        fit = em(socks.X, maximisation(socks.X, np.eye(3)[labels]), tolerance=1e-7)
        ax.plot(
            fit.history,
            color=BLUE,
            alpha=0.5,
            linewidth=1.4,
            label="a random start" if i == 0 else None,
        )
    ax.set(
        xscale="symlog",
        xlabel="iteration of EM",
        ylabel="ln p(X)",
        title="The likelihood never falls, though it may wait on a plateau",
    )
    ax.legend(loc="lower right", fontsize=8)
    _save(fig, path)


CHARTS = {
    "clusters.svg": clusters_chart,
    "number-of-groups.svg": choice_chart,
    "components.svg": components_chart,
    "likelihood.svg": likelihood_chart,
}


def animate(path: Path, frames: list, titles: list[str], draw) -> None:
    """One picture per frame, a third of a second each, and the last one for two seconds."""
    fig, ax = plt.subplots(figsize=(6, 4.2), dpi=80)

    def update(i: int) -> list:
        ax.clear()
        draw(ax, frames[i])
        ax.set(title=titles[i])
        return []

    update(0)
    fig.tight_layout()
    order = [*range(len(frames)), *[len(frames) - 1] * 5]
    FuncAnimation(fig, update, frames=order).save(path, writer=PillowWriter(fps=3))
    plt.close(fig)


def kmeans_animation(path: Path, seed: int) -> None:
    bees = load("bees")
    # All the first centres are bees of two hives, so that the centres have a long way to go.
    start = bees.X[np.isin(bees.y, (0, 1))][:5]
    run = lloyd(bees.X, start)
    titles = [
        f"k-means, iteration {i}: inertia {v:.0f}" for i, v in enumerate(run.history)
    ]
    animate(
        path,
        run.path,
        titles,
        lambda ax, centres: draw_groups(ax, bees, assign(bees.X, centres)[0], centres),
    )


def em_animation(path: Path, seed: int) -> None:
    socks = load("socks")
    labels = assign(socks.X, random_centres(socks.X, 3, np.random.default_rng(3)))[0]
    fit = em(socks.X, maximisation(socks.X, np.eye(3)[labels]), tolerance=1e-5)

    def draw(ax, mixture: Mixture) -> None:
        likely = np.argmax(expectation(mixture, socks.X)[0], axis=1)
        draw_groups(ax, socks, likely, mixture.means)
        draw_mixture(ax, mixture)
        ax.set(xlim=(-3, 13), ylim=(-0.5, 9.5))

    titles = [
        f"EM, iteration {i}: ln p(X) = {v:.1f}" for i, v in enumerate(fit.history)
    ]
    animate(path, fit.path, titles, draw)


ANIMATIONS = {"kmeans.gif": kmeans_animation, "em.gif": em_animation}


def write_plots(out: str, seed: int) -> list[Path]:
    folder = Path(out)
    folder.mkdir(parents=True, exist_ok=True)
    every = {**CHARTS, **ANIMATIONS}
    with plt.rc_context(LOOK):
        for name, draw in every.items():
            draw(folder / name, seed)
    return [folder / name for name in every]
