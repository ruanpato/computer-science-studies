"""The primal and the dual of the support vector machine, the subgradient, and the certificate that a solution is
the best one without asking another program.

primal:  minimise  P(w, b) = |w|^2 / 2 + C sum_i max(0, 1 - y_i (w.x_i + b))
dual:    maximise  D(beta) = sum_i y_i beta_i - beta' K beta / 2,  with sum_i beta_i = 0 and 0 <= y_i beta_i <= C

beta_i = y_i alpha_i is the multiplier of the textbooks with the sign of the class, so that w = sum_i beta_i x_i.
"""

from dataclasses import dataclass

import numpy as np


def signs(y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The two classes, and -1.0 or 1.0 for each sample: the class that sorts first is -1."""
    classes, codes = np.unique(y, return_inverse=True)
    if len(classes) != 2:
        raise ValueError(
            f"a support vector machine separates two classes, and these samples have {len(classes)}"
        )
    return classes, 2.0 * codes - 1.0


def check(X: np.ndarray, y: np.ndarray, C: float) -> None:
    if X.ndim != 2 or len(X) != len(y):
        raise ValueError("X must have one row per label")
    if not np.all(np.isfinite(X)):
        raise ValueError("X has numbers that are not finite")
    if not (C > 0 and np.isfinite(C)):
        raise ValueError(f"C must be a positive number, not {C}")


def hinge(margins: np.ndarray) -> np.ndarray:
    """max(0, 1 - y f(x)) for each margin y f(x): 0 from 1 on."""
    return np.maximum(0.0, 1.0 - margins)


def primal(w: np.ndarray, b: float, X: np.ndarray, s: np.ndarray, C: float) -> float:
    return float(0.5 * w @ w + C * hinge(s * (X @ w + b)).sum())


def subgradient(
    w: np.ndarray, b: float, X: np.ndarray, s: np.ndarray, C: float
) -> tuple[np.ndarray, float]:
    """One subgradient of P at (w, b). Each sample with a margin below 1 pulls with C; on the hinge itself, where
    the slope may be anything from -1 to 0, this one takes 0."""
    pull = C * s * (s * (X @ w + b) < 1.0)
    return w - X.T @ pull, float(-pull.sum())


def best_intercept(
    scores: np.ndarray, s: np.ndarray
) -> tuple[float, tuple[float, float], np.ndarray]:
    """The intercept that minimises the hinge losses of the scores w.x, the interval of all that do, and the share of
    its full pull with which each sample pulls there.

    As a function of b the losses are a convex line with a corner at b_i = y_i - w.x_i for each sample. A positive
    sample pulls b up (slope -1) while b < b_i, and a negative one pulls it down (slope 1) while b > b_i. So the best b
    is a corner where the slope changes sign, or all of the flat piece between two corners, whose middle is taken.
    On a corner the samples that stand on it pull with the share that makes the pulls add up to 0: that choice gives
    the subgradient of the function min_b P(w, b) of w alone, and a point that the dual accepts.
    """
    corners = s - scores
    edges = np.unique(corners)
    up, down = np.sort(corners[s > 0]), np.sort(corners[s < 0])
    # The slope just to the right of each corner: negatives at or before it minus positives after it.
    right = np.searchsorted(down, edges, "right") - (
        len(up) - np.searchsorted(up, edges, "right")
    )
    low = int(np.argmax(right >= 0))
    high = low + 1 if right[low] == 0 else low
    interval = (float(edges[low]), float(edges[high]))
    b = 0.5 * (interval[0] + interval[1])
    share = np.where(s > 0, corners > b, corners < b).astype(float)
    on = corners == b
    if on.any():
        # The total pull must be 0. Start with nobody on the corner pulling and let the side that is needed help.
        missing = -float((s * share).sum())
        helpers = on & (s == np.sign(missing))
        if missing:
            share[helpers] = abs(missing) / helpers.sum()
    return b, interval, share


@dataclass(frozen=True)
class Certificate:
    """What proves that a solution is the best one, up to `gap`.

    Any beta that respects the limits gives a dual value below any primal value, so the distance between the two says
    how far the solution can be from the best. `kkt` is the largest violation of the conditions of Karush, Kuhn and
    Tucker, in units of the margin y f(x): alpha = 0 needs a margin of 1 or more, alpha = C of 1 or less, and
    anything between them needs exactly 1. `outside` and `balance` are how far beta is from its limits and its sum
    from 0.
    """

    primal: float
    dual: float
    kkt: float
    outside: float
    balance: float

    @property
    def gap(self) -> float:
        return self.primal - self.dual


def certificate(
    K: np.ndarray, s: np.ndarray, C: float, beta: np.ndarray, b: float
) -> Certificate:
    pulled = K @ beta
    alpha = s * beta
    margins = s * (pulled + b)
    below, above = np.maximum(1.0 - margins, 0.0), np.maximum(margins - 1.0, 0.0)
    violation = np.maximum(
        np.where(alpha < C, below, 0.0), np.where(alpha > 0, above, 0.0)
    )
    square = float(beta @ pulled)
    return Certificate(
        primal=0.5 * square + C * float(hinge(margins).sum()),
        dual=float(alpha.sum()) - 0.5 * square,
        kkt=float(violation.max()),
        outside=float(np.maximum(np.maximum(-alpha, alpha - C), 0.0).max()),
        balance=abs(float(beta.sum())),
    )
