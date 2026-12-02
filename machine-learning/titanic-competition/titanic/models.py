"""The models compared, each in a pipeline that starts from the raw columns.

Every pipeline is FeatureBuilder, then make_encoder, then the classifier, so that cross-validation refits
the filling of empty fields, the scaling and the encoding on each training fold. Two baselines frame the
others: the majority class, and the majority outcome of each sex learned from the training rows.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass

import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

from titanic.features import COLUMN, ENGINEERED, FeatureBuilder, make_encoder

SEED = 67


class GroupMajority(ClassifierMixin, BaseEstimator):
    """Predicts, for each value of one raw column, the outcome most common among the training rows with
    that value; a value not seen in fit gets the overall majority. With column="sex" it is the rule "the
    women survive, the men do not" when the training rows say so."""

    def __init__(self, column: str = "sex") -> None:
        self.column = column

    def fit(self, X: np.ndarray, y: Sequence[int]) -> GroupMajority:
        X = np.asarray(X, dtype=object)
        y = np.asarray(y, dtype=int)
        self.classes_ = np.unique(y)
        index = COLUMN[self.column]
        self.overall_ = int(np.bincount(y, minlength=2).argmax())
        self.rule_: dict[object, int] = {}
        for value in sorted({row[index] for row in X}, key=str):
            mask = np.array([row[index] == value for row in X])
            counts = np.bincount(y[mask], minlength=2)
            self.rule_[value] = int(counts.argmax())
        self.n_features_in_ = X.shape[1]
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        X = np.asarray(X, dtype=object)
        index = COLUMN[self.column]
        return np.array(
            [self.rule_.get(row[index], self.overall_) for row in X], dtype=int
        )


@dataclass(frozen=True)
class Model:
    name: str
    what: str
    build: Callable[[int, Sequence[str]], Pipeline]


def _pipeline(classifier: object, columns: Sequence[str]) -> Pipeline:
    return Pipeline(
        [
            ("features", FeatureBuilder(columns=tuple(columns))),
            ("encode", make_encoder(tuple(columns))),
            ("model", classifier),
        ]
    )


MODELS: dict[str, Model] = {
    m.name: m
    for m in (
        Model(
            "majority",
            "always the most common outcome of the training rows",
            lambda seed, columns: Pipeline(
                [("model", DummyClassifier(strategy="most_frequent"))]
            ),
        ),
        Model(
            "sex-majority",
            "the most common outcome of each sex in the training rows",
            lambda seed, columns: Pipeline([("model", GroupMajority("sex"))]),
        ),
        Model(
            "logistic",
            "logistic regression, L2 penalty, C = 1",
            lambda seed, columns: _pipeline(
                LogisticRegression(C=1.0, max_iter=2000), columns
            ),
        ),
        Model(
            "knn",
            "k nearest neighbours, k = 15, on scaled features",
            lambda seed, columns: _pipeline(
                KNeighborsClassifier(n_neighbors=15), columns
            ),
        ),
        Model(
            "svm",
            "support vector machine, RBF kernel, C = 1",
            lambda seed, columns: _pipeline(
                SVC(C=1.0, gamma="scale", random_state=seed), columns
            ),
        ),
        Model(
            "tree",
            "decision tree, depth at most 5",
            lambda seed, columns: _pipeline(
                DecisionTreeClassifier(max_depth=5, random_state=seed), columns
            ),
        ),
        Model(
            "forest",
            "random forest, 300 trees of depth at most 7",
            lambda seed, columns: _pipeline(
                RandomForestClassifier(
                    n_estimators=300,
                    max_depth=7,
                    min_samples_leaf=2,
                    random_state=seed,
                    n_jobs=1,
                ),
                columns,
            ),
        ),
        Model(
            "boosting",
            "gradient boosting, 200 trees of depth 3, learning rate 0.05",
            lambda seed, columns: _pipeline(
                GradientBoostingClassifier(
                    n_estimators=200, max_depth=3, learning_rate=0.05, random_state=seed
                ),
                columns,
            ),
        ),
    )
}


def build(name: str, seed: int = SEED, columns: Sequence[str] = ENGINEERED) -> Pipeline:
    """The pipeline of a model of MODELS."""
    if name not in MODELS:
        raise KeyError(f"no model {name!r}; the models are: {', '.join(MODELS)}")
    return MODELS[name].build(seed, tuple(columns))
