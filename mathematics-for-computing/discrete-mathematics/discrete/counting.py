"""Counting without listing, and listing to check the count.

Each formula has a generator beside it that lists the same things, one by one and in lexicographic order of the positions.
The generators do not use itertools, and the tests compare them with it.
"""

import itertools
from collections.abc import Iterator, Sequence


def factorial(n: int) -> int:
    """The number of orders of n different things."""
    return falling(n, n)


def falling(n: int, k: int) -> int:
    """n (n - 1) ... (n - k + 1): the ways to choose k of n different things, one after the other."""
    check(n, k)
    product = 1
    for factor in range(n, n - k, -1):
        product *= factor
    return product


def binomial(n: int, k: int) -> int:
    """n! / (k! (n - k)!): the ways to choose k of n different things, when the order does not matter.

    The product after i steps is C(n - k + i, i), a whole number, so the division leaves nothing.
    """
    check(n, k)
    if k > n:
        return 0
    k = min(k, n - k)
    result = 1
    for i in range(1, k + 1):
        result = result * (n - k + i) // i
    return result


def multichoose(n: int, k: int) -> int:
    """The ways to choose k things of n kinds, when a kind can be repeated: k stars and n - 1 bars in a row."""
    check(n, k)
    return binomial(n + k - 1, k) if n else int(k == 0)


def pascal(rows: int) -> list[list[int]]:
    """The triangle of the binomial coefficients from sums alone: C(n, k) = C(n - 1, k - 1) + C(n - 1, k)."""
    triangle = [[1]]
    for _ in range(rows - 1):
        above = triangle[-1]
        sums = [a + b for a, b in itertools.pairwise(above)]
        triangle.append([1, *sums, 1])
    return triangle[:rows]


def check(n: int, k: int) -> None:
    if n < 0 or k < 0:
        raise ValueError(f"counting needs whole numbers from 0 up, not {min(n, k)}")


# ---------------------------------------------------------------- the same things, one by one


def permutations[T](items: Sequence[T]) -> Iterator[tuple[T, ...]]:
    """Every order of the items, each one made from the one before.

    The next order keeps the longest beginning that it can. From the right, find the first place whose neighbour on the
    right is larger. Exchange it with the smallest larger one after it, and turn the rest around.
    """
    order = list(range(len(items)))
    while True:
        yield tuple(items[i] for i in order)
        place = len(order) - 2
        while place >= 0 and order[place] > order[place + 1]:
            place -= 1
        if place < 0:
            return
        other = len(order) - 1
        while order[other] < order[place]:
            other -= 1
        order[place], order[other] = order[other], order[place]
        order[place + 1 :] = reversed(order[place + 1 :])


def arrangements[T](items: Sequence[T], k: int) -> Iterator[tuple[T, ...]]:
    """Every way to take k of the items, one after the other."""

    def extend(chosen: tuple[int, ...]) -> Iterator[tuple[T, ...]]:
        if len(chosen) == k:
            yield tuple(items[i] for i in chosen)
            return
        for i in range(len(items)):
            if i not in chosen:
                yield from extend((*chosen, i))

    return extend(())


def combinations[T](items: Sequence[T], k: int) -> Iterator[tuple[T, ...]]:
    """Every group of k of the items.

    Each group is a list of places that goes up. The next one moves the last place that can still move, and puts the ones
    after it right behind.
    """
    places = list(range(k))
    if k > len(items):
        return
    while True:
        yield tuple(items[i] for i in places)
        last = k - 1
        while last >= 0 and places[last] == len(items) - k + last:
            last -= 1
        if last < 0:
            return
        places[last] += 1
        for i in range(last + 1, k):
            places[i] = places[i - 1] + 1


def multisets[T](items: Sequence[T], k: int) -> Iterator[tuple[T, ...]]:
    """Every way to take k things of these kinds, with repetition.

    Adding 0, 1, 2, ... to the places of a multiset that goes up makes a group of k of n + k - 1 places, and taking them
    away brings it back. This is why the two are as many.
    """
    for group in combinations(range(len(items) + k - 1 if items else 0), k):
        yield tuple(items[place - i] for i, place in enumerate(group))


def set_partitions[T](items: Sequence[T]) -> Iterator[list[list[T]]]:
    """Every way to split the items into groups. The last item joins each group of a partition of the others, or is alone."""
    if not items:
        yield []
        return
    *others, last = items
    for groups in set_partitions(others):
        for i in range(len(groups)):
            yield [*groups[:i], [*groups[i], last], *groups[i + 1 :]]
        yield [*groups, [last]]


def cycles(order: Sequence[int]) -> list[list[int]]:
    """The round tables of a permutation of 0, 1, ...: each one sits to the left of the one where it is sent."""
    found, seen = [], set()
    for start in range(len(order)):
        table = []
        while start not in seen:
            seen.add(start)
            table.append(start)
            start = order[start]
        if table:
            found.append(table)
    return found
