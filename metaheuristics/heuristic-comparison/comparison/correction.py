"""The correction of Holm for a family of p-values."""

from collections.abc import Sequence
from typing import TypeVar

Number = TypeVar("Number")


def holm(p_values: Sequence[Number]) -> list[Number]:
    """The adjusted p-value of each one, in the order given.

    The smallest of m is multiplied by m, the next one by m - 1 and so on. None becomes smaller than one before it,
    or larger than 1. Rejecting those that are at most the level gives, for the whole family, at most that
    probability of rejecting anything true, whatever the p-values have to do with each other.
    """
    order = sorted(range(len(p_values)), key=p_values.__getitem__)
    adjusted = list(p_values)
    largest = 0
    for step, place in enumerate(order):
        largest = max(largest, min(1, (len(order) - step) * p_values[place]))
        adjusted[place] = largest
    return adjusted
