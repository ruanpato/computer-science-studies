"""Two ways to fool a cross-validation, measured on omens that predict nothing, and their correction.

1. A step that learns, fitted on all the samples before the folds are cut: the fold held out has already
   helped to choose the features. The correction is to put the step in the pipeline.
2. The score of the best of many candidates, reported as the score of the model: the folds that rank the
   candidates also flatter the winner. The correction is nested cross-validation.
"""

from dataclasses import dataclass

import numpy as np

from validation.crossval import (
    ACCURACY,
    Candidate,
    Make,
    cross_validate,
    nested,
    search,
)
from validation.data import omens
from validation.folds import StratifiedKFold
from validation.models import GaussianNB, gaussian
from validation.pipeline import Pipeline, SelectBest, Standardise


@dataclass(frozen=True)
class Leak:
    """Accuracy with the step outside the folds, with the step inside them, and on new bakers.

    Each array has one value per simulated contest."""

    outside: np.ndarray
    inside: np.ndarray
    new: np.ndarray


def selection_leak(
    kept: int = 20,
    contests: int = 20,
    n: int = 60,
    d: int = 2000,
    k: int = 5,
    seed: int = 13,
    new_bakers: int = 1000,
) -> Leak:
    """Choose the `kept` omens most correlated with the ribbons, before the folds and inside them."""
    outside, inside, new = [], [], []
    for r in range(contests):
        contest = omens(n, d, seed + r)
        X, y = contest.X, contest.y
        folds = StratifiedKFold(k, seed + r)
        chosen_on_everything = SelectBest(kept).fit(X, y).transform(X)
        outside.append(
            cross_validate(gaussian, chosen_on_everything, y, folds, ACCURACY).mean
        )
        inside.append(
            cross_validate(lambda: gaussian(kept), X, y, folds, ACCURACY).mean
        )
        rng = np.random.default_rng((seed + r, 1))
        bakers = rng.standard_normal((new_bakers, d))
        ribbons = rng.integers(0, 2, new_bakers)
        new.append(ACCURACY(ribbons, gaussian(kept).fit(X, y).predict(bakers)))
    return Leak(np.array(outside), np.array(inside), np.array(new))


def scaling_leak(
    make_model: Make, X: np.ndarray, y: np.ndarray, folds
) -> tuple[float, float]:
    """Accuracy with the standardiser fitted on all the samples, and with it inside the folds."""
    everything = Standardise().fit(X).transform(X)
    return (
        cross_validate(make_model, everything, y, folds, ACCURACY).mean,
        cross_validate(
            lambda: Pipeline(Standardise(), make_model()), X, y, folds, ACCURACY
        ).mean,
    )


@dataclass(frozen=True)
class Flattery:
    """The cross-validation score of the winner and the nested estimate, one value per simulated contest."""

    best: np.ndarray
    nested: np.ndarray


class OneOmen:
    """Keeps one column: a candidate that trusts a single omen, chosen before seeing any ribbon."""

    def __init__(self, column: int) -> None:
        self.column = column

    def fit(self, X: np.ndarray, y=None) -> "OneOmen":
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        return X[:, [self.column]]


def winners_flattery(
    candidates: int = 50,
    contests: int = 20,
    n: int = 60,
    k: int = 5,
    seed: int = 13,
) -> Flattery:
    """Search among models that each trust one omen: none is worth anything, and one always looks best."""
    options = [
        Candidate(
            f"omen {c + 1}", lambda c=c: Pipeline(OneOmen(c), GaussianNB()), "omen"
        )
        for c in range(candidates)
    ]
    best, honest = [], []
    for r in range(contests):
        contest = omens(n, candidates, seed + r)
        folds = StratifiedKFold(k, seed + r)
        found = search(options, contest.X, contest.y, folds, ACCURACY)
        best.append(found.means[found.chosen])
        table = nested(options, contest.X, contest.y, folds, folds, ACCURACY)
        honest.append(table.estimate().outer.mean())
    return Flattery(np.array(best), np.array(honest))
