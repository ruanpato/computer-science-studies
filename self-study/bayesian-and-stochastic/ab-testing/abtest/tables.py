"""P(B > A) and the expected losses for every pair of counts at once.

With one more success and one failure less for B, P(B > A) grows by a term that has a closed form. So one integral in a
corner and two cumulative sums fill the table of all the (n + 1)^2 pairs of counts of n people per variant. That is what a
simulation of thousands of runs, each looked at many times, needs.
"""

import math
from dataclasses import dataclass

import numpy as np

from abtest.posterior import by_quadrature
from beta_binomial.beta import Beta


@dataclass(frozen=True)
class Table:
    """The row is the number of successes of A, the column that of B, each from 0 to `top`."""

    shown: int
    better: np.ndarray  # P(B > A)
    loss_a: np.ndarray  # E[max(B - A, 0)], what is lost by keeping A
    loss_b: np.ndarray  # E[max(A - B, 0)], what is lost by keeping B


def log_gamma(start: float, count: int) -> np.ndarray:
    """ln Gamma at start, start + 1, ..., start + count - 1."""
    return np.array([math.lgamma(start + k) for k in range(count)])


def table(prior: Beta, shown: int, top: int | None = None) -> Table:
    """The table for `shown` people in each variant and the same prior for both.

    With A = Beta(a, b), B = Beta(c, d) and h = B(a + c, b + d) / (B(a, b) B(c, d)), where the B of two numbers is the beta
    function: P(B > A) grows by h / c when c grows by 1, and falls by h / d when d does. From (c, d + 1) to (c + 1, d), as a
    failure of B becomes a success, it grows by h (1/c + 1/d). For A it is the same with the opposite sign.
    """
    n, top = shown, shown if top is None else min(top, shown)
    x = np.arange(top + 1)
    a, b = prior.a + x, prior.b + n - x  # parameters of either posterior by its count
    total = prior.a + prior.b + n
    pairs = 2 * top + 1
    successes = log_gamma(2 * prior.a, pairs)  # ln Gamma(a + c) by x_a + x_b
    # ln Gamma(b + d) by x_a + x_b, as the two have 2 n - x_a - x_b failures.
    failures = np.array([math.lgamma(2 * prior.b + 2 * n - s) for s in range(pairs)])
    one = np.array(
        [
            math.lgamma(total) - math.lgamma(p) - math.lgamma(q)
            for p, q in zip(a, b, strict=True)
        ]
    )  # -ln B(a, b)
    sums = x[:, None] + x[None, :]
    log_h = (
        successes[sums]
        + failures[sums]
        - math.lgamma(2 * total)
        + one[:, None]
        + one[None, :]
    )
    h = np.exp(log_h)

    # One failure of B less: h(a, b, c, d - 1), from which the step to the next column starts.
    c, d = a[:-1], b[:-1] - 1
    less = (
        successes[sums[:, :-1]]
        + failures[sums[:, :-1] + 1]
        - math.lgamma(2 * total - 1)
        + one[:, None]
        + np.array(
            [
                math.lgamma(total - 1) - math.lgamma(p) - math.lgamma(q)
                for p, q in zip(c, d, strict=True)
            ]
        )
    )
    steps = np.exp(less) * (1 / c + 1 / d)

    better = np.empty((top + 1, top + 1))
    corner = by_quadrature(Beta(prior.a, prior.b + n), Beta(prior.a, prior.b + n))
    # Down the first column A gains successes. By symmetry its steps are those of the first row, with a minus.
    better[:, 0] = corner - np.concatenate([[0.0], np.cumsum(steps[0])])
    better[:, 1:] = better[:, :1] + np.cumsum(steps, axis=1)
    np.clip(better, 0.0, 1.0, out=better)

    mean = a / total
    gain = mean[None, :] - mean[:, None]
    both = h * 2 / total
    return Table(n, better, gain * better + both, -gain * (1 - better) + both)
