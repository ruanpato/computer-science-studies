"""Intervals for a cross-validation score, and a simulation of how often they hold the true value."""

from dataclasses import dataclass

import numpy as np

from validation.crossval import ACCURACY, out_of_fold
from validation.data import sourdough
from validation.folds import StratifiedKFold
from validation.models import gaussian

# The 97.5% quantile of Student's t with k - 1 degrees of freedom, for the usual numbers of folds.
T_975 = {5: 2.776445, 10: 2.262157}


def bootstrap_interval(
    per_sample: np.ndarray, level: float = 0.95, resamples: int = 2000, seed: int = 0
) -> tuple[float, float]:
    """The percentile bootstrap interval of the mean of `per_sample`, the out-of-fold value of each sample.

    Draws n of the n values with replacement, takes the mean, repeats, and cuts (1 - level) / 2 of the means
    on each side. The models are not fitted again, so the interval does not count what another training set
    would have changed.
    """
    per_sample = np.asarray(per_sample, dtype=float)
    if not 0.0 < level < 1.0:
        raise ValueError(f"the level must be between 0 and 1, not {level}")
    if len(per_sample) == 0 or resamples < 1:
        raise ValueError("the bootstrap needs at least one value and one resample")
    rng = np.random.default_rng(seed)
    n = len(per_sample)
    means = np.array(
        [per_sample[rng.integers(0, n, n)].mean() for _ in range(resamples)]
    )
    tail = (1.0 - level) / 2.0
    low, high = np.quantile(means, [tail, 1.0 - tail])
    return float(low), float(high)


def folds_interval(fold_scores: np.ndarray) -> tuple[float, float]:
    """mean +- t s / sqrt(k) over the k fold scores, as if the folds were independent measurements. They are
    not, because any two training parts share most of their samples."""
    k = len(fold_scores)
    if k not in T_975:
        raise ValueError(f"the t quantile is tabulated for 5 and 10 folds, not {k}")
    half = T_975[k] * fold_scores.std(ddof=1) / np.sqrt(k)
    mean = fold_scores.mean()
    return float(mean - half), float(mean + half)


@dataclass(frozen=True)
class Coverage:
    """Over the simulated datasets: the true accuracy of the model fitted on each one, its cross-validation
    score, and the two intervals as rows (low, high)."""

    truth: np.ndarray
    estimate: np.ndarray
    bootstrap: np.ndarray
    folds: np.ndarray

    def covered(self, intervals: np.ndarray) -> float:
        """The share of the datasets whose interval holds the true accuracy of their model."""
        inside = (intervals[:, 0] <= self.truth) & (self.truth <= intervals[:, 1])
        return float(inside.mean())

    @staticmethod
    def width(intervals: np.ndarray) -> float:
        return float(np.mean(intervals[:, 1] - intervals[:, 0]))


def coverage(
    simulations: int = 300,
    n: int = 120,
    k: int = 10,
    seed: int = 1000,
    resamples: int = 1000,
    new_loaves: int = 50_000,
) -> Coverage:
    """Bake `simulations` batches of n invented loaves, cross-validate the Gaussian Naive Bayes on each one,
    and compare its intervals with its accuracy on new loaves from the same bakery."""
    fresh = sourdough(new_loaves, seed=seed - 1)
    truth, estimate, boot, fold_based = [], [], [], []
    for s in range(simulations):
        batch = sourdough(n, seed=seed + s)
        folds = StratifiedKFold(k, seed=s)
        predictions = out_of_fold(gaussian, batch.X, batch.y, folds)
        right = ACCURACY.per_sample(batch.y, predictions)
        fold_of = folds.fold_of(batch.y)
        scores = np.array([right[fold_of == j].mean() for j in range(k)])
        truth.append(
            ACCURACY(fresh.y, gaussian().fit(batch.X, batch.y).predict(fresh.X))
        )
        estimate.append(right.mean())
        boot.append(bootstrap_interval(right, resamples=resamples, seed=s))
        fold_based.append(folds_interval(scores))
    return Coverage(
        np.array(truth), np.array(estimate), np.array(boot), np.array(fold_based)
    )
