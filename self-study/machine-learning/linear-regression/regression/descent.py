"""Gradient descent for least squares and Ridge: batch, mini-batch and stochastic, with a learning-rate
schedule.

The objective is scikit-learn's divided by 2n, which has the same minimum and a gradient of the size of
one sample:

    J(w, b) = 1/(2n) ||X w + b - y||^2 + alpha/(2n) ||w||^2
    grad_w J = 1/n X^T r + alpha/n w,   dJ/db = mean(r),   r = X w + b - y.

A mini-batch B of m rows uses 1/m X_B^T r_B + alpha/n w, whose mean over the batches is the full gradient.
"""

from dataclasses import dataclass, field

import numpy as np
from linear_algebra import power_method

from regression.closed_form import LinearModel

SCHEDULES = ("constant", "inverse", "exponential")


def loss_and_gradient(
    w: np.ndarray,
    b: float,
    X: np.ndarray,
    y: np.ndarray,
    alpha: float = 0.0,
    n_total: int | None = None,
) -> tuple[float, np.ndarray, float]:
    """J on the rows given, with the penalty scaled by n_total (the size of the whole training set)."""
    n = len(y)
    total = n_total or n
    r = X @ w + b - y
    loss = float(r @ r) / (2 * n) + alpha / (2 * total) * float(w @ w)
    return loss, X.T @ r / n + alpha / total * w, float(r.mean())


def with_ones(X: np.ndarray) -> np.ndarray:
    return np.column_stack([X, np.ones(len(X))])


def smoothness(X: np.ndarray, alpha: float = 0.0) -> float:
    """L, the largest eigenvalue of the Hessian [X 1]^T [X 1] / n + alpha/n (on w), by the power method.

    The gradient changes by at most L times the change in (w, b), so a step of 1/L never raises J.
    """
    tilde = with_ones(X)
    hessian = tilde.T @ tilde / len(X)
    return power_method(hessian, tol=1e-12, max_iterations=100_000).value + alpha / len(
        X
    )


def default_rate(X: np.ndarray, alpha: float, batch_size: int) -> float:
    """1/L for the whole batch; min(1/L, m / max_i ||(x_i, 1)||^2) for batches of m rows, since one row
    alone can bend J by up to ||(x_i, 1)||^2 and a mean of m rows by about 1/m of that."""
    inverse_l = 1.0 / smoothness(X, alpha)
    if batch_size >= len(X):
        return inverse_l
    widest = float(np.max(np.sum(X * X, axis=1) + 1.0))
    return min(inverse_l, batch_size / widest)


@dataclass(frozen=True)
class Schedule:
    """The learning rate after t epochs (t is fractional inside an epoch).

    constant: eta0; inverse: eta0 / (1 + t / decay); exponential: eta0 * decay^t, with 0 < decay < 1.
    eta0 None means the rate of default_rate.
    """

    kind: str = "constant"
    eta0: float | None = None
    decay: float = 1.0

    def __post_init__(self) -> None:
        if self.kind not in SCHEDULES:
            raise ValueError(
                f"the schedule must be one of {', '.join(SCHEDULES)}, not {self.kind!r}"
            )
        if self.eta0 is not None and self.eta0 <= 0:
            raise ValueError(f"the learning rate must be above 0, not {self.eta0}")
        if self.kind == "inverse" and self.decay <= 0:
            raise ValueError(
                f"the inverse schedule needs decay above 0, not {self.decay}"
            )
        if self.kind == "exponential" and not 0 < self.decay < 1:
            raise ValueError(
                f"the exponential schedule needs 0 < decay < 1, not {self.decay}"
            )

    def rate(self, eta0: float, t: float) -> float:
        if self.kind == "constant":
            return eta0
        if self.kind == "inverse":
            return eta0 / (1.0 + t / self.decay)
        return eta0 * self.decay**t


@dataclass
class Descent:
    """The fitted model and the run: J on the whole training set after each epoch (losses[0] is J at the
    start), J and the norm of the full gradient for the model returned, the updates made and the first
    learning rate."""

    model: LinearModel
    losses: list[float] = field(default_factory=list)
    final_loss: float = float("nan")
    gradient_norm: float = float("nan")
    updates: int = 0
    eta0: float = float("nan")
    converged: bool = False


def descend(
    X: np.ndarray,
    y: np.ndarray,
    alpha: float = 0.0,
    batch_size: int | None = None,
    epochs: int = 1000,
    schedule: Schedule | None = None,
    tol: float = 1e-10,
    seed: int = 0,
    average: bool = False,
    target: float | None = None,
) -> Descent:
    """Minimise J from w = 0, b = 0.

    batch_size None (or n) is batch gradient descent: one update per epoch, stopping as soon as the norm of
    the gradient is at most `tol`. Smaller batches shuffle the rows with the seed at each epoch and run all
    `epochs`. With `average`, the model returned is the mean of the iterates of the last half of the epochs
    (Polyak-Ruppert averaging), which cancels much of the noise of the stochastic steps. With `target`,
    any run stops after the first epoch that ends with J at most `target`.
    """
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    n, d = X.shape
    m = n if batch_size is None else int(batch_size)
    if not 1 <= m <= n:
        raise ValueError(f"the batch size must be from 1 to {n}, not {batch_size}")
    if epochs < 1:
        raise ValueError(f"epochs must be at least 1, not {epochs}")
    schedule = schedule or Schedule()
    if schedule.eta0 is not None:
        eta0 = schedule.eta0
    else:
        eta0 = default_rate(X, alpha, m)
    rng = np.random.default_rng(seed)
    w, b = np.zeros(d), 0.0
    w_sum, b_sum, counted = np.zeros(d), 0.0, 0
    per_epoch = -(-n // m)
    run = Descent(LinearModel(w, b), eta0=eta0)
    run.losses.append(loss_and_gradient(w, b, X, y, alpha)[0])
    for epoch in range(epochs):
        order = np.arange(n) if m == n else rng.permutation(n)
        for k, start in enumerate(range(0, n, m)):
            rows = order[start : start + m]
            _, gw, gb = loss_and_gradient(w, b, X[rows], y[rows], alpha, n)
            eta = schedule.rate(eta0, epoch + k / per_epoch)
            w, b = w - eta * gw, b - eta * gb
            run.updates += 1
            if average and epoch >= epochs // 2:
                w_sum, b_sum, counted = w_sum + w, b_sum + b, counted + 1
        loss, gw, gb = loss_and_gradient(w, b, X, y, alpha)
        run.losses.append(loss)
        run.gradient_norm = float(np.sqrt(gw @ gw + gb * gb))
        if not np.isfinite(loss):
            break
        if (m == n and run.gradient_norm <= tol) or (
            target is not None and loss <= target
        ):
            run.converged = True
            break
    if average and counted:
        w, b = w_sum / counted, b_sum / counted
    loss, gw, gb = loss_and_gradient(w, b, X, y, alpha)
    run.final_loss, run.gradient_norm = loss, float(np.sqrt(gw @ gw + gb * gb))
    run.model = LinearModel(w, float(b), run.updates)
    return run
