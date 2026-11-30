"""Data: two public datasets that come with scikit-learn, three invented ones, a stratified split and a
standardiser fitted on the training part only."""

import hashlib
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Dataset:
    name: str
    X: np.ndarray
    y: np.ndarray
    feature_names: list[str]
    class_names: list[str]
    counts: bool  # True when the features are counts, which the multinomial Naive Bayes can model
    about: str

    def label(self, code) -> str:
        return self.class_names[int(code)]


# The files scikit-learn 1.9.1 reads for these datasets, with their SHA-256. The data is part of the
# scikit-learn package, so nothing is downloaded; the checksum makes sure it is the data described here.
BUNDLED = {
    "breast-cancer": (
        "breast_cancer.csv",
        "fed3eb72d0575ef6192293f5093c6e801b1476b577d0386bf4455504522172ed",
    ),
    "digits": (
        "digits.csv.gz",
        "09f66e6debdee2cd2b5ae59e0d6abbb73fc2b0e0185d2e1957e9ebb51e23aa22",
    ),
}


def check_bundled(name: str) -> None:
    from importlib.resources import files

    file, expected = BUNDLED[name]
    data = (files("sklearn.datasets") / "data" / file).read_bytes()
    found = hashlib.sha256(data).hexdigest()
    if found != expected:
        raise ValueError(
            f"the {file} of this scikit-learn has SHA-256 {found}, not the {expected} recorded in "
            "classifiers/data.py; the results would not be the ones the README describes"
        )


def breast_cancer() -> Dataset:
    """569 cell nuclei described by 30 measurements; the class is malignant (0) or benign (1)."""
    from sklearn.datasets import load_breast_cancer

    check_bundled("breast-cancer")
    data = load_breast_cancer()
    return Dataset(
        "breast-cancer",
        data.data,
        data.target,
        list(data.feature_names),
        list(data.target_names),
        counts=False,
        about="Breast Cancer Wisconsin (Diagnostic), UCI, CC BY 4.0: 569 samples, 30 features, 2 classes",
    )


def digits() -> Dataset:
    """1797 handwritten digits as 8 by 8 grids of counts from 0 to 16; the class is the digit."""
    from sklearn.datasets import load_digits

    check_bundled("digits")
    data = load_digits()
    return Dataset(
        "digits",
        data.data,
        data.target,
        [f"pixel {i // 8},{i % 8}" for i in range(64)],
        [str(d) for d in data.target_names],
        counts=True,
        about="Optical Recognition of Handwritten Digits, UCI, CC BY 4.0: 1797 samples, 64 counts, 10 classes",
    )


def sourdough(n: int = 240, seed: int = 7) -> Dataset:
    """Invented: the loaves of the Leaven & Forget bakery, flat (0) or risen (1), by hours of proofing and
    kitchen temperature. Risen loaves proofed longer in a warmer kitchen, with overlap."""
    rng = np.random.default_rng(seed)
    y = (rng.random(n) < 0.45).astype(int)
    hours = np.where(y == 1, rng.normal(9.0, 2.0, n), rng.normal(6.0, 2.0, n))
    celsius = np.where(y == 1, rng.normal(25.0, 2.5, n), rng.normal(21.5, 2.5, n))
    return Dataset(
        "sourdough",
        np.column_stack([hours, celsius]),
        y,
        ["hours of proofing", "kitchen temperature (C)"],
        ["flat", "risen"],
        counts=False,
        about="invented: 240 loaves of the Leaven & Forget bakery, 2 features, 2 classes",
    )


def fruit_stall(n: int = 300, seed: int = 11) -> Dataset:
    """Invented: three fruits of Dona Quiteria's stall by weight and fizz, a sourness score."""
    rng = np.random.default_rng(seed)
    means = np.array([[120.0, 2.0], [60.0, 7.5], [180.0, 5.0]])
    spreads = np.array([[18.0, 1.0], [12.0, 1.4], [25.0, 1.6]])
    y = rng.integers(0, 3, n)
    X = means[y] + spreads[y] * rng.standard_normal((n, 2))
    return Dataset(
        "fruit-stall",
        X,
        y,
        ["weight (g)", "fizz"],
        ["moonplum", "grumbleberry", "fizzpear"],
        counts=False,
        about="invented: 300 fruits of Dona Quiteria's stall, 2 features, 3 classes",
    )


VILLAGE_WORDS = [
    "cat",
    "whiskers",
    "reward",
    "pie",
    "crust",
    "prize",
    "drums",
    "midnight",
    "rooster",
]


def village_mail(n: int = 180, seed: int = 3) -> Dataset:
    """Invented: letters to the post office of Vila Sossego as counts of nine words; the class is the
    topic: a lost cat, the pie contest or a noise complaint."""
    rng = np.random.default_rng(seed)
    profiles = np.array(
        [
            [8, 5, 4, 1, 1, 1, 1, 2, 1],  # lost cat
            [1, 1, 1, 8, 5, 5, 1, 1, 1],  # pie contest
            [1, 1, 1, 1, 1, 1, 6, 6, 5],  # noise complaint
        ],
        dtype=float,
    )
    profiles /= profiles.sum(axis=1, keepdims=True)
    y = rng.integers(0, 3, n)
    lengths = rng.integers(8, 30, n)
    X = np.array(
        [rng.multinomial(lengths[i], profiles[y[i]]) for i in range(n)], dtype=float
    )
    return Dataset(
        "village-mail",
        X,
        y,
        list(VILLAGE_WORDS),
        ["lost cat", "pie contest", "noise complaint"],
        counts=True,
        about="invented: 180 letters to the Vila Sossego post office, counts of 9 words, 3 classes",
    )


DATASETS = {
    "breast-cancer": breast_cancer,
    "digits": digits,
    "sourdough": sourdough,
    "fruit-stall": fruit_stall,
    "village-mail": village_mail,
}


def load(name: str) -> Dataset:
    if name not in DATASETS:
        raise ValueError(
            f"unknown dataset {name!r}; choose one of {', '.join(DATASETS)}"
        )
    return DATASETS[name]()


def stratified_split(y, fractions: tuple[float, ...], seed: int) -> list[np.ndarray]:
    """Index arrays, one per fraction (adding up to 1), each holding about that fraction of every class.

    The indices of each class are shuffled with the seed and cut in order; the last part takes what is left.
    """
    y = np.asarray(y)
    if not np.isclose(sum(fractions), 1.0):
        raise ValueError(f"the fractions must add up to 1, not {sum(fractions)}")
    rng = np.random.default_rng(seed)
    parts: list[list[np.ndarray]] = [[] for _ in fractions]
    for label in np.unique(y):
        members = rng.permutation(np.flatnonzero(y == label))
        cuts = np.round(np.cumsum(fractions)[:-1] * len(members)).astype(int)
        for i, piece in enumerate(np.split(members, cuts)):
            parts[i].append(piece)
    return [np.sort(np.concatenate(p)) for p in parts]


@dataclass
class Standardiser:
    """x -> (x - mean) / sd, with the mean and sd of the training data; a constant feature keeps sd 1."""

    mean_: np.ndarray | None = None
    sd_: np.ndarray | None = None

    def fit(self, X: np.ndarray) -> "Standardiser":
        self.mean_ = X.mean(axis=0)
        sd = X.std(axis=0)
        self.sd_ = np.where(sd > 0, sd, 1.0)
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        return (X - self.mean_) / self.sd_
