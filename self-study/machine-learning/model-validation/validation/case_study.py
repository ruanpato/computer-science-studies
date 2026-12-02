"""A complete study on one dataset, with the order of the steps written into the code.

1. Cut the data into a development part and a part held out, by class. Nothing below reads the second part
   until step 5.
2. Baselines: the majority class and a model that reads one measurement.
3. Candidates: logistic regression and the Gaussian Naive Bayes over grids of settings, with every step that
   learns inside a pipeline.
4. Nested cross-validation on the development part estimates the whole procedure, "search and refit"; then
   the search runs once on the whole development part and its winner is fitted there.
5. One measurement of that model, and of the baselines, on the part held out.
"""

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from validation import neighbours  # noqa: F401  (puts beta_binomial and classifiers on the path)
from validation.crossval import (
    ACCURACY,
    Candidate,
    Nested,
    NestedEstimate,
    Search,
    nested,
    search,
)
from validation.data import breast_cancer, sourdough, stratified_split
from validation.folds import StratifiedKFold
from validation.models import Majority, gaussian, logistic

from beta_binomial.intervals import Interval, wilson  # isort: skip
from classifiers.metrics import confusion_matrix  # isort: skip

HELD_OUT = 0.25
SEED = 113
DATASETS = {"breast-cancer": breast_cancer, "sourdough": sourdough}
# The class whose recall is reported: missing it is the costly mistake.
WATCHED = {"breast-cancer": 0, "sourdough": 0}

CS = (0.001, 0.01, 0.1, 1.0, 10.0, 100.0)
KS = (5, 10, 20)

BASELINES = ("majority", "one measurement")


def candidates(d: int) -> list[Candidate]:
    """Every setting for d features, from the simplest family to the most complex, and inside a family from
    the fewest features and the strongest penalty up."""
    ks = [k for k in KS if k < d]
    options = [
        Candidate("majority class", Majority, "majority"),
        Candidate(
            "best single feature, C=1", lambda: logistic(1.0, 1), "one measurement"
        ),
    ]
    for k in [*ks, None]:
        name = f"k={k}" if k else f"all {d} features"
        options.append(Candidate(name, lambda k=k: gaussian(k), "gaussian-nb"))
    options += [Candidate(f"C={C:g}", lambda C=C: logistic(C), "logistic") for C in CS]
    options += [
        Candidate(
            f"k={k}, C={C:g}", lambda C=C, k=k: logistic(C, k), "select + logistic"
        )
        for k in ks
        for C in CS[2:5]
    ]
    return options


def families(options: Sequence[Candidate]) -> list[str]:
    return list(dict.fromkeys(option.family for option in options))


@dataclass(frozen=True)
class Measurement:
    """A fitted candidate on the part held out: the share it got right and the share of the watched class it
    found, each with its 95% Wilson interval, and the confusion matrix."""

    name: str
    accuracy: float
    accuracy_interval: Interval
    recall: float
    recall_interval: Interval
    matrix: np.ndarray


@dataclass(frozen=True)
class Study:
    dataset: object
    seed: int
    development: np.ndarray
    held_out: np.ndarray
    candidates: list[Candidate]
    search: Search
    nested: Nested
    measurements: list[Measurement]

    @property
    def procedure(self) -> NestedEstimate:
        return self.nested.estimate()


def measure(
    name: str, model, X: np.ndarray, y: np.ndarray, watched: int
) -> Measurement:
    predicted = model.predict(X)
    right = int(np.sum(predicted == y))
    members = y == watched
    found = int(np.sum(predicted[members] == watched))
    return Measurement(
        name,
        right / len(y),
        wilson(right, len(y)),
        found / int(members.sum()),
        wilson(found, int(members.sum())),
        confusion_matrix(y, predicted, np.array([0, 1]))[0],
    )


def cut(y: np.ndarray, seed: int = SEED) -> tuple[np.ndarray, np.ndarray]:
    """The indices of the development part and of the part held out."""
    development, held_out = stratified_split(y, (1.0 - HELD_OUT, HELD_OUT), seed)
    return development, held_out


def run(name: str = "breast-cancer", seed: int = SEED, k: int = 5) -> Study:
    """The five steps. The same seed gives the same study, number for number."""
    if name not in DATASETS:
        raise ValueError(
            f"the dataset must be one of {', '.join(DATASETS)}, not {name!r}"
        )
    dataset = DATASETS[name]()
    development, held_out = cut(dataset.y, seed)
    X, y = dataset.X[development], dataset.y[development]
    options = candidates(X.shape[1])

    inner, outer = StratifiedKFold(k, seed + 1), StratifiedKFold(k, seed)
    table = nested(options, X, y, outer, inner, ACCURACY)
    found = search(options, X, y, outer, ACCURACY)

    # The part held out is read here, and only here.
    X_out, y_out = dataset.X[held_out], dataset.y[held_out]
    finalists = [option for option in options if option.family in BASELINES]
    measurements = []
    for option in [*finalists, found.winner]:
        model = option.make()
        model.fit(X, y)
        measurements.append(
            measure(
                f"{option.family}: {option.name}", model, X_out, y_out, WATCHED[name]
            )
        )
    return Study(
        dataset, seed, development, held_out, options, found, table, measurements
    )
