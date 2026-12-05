"""How long each search takes and how much room it needs, and what the approximate one misses."""

import statistics
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass

import numpy as np

from dense.search import Approximate, Exact, recall


def median_ms(search: Callable[[int], object], count: int, rounds: int = 5) -> float:
    """The median of the milliseconds of `count` searches, each one timed `rounds` times and measured by its best time: what is
    above the best is the work of other programs."""
    best = [float("inf")] * count
    for _ in range(rounds):
        for i in range(count):
            started = time.perf_counter()
            search(i)
            best[i] = min(best[i], time.perf_counter() - started)
    return 1000 * statistics.median(best)


@dataclass(frozen=True)
class Point:
    probes: int  # the groups looked into; 0 for the exact search
    looked: float  # the share of the passages that were compared
    recall: float  # the share of the ten closest that were found
    ms: float


def approximate_curve(
    rows: np.ndarray, queries: np.ndarray, groups: int, probes: Sequence[int]
) -> tuple[list[Point], float]:
    """The exact search and the approximate one with each number of probes, and the seconds of grouping the passages."""
    exact = Exact(rows)
    right = [exact.search(query, 10) for query in queries]
    ms = median_ms(lambda i: exact.search(queries[i], 10), len(queries))
    points = [Point(0, 1.0, 1.0, ms)]
    started = time.perf_counter()
    grouped = Approximate(rows, groups)
    seconds = time.perf_counter() - started
    for count in probes:
        grouped.probes = count
        found = [grouped.search(query, 10) for query in queries]
        looked = [
            sum(part.stop - part.start for part in grouped.candidates(query))
            for query in queries
        ]
        points.append(
            Point(
                count,
                float(np.mean(looked)) / len(rows),
                float(np.mean([recall(f, r) for f, r in zip(found, right, strict=True)])),
                median_ms(lambda i: grouped.search(queries[i], 10), len(queries)),
            )
        )  # fmt: skip
    return points, seconds
