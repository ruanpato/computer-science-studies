"""The travelling salesman problem as an integer program, solved with the constraints that it turns out to need.

A variable for each pair of cities says whether the tour uses the road between them, and each city has two roads. That lets a
solution fall into several small tours, so each set of cities that keeps too many roads inside gets a constraint. There is one
for almost every set, and only the few that a solution breaks are added."""

import math
import re
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from pathlib import Path

from lp.branch import Search, branch_and_bound
from lp.model import Constraint, Model, Variable
from lp.simplex import solve

ONE = Fraction(1)
MOST = 14


@dataclass(frozen=True)
class Round:
    """One linear program: how many sets had a constraint, the length of its best solution, and how many sets it breaks."""

    sets: int
    length: Fraction
    broken: int
    pivots: int


@dataclass(frozen=True)
class Tour:
    cities: int
    rounds: list[Round]
    search: Search
    order: list[int]  # cities, from 1
    length: int


def read_cities(path: Path) -> list[tuple[float, float]]:
    """The coordinates of a TSPLIB file with the edge weights EUC_2D."""
    text = path.read_text(encoding="utf-8")
    if not re.search(r"^EDGE_WEIGHT_TYPE\s*:\s*EUC_2D\s*$", text, re.MULTILINE):
        raise ValueError(
            f"{path.name} is not a TSPLIB file with the edge weights EUC_2D"
        )
    body = text.split("NODE_COORD_SECTION", 1)[-1].split("EOF", 1)[0]
    cities = []
    for line in body.strip().splitlines():
        words = line.split()
        if len(words) != 3 or words[0] != str(len(cities) + 1):
            raise ValueError(
                f"{path.name}: '{line.strip()}' is not the city {len(cities) + 1}"
            )
        cities.append((float(words[1]), float(words[2])))
    if not 3 <= len(cities) <= MOST:
        raise ValueError(
            f"the command takes from 3 to {MOST} cities, and {path.name} has {len(cities)}"
        )
    return cities


def distance(a: tuple[float, float], b: tuple[float, float]) -> int:
    """TSPLIB rounds the distance to the nearest whole number."""
    return int(math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) + 0.5)


def road(i: int, j: int) -> str:
    return f"r{min(i, j) + 1}_{max(i, j) + 1}"


def program(cities: list[tuple[float, float]], sets: list[tuple[int, ...]]) -> Model:
    count = len(cities)
    roads = list(combinations(range(count), 2))
    rows = [
        Constraint(
            f"city{i + 1}",
            {road(i, j): ONE for j in range(count) if j != i},
            "=",
            Fraction(2),
        )
        for i in range(count)
    ]
    rows += [
        Constraint(
            f"set{k + 1}",
            {road(i, j): ONE for i, j in combinations(inside, 2)},
            "<=",
            Fraction(len(inside) - 1),
        )
        for k, inside in enumerate(sets)
    ]
    return Model(
        "tour",
        False,
        {road(i, j): Fraction(distance(cities[i], cities[j])) for i, j in roads},
        [Variable(road(i, j), integer=True) for i, j in roads],
        rows,
        "length",
    )


def broken_sets(point: dict[str, Fraction], count: int) -> list[tuple[int, ...]]:
    """Every set of 2 to count / 2 cities with more roads inside than a tour can have. The larger sets say the same."""
    used = [
        (i, j, point[road(i, j)])
        for i, j in combinations(range(count), 2)
        if point[road(i, j)]
    ]
    found = []
    for size in range(2, count // 2 + 1):
        for inside in combinations(range(count), size):
            chosen = set(inside)
            if sum(v for i, j, v in used if i in chosen and j in chosen) > size - 1:
                found.append(inside)
    return found


def disjoint(sets: list[tuple[int, ...]]) -> list[tuple[int, ...]]:
    """Some of the sets, the smallest first, with no city twice."""
    chosen: list[tuple[int, ...]] = []
    seen: set[int] = set()
    for one in sets:
        if not seen & set(one):
            chosen.append(one)
            seen |= set(one)
    return chosen


def in_order(point: dict[str, Fraction], count: int) -> list[int]:
    order = [0]
    while len(order) < count:
        order.append(
            next(
                j
                for j in range(count)
                if j not in order and point[road(order[-1], j)] == 1
            )
        )
    return [city + 1 for city in order]


def solve_tour(cities: list[tuple[float, float]]) -> Tour:
    count = len(cities)
    sets: list[tuple[int, ...]] = []
    rounds = []
    while True:
        result = solve(program(cities, sets))
        assert result.point is not None and result.value is not None
        missing = broken_sets(result.point, count)
        rounds.append(Round(len(sets), result.value, len(missing), sum(result.pivots)))
        if not missing:
            break
        sets += disjoint(missing)
    while True:
        search = branch_and_bound(program(cities, sets))
        if search.point is None or search.value is None:
            raise ValueError("the search stopped before it had a tour")
        missing = broken_sets(search.point, count)
        if not missing:
            break
        sets += disjoint(missing)
    return Tour(count, rounds, search, in_order(search.point, count), int(search.value))
