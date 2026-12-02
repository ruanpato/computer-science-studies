"""How mixed a group of samples is, from the counts of its classes. Every function takes the classes in the last
axis, so that one call measures many groups. An empty group has impurity 0."""

import numpy as np


def shares(counts: np.ndarray) -> np.ndarray:
    counts = np.asarray(counts, dtype=float)
    totals = counts.sum(axis=-1, keepdims=True)
    return np.divide(counts, totals, out=np.zeros_like(counts), where=totals > 0)


def entropy(counts: np.ndarray) -> np.ndarray:
    """H = -sum p log2 p, in bits, with 0 log 0 = 0: 0 for one class, log2 K for K classes in equal parts."""
    p = shares(counts)
    logs = np.log2(p, out=np.zeros_like(p), where=p > 0)
    return np.abs(np.sum(p * logs, axis=-1))


def gini(counts: np.ndarray) -> np.ndarray:
    """G = 1 - sum p^2: the chance that two samples drawn with replacement are of different classes."""
    p = shares(counts)
    empty = np.sum(counts, axis=-1) == 0
    return np.where(empty, 0.0, 1.0 - np.sum(p * p, axis=-1))


def error_rate(counts: np.ndarray) -> np.ndarray:
    """E = 1 - max p: the mistakes of the majority class. Shown for comparison; the trees do not grow by it."""
    p = shares(counts)
    empty = np.sum(counts, axis=-1) == 0
    return np.where(empty, 0.0, 1.0 - np.max(p, axis=-1))


CRITERIA = {"gini": gini, "entropy": entropy}


def decrease(parent, left, right, criterion=gini) -> float:
    """What a split gains: the impurity of the parent minus the mean impurity of its two children, weighted by
    their sizes. With the entropy it is the information gain."""
    n, n_left, n_right = np.sum(parent), np.sum(left), np.sum(right)
    children = (n_left * criterion(left) + n_right * criterion(right)) / n
    return float(criterion(parent) - children)
