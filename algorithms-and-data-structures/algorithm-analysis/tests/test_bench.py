"""The recorded measurements of the sorting bench next to the predictions, and the fits of their growth."""

import math
import random
import tempfile
import unittest
from itertools import combinations, permutations
from pathlib import Path
from statistics import pstdev

from algorithm_analysis import growth, measurements, predictions
from algorithm_analysis.errors import AnalysisError

QUADRATIC = ("insertion", "selection", "list-insertion", "list-selection")


def expected(algorithm: str, kind: str) -> str:
    """What the analysis says about the comparisons."""
    if algorithm == "insertion" and kind == "sorted":
        return "n"
    if algorithm in QUADRATIC or (algorithm == "quick" and kind != "random"):
        return "n^2"
    return "n lg n"


class Bench(unittest.TestCase):
    def test_every_prediction_holds(self) -> None:
        found = predictions.compare(measurements.read())
        self.assertEqual(len(found), len(predictions.PREDICTIONS))
        for one in found:
            self.assertTrue(one.agrees, one.prediction.name)

    def test_a_prediction_that_is_one_comparison_away_fails(self) -> None:
        """The check would see a formula that is wrong by 1 in a million."""
        series = measurements.read()["merge sorted"]
        for distance in (0, 1):
            wrong = predictions.Comparison(
                predictions.Prediction("merge sorted", True, "", float),
                series,
                tuple(value + distance for value in series.values),
            )
            self.assertEqual(wrong.agrees, distance == 0)

    def test_an_average_that_is_far_fails(self) -> None:
        """The random input of the quick sort, against its average and against one that is 5 deviations away."""
        (one,) = (
            one
            for one in predictions.compare(measurements.read())
            if one.prediction.name == "quick random"
        )
        self.assertTrue(one.agrees)
        far = tuple(
            value + 5 * one.prediction.deviation(n)
            for n, value in zip(one.series.sizes, one.predicted, strict=True)
        )
        self.assertFalse(predictions.Comparison(one.prediction, one.series, far).agrees)

    def test_deviation_of_the_inversions(self) -> None:
        """Over all the orders of up to 7 items, the pairs out of order vary as the formula says."""
        for n in range(1, 8):
            counts = [
                sum(a > b for a, b in combinations(order, 2))
                for order in permutations(range(n))
            ]
            self.assertAlmostEqual(pstdev(counts), predictions.inversions_deviation(n))

    def test_random_inputs_of_the_quick_sort_are_near_its_average(self) -> None:
        distances = predictions.quick_distances(measurements.read()["quick random"])
        self.assertEqual(len(distances), 13)
        self.assertTrue(all(abs(distance) < 2 for distance in distances))

    def test_the_growth_of_every_count(self) -> None:
        """The best fit of the comparisons is the growth of the analysis in the 36 series."""
        series = measurements.read()
        self.assertEqual(len(series), 36)
        for name, one in series.items():
            best = growth.fits(one.points)[0]
            self.assertEqual(best.growth, expected(one.algorithm, one.input), name)

    def test_searches_of_the_binary_insertion(self) -> None:
        """On reversed items each search among n to 2n - 1 items is the worst one, lg n + 1."""
        searches = measurements.per_search(
            measurements.read()["binary-insertion reversed"]
        )
        self.assertEqual(
            list(searches.values), [math.log2(n) + 1 for n in searches.sizes]
        )


class Fits(unittest.TestCase):
    def test_finds_each_candidate_under_noise(self) -> None:
        """Points of each growth, each one up to 5% away from the curve."""
        draw = random.Random(128)
        sizes = [2**k for k in range(8, 21)]
        for name, curve in growth.CANDIDATES.items():
            points = [(n, 0.037 * curve(n) * draw.uniform(0.95, 1.05)) for n in sizes]
            best = growth.fits(points)[0]
            self.assertEqual(best.growth, name)
            self.assertAlmostEqual(best.constant, 0.037, delta=0.002)
            self.assertLess(best.spread, 0.05)

    def test_an_exact_curve_has_no_spread(self) -> None:
        best = growth.fits([(n, 7 * n * n) for n in (2, 40, 900)])[0]
        self.assertEqual(best.growth, "n^2")
        self.assertAlmostEqual(best.constant, 7)
        self.assertAlmostEqual(best.spread, 0)

    def test_refused(self) -> None:
        for points in ([(2, 1), (4, 2)], [(1, 1), (2, 2), (4, 3)], [(2, 0)] * 3):
            with self.assertRaises(AnalysisError):
                growth.fits(points)


class Files(unittest.TestCase):
    def test_refused(self) -> None:
        """A missing file, one without the columns, one with a word in the place of a number and an empty one."""
        header = "algorithm,input,size,comparisons,median_us\n"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "some.csv"
            self.assertRaises(AnalysisError, measurements.read, path)
            for text in ("a,b\n1,2\n", header + "merge,random,many,1,1\n", header):
                path.write_text(text, encoding="utf-8")
                self.assertRaises(AnalysisError, measurements.read, path)

    def test_sorts_the_sizes(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "some.csv"
            path.write_text(
                "algorithm,input,size,comparisons,median_us\nm,r,8,17,1.5\nm,r,4,5,0.5\n",
                encoding="utf-8",
            )
            self.assertEqual(measurements.read(path)["m r"].points, [(4, 5), (8, 17)])
            with self.assertRaises(AnalysisError):
                measurements.per_search(measurements.Series("m", "r", (4,), (5,)))
            times = measurements.read(path, "time")
            self.assertEqual(times["m r"].values, (0.5, 1.5))


if __name__ == "__main__":
    unittest.main()
