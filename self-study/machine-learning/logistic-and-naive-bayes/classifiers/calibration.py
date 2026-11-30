"""Calibration of the scores of a binary classifier on data held out from training.

- Platt scaling fits P(y = 1 | f) = 1 / (1 + exp(A f + B)) to the scores f, a logistic regression with one
  feature, solved by Newton's method. The targets are Platt's: (N+ + 1) / (N+ + 2) for positives and
  1 / (N- + 2) for negatives, so that a perfect separation still gives a finite A.
- Isotonic regression fits the non-decreasing step function closest to the outcomes in squared error,
  by the pool-adjacent-violators algorithm, and interpolates linearly between its points.
"""

from dataclasses import dataclass, field

import numpy as np

from classifiers.logistic import sigmoid


@dataclass
class PlattScaling:
    max_iter: int = 100
    tol: float = 1e-12
    a_: float = field(init=False, repr=False)
    b_: float = field(init=False, repr=False)

    def fit(self, scores, y) -> "PlattScaling":
        f = np.asarray(scores, dtype=float)
        y = np.asarray(y).astype(bool)
        positives = y.sum()
        negatives = len(y) - positives
        t = np.where(y, (positives + 1.0) / (positives + 2.0), 1.0 / (negatives + 2.0))
        params = np.array([0.0, np.log((negatives + 1.0) / (positives + 1.0))])

        def loss(p: np.ndarray) -> float:
            z = -(p[0] * f + p[1])  # the log-odds of a positive
            return float(np.sum(np.logaddexp(0.0, z) - t * z))

        current = loss(params)
        for _ in range(self.max_iter):
            p = sigmoid(-(params[0] * f + params[1]))
            r = p - t
            gradient = -np.array([r @ f, r.sum()])
            w = p * (1.0 - p)
            hessian = np.array(
                [[w @ (f * f), w @ f], [w @ f, w.sum()]]
            ) + 1e-12 * np.eye(2)
            direction = -np.linalg.solve(hessian, gradient)
            step = 1.0
            while (
                step > 1e-10
            ):  # backtracking: halve the Newton step until the loss goes down
                candidate = params + step * direction
                value = loss(candidate)
                if value <= current + 1e-4 * step * (gradient @ direction):
                    break
                step /= 2.0
            params, previous, current = candidate, current, value
            if abs(previous - current) <= self.tol * max(1.0, abs(current)):
                break
        self.a_, self.b_ = float(params[0]), float(params[1])
        return self

    def predict(self, scores) -> np.ndarray:
        return sigmoid(-(self.a_ * np.asarray(scores, dtype=float) + self.b_))


def pool_adjacent_violators(y: np.ndarray, weights: np.ndarray) -> np.ndarray:
    """The non-decreasing sequence closest to y in weighted squared error.

    Walk from left to right keeping blocks of pooled values; when a new value is below the block before
    it, merge the two into their weighted mean, and keep merging backwards while the order is broken.
    """
    means: list[float] = []
    sizes: list[float] = []
    lengths: list[int] = []
    for value, weight in zip(y.tolist(), weights.tolist(), strict=True):
        means.append(value)
        sizes.append(weight)
        lengths.append(1)
        while len(means) > 1 and means[-2] > means[-1]:
            total = sizes[-2] + sizes[-1]
            mean = (means[-2] * sizes[-2] + means[-1] * sizes[-1]) / total
            length = lengths[-2] + lengths[-1]
            for stack in (means, sizes, lengths):
                stack.pop()
            means[-1], sizes[-1], lengths[-1] = mean, total, length
    return np.repeat(means, lengths)


@dataclass
class IsotonicCalibration:
    x_: np.ndarray = field(init=False, repr=False)
    y_: np.ndarray = field(init=False, repr=False)

    def fit(self, scores, y) -> "IsotonicCalibration":
        f = np.asarray(scores, dtype=float)
        y = np.asarray(y, dtype=float)
        x, inverse = np.unique(
            f, return_inverse=True
        )  # tied scores become one point with their mean
        weights = np.bincount(inverse).astype(float)
        means = np.bincount(inverse, weights=y) / weights
        self.x_ = x
        self.y_ = pool_adjacent_violators(means, weights)
        return self

    def predict(self, scores) -> np.ndarray:
        """Linear interpolation between the fitted points; scores outside them take the value at the end."""
        return np.interp(np.asarray(scores, dtype=float), self.x_, self.y_)


METHODS = {"platt": PlattScaling, "isotonic": IsotonicCalibration}


@dataclass
class CalibratedClassifier:
    """A fitted binary classifier whose decision_function is mapped to a probability by a calibrator
    fitted on a separate calibration set."""

    model: object
    method: str = "platt"
    calibrator_: object = field(init=False, repr=False)

    def fit(self, X, y) -> "CalibratedClassifier":
        if self.method not in METHODS:
            raise ValueError(
                f"method must be one of {sorted(METHODS)}, not {self.method!r}"
            )
        positive = np.asarray(y) == self.model.classes_[1]
        self.calibrator_ = METHODS[self.method]().fit(
            self.model.decision_function(X), positive
        )
        return self

    @property
    def classes_(self) -> np.ndarray:
        return self.model.classes_

    def predict_proba(self, X) -> np.ndarray:
        p = np.clip(self.calibrator_.predict(self.model.decision_function(X)), 0.0, 1.0)
        return np.column_stack([1.0 - p, p])

    def predict(self, X) -> np.ndarray:
        return self.classes_[(self.predict_proba(X)[:, 1] > 0.5).astype(int)]
