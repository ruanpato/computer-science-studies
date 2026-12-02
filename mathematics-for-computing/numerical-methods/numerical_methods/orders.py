"""How fast an error shrinks, measured from the errors themselves, and where rounding takes over."""

import math
from collections.abc import Sequence
from itertools import pairwise
from typing import Any

import numpy as np

from numerical_methods.errors import InvalidInputError


def order_between(h1: float, e1: float, h2: float, e2: float) -> float:
    """p such that the errors e1 and e2, with steps h1 and h2, both follow C h^p."""
    return math.log(e1 / e2) / math.log(h1 / h2)


def step_order(
    steps: Sequence[float], errors: Sequence[float], floor: float = 0.0
) -> float:
    """The order p of an error C h^p: the slope of log e against log h, over the finest half of the steps
    whose error is above `floor`, where the terms of higher order no longer show and rounding does not yet."""
    clean = [(h, e) for h, e in zip(steps, errors, strict=True) if e > floor]
    clean = clean[len(clean) // 2 - (len(clean) < 4) :]
    if len(clean) < 2:
        raise InvalidInputError("The order needs at least two errors above the floor.")
    h, e = np.log(np.array(clean)).T
    return float(np.polyfit(h, e, 1)[0])


def iteration_orders(errors: Sequence[Any]) -> list[float]:
    """The order p of an iteration with |e_(k+1)| about C |e_k|^p, from each three errors in a row.

    The errors may be Decimals, far smaller than any double.
    """
    logs = [
        float(e.ln()) if hasattr(e, "ln") else math.log(e)
        for e in errors
        if 0 < e != math.inf
    ]
    changes = [b - a for a, b in pairwise(logs)]
    return [after / before for before, after in pairwise(changes)]


def iteration_rate(errors: Sequence[float], floor: float = 0.0) -> float:
    """The mean factor by which an iteration of order 1 multiplies the error, over those above `floor`."""
    clean = [e for e in errors if e > floor]
    if len(clean) < 2:
        raise InvalidInputError("The rate needs at least two errors above the floor.")
    return (clean[-1] / clean[0]) ** (1 / (len(clean) - 1))


def turning_point(errors: Sequence[float], order: float | None = None) -> int | None:
    """The index where the error stops falling as the method promises, because rounding has overtaken it.

    With an order p, and counts that double, each error should be 2^p times smaller than the one before. The
    point is the last one before the observed order falls under p / 2, after the first two doublings, which
    may still be too coarse to follow it. Without an order it is the first error within a factor of 2 of the
    smallest one.
    """
    if order is None:
        return int(np.argmax(np.asarray(errors) <= 2 * min(errors)))
    for k in range(2, len(errors) - 1):
        if errors[k] == 0 or errors[k + 1] > errors[k] / 2 ** (order / 2):
            return k
    return None
