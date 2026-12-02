"""Invented groups made from seeds, where the truth is known, and the digits of the classifiers work."""

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from clusters import siblings  # noqa: F401  (puts classifiers on the path)
from clusters.mixture import Mixture

from classifiers import data as classic  # isort: skip


@dataclass(frozen=True)
class Groups:
    """`y` is the group each sample came from. No model reads it; it serves to compare."""

    name: str
    X: np.ndarray
    y: np.ndarray
    feature_names: list[str]
    group_names: list[str]
    about: str


def spread(width: float, height: float, degrees: float) -> np.ndarray:
    """The covariance of a cloud with these standard deviations along two axes, turned by this angle."""
    turn = np.radians(degrees)
    axes = np.array([[np.cos(turn), -np.sin(turn)], [np.sin(turn), np.cos(turn)]])
    return axes @ np.diag([width**2, height**2]) @ axes.T


# The three clothes lines of Vila Sossego. The wind stretches what falls from each of them along the line.
SOCKS = Mixture(
    np.array([0.5, 0.3, 0.2]),
    np.array([[4.0, 3.0], [5.0, 6.2], [10.0, 5.0]]),
    np.array([spread(2.2, 0.5, 15), spread(1.8, 0.45, 15), spread(0.6, 1.6, 15)]),
)


def socks(n: int = 400, seed: int = 112) -> Groups:
    """Invented: where the lost socks were found, in metres. They fell from three clothes lines, each cloud with its
    own share, size and direction."""
    X, y = SOCKS.sample(n, np.random.default_rng(seed))
    return Groups(
        "socks",
        X,
        y,
        ["metres to the east", "metres to the north"],
        ["Dona Quiteria's line", "the post office's line", "the bakery's line"],
        f"invented: {n} lost socks from three clothes lines, 2 features, 3 long groups",
    )


HIVES = np.array([[2.0, 2.0], [8.0, 2.5], [2.5, 8.0], [7.5, 7.5], [5.0, 5.0]])


def bees(n: int = 300, seed: int = 5) -> Groups:
    """Invented: where the bees of five hives were seen, in metres, around each hive at the same distance."""
    rng = np.random.default_rng(seed)
    y = np.arange(n) % len(HIVES)
    return Groups(
        "bees",
        HIVES[y] + rng.normal(0.0, 0.6, (n, 2)),
        y,
        ["metres to the east", "metres to the north"],
        [f"hive {i + 1}" for i in range(len(HIVES))],
        f"invented: {n} bees around five hives, 2 features, 5 round groups",
    )


def fog(n: int = 300, seed: int = 9) -> Groups:
    """Invented: the same place with no hive at all. The points are uniform, and there is nothing to find."""
    X = np.random.default_rng(seed).uniform(0.0, 10.0, (n, 2))
    return Groups(
        "fog",
        X,
        np.zeros(n, dtype=int),
        ["metres to the east", "metres to the north"],
        ["fog"],
        f"invented: {n} points without any groups, 2 features",
    )


def digits() -> Groups:
    """The handwritten digits, with the digit as the group that nobody reads."""
    data = classic.digits()
    return Groups(
        "digits", data.X, data.y, data.feature_names, data.class_names, data.about
    )


DATASETS: dict[str, Callable[[], Groups]] = {
    "bees": bees,
    "socks": socks,
    "fog": fog,
    "digits": digits,
}


def load(name: str) -> Groups:
    if name not in DATASETS:
        raise ValueError(
            f"unknown dataset {name!r}; choose one of {', '.join(DATASETS)}"
        )
    return DATASETS[name]()
