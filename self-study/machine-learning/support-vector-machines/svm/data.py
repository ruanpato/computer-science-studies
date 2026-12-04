"""The geese and the tomatoes of Vila Sossego, made from seeds, and two public datasets of the classifiers work."""

import numpy as np

from svm import siblings  # noqa: F401  (puts classifiers on the path)

from classifiers import data as classic  # isort: skip
from classifiers.data import Dataset, Standardiser, stratified_split  # isort: skip

__all__ = [
    "DATASETS",
    "HALF",
    "LEVEL",
    "LINE",
    "PLANE",
    "POND",
    "RADIUS",
    "Dataset",
    "Standardiser",
    "load",
    "stratified_split",
]

GEESE = ["goose", "tomato"]
PLACE = ["metres east of the well", "metres north of the well"]
# The village is a rectangle of 24 m by 16 m with the well in the middle. The surveyor's line runs where 3 x + 4 y = 10,
# 2 m from the well.
HALF = np.array([12.0, 8.0])
LINE, LEVEL = np.array([0.6, 0.8]), 2.0
# The pond is a circle.
POND, RADIUS = np.array([-1.0, 0.0]), 5.0


def _plane(name: str, X: np.ndarray, y: np.ndarray, about: str) -> Dataset:
    return Dataset(name, X, y, PLACE, GEESE, counts=False, about=f"invented: {about}")


def six_stakes() -> Dataset:
    """Three geese and three tomato plants, small enough for a road by hand: w = (1/2, 1/2) and b = -2."""
    X = np.array([[2, 0], [0, 2], [1, 0], [3, 3], [4, 3], [3, 5]], dtype=float)
    y = np.array([0, 0, 0, 1, 1, 1])
    return _plane("six-stakes", X, y, "3 geese and 3 tomato plants, for a road by hand")


def four_corners() -> Dataset:
    """Geese in two opposite corners of a square and tomatoes in the other two: no straight road separates them."""
    X = np.array([[1, 1], [-1, -1], [1, -1], [-1, 1]], dtype=float)
    y = np.array([1, 1, 0, 0])
    return _plane(
        "four-corners", X, y, "2 geese and 2 tomato plants in opposite corners"
    )


def village(n: int = 60, seed: int = 157, room: float = 1.0) -> Dataset:
    """A calm day. Geese south-west of the surveyor's line and tomatoes north-east of it, nobody within `room` metres:
    a road of 2 m fits, so the widest one is at least that wide."""
    rng = np.random.default_rng(seed)
    X = rng.uniform(-HALF, HALF, (20 * n, 2))
    side = X @ LINE - LEVEL
    keep = np.flatnonzero(np.abs(side) >= room)[:n]
    return _plane(
        "village",
        X[keep],
        (side[keep] > 0).astype(int),
        f"{n} geese and tomato plants, with a straight road between them",
    )


def windy(n: int = 120, seed: int = 158, wind: float = 1.5) -> Dataset:
    """The morning after a windy night: the same line, and everybody moved by some metres. No road separates them."""
    rng = np.random.default_rng(seed)
    X = rng.uniform(-HALF, HALF, (n, 2))
    y = (X @ LINE > LEVEL).astype(int)
    return _plane(
        "windy",
        X + rng.normal(0.0, wind, X.shape),
        y,
        f"{n} geese and tomato plants after a windy night, mixed near the line",
    )


def pond(n: int = 160, seed: int = 159, flip: float = 0.05) -> Dataset:
    """Geese in the round pond and tomatoes around it, except that one in twenty is a goose on a walk or a tomato that
    fell into the water."""
    rng = np.random.default_rng(seed)
    X = rng.uniform(-HALF, HALF, (n, 2))
    y = (np.hypot(*(X - POND).T) > RADIUS) ^ (rng.random(n) < flip)
    return _plane(
        "pond",
        X,
        y.astype(int),
        f"{n} geese in a round pond and tomato plants around it, 5% astray",
    )


def ditches(n: int = 120, seed: int = 160, mud: float = 1.1) -> Dataset:
    """Two curved ditches that reach into each other, geese along one and tomatoes along the other."""
    rng = np.random.default_rng(seed)
    y = np.arange(n) % 2
    angle = rng.uniform(0.0, np.pi, n)
    X = np.column_stack(
        [
            np.where(y == 0, -3.0 + 6.0 * np.cos(angle), 3.0 - 6.0 * np.cos(angle)),
            np.where(y == 0, -2.0 + 7.0 * np.sin(angle), 2.0 - 7.0 * np.sin(angle)),
        ]
    )
    return _plane(
        "ditches",
        X + rng.normal(0.0, mud, X.shape),
        y,
        f"{n} geese and tomato plants along two ditches that interlock",
    )


def three_or_eight() -> Dataset:
    """The 3s and the 8s of the public digits."""
    data = classic.digits()
    keep = np.isin(data.y, (3, 8))
    return Dataset(
        "three-or-eight",
        data.X[keep],
        (data.y[keep] == 8).astype(int),
        data.feature_names,
        ["3", "8"],
        counts=True,
        about=f"the 3s and the 8s of Optical Recognition of Handwritten Digits, UCI, CC BY 4.0: {keep.sum()} samples, 64 counts",
    )


PLANE = {
    "six-stakes": six_stakes,
    "four-corners": four_corners,
    "village": village,
    "windy": windy,
    "pond": pond,
    "ditches": ditches,
}
DATASETS = {
    **PLANE,
    "sourdough": classic.sourdough,
    "breast-cancer": classic.breast_cancer,
    "three-or-eight": three_or_eight,
}


def load(name: str) -> Dataset:
    if name not in DATASETS:
        raise ValueError(
            f"unknown dataset {name!r}; choose one of {', '.join(DATASETS)}"
        )
    return DATASETS[name]()


FRESH = 4000


def fresh(name: str, n: int = FRESH) -> Dataset:
    """New geese and tomatoes of the same day: the same recipe with another seed. The two sets drawn by hand have no
    others."""
    if name not in PLANE or name in ("six-stakes", "four-corners"):
        raise ValueError(f"{name} has no recipe to draw new samples from")
    return PLANE[name](n, seed=2026)
