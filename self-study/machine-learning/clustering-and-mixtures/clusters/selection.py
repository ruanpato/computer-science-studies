"""How many groups? The elbow of the inertia, the silhouette, and the comparison of a grouping with a known one."""

from dataclasses import dataclass

import numpy as np

from clusters import siblings  # noqa: F401  (puts trees on the path)

from trees.distances import pairwise  # isort: skip


def elbow(ks: np.ndarray, inertias: np.ndarray) -> int:
    """The k whose point is farthest below the straight line from the first to the last one, after both axes are
    brought to 0..1. It always gives an answer, also when the curve has no elbow, and it depends on the last k."""
    ks, inertias = np.asarray(ks, dtype=float), np.asarray(inertias, dtype=float)
    if len(ks) < 3:
        raise ValueError(f"an elbow needs at least 3 values of k, not {len(ks)}")
    across = (ks - ks[0]) / (ks[-1] - ks[0])
    down = (inertias - inertias[-1]) / (inertias[0] - inertias[-1])
    return int(ks[np.argmax(1.0 - across - down)])


def silhouettes(X: np.ndarray, labels: np.ndarray, block: int = 256) -> np.ndarray:
    """s = (b - a) / max(a, b) of each sample: a is its mean distance to the others of its group, and b the mean
    distance to the closest other group. Near 1: well placed. Near 0: on a border. Negative: closer to another
    group. A sample alone in its group has 0."""
    X = np.asarray(X, dtype=float)
    groups, codes = np.unique(labels, return_inverse=True)
    if not 2 <= len(groups) < len(X):
        raise ValueError(
            f"a silhouette needs from 2 to {len(X) - 1} groups, not {len(groups)}"
        )
    member = np.eye(len(groups))[codes]
    sizes = member.sum(axis=0)
    sums = np.concatenate(
        [pairwise(X[i : i + block], X) @ member for i in range(0, len(X), block)]
    )
    rows = np.arange(len(X))
    own = sizes[codes]
    a = sums[rows, codes] / np.maximum(own - 1, 1)
    means = sums / sizes
    means[rows, codes] = np.inf
    b = means.min(axis=1)
    largest = np.maximum(a, b)
    s = np.divide(b - a, largest, out=np.zeros_like(a), where=largest > 0)
    return np.where(own == 1, 0.0, s)


def silhouette(X: np.ndarray, labels: np.ndarray) -> float:
    """The mean silhouette of the samples."""
    return float(silhouettes(X, labels).mean())


@dataclass(frozen=True)
class Agreement:
    """A grouping beside the true one. `rand` is the adjusted Rand index: 1 for the same groups under any names, and
    0 on average for groups made at random. `purity` is the share of samples in the majority class of their
    group, which grows with the number of groups."""

    table: np.ndarray
    rand: float
    purity: float


def agreement(truth: np.ndarray, labels: np.ndarray) -> Agreement:
    _, t = np.unique(truth, return_inverse=True)
    _, g = np.unique(labels, return_inverse=True)
    table = np.zeros((t.max() + 1, g.max() + 1), dtype=int)
    np.add.at(table, (t, g), 1)

    def pairs(counts: np.ndarray) -> float:
        return float(np.sum(counts * (counts - 1)) / 2)

    together, rows, columns = (
        pairs(table),
        pairs(table.sum(axis=1)),
        pairs(table.sum(axis=0)),
    )
    everything = pairs(np.array([len(t)]))
    expected = rows * columns / everything if everything else 0.0
    largest = (rows + columns) / 2
    rand = 1.0 if largest == expected else (together - expected) / (largest - expected)
    return Agreement(table, rand, float(table.max(axis=0).sum() / len(t)))
