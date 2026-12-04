"""Sequential minimal optimisation: the dual of the support vector machine, two multipliers at a time.

The multipliers must add up to 0, so one alone cannot move. Two can: what one gains the other loses, and the best
amount along that line is the answer of an equation of the second degree, cut at the limits. No solver of quadratic
programs is needed.
"""

from dataclasses import dataclass

import numpy as np

SELECTIONS = ("slope", "gain")


@dataclass(frozen=True)
class Solution:
    """beta_i = y_i alpha_i, the intercept, the pair steps taken, how many of them were cut at a limit, the last
    violation, and whether it is below the tolerance."""

    beta: np.ndarray
    b: float
    steps: int
    clipped: int
    violation: float
    converged: bool


def pair_step(slope: float, curvature: float, room: float) -> float:
    """How much to move along a pair. The dual gains slope t - curvature t^2 / 2 for a move t between 0 and room.

    With a curvature above 0 the top is at slope / curvature, if there is room for it. With 0, as for two equal
    samples of different classes, the gain is a straight line, and with a negative one, which no true kernel has, it
    bends upwards: both are largest at the limit, since the slope is positive.
    """
    if curvature <= 0.0:
        return room
    return min(slope / curvature, room)


def solve(
    K: np.ndarray,
    s: np.ndarray,
    C: float,
    tol: float = 1e-4,
    max_steps: int = 200_000,
    selection: str = "gain",
) -> Solution:
    """Maximise sum_i y_i beta_i - beta' K beta / 2 with sum beta = 0 and 0 <= y_i beta_i <= C.

    F_i = y_i - sum_j K_ij beta_j is the slope of the dual in beta_i, and also the intercept that would put sample i on
    the edge of its margin. At the best point there is one intercept for all: no sample that can still grow has an F
    above the F of one that can still shrink. The pair that breaks this the most is (i, j):

    - selection="slope": i has the largest F of those that can grow, j the smallest of those that can shrink;
    - selection="gain": the same i, and the j whose step, if nothing cut it, would raise the dual the most.

    It stops when the break is at most tol, in units of the margin y f(x).
    """
    if selection not in SELECTIONS:
        raise ValueError(
            f"the selection must be one of {', '.join(SELECTIONS)}, not {selection!r}"
        )
    n = len(s)
    low, high = np.where(s > 0, 0.0, -C), np.where(s > 0, C, 0.0)
    beta, F, diagonal = np.zeros(n), s.copy(), np.diag(K).copy()
    steps = clipped = 0
    fresh = True
    while True:
        grows, shrinks = beta < high, beta > low
        up = np.where(grows, F, -np.inf)
        down = np.where(shrinks, F, np.inf)
        i = int(np.argmax(up))
        violation = float(up[i] - down.min())
        if violation <= tol or steps >= max_steps:
            if fresh:
                break
            # F was updated step by step and has gathered rounding errors: compute it again before believing it.
            F, fresh = s - K @ beta, True
            continue
        slopes = up[i] - down
        curvatures = diagonal[i] + diagonal - 2.0 * K[i]
        if selection == "slope":
            j = int(np.argmin(down))
        else:
            gains = np.where(
                slopes > 0, slopes**2 / np.maximum(curvatures, 1e-12), -np.inf
            )
            gains[~shrinks] = -np.inf
            j = int(np.argmax(gains))
        room_i, room_j = high[i] - beta[i], beta[j] - low[j]
        room = min(room_i, room_j)
        t = pair_step(float(slopes[j]), float(curvatures[j]), room)
        # At a limit the multiplier is set to it, so that 0 and C are exact and not almost.
        beta[i] = high[i] if t == room_i else beta[i] + t
        beta[j] = low[j] if t == room_j else beta[j] - t
        F -= t * (K[i] - K[j])
        fresh = False
        steps += 1
        clipped += t == room
    inside = (beta > low) & (beta < high)
    b = float(F[inside].mean()) if inside.any() else 0.5 * float(up[i] + down.min())
    return Solution(beta, b, steps, clipped, violation, violation <= tol)
