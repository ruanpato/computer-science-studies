"""The linear support vector machine trained by subgradient descent on the hinge loss."""

import numpy as np

from svm.objective import best_intercept, check, hinge, signs

INTERCEPTS = ("free", "penalised")


class LinearSVM:
    """Minimise |w|^2 / 2 + C sum_i max(0, 1 - y_i (w.x_i + b)) by subgradient descent.

    The intercept of each step is the best one for its w (svm.objective.best_intercept), so the descent walks on a
    function of w alone, which is strongly convex with constant 1. The step 2 / (t + 1) is the textbook one for that:
    w_(t+1) = w_t - 2 / (t + 1) (w_t - sum_i beta_i x_i), where beta_i = C y_i for the samples that pull.

    So w is always a weighted mean of vectors of the form sum_i beta_i x_i, and the same mean of the beta is a point
    that the dual accepts. Its dual value is below every primal value: `gap_`, the best primal value seen minus the
    best dual value seen, says how far the answer can be from the best one, and stops the descent at `tol` times the
    primal value. No step needs the matrix of the products.

    intercept="penalised" solves another problem, in which b also pays b^2 / 2, as one more weight of a feature that
    is always 1. It is the problem of LinearSVC of scikit-learn with loss="hinge".
    """

    def __init__(
        self,
        C: float = 1.0,
        steps: int = 20_000,
        tol: float = 1e-3,
        intercept: str = "free",
    ) -> None:
        if intercept not in INTERCEPTS:
            raise ValueError(
                f"the intercept must be one of {', '.join(INTERCEPTS)}, not {intercept!r}"
            )
        if steps < 1:
            raise ValueError(f"the descent needs at least 1 step, not {steps}")
        self.C = C
        self.steps = steps
        self.tol = tol
        self.intercept = intercept

    def fit(self, X, y) -> "LinearSVM":
        X, y = np.asarray(X, dtype=float), np.asarray(y)
        check(X, y, self.C)
        self.classes_, s = signs(y)
        free = self.intercept == "free"
        rows = X if free else np.column_stack([X, np.ones(len(X))])
        w, beta = np.zeros(rows.shape[1]), np.zeros(len(X))
        best, self.dual_ = np.inf, -np.inf
        self.history_: list[tuple[float, float]] = []
        for t in range(1, self.steps + 1):
            scores = rows @ w
            if free:
                b, _, share = best_intercept(scores, s)
            else:
                b, share = 0.0, (s * scores < 1.0).astype(float)
            value = float(0.5 * w @ w + self.C * hinge(s * (scores + b)).sum())
            if value < best:
                best, best_w, best_b = value, w, b
            dual = float(s @ beta - 0.5 * w @ w)
            if dual > self.dual_:
                self.dual_, self.beta_ = dual, beta
            self.history_.append((best, self.dual_))
            if best - self.dual_ <= self.tol * best:
                break
            pull = self.C * s * share
            step = 2.0 / (t + 1)
            w = (1.0 - step) * w + step * (rows.T @ pull)
            beta = (1.0 - step) * beta + step * pull
        self.primal_, self.gap_ = best, best - self.dual_
        self.converged_ = self.gap_ <= self.tol * best
        if free:
            self.w_, self.b_ = best_w, float(best_b)
        else:
            self.w_, self.b_ = best_w[:-1], float(best_w[-1])
        return self

    @property
    def half_width_(self) -> float:
        """The distance from the boundary to each side of the road, 1 / |w|."""
        length = float(np.linalg.norm(self.w_))
        return 1.0 / length if length > 0 else np.inf

    def decision_function(self, X) -> np.ndarray:
        return np.asarray(X, dtype=float) @ self.w_ + self.b_

    def predict(self, X) -> np.ndarray:
        return self.classes_[(self.decision_function(X) > 0).astype(int)]
