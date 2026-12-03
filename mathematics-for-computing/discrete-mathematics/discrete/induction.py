"""Three identities that the note proves by induction, and a guess that is false. Here they are only checked for small n.

A check of many cases proves none of the others. It finds a mistake in a formula quickly, and that is all it is good for.
The guess about the chords of a circle holds for the first five cases, and fails at the sixth.
"""

from collections.abc import Callable, Iterator
from typing import NamedTuple

from discrete import recurrences
from discrete.counting import binomial, combinations

type Case = tuple[str, int, int]  # what it is, the left side and the right side


class Identity(NamedTuple):
    name: str
    statement: str
    first: int  # the smallest n
    cases: Callable[[int], Iterator[Case]]
    true: bool = True


class Checked(NamedTuple):
    n: int
    cases: int
    sample: Case  # the last case of this n, or the first one that fails
    holds: bool


def hockey_stick(n: int) -> Iterator[Case]:
    """C(k, k) + C(k + 1, k) + ... + C(n, k) = C(n + 1, k + 1), for every k up to n."""
    for k in range(n + 1):
        total = sum(binomial(i, k) for i in range(k, n + 1))
        yield f"k = {k}", total, binomial(n + 1, k + 1)


def cassini(n: int) -> Iterator[Case]:
    """F(n - 1) F(n + 1) - F(n)^2 = (-1)^n."""
    f = recurrences.RECURRENCES["fibonacci"].terms(n + 2)
    yield (
        f"{f[n - 1]} * {f[n + 1]} - {f[n]}^2",
        f[n - 1] * f[n + 1] - f[n] ** 2,
        (-1) ** n,
    )


def rising(n: int) -> Iterator[Case]:
    """x (x + 1) ... (x + n - 1) = c(n, 0) + c(n, 1) x + ... + c(n, n) x^n, for x from -n to n + 1.

    Two polynomials of degree n that agree for more than n values of x are the same one.
    """
    row = recurrences.stirling_first(n + 1)[n]
    for x in range(-n, n + 2):
        product = 1
        for j in range(n):
            product *= x + j
        yield f"x = {x}", product, sum(c * x**k for k, c in enumerate(row))


def chords(n: int) -> Iterator[Case]:
    """The regions of a circle with all the chords of n points, where no three chords meet, against 2^(n - 1)."""
    yield f"points: {n}", regions(n), 2 ** (n - 1)


def regions(n: int) -> int:
    """Draws one chord after the other. Each one adds a region, and one more for each chord that it crosses.

    The chords a-b and c-d cross when one end of the second is between a and b and the other is not.
    """
    total, drawn = 1, []
    for a, b in combinations(range(n), 2):
        total += 1 + sum(
            (a < c < b) != (a < d < b) and not {a, b} & {c, d} for c, d in drawn
        )
        drawn.append((a, b))
    return total


def regions_closed(n: int) -> int:
    """One region, one more for each chord, and one more for each crossing: four points make exactly one crossing."""
    return 1 + binomial(n, 2) + binomial(n, 4)


IDENTITIES = {
    "hockey-stick": Identity(
        "the hockey stick",
        "C(k, k) + C(k + 1, k) + ... + C(n, k) = C(n + 1, k + 1)",
        0,
        hockey_stick,
    ),
    "cassini": Identity(
        "Cassini's identity", "F(n - 1) F(n + 1) - F(n)^2 = (-1)^n", 1, cassini
    ),
    "rising": Identity(
        "the rising product",
        "x (x + 1) ... (x + n - 1) = c(n, 0) + c(n, 1) x + ... + c(n, n) x^n",
        0,
        rising,
    ),
    "chords": Identity(
        "the chords of a circle",
        "n points and all their chords cut a circle into 2^(n - 1) regions",
        1,
        chords,
        true=False,
    ),
}


def check(identity: Identity, last: int) -> list[Checked]:
    """Both sides for every n from the first to the last, or to the first n that fails."""
    found = []
    for n in range(identity.first, last + 1):
        cases = list(identity.cases(n))
        wrong = [case for case in cases if case[1] != case[2]]
        found.append(Checked(n, len(cases), (wrong or cases[-1:])[0], not wrong))
        if wrong:
            break
    return found
