"""Reservoir sampling: k items of a stream, every group of k with the same probability, without knowing its length."""

import math
from collections.abc import Iterable
from itertools import islice
from random import Random, SystemRandom
from typing import NamedTuple


class Sample[T](NamedTuple):
    items: list[T]
    draws: int  # random numbers that it took
    changes: int  # times that an item left the reservoir


def algorithm_r[T](stream: Iterable[T], size: int, rng: Random | None = None) -> Sample:
    """One random number for each item.

    The first k items fill the reservoir. The item number i > k enters with probability k / i, in the place of one of the
    k that are there, chosen with equal probability.
    """
    check_size(size)
    rng = rng or SystemRandom()
    source = iter(stream)
    kept = list(islice(source, size))
    draws = changes = 0
    for seen, item in enumerate(source, start=size + 1):
        place = rng.randrange(seen)
        draws += 1
        if place < size:
            kept[place] = item
            changes += 1
    return Sample(kept, draws, changes)


def algorithm_l[T](stream: Iterable[T], size: int, rng: Random | None = None) -> Sample:
    """The same sample, with random numbers only for the items that enter.

    Give each item a uniform number, and keep the k smallest numbers. The largest of those, w, is all that has to be
    known: an item enters with probability w, so the number of items to skip is geometric, and one logarithm gives it.
    """
    check_size(size)
    rng = rng or SystemRandom()
    source = iter(stream)
    kept = list(islice(source, size))
    if len(kept) < size:
        return Sample(kept, 0, 0)
    draws = changes = 0
    log_w = 0.0
    while True:
        # The largest of k uniforms is u^(1/k), and the next largest is that one times another.
        log_w += math.log(1 - rng.random()) / size
        miss = log1mexp(log_w)
        skip = math.floor(math.log(1 - rng.random()) / miss) if miss else math.inf
        draws += 2
        item = next(islice(source, skip, None), _END) if skip < 2**62 else _END
        if item is _END:
            return Sample(kept, draws, changes)
        kept[rng.randrange(size)] = item
        draws += 1
        changes += 1


_END = object()


def log1mexp(x: float) -> float:
    """ln(1 - e^x) for x < 0, exact also when e^x is near 0 or near 1."""
    if x > -math.log(2):
        return math.log(-math.expm1(x)) if x < 0 else -math.inf
    return math.log1p(-math.exp(x))


def check_size(size: int) -> None:
    if size < 1:
        raise ValueError("the sample needs at least one item")


def expected_changes(items: int, size: int) -> float:
    """k (H(n) - H(k)): the sum of k / i over the items that come after the first k."""
    return size * math.fsum(1 / i for i in range(size + 1, items + 1))


ALGORITHMS = {"R": algorithm_r, "L": algorithm_l}
