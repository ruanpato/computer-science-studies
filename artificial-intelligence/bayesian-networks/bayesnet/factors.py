"""Factors: tables of numbers over a few variables, with a name for each axis.

A conditional probability table is a factor. Products and sums of factors are factors too, and most of them are not
probabilities of anything. They are the intermediate results of the arithmetic.
"""

import math
from collections.abc import Iterable, Mapping
from dataclasses import dataclass

import numpy as np

from bayesnet.network import Network


@dataclass(frozen=True)
class Factor:
    """The numbers are the ones of the table times e^log_scale."""

    names: tuple[str, ...]
    table: np.ndarray
    log_scale: float = 0.0

    @property
    def values(self) -> np.ndarray:
        """The numbers themselves, which round to 0 when the scale is very small."""
        return self.table * math.exp(self.log_scale)

    def scaled(self) -> "Factor":
        """The same numbers, with 1 as the largest one of the table."""
        top = float(self.table.max())
        if not top > 0:
            return self
        return Factor(self.names, self.table / top, self.log_scale + math.log(top))

    def spread(self, names: tuple[str, ...]) -> np.ndarray:
        """The table with one axis for each of the names, in their order. An axis of a name that it lacks has length 1,
        and NumPy repeats it when it multiplies."""
        own = [name for name in names if name in self.names]
        table = self.table.transpose([self.names.index(name) for name in own])
        lengths = iter(table.shape)
        return table.reshape([next(lengths) if n in self.names else 1 for n in names])

    def __mul__(self, other: "Factor") -> "Factor":
        """Each number of the product is the product of the two numbers that agree on the states they share."""
        names = self.names + tuple(n for n in other.names if n not in self.names)
        table = self.spread(names) * other.spread(names)
        return Factor(names, table, self.log_scale + other.log_scale)

    def sum_out(self, name: str) -> "Factor":
        """Add over every state of a variable, which disappears."""
        axis = self.names.index(name)
        names = self.names[:axis] + self.names[axis + 1 :]
        return Factor(names, self.table.sum(axis=axis), self.log_scale)

    def given(self, evidence: Mapping[str, int]) -> "Factor":
        """Keep only the numbers that agree with the evidence. The observed variables disappear."""
        cut = tuple(evidence.get(name, slice(None)) for name in self.names)
        names = tuple(name for name in self.names if name not in evidence)
        return Factor(names, np.asarray(self.table[cut]), self.log_scale)


def factors_of(network: Network, names: Iterable[str] | None = None) -> list[Factor]:
    """The tables of some variables, or of all of them, as factors."""
    return [
        Factor((*network[name].parents, name), network[name].table)
        for name in (network.names if names is None else names)
    ]
