"""The studies of the interface: what C and gamma do, the kernels side by side, the two solvers step by step, and
the machines beside the logistic regression of the validation work."""

from dataclasses import dataclass

import numpy as np

from svm import siblings  # noqa: F401  (puts validation on the path)
from svm.data import PLANE, Dataset, Standardiser, fresh, load, stratified_split
from svm.linear import LinearSVM
from svm.machine import KernelSVM

from validation import (  # isort: skip
    ACCURACY,
    Candidate,
    Pipeline,
    Standardise,
    StratifiedKFold,
    nested,
)
from validation.case_study import SEED as STUDY_SEED, candidates, cut  # isort: skip

CS = (0.001, 0.01, 0.1, 1.0, 10.0, 100.0)
GAMMAS = (0.001, 0.01, 0.1, 1.0, 10.0)
KERNELS = {
    "linear": {"kernel": "linear"},
    "poly, degree 2": {"kernel": "poly", "degree": 2},
    "poly, degree 3": {"kernel": "poly", "degree": 3},
    "rbf": {"kernel": "rbf"},
}


@dataclass(frozen=True)
class Parts:
    """The samples a model learns from and the new ones that judge it."""

    X: np.ndarray
    y: np.ndarray
    X_new: np.ndarray
    y_new: np.ndarray
    about: str


def parts(dataset: Dataset, seed: int = 2026) -> Parts:
    """For the plane, all the samples and 4,000 new ones of the same recipe, in metres. For the other datasets, 75% and
    25%, standardised with the mean and the deviation of the first part."""
    if dataset.name in PLANE:
        new = fresh(dataset.name)
        about = f"{len(dataset.y)} samples in metres, {len(new.y)} new ones"
        return Parts(dataset.X, dataset.y, new.X, new.y, about)
    train, test = stratified_split(dataset.y, (0.75, 0.25), seed)
    scaler = Standardiser().fit(dataset.X[train])
    return Parts(
        scaler.transform(dataset.X[train]),
        dataset.y[train],
        scaler.transform(dataset.X[test]),
        dataset.y[test],
        f"{len(train)} samples, standardised, {len(test)} new ones (seed {seed})",
    )


@dataclass(frozen=True)
class Row:
    """One fitted machine: its support vectors, how many of them are on or beyond their edge of the margin with
    alpha = C, 1 / |w|, the accuracies and the pair steps."""

    name: str
    C: float
    support: int
    bounded: int
    half_width: float
    train: float
    new: float
    steps: int
    converged: bool


def row(name: str, data: Parts, C: float, **options) -> Row:
    model = KernelSVM(C, **options).fit(data.X, data.y)
    return Row(
        name,
        C,
        len(model.support_),
        int(model.bounded_.sum()),
        model.half_width_,
        float(np.mean(model.predict(data.X) == data.y)),
        float(np.mean(model.predict(data.X_new) == data.y_new)),
        model.steps_,
        model.converged_,
    )


def knob_table(data: Parts, **options) -> list[Row]:
    """The same machine for each C."""
    return [row(f"C = {C:g}", data, C, **options) for C in CS]


def kernel_table(data: Parts, C: float) -> list[Row]:
    return [row(name, data, C, **options) for name, options in KERNELS.items()]


def grid(data: Parts) -> list[list[Row]]:
    """The RBF machine for each gamma (rows) and each C (columns)."""
    return [
        [row(f"gamma = {gamma:g}", data, C, kernel="rbf", gamma=gamma) for C in CS]
        for gamma in GAMMAS
    ]


STAGES = (1, 10, 100, 1000, 10_000)


@dataclass(frozen=True)
class Race:
    """How fast the two ways to the same linear machine close the gap between the primal and the dual."""

    C: float
    stages: list[tuple[int, float]]  # steps of the descent, gap as a share of the value
    best: float  # the value of the problem, by the dual solver
    slope_steps: int  # pair steps of SMO by each selection
    gain_steps: int
    history: np.ndarray  # best primal and best dual of each step of the descent


def race(data: Parts, C: float) -> Race:
    model = LinearSVM(C, steps=STAGES[-1], tol=0.0).fit(data.X, data.y)
    history = np.array(model.history_)
    solvers = {
        selection: KernelSVM(C, "linear", selection=selection).fit(data.X, data.y)
        for selection in ("slope", "gain")
    }
    best = solvers["gain"].certificate_.primal
    return Race(
        C,
        [
            (t, float((history[t - 1, 0] - history[t - 1, 1]) / best))
            for t in STAGES
            if t <= len(history)
        ],
        best,
        solvers["slope"].steps_,
        solvers["gain"].steps_,
        history,
    )


@dataclass(frozen=True)
class Family:
    """A family of models measured by nested cross-validation."""

    name: str
    settings: int
    estimate: float
    spread: float
    chosen: list[str]


def _machine(**options) -> Pipeline:
    return Pipeline(Standardise(), KernelSVM(tol=1e-3, **options))


def family_candidates(d: int) -> list[Candidate]:
    """The linear machine with the C of the logistic regression, and the RBF machine with four gammas around 1 / d."""
    options = [
        Candidate(
            f"C={C:g}",
            lambda C=C: _machine(C=C, kernel="linear"),
            "SVM, linear",
        )
        for C in CS[:-1]
    ]
    options += [
        Candidate(
            f"C={C:g}, gamma={times:g}/d",
            lambda C=C, gamma=times / d: _machine(C=C, kernel="rbf", gamma=gamma),
            "SVM, rbf",
        )
        for C in (0.1, 1.0, 10.0, 100.0)
        for times in (0.01, 0.1, 1.0)
    ]
    return options


def validate() -> list[Family]:
    """Nested cross-validation on the development part of the case study of the model validation work, with its folds,
    and the logistic regression of that study as one more family. The part held out there is not read."""
    data = load("breast-cancer")
    development, _ = cut(data.y)
    X, y = data.X[development], data.y[development]
    logistic = [c for c in candidates(X.shape[1]) if c.family == "logistic"]
    table = nested(
        family_candidates(X.shape[1]) + logistic,
        X,
        y,
        StratifiedKFold(5, STUDY_SEED),
        StratifiedKFold(5, STUDY_SEED + 1),
        ACCURACY,
    )
    families = []
    for name in dict.fromkeys(c.family for c in table.candidates):
        found = table.estimate(name)
        families.append(
            Family(
                name,
                sum(c.family == name for c in table.candidates),
                float(found.outer.mean()),
                float(found.outer.std(ddof=1)),
                [c.name for c in found.chosen],
            )
        )
    return families
