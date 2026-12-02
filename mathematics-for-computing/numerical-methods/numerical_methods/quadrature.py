"""The composite trapezoid and Simpson rules, with nodes and sums in the precision of `dtype`."""

import math
from collections.abc import Callable

import numpy as np

from numerical_methods.errors import InvalidInputError, UndefinedValueError

ArrayFunction = Callable[[np.ndarray], np.ndarray]


def _samples(
    f: ArrayFunction, a: float, b: float, panels: int, dtype: type
) -> tuple[np.ndarray, float]:
    """The values of f at the panels + 1 nodes, and the width of a panel."""
    if panels < 1:
        raise InvalidInputError(
            f"The number of panels must be at least 1, not {panels}."
        )
    if not (math.isfinite(a) and math.isfinite(b)):
        raise InvalidInputError(
            "Both ends must be finite. Change the variable to bring an infinite end to a finite one."
        )
    width = (b - a) / panels
    nodes = np.asarray(a + width * np.arange(panels + 1), dtype=dtype)
    with np.errstate(all="ignore"):
        values = np.broadcast_to(np.asarray(f(nodes), dtype=dtype), nodes.shape)
    bad = np.flatnonzero(~np.isfinite(values))
    if bad.size:
        raise UndefinedValueError(
            f"The integrand has no finite value at x = {nodes[bad[0]]:.6g}. These rules need the values at both "
            "ends and at every node: stop short of the point, or change the variable."
        )
    return values, width


def trapezoid(
    f: ArrayFunction, a: float, b: float, panels: int, dtype: type = np.float64
) -> float:
    """h (f_0/2 + f_1 + ... + f_(n-1) + f_n/2): a straight line over each panel."""
    values, width = _samples(f, a, b, panels, dtype)
    total = (values[0] + values[-1]) / 2 + np.sum(values[1:-1])
    return float(dtype(width) * total)


def simpson(
    f: ArrayFunction, a: float, b: float, panels: int, dtype: type = np.float64
) -> float:
    """h/3 (f_0 + 4 f_1 + 2 f_2 + 4 f_3 + ... + f_n): a parabola over each pair of panels."""
    if panels % 2:
        raise InvalidInputError(
            f"Simpson's rule fits a parabola over each pair of panels, so their number must be even, not {panels}."
        )
    values, width = _samples(f, a, b, panels, dtype)
    total = (
        values[0] + values[-1] + 4 * np.sum(values[1::2]) + 2 * np.sum(values[2:-1:2])
    )
    return float(dtype(width / 3) * total)


def doubling_estimate(coarse: float, fine: float, order: int) -> float:
    """The error left in `fine`, from the same rule with half the panels: what remains is about
    1 / (2^order - 1) of the last change."""
    return (fine - coarse) / (2**order - 1)
