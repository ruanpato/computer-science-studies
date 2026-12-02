"""The numbers and the charts of the two concept notes, and the tables of the README, in both languages."""

import math
import re
import unittest
from pathlib import Path

import numpy as np

from montecarlo import bootstrap, cli, estimate, intervals, limit, report, testing
from montecarlo.distributions import Exponential, Normal, Poisson

WORK = Path(__file__).resolve().parents[1]
NOTES = WORK.parent / "notes"
EXPECTED = WORK / "tests/expected"


def read(folder: Path, name: str) -> tuple[str, str]:
    return tuple(
        (folder / f"{name}{end}").read_text(encoding="utf-8")
        for end in (".md", ".pt-BR.md")
    )


SIMULATION = read(NOTES, "monte-carlo-simulation")
INFERENCE = read(NOTES, "intervals-and-tests")
README = read(WORK, "README")


def swapped(text: str, decimal: str = ",") -> str:
    """A number as Portuguese writes it: the comma and the point trade places."""
    return text.replace(",", ";").replace(".", decimal).replace(";", ".")


def percent(share: float) -> str:
    return f"{100 * share:.2f}%"


class Documents(unittest.TestCase):
    def assert_says(self, texts: tuple[str, str], *numbers: str) -> None:
        english, portuguese = texts
        for number in numbers:
            # The whole number, and not the end of a longer one.
            pattern = rf"(?<![\d.,}}]){re.escape(number)}(?!\d)"
            self.assertRegex(english, pattern)
            forms = (swapped(number), swapped(number, "{,}"))
            patterns = [rf"(?<![\d.,}}]){re.escape(form)}(?!\d)" for form in forms]
            self.assertRegex(portuguese, "|".join(patterns))

    def assert_row(self, texts: tuple[str, str], *cells: str) -> None:
        """A table has these cells, one after the other."""
        row = "| " + " | ".join(cells) + " |"
        self.assertIn(row, texts[0])
        self.assertIn(swapped(row), texts[1])

    def test_the_worked_examples_of_the_draws(self) -> None:
        """One wait, one Poisson number and two normals from given uniforms."""
        one = Poisson(3.2)
        k = np.arange(4)
        self.assert_says(SIMULATION, *(f"{p:.4f}" for p in one.pdf(k)))
        self.assert_says(SIMULATION, *(f"{p:.4f}" for p in one.ends[:6]))
        self.assertEqual(int(np.searchsorted(one.ends, 0.4, side="right")), 3)
        self.assert_says(SIMULATION, f"{-math.log(0.6) / 0.5:.4f}")
        radius = math.sqrt(-2 * math.log(0.5))
        self.assert_says(SIMULATION, f"{radius:.4f}", f"{radius / math.sqrt(2):.4f}")
        draws = one.sample(20_000, np.random.default_rng(2026))
        mean = report.moments(one, draws)[0]
        self.assert_says(SIMULATION, f"{mean.simulated:.4f}", f"{mean.distance:.2f}")
        self.assert_says(SIMULATION, f"{mean.error:.4f}")

    def test_the_charts(self) -> None:
        """The four charts are the ones that the command mermaid prints."""
        charts = report.charts(2026)
        for name, texts in (
            ("poisson", SIMULATION),
            ("error", SIMULATION),
            ("coverage", INFERENCE),
            ("power", INFERENCE),
        ):
            for text in texts:
                self.assertIn(f"```mermaid\n{charts[name]}\n```", text)

    def test_the_central_limit_theorem(self) -> None:
        """The strips, the exact distances and the widths of the Cauchy."""
        saved = (EXPECTED / "limit-exponential.txt").read_text(encoding="utf-8")
        strips = saved.split("\n\n")[1]
        for text in (*SIMULATION, *README):
            self.assertIn(strips, text)
        names = ("exponential", "poisson", "raffle")
        for size in (1, 5, 30, 200):
            gaps = [limit.exact_distance(limit.source(one)[0], size) for one in names]
            self.assert_row(SIMULATION, str(size), *(f"{gap:.4f}" for gap in gaps))
        rng = np.random.default_rng(2026)
        rows = limit.study(limit.source("cauchy")[0], (1, 2, 5, 30, 200), 20_000, rng)
        for row in (rows[0], rows[-1]):
            self.assert_says(SIMULATION, f"{limit.quartile_width(row.means):.3f}")
        self.assertEqual(round(100 * 0.98**30), 55)

    def test_the_estimates(self) -> None:
        """The pastel, its formula, and the four ways to spend the points."""
        saved = (EXPECTED / "estimate-pastel.txt").read_text(encoding="utf-8")
        for line in saved.splitlines()[-4:]:
            points, one, error, expected, _ = line.split()
            self.assert_row(SIMULATION, points, f"{float(one):.2f}", error, expected)
        for radius in (3, 2):
            self.assert_says(SIMULATION, f"{estimate.lens(10, 10, radius):.3f}")
        self.assert_says(SIMULATION, f"{estimate.pastel_left():.3f}")
        self.assert_says(SIMULATION, f"{estimate.problem('pi').sigma:.3f}")
        self.assert_says(SIMULATION, f"{estimate.CONTROL:.4f}")
        base = estimate.EXP_VARIANCE / 100
        for _, variance in estimate.WAYS.values():
            worth = f"{base / variance(100):,.0f}"
            self.assert_row(SIMULATION, f"{math.sqrt(variance(100)):.5g}", worth)

    def test_the_interval_of_a_mean(self) -> None:
        """The factors of the t, the coverage of the z with a borrowed s, and the ten pasteis."""
        sizes = (2, 5, 10, 30, 100)
        factors = [f"{intervals.t_value(0.95, n - 1):.3f}" for n in sizes]
        self.assert_row(INFERENCE, *factors)
        shares = [intervals.exact_mean_coverage("z with s", n, 0.95) for n in sizes]
        self.assert_row(INFERENCE, *map(percent, shares))
        data = np.array(cli.PASTEIS, dtype=float)
        centre, error = intervals.centre_and_half(data)
        ends = intervals.mean_t(data, 0, 0.95)
        self.assert_says(INFERENCE, f"{centre:.1f}", f"{data.std(ddof=1):.4f}")
        self.assert_says(INFERENCE, f"{error:.4f}", *(f"{end:.2f}" for end in ends))
        verdict = testing.t_test(data, 120)
        self.assert_says(INFERENCE, f"{verdict.statistic:.4f}"[1:])
        self.assert_says(INFERENCE, f"{verdict.p_value:.4f}")
        for number in data:
            self.assert_says(INFERENCE, f"{number:g}")

    def test_the_fan(self) -> None:
        saved = (EXPECTED / "fan.txt").read_text(encoding="utf-8")
        first = "\n".join(saved.splitlines()[1:7])
        for text in INFERENCE:
            self.assertIn(f"```text\n{first}\n```", text)
        self.assertIn("1 of 30 missed", saved)

    def test_the_coverage_on_lopsided_data(self) -> None:
        """The t on exponential data, and the bootstrap, as the commands print them."""
        rng = np.random.default_rng(2026)
        sizes = (5, 10, 30, 100)
        shares = [
            intervals.mean_coverage(Exponential(), n, 0.95, 20_000, rng)[2].covered
            for n in sizes
        ]
        self.assert_row(INFERENCE, *map(percent, shares))
        self.assert_says(README, percent(shares[0]))
        rng = np.random.default_rng(2026)
        found = bootstrap.bootstrap_coverage(Exponential(), 10, 0.95, 2000, 999, rng)
        for one in found:
            self.assert_row(INFERENCE, percent(one.covered), f"{one.width:.5g}")

    def test_the_interval_of_a_proportion(self) -> None:
        """The empty box, the box with one broken mug, and the exact coverage of the three recipes."""
        self.assert_says(INFERENCE, f"{0.98**20:.3f}")
        one = np.array([1])
        ends = [float(end[0]) for end in intervals.wald(one, 20, 0.95)]
        self.assert_says(INFERENCE, f"{-ends[0]:.3f}", f"{ends[1]:.3f}")
        upper = float(intervals.wilson(np.array([0]), 20, 0.95)[1][0])
        self.assert_says(INFERENCE, f"{upper:.3f}")
        for trials, p in cli.CASES:
            shares = [
                percent(intervals.exact_proportion_coverage(name, trials, p, 0.95))
                for name in intervals.PROPORTION_RECIPES
            ]
            self.assert_row(
                INFERENCE, str(trials), f"{p:g}", f"{trials * p:g}", *shares
            )

    def test_the_errors_the_power_and_the_looks(self) -> None:
        saved = (EXPECTED / "errors-normal.txt").read_text(encoding="utf-8")
        for name in ("t", "z with s"):
            share = re.search(rf"n = 10 +{name} +(\S+) +(\S+)", saved)
            self.assert_says(INFERENCE, share[1])
            if name == "z with s":
                self.assert_says(INFERENCE, share[2])
        self.assertEqual(round(100 * testing.t_power(10, 0.5, 0.05)), 29)
        for shift in (0.2, 0.5, 1.0):
            self.assert_says(INFERENCE, str(testing.needed_size(shift, 0.8, 0.05)))
        looks = testing.exact_peeking(10, 0.05)[[0, 1, 4, 9]]
        self.assert_row(INFERENCE, *map(percent, looks))

    def test_the_results_of_the_readme(self) -> None:
        """Each pair of a measured and an exact share is a line of a saved report, and the sample is quoted whole."""
        quoted = [
            ("mean-normal", "n = 5", "z with s"),
            ("mean-normal", "n = 5", "t"),
            ("proportion", "n = 20, p = 0.02", "Wald"),
            ("proportion", "n = 1000, p = 0.002", "Wald"),
            ("proportion", "n = 20, p = 0.02", "Wilson"),
            ("errors-normal", "n = 10", "t"),
            ("errors-normal", "n = 5", "z with s"),
        ]
        for name, sample, recipe in quoted:
            saved = (EXPECTED / f"{name}.txt").read_text(encoding="utf-8")
            pattern = rf"^{re.escape(sample)} +{recipe} +([\d.]+%)!? +([\d.]+%)"
            found = re.search(pattern, saved, re.MULTILINE)
            self.assert_row(README, found[1], found[2])
        last = (EXPECTED / "peek.txt").read_text(encoding="utf-8").splitlines()[-1]
        self.assert_row(README, *last.split()[2:])
        saved = (EXPECTED / "sample.txt").read_text(encoding="utf-8")
        for text in README:
            self.assertIn(f"```text\n{saved}```", text)
        self.assertEqual(Normal().mean, 120)

    def test_the_largest_draws(self) -> None:
        """The limits that the README gives for the draws of a uniform number with 53 bits."""
        self.assert_says(README, f"{53 * math.log(2):.1f}")
        self.assert_says(README, f"{math.sqrt(2 * 53 * math.log(2)):.1f}")


if __name__ == "__main__":
    unittest.main()
