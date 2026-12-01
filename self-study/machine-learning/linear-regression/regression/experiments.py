"""The experiments behind the commands: each solver against scikit-learn, the runs of gradient descent, the
regularisation paths, the effect of feature scaling and the cost of each batch size."""

import time
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
from linear_algebra import inverse_iteration, power_method

from regression.closed_form import LinearModel, normal_equation, ridge, ridge_path
from regression.data import Dataset, Scaler, split
from regression.descent import Schedule, descend, loss_and_gradient, with_ones
from regression.lasso import alpha_max, lasso, lasso_path

TRAIN = 0.75
STOCHASTIC = Schedule("inverse", decay=20.0)


@dataclass(frozen=True)
class Prepared:
    """A dataset split with the seed, its features scaled with what the training part shows."""

    dataset: Dataset
    X_train: np.ndarray
    y_train: np.ndarray
    X_test: np.ndarray
    y_test: np.ndarray
    scaling: str


def prepare(dataset: Dataset, seed: int, scaling: str = "standard") -> Prepared:
    train, test = split(len(dataset.y), TRAIN, seed)
    scaler = Scaler(scaling).fit(dataset.X[train])
    return Prepared(
        dataset,
        scaler.transform(dataset.X[train]),
        dataset.y[train],
        scaler.transform(dataset.X[test]),
        dataset.y[test],
        scaling,
    )


def rmse(model, X: np.ndarray, y: np.ndarray) -> float:
    r = model.predict(X) - y
    return float(np.sqrt(np.mean(r * r)))


def r_squared(model, X: np.ndarray, y: np.ndarray) -> float:
    r = model.predict(X) - y
    return 1.0 - float(r @ r) / float(((y - y.mean()) ** 2).sum())


def relative_gap(ours: np.ndarray, reference: np.ndarray) -> float:
    """max_j |w_j - w_ref_j| / max_j |w_ref_j|: the error in units of the largest coefficient."""
    scale = max(float(np.max(np.abs(reference))), 1e-12)
    return float(np.max(np.abs(ours - reference))) / scale


@dataclass(frozen=True)
class Solver:
    name: str
    penalty: str  # "none", "ridge" or "lasso"
    fit: Callable[[np.ndarray, np.ndarray, float, float, int], LinearModel]


def _sgd(batch: int, epochs: int) -> Callable:
    def fit(X, y, _ridge, _lasso, seed):
        return descend(
            X,
            y,
            batch_size=batch,
            epochs=epochs,
            schedule=STOCHASTIC,
            seed=seed,
            average=True,
        ).model

    return fit


SOLVERS = [
    Solver(
        "normal equation, Cholesky", "none", lambda X, y, a, b, s: normal_equation(X, y)
    ),
    Solver(
        "normal equation, QR", "none", lambda X, y, a, b, s: normal_equation(X, y, "qr")
    ),
    Solver("batch gradient descent", "none", lambda X, y, a, b, s: descend(X, y).model),
    Solver("mini-batch descent, 32", "none", _sgd(32, 300)),
    Solver("stochastic descent", "none", _sgd(1, 100)),
    Solver("ridge, Cholesky", "ridge", lambda X, y, a, b, s: ridge(X, y, a)),
    Solver(
        "ridge, QR of [X; sqrt(a) I]",
        "ridge",
        lambda X, y, a, b, s: ridge(X, y, a, "qr"),
    ),
    Solver(
        "ridge, gradient descent",
        "ridge",
        lambda X, y, a, b, s: descend(X, y, alpha=a).model,
    ),
    Solver(
        "lasso, coordinate descent", "lasso", lambda X, y, a, b, s: lasso(X, y, b).model
    ),
]


def reference(penalty: str, ridge_alpha: float, lasso_alpha: float):
    from sklearn.linear_model import Lasso, LinearRegression, Ridge

    if penalty == "ridge":
        return Ridge(alpha=ridge_alpha)
    if penalty == "lasso":
        return Lasso(alpha=lasso_alpha, tol=1e-12, max_iter=1_000_000)
    return LinearRegression()


REFERENCE_NAMES = {"none": "LinearRegression", "ridge": "Ridge", "lasso": "Lasso"}


@dataclass(frozen=True)
class Row:
    solver: str
    reference: str
    coef_gap: float
    intercept_gap: float
    rmse_ours: float
    rmse_reference: float
    r2_ours: float
    iterations: int | None
    seconds: float
    zeros: int


def compare(
    prepared: Prepared,
    ridge_alpha: float = 10.0,
    lasso_alpha: float = 1.0,
    seed: int = 0,
) -> list[Row]:
    """Each solver fitted on the training part, set beside scikit-learn's model fitted on the same rows."""
    p = prepared
    references = {
        penalty: reference(penalty, ridge_alpha, lasso_alpha).fit(p.X_train, p.y_train)
        for penalty in REFERENCE_NAMES
    }
    rows = []
    for solver in SOLVERS:
        start = time.perf_counter()
        model = solver.fit(p.X_train, p.y_train, ridge_alpha, lasso_alpha, seed)
        seconds = time.perf_counter() - start
        ref = references[solver.penalty]
        rows.append(
            Row(
                solver.name,
                REFERENCE_NAMES[solver.penalty],
                relative_gap(model.coef_, ref.coef_),
                abs(model.intercept_ - float(ref.intercept_)),
                rmse(model, p.X_test, p.y_test),
                rmse(ref, p.X_test, p.y_test),
                r_squared(model, p.X_test, p.y_test),
                model.iterations,
                seconds,
                int(np.sum(model.coef_ == 0.0)),
            )
        )
    return rows


@dataclass(frozen=True)
class Curve:
    """One run of descent: J - J* after each epoch, where J* is the minimum from the normal equation."""

    label: str
    batch: int
    gaps: np.ndarray
    updates: int
    seconds: float
    eta0: float


def minimum(X: np.ndarray, y: np.ndarray, alpha: float = 0.0) -> float:
    model = ridge(X, y, alpha) if alpha else normal_equation(X, y, "qr")
    return loss_and_gradient(model.coef_, model.intercept_, X, y, alpha)[0]


def descent_curves(
    X: np.ndarray,
    y: np.ndarray,
    batches: list[int],
    epochs: int,
    schedule: Schedule | None = None,
    seed: int = 0,
) -> list[Curve]:
    """Batch, mini-batch and stochastic descent on the same data, without averaging, for the loss chart."""
    best = minimum(X, y)
    curves = []
    for batch in batches:
        m = min(batch, len(y))
        start = time.perf_counter()
        run = descend(
            X,
            y,
            batch_size=m,
            epochs=epochs,
            schedule=schedule if m < len(y) else None,
            tol=0.0,
            seed=seed,
        )
        seconds = time.perf_counter() - start
        label = (
            "batch" if m == len(y) else ("stochastic" if m == 1 else f"mini-batch {m}")
        )
        curves.append(
            Curve(
                label,
                m,
                np.maximum(np.array(run.losses) - best, 0.0),
                run.updates,
                seconds,
                run.eta0,
            )
        )
    return curves


def ridge_alphas(n: int) -> np.ndarray:
    return np.logspace(-2, 5, 29) * n / 100.0


def lasso_alphas(X: np.ndarray, y: np.ndarray, count: int = 30) -> np.ndarray:
    return alpha_max(X, y) * np.logspace(0, -3, count)


@dataclass(frozen=True)
class RegularisationPath:
    kind: str
    alphas: np.ndarray
    coefs: np.ndarray  # one row per alpha


def paths(prepared: Prepared) -> tuple[RegularisationPath, RegularisationPath]:
    X, y = prepared.X_train, prepared.y_train
    ridge_grid = ridge_alphas(len(y))
    lasso_grid = lasso_alphas(X, y)
    return (
        RegularisationPath("ridge", ridge_grid, ridge_path(X, y, ridge_grid)),
        RegularisationPath("lasso", lasso_grid, lasso_path(X, y, lasso_grid)),
    )


@dataclass(frozen=True)
class ScalingRow:
    """Batch descent with step 1/L on features scaled one way: the condition number of the Hessian
    (largest over smallest eigenvalue) and the iterations until J - J* <= tolerance * J*."""

    scaling: str
    largest: float
    smallest: float
    iterations: int
    reached: bool
    gap: float
    gaps: np.ndarray

    @property
    def kappa(self) -> float:
        return self.largest / self.smallest


def scaling_experiment(
    dataset: Dataset, seed: int, max_iterations: int = 20_000, tolerance: float = 1e-6
) -> list[ScalingRow]:
    rows = []
    for kind in ("none", "min-max", "standard"):
        p = prepare(dataset, seed, kind)
        tilde = with_ones(p.X_train)
        hessian = tilde.T @ tilde / len(p.y_train)
        largest = power_method(hessian, tol=1e-12, max_iterations=100_000).value
        smallest = inverse_iteration(
            hessian, 0.0, tol=1e-12, max_iterations=10_000
        ).value
        best = minimum(p.X_train, p.y_train)
        run = descend(
            p.X_train,
            p.y_train,
            epochs=max_iterations,
            tol=0.0,
            target=best * (1 + tolerance),
        )
        gaps = np.maximum(np.array(run.losses) - best, 0.0)
        rows.append(
            ScalingRow(
                kind,
                largest,
                smallest,
                run.updates,
                run.converged,
                float(gaps[-1] / best),
                gaps,
            )
        )
    return rows


@dataclass(frozen=True)
class TimingRow:
    batch: int
    eta0: float
    epochs: int
    updates: int
    seconds: float
    reached: bool


def batch_timing(
    prepared: Prepared,
    batches: list[int],
    tolerance: float = 1e-3,
    max_epochs: int = 300,
    seed: int = 0,
) -> list[TimingRow]:
    """For each batch size, the time until J - J* <= tolerance * J*, with the stochastic schedule."""
    X, y = prepared.X_train, prepared.y_train
    best = minimum(X, y)
    rows = []
    for batch in batches:
        m = min(batch, len(y))
        start = time.perf_counter()
        run = descend(
            X,
            y,
            batch_size=m,
            epochs=max_epochs,
            schedule=STOCHASTIC if m < len(y) else None,
            tol=0.0,
            seed=seed,
            target=best * (1 + tolerance),
        )
        seconds = time.perf_counter() - start
        rows.append(
            TimingRow(
                m, run.eta0, len(run.losses) - 1, run.updates, seconds, run.converged
            )
        )
    return rows
