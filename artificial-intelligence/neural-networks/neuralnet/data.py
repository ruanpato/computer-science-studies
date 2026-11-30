"""Small invented problems, generated from a seed, and the 8x8 digits that ship with scikit-learn.

Whiskers is an invented cat with strong opinions. The generated features are measured in units
a cat owner would use and are standardised (mean 0, standard deviation 1) before training; `raw` keeps
the readable values.

- `treats`: two features, treats and vacuum noise; whether the cat purrs is almost a straight line in
  that plane, so one neuron is enough.
- `mood`: four features; the cat purrs when it slept well and the house is quiet, or when it slept
  badly and got three treats or more. That is not a straight line, so it needs the hidden layer of the
  4-3-2 network. Brushing does not matter to Whiskers at all.
- `donut`: points of a plane, inside the dough of a ring or not; two inputs, so the decision boundary
  can be drawn.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class Dataset:
    name: str
    X: np.ndarray  # standardised features, one sample per row
    labels: np.ndarray  # class numbers
    raw: np.ndarray  # the features in their own units
    feature_names: list[str]
    units: list[str]
    class_names: list[str]
    description: str

    @property
    def classes(self) -> int:
        return len(self.class_names)

    def one_hot(self) -> np.ndarray:
        out = np.zeros((len(self.labels), self.classes))
        out[np.arange(len(self.labels)), self.labels] = 1.0
        return out

    def describe(self, i: int) -> str:
        """Sample i in words: its readable features and its class."""
        parts = [
            f"{name} {value:g}{unit}"
            for name, value, unit in zip(self.feature_names, self.raw[i], self.units, strict=True)
        ]
        return ", ".join(parts) + f" -> {self.class_names[self.labels[i]]}"


def _standardise(raw: np.ndarray) -> np.ndarray:
    return (raw - raw.mean(axis=0)) / raw.std(axis=0)


def treats(n: int = 60, seed: int = 3) -> Dataset:
    """Treats eaten and vacuum noise; the cat purrs when 1.2 treats - 0.06 (dB - 60) + noise > 1.5."""
    rng = np.random.default_rng(seed)
    count = rng.integers(0, 6, n).astype(float)
    noise_db = rng.uniform(30, 90, n).round()
    mood = 1.2 * count - 0.06 * (noise_db - 60) + rng.normal(0, 0.6, n)
    labels = (mood > 1.5).astype(int)
    raw = np.column_stack([count, noise_db])
    return Dataset(
        "treats",
        _standardise(raw),
        labels,
        raw,
        ["treats", "vacuum"],
        ["", " dB"],
        ["hisses", "purrs"],
        "Whiskers: purrs with treats, hisses at the vacuum cleaner",
    )


def mood(n: int = 200, seed: int = 11) -> Dataset:
    """Hours napped, treats, minutes since brushing and vacuum noise; four inputs, two classes."""
    rng = np.random.default_rng(seed)
    nap = rng.uniform(0, 12, n).round(1)
    count = rng.integers(0, 6, n).astype(float)
    brushed = rng.integers(0, 121, n).astype(float)
    noise_db = rng.uniform(30, 90, n).round()
    rested = nap > 6
    purrs = (rested & (noise_db < 60)) | (~rested & (count >= 3))
    raw = np.column_stack([nap, count, brushed, noise_db])
    return Dataset(
        "mood",
        _standardise(raw),
        purrs.astype(int),
        raw,
        ["nap", "treats", "brushed", "vacuum"],
        [" h", "", " min ago", " dB"],
        ["hisses", "purrs"],
        "Whiskers: rested and in a quiet house, or tired but well fed, then purrs",
    )


def donut(n: int = 300, seed: int = 5) -> Dataset:
    """Points of [-1.5, 1.5]^2; class 1 when 0.5 <= distance to the centre <= 1.1."""
    rng = np.random.default_rng(seed)
    raw = rng.uniform(-1.5, 1.5, (n, 2)).round(3)
    radius = np.hypot(raw[:, 0], raw[:, 1])
    labels = ((radius >= 0.5) & (radius <= 1.1)).astype(int)
    return Dataset(
        "donut",
        raw.copy(),  # already centred and of unit scale; kept as is so the plot shows the donut
        labels,
        raw,
        ["x", "y"],
        ["", ""],
        ["hole or crumbs", "dough"],
        "The Holey Moley bakery: is this point on the dough of the donut?",
    )


def digits(test_fraction: float = 0.25, seed: int = 0):
    """The 8x8 handwritten digits bundled with scikit-learn (1797 images, no download), scaled to
    [0, 1] and split into a training and a test set. Returns (X_train, y_train, X_test, y_test)."""
    from sklearn.datasets import load_digits

    bunch = load_digits()
    X = bunch.data / 16.0
    y = bunch.target.astype(int)
    order = np.random.default_rng(seed).permutation(len(X))
    cut = int(len(X) * (1 - test_fraction))
    train, test = order[:cut], order[cut:]
    return X[train], y[train], X[test], y[test]


PROBLEMS = {"treats": treats, "mood": mood, "donut": donut}
