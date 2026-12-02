"""The bias-variance decomposition of a model, by simulation and exactly.

The times x_1..x_n stay fixed and only the noise is drawn again, so that a training set is y = f(x) + noise.
At each time the mean squared error on a new measurement splits into three parts:

    E (y_new - fhat)^2 = (E fhat - f)^2 + E (fhat - E fhat)^2 + sigma^2
                         bias squared     variance              noise

and the numbers below are the averages over the n times.
"""

from dataclasses import dataclass

import numpy as np

from validation.crossval import Make


@dataclass(frozen=True)
class Decomposition:
    """`error` is measured on new noisy data, apart from the three parts, with `error_se` its standard error
    over the simulated training sets."""

    bias2: float
    variance: float
    noise: float
    error: float
    error_se: float

    @property
    def total(self) -> float:
        return self.bias2 + self.variance + self.noise


def simulate(
    make: Make,
    x: np.ndarray,
    f: np.ndarray,
    sigma: float,
    repeats: int = 500,
    seed: int = 0,
) -> Decomposition:
    """Fit the model on `repeats` training sets that differ only in their noise, and measure the parts."""
    if repeats < 2:
        raise ValueError(
            f"the simulation needs at least 2 training sets, not {repeats}"
        )
    rng = np.random.default_rng(seed)
    n = len(f)
    predictions = np.empty((repeats, n))
    errors = np.empty(repeats)
    for r in range(repeats):
        model = make()
        model.fit(x, f + rng.normal(0.0, sigma, n))
        predictions[r] = model.predict(x)
        y_new = f + rng.normal(0.0, sigma, n)
        errors[r] = np.mean((y_new - predictions[r]) ** 2)
    centre = predictions.mean(axis=0)
    return Decomposition(
        bias2=float(np.mean((centre - f) ** 2)),
        variance=float(np.mean((predictions - centre) ** 2)),
        noise=sigma**2,
        error=float(errors.mean()),
        error_se=float(errors.std(ddof=1) / np.sqrt(repeats)),
    )


def smoother(make: Make, x: np.ndarray) -> np.ndarray:
    """The matrix H with fhat(x) = H y of a model that is linear in y, as least squares and Ridge are.

    Column i is what the model predicts after a fit on the target that is 1 at sample i and 0 elsewhere.
    """
    columns = []
    for unit in np.eye(len(x)):
        model = make()
        model.fit(x, unit)
        columns.append(model.predict(x))
    return np.column_stack(columns)


def exact(
    make: Make, x: np.ndarray, f: np.ndarray, sigma: float
) -> tuple[float, float]:
    """The bias squared and the variance of a model linear in y, without simulation.

    E fhat = H f, so the bias is (H - I) f; the covariance of fhat is sigma^2 H H^T, whose mean diagonal is
    sigma^2 ||H||_F^2 / n. For least squares with p coefficients H is a projection and that is sigma^2 p / n.
    """
    H = smoother(make, x)
    bias2 = float(np.mean((H @ f - f) ** 2))
    return bias2, float(sigma**2 * np.sum(H * H) / len(f))
