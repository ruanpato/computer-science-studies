"""The goat Jurema and her hats, made from seeds, and the datasets of the classifiers work."""

import numpy as np

from trees import siblings  # noqa: F401  (puts classifiers on the path)

from classifiers import data as classic  # isort: skip
from classifiers.data import Dataset, Standardiser, stratified_split  # isort: skip

__all__ = [
    "BAYES",
    "DATASETS",
    "FLIP",
    "ROPE",
    "SIDE",
    "STAKE",
    "Dataset",
    "Standardiser",
    "load",
    "pasture",
    "pasture_grid",
    "reached",
    "stratified_split",
    "ten_hats",
    "wardrobe",
]

# The pasture is a square of 12 m. Jurema is tied to a stake by a rope of 4 m.
SIDE = 12.0
STAKE = np.array([5.5, 6.5])
ROPE = 4.0
# The wind takes a hat away before she eats it, or she unties the knot, one time in twelve or so.
FLIP = 0.08
BAYES = 1.0 - FLIP  # the accuracy of somebody who knows the rope


def ten_hats() -> Dataset:
    """Ten hats small enough for a tree by hand: their smell of cheese, from 0 to 9, and the width of the brim."""
    rows = np.array(
        [
            [0, 9, 0],
            [1, 14, 0],
            [2, 7, 0],
            [3, 12, 0],
            [4, 8, 1],
            [5, 11, 1],
            [6, 16, 0],
            [7, 6, 1],
            [8, 10, 1],
            [9, 13, 1],
        ]
    )
    return Dataset(
        "ten-hats",
        rows[:, :2].astype(float),
        rows[:, 2],
        ["smell of cheese", "brim (cm)"],
        ["ignored", "eaten"],
        counts=False,
        about="invented: ten hats that the goat Jurema ate or ignored, 2 features, 2 classes",
    )


def reached(X: np.ndarray) -> np.ndarray:
    """1 for the points of the pasture within the rope, 0 for the others."""
    X = np.asarray(X, dtype=float)
    return (np.hypot(*(X[:, :2] - STAKE).T) <= ROPE).astype(int)


def pasture(n: int = 300, seed: int = 111) -> Dataset:
    """Invented: where n hats landed in the pasture, and whether Jurema ate them. The truth is a circle, with
    8% of the fates turned around."""
    rng = np.random.default_rng(seed)
    X = rng.uniform(0.0, SIDE, (n, 2))
    y = reached(X) ^ (rng.random(n) < FLIP)
    return Dataset(
        "pasture",
        X,
        y,
        ["metres from the gate", "metres from the pond"],
        ["ignored", "eaten"],
        counts=False,
        about=f"invented: {n} hats in the pasture of the goat Jurema, 2 features, 2 classes",
    )


def pasture_grid(columns: int, rows: int) -> np.ndarray:
    """The centres of a grid of cells over the pasture, the row farthest from the pond first."""
    x = (np.arange(columns) + 0.5) * SIDE / columns
    y = SIDE - (np.arange(rows) + 0.5) * SIDE / rows
    return np.column_stack([np.tile(x, rows), np.repeat(y, columns)])


def wardrobe(n: int = 400, seed: int = 7) -> Dataset:
    """Invented: the hats of the pasture with four columns more, to see what the two importances say of them.

    The paces from the gate measure the first column again, a little wrong. The price, the serial number and the
    ribbon say nothing: the first two have as many values as hats, and the ribbon only two.
    """
    hats = pasture(n, seed)
    rng = np.random.default_rng((seed, 1))
    X = np.column_stack(
        [
            hats.X,
            hats.X[:, 0] / 0.8 + rng.normal(0.0, 0.5, n),
            np.round(rng.lognormal(3.5, 0.6, n), 2),
            rng.permutation(n) + 1.0,
            rng.integers(0, 2, n),
        ]
    )
    return Dataset(
        "wardrobe",
        X,
        hats.y,
        [
            *hats.feature_names,
            "paces from the gate",
            "price of the hat",
            "serial number",
            "has a ribbon",
        ],
        hats.class_names,
        counts=False,
        about=f"invented: {n} hats, the 2 features of the pasture, a copy of one and 3 useless ones",
    )


DATASETS = {
    "breast-cancer": classic.breast_cancer,
    "digits": classic.digits,
    "sourdough": classic.sourdough,
    "fruit-stall": classic.fruit_stall,
    "pasture": pasture,
    "wardrobe": wardrobe,
    "ten-hats": ten_hats,
}


def load(name: str) -> Dataset:
    if name not in DATASETS:
        raise ValueError(
            f"unknown dataset {name!r}; choose one of {', '.join(DATASETS)}"
        )
    return DATASETS[name]()
