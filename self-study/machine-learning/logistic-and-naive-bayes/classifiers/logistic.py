"""Logistic regression trained by gradient descent: binary (sigmoid) and multiclass (softmax).

Both minimise the objective of scikit-learn's LogisticRegression with an L2 penalty, divided by C n so that
the loss reads as a mean:

    J(w, b) = (1/n) sum_i loss_i(w, b) + ||w||^2 / (2 C n)

The intercept is not penalised. X may be a NumPy array or a SciPy sparse matrix: the code only multiplies
by X and by its transpose.
"""

from dataclasses import dataclass, field

import numpy as np


def sigmoid(z: np.ndarray) -> np.ndarray:
    """1 / (1 + e^-z), computed without overflow for large |z|."""
    z = np.asarray(z, dtype=float)
    out = np.empty_like(z)
    positive = z >= 0
    out[positive] = 1.0 / (1.0 + np.exp(-z[positive]))
    e = np.exp(z[~positive])
    out[~positive] = e / (1.0 + e)
    return out


def log_softmax(z: np.ndarray) -> np.ndarray:
    """log softmax of each row: z - logsumexp(z), shifted by the row maximum."""
    shifted = z - z.max(axis=1, keepdims=True)
    return shifted - np.log(np.exp(shifted).sum(axis=1, keepdims=True))


def softmax(z: np.ndarray) -> np.ndarray:
    return np.exp(log_softmax(z))


def penalty_weight(C: float | None, n: int) -> float:
    """The factor 1 / (C n) of ||w||^2 / 2; zero without a penalty (C None or infinite)."""
    return 0.0 if C is None or np.isinf(C) else 1.0 / (C * n)


def binary_loss_and_gradient(
    w: np.ndarray, b: float, X, y: np.ndarray, C: float | None = 1.0
) -> tuple[float, np.ndarray, float]:
    """J and its gradient for y in {0, 1}: loss_i = log(1 + e^z_i) - y_i z_i, with z = X w + b."""
    n = X.shape[0]
    z = np.asarray(X @ w).ravel() + b
    lam = penalty_weight(C, n)
    loss = float(np.mean(np.logaddexp(0.0, z) - y * z) + 0.5 * lam * (w @ w))
    residual = sigmoid(z) - y
    grad_w = np.asarray(X.T @ residual).ravel() / n + lam * w
    return loss, grad_w, float(residual.mean())


def softmax_loss_and_gradient(
    W: np.ndarray, b: np.ndarray, X, Y: np.ndarray, C: float | None = 1.0
) -> tuple[float, np.ndarray, np.ndarray]:
    """J and its gradient for one-hot Y (n by K): loss_i = -log softmax(z_i)[y_i], with Z = X W + b."""
    n = X.shape[0]
    Z = np.asarray(X @ W) + b
    log_p = log_softmax(Z)
    lam = penalty_weight(C, n)
    loss = float(-np.sum(Y * log_p) / n + 0.5 * lam * np.sum(W * W))
    residual = np.exp(log_p) - Y
    grad_W = np.asarray(X.T @ residual) / n + lam * W
    return loss, grad_W, residual.mean(axis=0)


def largest_gram_eigenvalue(X, iterations: int = 100, seed: int = 0) -> float:
    """The largest eigenvalue of [X 1]^T [X 1] / n, by the power method (the 1 is the intercept column)."""
    n, d = X.shape
    v = np.random.default_rng(seed).standard_normal(d + 1)
    value = 0.0
    for _ in range(iterations):
        v /= np.linalg.norm(v)
        u = np.asarray(X @ v[:d]).ravel() + v[d]
        v = np.concatenate([np.asarray(X.T @ u).ravel(), [u.sum()]]) / n
        value = float(np.linalg.norm(v))
    return value


@dataclass
class LogisticRegression:
    """Logistic regression with an L2 penalty, fitted by gradient descent.

    Two classes use the sigmoid and one weight vector; three or more use the softmax and one weight vector
    per class, as scikit-learn does. coef_ has one row per weight vector, like scikit-learn's.

    method "nesterov" adds Nesterov's momentum and restarts it when the loss goes up; method "plain" is
    batch gradient descent. learning_rate None takes 1 / L, where L bounds the curvature of J.
    """

    C: float | None = 1.0
    learning_rate: float | None = None
    method: str = "nesterov"
    max_iter: int = 20000
    tol: float = 1e-9
    coef_: np.ndarray = field(init=False, repr=False)
    intercept_: np.ndarray = field(init=False, repr=False)
    classes_: np.ndarray = field(init=False, repr=False)
    loss_history_: list[float] = field(init=False, repr=False)
    n_iter_: int = field(init=False, repr=False)
    converged_: bool = field(init=False, repr=False)

    def fit(self, X, y) -> "LogisticRegression":
        if self.method not in ("nesterov", "plain"):
            raise ValueError(
                f"method must be 'nesterov' or 'plain', not {self.method!r}"
            )
        y = np.asarray(y)
        self.classes_, codes = np.unique(y, return_inverse=True)
        k = len(self.classes_)
        if k < 2:
            raise ValueError("the training data must hold at least two classes")
        n, d = X.shape
        binary = k == 2
        curvature = (
            0.25 if binary else 0.5
        )  # the largest second derivative of the loss of one sample
        step = self.learning_rate
        if step is None:
            step = 1.0 / (
                curvature * largest_gram_eigenvalue(X) + penalty_weight(self.C, n)
            )
        if binary:
            target = codes.astype(float)
            params = np.zeros(d + 1)

            def objective(p: np.ndarray) -> tuple[float, np.ndarray]:
                loss, gw, gb = binary_loss_and_gradient(p[:d], p[d], X, target, self.C)
                return loss, np.append(gw, gb)
        else:
            target = np.eye(k)[codes]
            params = np.zeros((d + 1, k))

            def objective(p: np.ndarray) -> tuple[float, np.ndarray]:
                loss, gW, gb = softmax_loss_and_gradient(p[:d], p[d], X, target, self.C)
                return loss, np.vstack([gW, gb])

        params, self.loss_history_, self.n_iter_, self.converged_ = descend(
            objective, params, step, self.method, self.max_iter, self.tol
        )
        if binary:
            self.coef_ = params[:d][np.newaxis, :]
            self.intercept_ = params[d : d + 1]
        else:
            self.coef_ = params[:d].T
            self.intercept_ = params[d]
        return self

    def decision_function(self, X) -> np.ndarray:
        """X w + b: one column for two classes (the log-odds of the second), one per class otherwise."""
        scores = np.asarray(X @ self.coef_.T) + self.intercept_
        return scores.ravel() if len(self.classes_) == 2 else scores

    def predict_proba(self, X) -> np.ndarray:
        scores = self.decision_function(X)
        if len(self.classes_) == 2:
            p = sigmoid(scores)
            return np.column_stack([1.0 - p, p])
        return softmax(scores)

    def predict(self, X) -> np.ndarray:
        return self.classes_[np.argmax(self.predict_proba(X), axis=1)]


def descend(
    objective, params: np.ndarray, step: float, method: str, max_iter: int, tol: float
):
    """Gradient descent from params until the largest component of the gradient is below tol.

    Returns the parameters, the loss at each iteration, the number of iterations and whether it converged.
    """
    history = []
    previous = params.copy()
    momentum_point = params.copy()
    t = 1.0
    loss, grad = objective(params)
    for iteration in range(1, max_iter + 1):
        history.append(loss)
        if np.max(np.abs(grad)) < tol:
            return params, history, iteration - 1, True
        if method == "plain":
            params = params - step * grad
            loss, grad = objective(params)
            continue
        _, grad_at_momentum = objective(momentum_point)
        previous, params = params, momentum_point - step * grad_at_momentum
        new_loss, grad = objective(params)
        if (
            new_loss > loss
        ):  # restart: drop the momentum and take a plain step from the last point
            params = previous - step * objective(previous)[1]
            new_loss, grad = objective(params)
            t = 1.0
            momentum_point = params.copy()
        else:
            t_next = (1.0 + np.sqrt(1.0 + 4.0 * t * t)) / 2.0
            momentum_point = params + (t - 1.0) / t_next * (params - previous)
            t = t_next
        loss = new_loss
    history.append(loss)
    return params, history, max_iter, bool(np.max(np.abs(grad)) < tol)
