"""The comparisons that the analysis predicts for the sorts of the bench, and how far the measured ones are."""

import math
from collections.abc import Callable
from dataclasses import dataclass

from algorithm_analysis import recurrences as r
from algorithm_analysis.measurements import Measurements, Series


@dataclass(frozen=True)
class Prediction:
    """An exact prediction is for this very input; an average, for all the inputs in random order. `deviation` is the
    standard deviation of one input around the average, where there is a formula for it."""

    name: str
    exact: bool
    formula: str
    value: Callable[[int], float]
    deviation: Callable[[int], float] | None = None


def pairs(n: int) -> int:
    return n * (n - 1) // 2


def inversions_deviation(n: int) -> float:
    """The standard deviation of the pairs out of order, in a random order of n items."""
    return math.sqrt(n * (n - 1) * (2 * n + 5) / 72)


PREDICTIONS = (
    Prediction("insertion sorted", True, "n - 1", lambda n: n - 1),
    Prediction("insertion reversed", True, "n(n - 1)/2", pairs),
    Prediction(
        "insertion random",
        False,
        "n(n - 1)/4 + n - H_n",
        lambda n: pairs(n) / 2 + n - r.harmonic(n),
        inversions_deviation,
    ),
    Prediction("selection random", True, "n(n - 1)/2", pairs),
    Prediction("list-insertion sorted", True, "n(n - 1)/2", pairs),
    Prediction("list-insertion reversed", True, "n(n - 1)", lambda n: 2 * pairs(n)),
    Prediction(
        "list-insertion random",
        False,
        "3n(n - 1)/4",
        lambda n: 1.5 * pairs(n),
        inversions_deviation,
    ),
    Prediction(
        "binary-insertion sorted",
        True,
        "sum of floor(lg(i + 1))",
        r.binary_insertion_best,
    ),
    Prediction(
        "binary-insertion reversed",
        True,
        "n ceil(lg n) - 2^ceil(lg n) + 1",
        r.merge_worst_solved,
    ),
    Prediction(
        "binary-insertion random",
        False,
        "by the recurrence",
        r.binary_insertion_average,
    ),
    Prediction("merge sorted", True, "(n/2) lg n", r.merge_best_solved),
    Prediction("merge reversed", True, "(n/2) lg n", r.merge_best_solved),
    Prediction("merge random", False, "by the recurrence", r.merge_average),
    Prediction("quick sorted", True, "n(n - 1)/2", pairs),
    Prediction("quick reversed", True, "n(n - 1)/2", pairs),
    Prediction(
        "quick random",
        False,
        "2(n + 1)H_n - 4n",
        r.quick_average_solved,
        r.quick_deviation_solved,
    ),
)


@dataclass(frozen=True)
class Comparison:
    prediction: Prediction
    series: Series
    predicted: tuple[float, ...]

    @property
    def errors(self) -> list[float]:
        """The relative difference at each size."""
        return [
            measured / predicted - 1
            for measured, predicted in zip(
                self.series.values, self.predicted, strict=True
            )
        ]

    @property
    def worst(self) -> float:
        """The relative difference farthest from 0, with its sign."""
        return max(self.errors, key=abs)

    @property
    def agrees(self) -> bool:
        """At every size, an exact prediction holds to the last comparison, and an average within four standard
        deviations, or within 5% where there is no formula for them."""
        return all(
            abs(measured - predicted) <= self.tolerance(n, predicted)
            for n, measured, predicted in zip(
                self.series.sizes, self.series.values, self.predicted, strict=True
            )
        )

    def tolerance(self, n: int, predicted: float) -> float:
        if self.prediction.exact:
            return 0.0
        if self.prediction.deviation:
            return 4 * self.prediction.deviation(n)
        return 0.05 * predicted


def compare(measured: Measurements) -> list[Comparison]:
    """Every prediction whose series is in the file."""
    return [
        Comparison(
            prediction,
            measured[prediction.name],
            tuple(prediction.value(n) for n in measured[prediction.name].sizes),
        )
        for prediction in PREDICTIONS
        if prediction.name in measured
    ]


def quick_distances(measured: Series) -> list[float]:
    """How many standard deviations each random input is from the average of the quick sort."""
    return [
        (value - r.quick_average_solved(n)) / r.quick_deviation_solved(n)
        for n, value in measured.points
        if not math.isclose(r.quick_deviation_solved(n), 0)
    ]
