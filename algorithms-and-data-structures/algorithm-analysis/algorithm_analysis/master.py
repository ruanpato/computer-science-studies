"""The master theorem for T(n) = a T(n/b) + n^k lg^p n, and the recursion tree that it adds up."""

import math
from collections.abc import Callable
from dataclasses import dataclass

from algorithm_analysis.errors import AnalysisError


@dataclass(frozen=True)
class Recurrence:
    """T(n) = a T(n/b) + n^k lg^p n, with T(1) = 1. The n are powers of b, so every n/b is whole."""

    a: int
    b: int
    k: float
    p: float = 0.0

    def __post_init__(self) -> None:
        if self.a < 1 or self.b < 2:
            raise AnalysisError("The recurrence needs a >= 1 and b >= 2.")

    @property
    def critical(self) -> float:
        """log_b a: the leaves of the tree are n^critical."""
        return math.log(self.a) / math.log(self.b)

    def work(self, n: float) -> float:
        """f(n) = n^k lg^p n, outside the recursive calls."""
        return n**self.k * (math.log2(n) ** self.p if self.p else 1.0)

    def levels(self, depth: int) -> list[float]:
        """What each level of the tree of n = b^depth costs, from the root to the leaves."""
        n = float(self.b**depth)
        inner = [self.a**j * self.work(n / self.b**j) for j in range(depth)]
        return [*inner, float(self.a**depth)]

    def solve(self, depth: int) -> float:
        """T(b^depth), from the recurrence itself."""
        value = 1.0
        for level in range(1, depth + 1):
            value = self.a * value + self.work(float(self.b**level))
        return value

    def __str__(self) -> str:
        calls = "T" if self.a == 1 else f"{self.a} T"
        return f"T(n) = {calls}(n/{self.b}) + {term(self.k, self.p)}"


@dataclass(frozen=True)
class Answer:
    """`case` is the case of the master theorem, or None where it says nothing and the tree gives the growth."""

    case: int | None
    growth: str
    value: Callable[[float], float]
    reason: str


def term(k: float, p: float = 0.0) -> str:
    """n^k lg^p n as text."""
    power = {0.0: "", 1.0: "n"}.get(round(k, 3), f"n^{k:.4g}")
    log = {0.0: "", 1.0: "lg n"}.get(p, f"lg^{p:g} n")
    return " ".join(part for part in (power, log) if part) or "1"


def master(recurrence: Recurrence) -> Answer:
    critical, k, p = recurrence.critical, recurrence.k, recurrence.p
    leaves = f"n^(log_{recurrence.b} {recurrence.a}) = {term(critical)}"
    if math.isclose(k, critical, abs_tol=1e-9):
        if p == 0:
            return Answer(
                2,
                term(k, 1),
                lambda n: n**k * math.log2(n),
                f"f(n) grows like {leaves}: every level costs the same",
            )
        reason = f"f(n) is {term(0, p)} times {leaves}, which is not a power of n"
        if p > -1:
            return Answer(
                None, term(k, p + 1), lambda n: n**k * math.log2(n) ** (p + 1), reason
            )
        if p == -1:
            growth = f"{term(k)} lg lg n" if k else "lg lg n"
            return Answer(
                None, growth, lambda n: n**k * math.log2(math.log2(n)), reason
            )
        return Answer(None, term(k), lambda n: n**k, reason)
    if k < critical:
        return Answer(
            1,
            term(critical),
            lambda n: n**critical,
            f"f(n) is smaller than {leaves} by a power of n: the leaves decide",
        )
    return Answer(
        3,
        term(k, p),
        lambda n: n**k * math.log2(n) ** p,
        f"f(n) is larger than {leaves} by a power of n: the root decides",
    )
