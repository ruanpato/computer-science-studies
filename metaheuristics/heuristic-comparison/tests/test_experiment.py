"""The stored runs and what the analysis makes of them."""

import math
import random
import shutil
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy import stats

from comparison import pitfall
from comparison.analysis import analyse, analyse_table, exponent
from comparison.experiment import FOLDER, load, log_ratios, percent
from comparison.text import box

FILES = ("plan.toml", "instances.csv", "runs.csv", "curves.csv")


class Stored(unittest.TestCase):
    def test_the_files_have_the_plan(self) -> None:
        """2,880 runs, 24 instances and two instances with curves, and no tour below the bound of its instance."""
        experiment = load()
        self.assertEqual(len(experiment.instances), 24)
        self.assertEqual(sum(map(len, experiment.costs.values())), 2880)
        self.assertEqual(len(experiment.curves), 2 * 8)
        for who in experiment.techniques:
            self.assertGreaterEqual(min(experiment.gaps(who)), 0)
        for runs in experiment.curves.values():
            for run in runs:
                costs = [cost for cost in run if cost is not None]
                self.assertEqual(costs, sorted(costs, reverse=True))

    def test_a_file_that_is_not_the_plan_is_refused(self) -> None:
        """A missing line, a run twice, a cost below the bound, other columns and a wrong curve each have a message."""
        changes = {
            "every run of the plan once": ("runs.csv", lambda lines: lines[:-1]),
            "not in the plan": ("runs.csv", lambda lines: [*lines, lines[-1]]),
            "do not agree": (
                "runs.csv",
                lambda lines: [
                    *lines[:-1],
                    ",".join([*lines[-1].split(",")[:7], "1,,"]),
                ],
            ),
            "more than its budget": (
                "runs.csv",
                lambda lines: [
                    *lines[:-1],
                    lines[-1].replace(",20000,", ",20000,9", 1),
                ],
            ),
            "have the columns": ("runs.csv", lambda lines: lines[1:]),
            "have the instances of plan": ("instances.csv", lambda lines: lines[:-1]),
            "have every part": ("curves.csv", lambda lines: lines[:-1]),
            "do not end at the costs": (
                "curves.csv",
                lambda lines: [*lines[:-1], lines[-1] + "9"],
            ),
            "have the instances of the plan": ("curves.csv", lambda lines: lines[:99]),
        }
        for message, (name, change) in changes.items():
            with (
                self.subTest(message),
                tempfile.TemporaryDirectory() as temporary,
            ):
                folder = Path(temporary)
                for file in FILES:
                    shutil.copy(FOLDER / file, folder / file)
                lines = (folder / name).read_text(encoding="utf-8").splitlines()
                (folder / name).write_text(
                    "\n".join(change(lines)) + "\n", encoding="utf-8"
                )
                with self.assertRaisesRegex(ValueError, message):
                    load(folder)

    def test_the_analysis_of_the_plan_in_scipy(self) -> None:
        """The same medians, ranked and compared by SciPy, give the statistic and the 28 p-values."""
        experiment = load()
        medians = {
            who: np.array(
                [
                    np.median(experiment.costs[one.name, who])
                    for one in experiment.instances
                ]
            )
            for who in experiment.techniques
        }
        found = analyse(experiment)
        whole = stats.friedmanchisquare(*medians.values())
        self.assertAlmostEqual(found.friedman.statistic, whole.statistic, places=9)
        for pair in found.pairs:
            ratios = np.log(medians[pair.better]) - np.log(medians[pair.worse])
            ranks = stats.rankdata(np.abs(ratios)) * (ratios != 0)
            plus = ranks[ratios > 0].sum()
            if not (ratios == 0).any():
                p = stats.wilcoxon(ratios, method="exact").pvalue
            else:  # SciPy has no exact distribution with zeros: the signs are drawn, and 4.9 errors allowed
                rng = np.random.default_rng(1)
                drawn = rng.integers(0, 2, (200_000, len(ranks))) @ ranks
                far = np.abs(drawn - ranks.sum() / 2) >= abs(plus - ranks.sum() / 2)
                p = far.mean()
                error = 4.9 * math.sqrt(float(pair.p) / 200_000) + 1e-12
                self.assertLess(abs(p - float(pair.p)), error + 5 / 200_000)
                continue
            self.assertTrue(math.isclose(p, float(pair.p), rel_tol=1e-9))


class Analyses(unittest.TestCase):
    NAMES = ("ant", "bee", "cat", "dog")

    def table(self, seed: int, rows: int = 12) -> list[list[float]]:
        rng = random.Random(seed)
        return [
            [100 + 20 * i + 25 * rng.random() for i in range(len(self.NAMES))]
            for _ in range(rows)
        ]

    def test_the_order_of_the_rows_and_columns_does_not_matter(self) -> None:
        """Another order of the instances or of the techniques gives the same verdicts and the same p-values."""
        for seed in range(20):
            table = self.table(seed)
            one = analyse_table(self.NAMES, table, 0.05, "pratt")
            turned = analyse_table(
                self.NAMES[::-1], [row[::-1] for row in table[::-1]], 0.05, "pratt"
            )
            self.assertEqual(one.techniques, turned.techniques)
            for pair in one.pairs:
                other = turned.pair(pair.better, pair.worse)
                self.assertEqual((pair.p, pair.adjusted), (other.p, other.adjusted))
                self.assertEqual(pair.different, other.different)

    def test_the_unit_of_an_instance_does_not_matter(self) -> None:
        """A map in metres or in kilometres gives the same ranks and the same sizes, to 9 digits."""
        table = self.table(3)
        scaled = [
            [cost * 1000 ** (i % 3) for cost in row] for i, row in enumerate(table)
        ]
        one, other = (
            analyse_table(self.NAMES, t, 0.05, "pratt") for t in (table, scaled)
        )
        for pair in one.pairs:
            again = other.pair(pair.better, pair.worse)
            self.assertEqual(pair.p, again.p)
            self.assertAlmostEqual(pair.shift.estimate, again.shift.estimate, places=9)

    def test_no_pair_differs_when_friedman_finds_nothing(self) -> None:
        """The first test decides if the others are looked at."""
        table = [[1, 2, 3], [2, 3, 1], [3, 1, 2]] * 4
        found = analyse_table("abc", table, 0.05, "pratt")
        self.assertEqual(found.friedman.p, 1)
        self.assertFalse(any(pair.different for pair in found.pairs))
        self.assertEqual(found.groups(), [("a", "b", "c")])

    def test_the_groups(self) -> None:
        """Two close techniques and two that are far away make one group, and a critical difference makes others."""
        rng = random.Random(5)
        table = []
        for _ in range(20):
            close = 100 + rng.random()
            table.append(
                [close, close + rng.choice((-1, 1)) * 0.1, 200 + rng.random(), 300]
            )
        found = analyse_table(self.NAMES, table, 0.05, "pratt")
        self.assertEqual([set(group) for group in found.groups()], [{"ant", "bee"}])
        self.assertEqual(found.groups(apart=0.0), [])
        self.assertEqual(found.groups(apart=9.0), [found.techniques])

    def test_the_best_technique_is_the_one_with_less(self) -> None:
        """A technique that is 10% longer everywhere has the larger rank, the effect +1 and a shift of 10%."""
        table = [[100 * i, 110 * i, 400 * i] for i in range(1, 13)]
        pair = analyse_table("abc", table, 0.05, "pratt").pair("b", "a")
        self.assertEqual((pair.better, pair.worse), ("a", "b"))
        self.assertEqual((pair.wins, pair.effect), ((12, 0, 0), 1))
        self.assertAlmostEqual(percent(-pair.shift.estimate), 10)
        self.assertEqual(pair.p, Fraction(2, 2**12))

    def test_small_things(self) -> None:
        """The same medians have the ratio 0 exactly, the p-values have two digits, and a box has its five marks."""
        self.assertEqual(log_ratios([3482], [3482]), [0])
        self.assertEqual(exponent(Fraction(1, 2**24)), "6e-08")
        self.assertEqual(exponent(0.04567), "0.0457")
        self.assertEqual(box((0, 2, 4, 6, 10), 0, 10, 11), "|-[=#=]---|")
        self.assertEqual(box((5, 5, 5, 5, 5), 0, 10, 11).strip(), "#")


class Pitfall(unittest.TestCase):
    def test_the_level_of_the_exact_test(self) -> None:
        """With 24 pairs the smaller sum has to be 81 at most, as in the printed tables, and the true level is 4.91%."""
        last, true = pitfall.limit(24, Fraction(1, 20))
        self.assertEqual(last, 81)
        self.assertAlmostEqual(float(true), 0.0491, places=4)
        self.assertEqual(pitfall.limit(5, Fraction(1, 20)), (-1, 0))
        self.assertEqual(pitfall.limit(6, Fraction(1, 20)), (0, Fraction(2, 64)))

    def test_medians_keep_the_promise_and_runs_break_it(self) -> None:
        """In 4,000 experiments the medians give about 4.9% false alarms, and the runs as pairs many more.

        A right program leaves the interval of the medians with probability 1e-6.
        """
        low, high = stats.binom.interval(1 - 1e-6, 4000, 0.0491)
        found = pitfall.simulate(24, [1, 5, 15], 1.0, 4000, Fraction(1, 20), 7)
        for one in found:
            self.assertTrue(low <= 4000 * one.per_instance <= high, one)
        self.assertEqual(found[0].per_instance, found[0].per_run)
        self.assertGreater(found[1].per_run, 0.12)
        self.assertGreater(found[2].per_run, 0.3)

    def test_without_a_spread_the_runs_are_pairs(self) -> None:
        """When no instance favours anybody, both ways keep the promise."""
        (one,) = pitfall.simulate(12, [10], 0.0, 4000, Fraction(1, 20), 8)
        _, true = pitfall.limit(120, Fraction(1, 20))
        low, high = stats.binom.interval(1 - 1e-6, 4000, float(true))
        self.assertTrue(low <= 4000 * one.per_run <= high, one)


if __name__ == "__main__":
    unittest.main()
