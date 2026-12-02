"""The studies of the interface: the starts of k-means, the number of groups, and the digits without their labels."""

from dataclasses import dataclass

import numpy as np

from clusters.data import Groups
from clusters.kmeans import STARTS, KMeans, lloyd
from clusters.mixture import SHAPES, GaussianMixture
from clusters.pca import PCA
from clusters.selection import Agreement, agreement, elbow, silhouette


@dataclass(frozen=True)
class StartsRow:
    """Many single descents of one kind of start. `best` is the share that reached the smallest inertia found by any
    descent, to within a millionth; the ratios are inertias divided by that one."""

    start: str
    best: float
    mean_ratio: float
    worst_ratio: float
    iterations: float


def starts(
    X: np.ndarray, k: int, descents: int = 200, seed: int = 0
) -> list[StartsRow]:
    runs = {}
    for name, choose in STARTS.items():
        rng = np.random.default_rng(seed)
        runs[name] = [lloyd(X, choose(X, k, rng)) for _ in range(descents)]
    smallest = min(run.inertia for group in runs.values() for run in group)
    rows = []
    for name, group in runs.items():
        ratio = np.array([run.inertia for run in group]) / smallest
        rows.append(
            StartsRow(
                name,
                float(np.mean(ratio < 1 + 1e-6)),
                float(ratio.mean()),
                float(ratio.max()),
                float(np.mean([len(run.history) - 1 for run in group])),
            )
        )
    return rows


@dataclass(frozen=True)
class Choice:
    """The criteria for each number of groups, and what each one would choose. `silhouettes` starts at k = 2 and is
    NaN for k = 1; `bics[shape]` has one value per k."""

    ks: np.ndarray
    inertias: np.ndarray
    silhouettes: np.ndarray
    bics: dict[str, np.ndarray]

    @property
    def by_elbow(self) -> int:
        return elbow(self.ks, self.inertias)

    @property
    def by_silhouette(self) -> int:
        return int(self.ks[np.nanargmax(self.silhouettes)])

    @property
    def by_bic(self) -> tuple[int, str]:
        shape = min(self.bics, key=lambda name: self.bics[name].min())
        return int(self.ks[np.argmin(self.bics[shape])]), shape


def choose(X: np.ndarray, largest: int = 8, seed: int = 0) -> Choice:
    ks = np.arange(1, largest + 1)
    models = [KMeans(int(k), seed=seed).fit(X) for k in ks]
    return Choice(
        ks,
        np.array([m.inertia_ for m in models]),
        np.array([np.nan] + [silhouette(X, m.labels_) for m in models[1:]]),
        {
            shape: np.array(
                [GaussianMixture(int(k), shape, 3, seed=seed).fit(X).bic_ for k in ks]
            )
            for shape in SHAPES
        },
    )


@dataclass(frozen=True)
class DigitsRow:
    """Ten groups of the digits projected on `components` principal components, by k-means and by a mixture with full
    covariances, beside the digits themselves."""

    components: int
    explained: float
    kmeans: Agreement
    mixture: Agreement | None


def digits_study(
    data: Groups, sizes=(2, 5, 10, 20, 40), seed: int = 0
) -> list[DigitsRow]:
    """The components are computed once. The last row is k-means on all the features."""
    pca = PCA(max(sizes)).fit(data.X)
    Z = pca.transform(data.X)
    rows = []
    for q in sizes:
        groups = KMeans(10, seed=seed).fit(Z[:, :q]).labels_
        mixture = GaussianMixture(10, restarts=3, seed=seed, tolerance=1e-5)
        rows.append(
            DigitsRow(
                q,
                float(pca.ratio_[:q].sum()),
                agreement(data.y, groups),
                agreement(data.y, mixture.fit(Z[:, :q]).predict(Z[:, :q])),
            )
        )
    groups = KMeans(10, seed=seed).fit(data.X).labels_
    rows.append(DigitsRow(data.X.shape[1], 1.0, agreement(data.y, groups), None))
    return rows
