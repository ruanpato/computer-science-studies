"""Feature engineering as scikit-learn transformers, so that every value learned from the data is learned
inside the training folds only.

A passenger list becomes a matrix of objects with one column per raw field (RAW). FeatureBuilder derives
the features of a chosen set from it: the honorific in the name grouped into five titles, the family size
and its kind, the deck of the cabin, the logarithm of the fare, and flags for what was empty. Its fit
learns how to fill the empty fields (the median age of each title, the median fare of each class and the
most common port); transform uses only what fit learned. make_encoder then scales the numeric features and
one-hot encodes the categories.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from collections.abc import Sequence
from statistics import median

import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from titanic.data import Passenger

RAW = (
    "pclass",
    "name",
    "sex",
    "age",
    "sibsp",
    "parch",
    "ticket",
    "fare",
    "cabin",
    "embarked",
)
COLUMN = {name: i for i, name in enumerate(RAW)}

NUMERIC = ("age", "age_missing", "sibsp", "parch", "fare", "family_size", "cabin_known")
CATEGORICAL = ("pclass", "sex", "embarked", "title", "family", "deck")
KNOWN = NUMERIC + CATEGORICAL

BASIC = ("pclass", "sex", "age", "sibsp", "parch", "fare", "embarked")
ENGINEERED = (
    "pclass",
    "sex",
    "age",
    "age_missing",
    "fare",
    "embarked",
    "title",
    "family_size",
    "family",
    "cabin_known",
    "deck",
)
FEATURE_SETS = {"basic": BASIC, "engineered": ENGINEERED}

TITLE_GROUPS = {
    "Mr": "Mr",
    "Mrs": "Mrs",
    "Mme": "Mrs",
    "Miss": "Miss",
    "Mlle": "Miss",
    "Ms": "Miss",
    "Master": "Master",
}
TITLES = ("Mr", "Mrs", "Miss", "Master", "Rare")
_TITLE = re.compile(r",\s*([^.,]+?)\s*\.")


def as_matrix(passengers: Sequence[Passenger]) -> np.ndarray:
    """A matrix of objects with one row per passenger and the columns of RAW; None for an empty field."""
    rows = [
        (
            p.pclass,
            p.name,
            p.sex,
            p.age,
            p.sibsp,
            p.parch,
            p.ticket,
            p.fare,
            p.cabin,
            p.embarked,
        )
        for p in passengers
    ]
    matrix = np.empty((len(rows), len(RAW)), dtype=object)
    for i, row in enumerate(rows):
        matrix[i, :] = row
    return matrix


def raw_title(name: str) -> str:
    """The honorific between the comma after the surname and the next full stop, or "" when there is none:
    "Fizzwick, Miss. Tansy" gives "Miss"."""
    match = _TITLE.search(name)
    return match.group(1) if match else ""


def title_group(title: str) -> str:
    """One of Mr, Mrs, Miss, Master and Rare: Mme counts as Mrs, Mlle and Ms as Miss, and every other
    honorific (or none) as Rare."""
    return TITLE_GROUPS.get(title, "Rare")


def family_kind(size: int) -> str:
    """alone for 1, small for 2 to 4, large for 5 or more."""
    if size <= 1:
        return "alone"
    return "small" if size <= 4 else "large"


def deck_of(cabin: str | None) -> str:
    """The letter of the first cabin, or "unknown" without one: "C23 C25" gives "C"."""
    if not cabin:
        return "unknown"
    letter = cabin.strip()[0].upper()
    return letter if letter.isalpha() else "unknown"


def _is_empty(value: object) -> bool:
    return value is None or (isinstance(value, float) and math.isnan(value))


def _check_columns(columns: Sequence[str]) -> None:
    unknown = [c for c in columns if c not in KNOWN]
    if unknown:
        raise ValueError(
            f"unknown features: {', '.join(unknown)}; known: {', '.join(KNOWN)}"
        )
    if len(set(columns)) != len(columns):
        raise ValueError("a feature is named twice")


class FeatureBuilder(TransformerMixin, BaseEstimator):
    """From the raw columns to the chosen features, with the empty fields filled by what fit learned.

    columns: the features to output, in order (see KNOWN and FEATURE_SETS).
    age_by_title: fill an empty age with the median age of the passenger's title (True) or with the median
    age of everybody (False).
    """

    def __init__(
        self, columns: Sequence[str] = ENGINEERED, age_by_title: bool = True
    ) -> None:
        self.columns = columns
        self.age_by_title = age_by_title

    def fit(self, X: np.ndarray, y: object = None) -> FeatureBuilder:
        _check_columns(self.columns)
        X = np.asarray(X, dtype=object)
        ages = [
            (title_group(raw_title(r[COLUMN["name"]])), r[COLUMN["age"]]) for r in X
        ]
        known_ages = [float(a) for _, a in ages if not _is_empty(a)]
        self.age_median_ = median(known_ages) if known_ages else 30.0
        by_title: dict[str, list[float]] = {}
        for title, age in ages:
            if not _is_empty(age):
                by_title.setdefault(title, []).append(float(age))
        self.age_by_title_ = {t: median(v) for t, v in sorted(by_title.items())}
        fares: dict[int, list[float]] = {}
        for r in X:
            if not _is_empty(r[COLUMN["fare"]]):
                fares.setdefault(int(r[COLUMN["pclass"]]), []).append(
                    float(r[COLUMN["fare"]])
                )
        all_fares = [f for v in fares.values() for f in v]
        self.fare_median_ = median(all_fares) if all_fares else 0.0
        self.fare_by_class_ = {c: median(v) for c, v in sorted(fares.items())}
        ports = Counter(
            r[COLUMN["embarked"]] for r in X if not _is_empty(r[COLUMN["embarked"]])
        )
        # The most common port; ties go to the first in alphabetical order, so the result does not depend
        # on the order of the rows.
        self.embarked_mode_ = min(ports, key=lambda p: (-ports[p], p)) if ports else "S"
        self.n_features_in_ = X.shape[1]
        return self

    def fill_age(self, name: str, age: object) -> float:
        if not _is_empty(age):
            return float(age)  # type: ignore[arg-type]
        if self.age_by_title:
            return self.age_by_title_.get(
                title_group(raw_title(name)), self.age_median_
            )
        return self.age_median_

    def fill_fare(self, pclass: int, fare: object) -> float:
        if not _is_empty(fare):
            return float(fare)  # type: ignore[arg-type]
        return self.fare_by_class_.get(int(pclass), self.fare_median_)

    def derive(self, row: Sequence[object]) -> dict[str, object]:
        """Every known feature of one raw row."""
        name = str(row[COLUMN["name"]])
        sibsp = int(row[COLUMN["sibsp"]])  # type: ignore[call-overload]
        parch = int(row[COLUMN["parch"]])  # type: ignore[call-overload]
        size = sibsp + parch + 1
        cabin = row[COLUMN["cabin"]]
        port = row[COLUMN["embarked"]]
        pclass = int(row[COLUMN["pclass"]])  # type: ignore[call-overload]
        return {
            "pclass": str(pclass),
            "sex": str(row[COLUMN["sex"]]),
            "age": self.fill_age(name, row[COLUMN["age"]]),
            "age_missing": 1.0 if _is_empty(row[COLUMN["age"]]) else 0.0,
            "sibsp": float(sibsp),
            "parch": float(parch),
            "fare": math.log1p(self.fill_fare(pclass, row[COLUMN["fare"]])),
            "embarked": self.embarked_mode_ if _is_empty(port) else str(port),
            "title": title_group(raw_title(name)),
            "family_size": float(size),
            "family": family_kind(size),
            "cabin_known": 0.0 if _is_empty(cabin) else 1.0,
            "deck": deck_of(None if _is_empty(cabin) else str(cabin)),
        }

    def transform(self, X: np.ndarray) -> np.ndarray:
        if not hasattr(self, "embarked_mode_"):
            raise RuntimeError("FeatureBuilder is used before fit")
        X = np.asarray(X, dtype=object)
        out = np.empty((X.shape[0], len(self.columns)), dtype=object)
        for i, row in enumerate(X):
            derived = self.derive(row)
            out[i, :] = [derived[c] for c in self.columns]
        return out

    def get_feature_names_out(self, input_features: object = None) -> np.ndarray:
        return np.asarray(list(self.columns), dtype=object)


def make_encoder(columns: Sequence[str] = ENGINEERED) -> ColumnTransformer:
    """Standard scaling of the numeric features and one-hot encoding of the categories, by position in
    columns. A category not seen in fit is encoded as all zeros."""
    _check_columns(columns)
    numeric = [i for i, c in enumerate(columns) if c in NUMERIC]
    categorical = [i for i, c in enumerate(columns) if c in CATEGORICAL]
    parts = []
    if numeric:
        parts.append(("numeric", StandardScaler(), numeric))
    if categorical:
        parts.append(
            (
                "category",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                categorical,
            )
        )
    return ColumnTransformer(parts)
