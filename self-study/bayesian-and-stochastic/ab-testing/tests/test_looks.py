"""Repeated looks: the tables, the exact shares, the simulation, and what is true when a rule stops."""

import math
import unittest

import numpy as np

from abtest import looks, posterior, report
from abtest.counts import UNIFORM
from abtest.looks import RULES, Plan
from abtest.tables import table
from abtest.ztest import exact_size
from beta_binomial.beta import Beta
from markov.compare import LIMIT

RUNS = 20_000
SMALL = Plan(step=10, looks=5)


class Tables(unittest.TestCase):
    def test_the_recurrence_equals_the_integral(self) -> None:
        """Cells of the table of 300 people equal the quadrature and the closed form of one pair at a time."""
        for prior in (UNIFORM, Beta(0.5, 0.5), Beta(60, 440)):
            one = table(prior, 300)
            for x, y in ((0, 0), (300, 300), (0, 300), (40, 52), (170, 120), (299, 1)):
                A = Beta(prior.a + x, prior.b + 300 - x)
                B = Beta(prior.a + y, prior.b + 300 - y)
                self.assertAlmostEqual(
                    one.better[x, y], posterior.by_quadrature(A, B), 9
                )
                losses = posterior.expected_losses(A, B)
                self.assertAlmostEqual(one.loss_a[x, y], losses[0], 9)
                self.assertAlmostEqual(one.loss_b[x, y], losses[1], 9)

    def test_exchanging_the_variants_transposes_the_table(self) -> None:
        """P(B > A) at (x, y) and at (y, x) add up to 1, and the two losses change places."""
        one = table(UNIFORM, 200)
        np.testing.assert_allclose(one.better + one.better.T, 1, atol=1e-10)
        np.testing.assert_allclose(one.loss_a, one.loss_b.T, atol=1e-10)

    def test_a_cut_table_is_a_corner_of_the_whole_one(self) -> None:
        """With few successes to expect, the rest is not needed."""
        whole, corner = table(UNIFORM, 200), table(UNIFORM, 200, 50)
        np.testing.assert_allclose(corner.better, whole.better[:51, :51], atol=1e-12)
        np.testing.assert_allclose(corner.loss_a, whole.loss_a[:51, :51], atol=1e-12)


class EqualRates(unittest.TestCase):
    def test_the_first_look_is_the_test_of_before(self) -> None:
        """After one look the share of false alarms is the size of the z test."""
        for rate in (0.12, 0.5):
            share = looks.exact_equal(Plan(), rate, ("z test",))["z test"][0]
            self.assertAlmostEqual(share, exact_size(50, rate, 0.05), 9)

    def test_every_path_of_a_tiny_plan(self) -> None:
        """Two looks with three people each: the shares equal the sum over all the 256 pairs of groups."""
        plan = Plan(step=3, looks=2, alpha=0.2, sure=0.85, care=0.05)
        rate, seen = 0.3, looks.tables(plan)
        chance = [math.comb(3, k) * rate**k * (1 - rate) ** (3 - k) for k in range(4)]
        for name, rule in RULES.items():
            stops = [rule(one, plan) for one in seen]
            first = second = 0.0
            for a, b, c, d in np.ndindex(4, 4, 4, 4):
                p = chance[a] * chance[b] * chance[c] * chance[d]
                first += p * stops[0][a, b]
                second += p * (stops[0][a, b] or stops[1][a + c, b + d])
            exact = looks.exact_equal(plan, rate, (name,))[name]
            np.testing.assert_allclose(exact, [first, second], atol=1e-11)

    def test_the_runs_agree_with_the_exact_shares(self) -> None:
        """The three rules, at every look, within 4.5 standard errors of the shares found without draws."""
        for seed, (plan, rate) in enumerate(((Plan(), 0.12), (SMALL, 0.4))):
            exact = looks.exact_equal(plan, rate)
            rng = np.random.default_rng(seed)
            runs = looks.simulate(
                plan, looks.equal_rates(rate, RUNS), rng, looks.tables(plan)
            )
            for name in RULES:
                p = np.clip(exact[name], 0, 1)
                error = np.sqrt(p * (1 - p) / RUNS) + 1e-9
                gap = np.abs(runs[name].by_look() - p)
                self.assertTrue((gap <= LIMIT * error).all(), (name, gap / error))

    def test_both_approaches_are_fooled_by_repeated_looks(self) -> None:
        """Twenty looks multiply the false alarms of the z test and of the posterior by more than four."""
        exact = looks.exact_equal(Plan(), 0.12)
        for name in ("z test", "posterior"):
            self.assertLess(exact[name][0], 0.06)
            self.assertGreater(exact[name][-1], 0.2)
            self.assertGreater(exact[name][-1], 4 * exact[name][0])
            self.assertTrue((np.diff(exact[name]) >= 0).all())

    def test_the_loss_rule_declares_between_two_equal_variants(self) -> None:
        """It stops in more than 99.9% of the runs, and the choice never costs anything."""
        plan = Plan()
        self.assertGreater(looks.exact_equal(plan, 0.12, ("loss",))["loss"][-1], 0.999)
        rng = np.random.default_rng(5)
        runs = looks.simulate(
            plan, looks.equal_rates(0.12, 1000), rng, looks.tables(plan)
        )
        self.assertEqual(runs["loss"].lost.max(), 0)


class DrawnRates(unittest.TestCase):
    def runs(self, world: Beta, prior: Beta, plan: Plan, seed: int) -> dict:
        return report.world_runs(plan, world, prior, RUNS, np.random.default_rng(seed))

    def test_the_right_prior_keeps_its_promises(self) -> None:
        """The rates come from the prior: what is claimed at the stop is true for the three rules, after up to 20 looks."""
        for seed, prior in enumerate((UNIFORM, report.HARBOUR)):
            for name, one in self.runs(prior, prior, Plan(), seed).items():
                self.assertTrue(one.calibration(name).agrees, one.calibration(name))
                self.assertTrue(one.promise(name).agrees, one.promise(name))

    def test_the_wrong_prior_does_not(self) -> None:
        """Rates close to each other and a uniform prior: 98% claimed, less than 92% right, and a loss above the promised."""
        one = self.runs(report.HARBOUR, UNIFORM, Plan(), 7)["posterior"]
        sure, loss = one.calibration("posterior"), one.promise("posterior")
        self.assertGreater(sure.exact, 0.975)
        self.assertLess(sure.simulated, 0.92)
        self.assertGreater(loss.simulated, 3 * loss.exact)

    def test_with_the_wrong_prior_more_looks_are_worse(self) -> None:
        """The same 1000 people looked at once and a hundred times."""
        gaps = []
        for plan in (Plan(1000, 1), Plan(10, 100)):
            one = self.runs(report.HARBOUR, UNIFORM, plan, 8)["posterior"].calibration(
                ""
            )
            gaps.append(one.exact - one.simulated)
        self.assertGreater(gaps[1], 4 * gaps[0])

    def test_without_draws(self) -> None:
        """The share declared, and the share of those that are right, equal the sums over the predictive distribution."""
        for name in RULES:
            declared, right = looks.exact_drawn(SMALL, name)
            one = self.runs(UNIFORM, UNIFORM, SMALL, 9)[name]
            error = math.sqrt(declared * (1 - declared) / RUNS)
            self.assertLessEqual(abs(one.declared.mean() - declared), LIMIT * error)
            count = one.declared.sum()
            error = math.sqrt(right * (1 - right) / count)
            self.assertLessEqual(
                abs(one.right[one.declared].mean() - right), LIMIT * error
            )


class Plans(unittest.TestCase):
    def test_impossible_plans(self) -> None:
        """No looks, a certainty below one half, a loss of 0 and a level of 1 are refused."""
        for wrong in (
            {"looks": 0},
            {"step": 0},
            {"sure": 0.5},
            {"care": 0},
            {"alpha": 1},
        ):
            with self.assertRaises(ValueError, msg=wrong):
                Plan(**wrong)

    def test_nobody_stopped(self) -> None:
        """Without a winner there is nothing to compare, and the message says what to do."""
        plan = Plan(step=1, looks=1)
        rng = np.random.default_rng(1)
        runs = looks.simulate(plan, looks.equal_rates(0.5, 10), rng, looks.tables(plan))
        with self.assertRaisesRegex(ValueError, "use more runs"):
            runs["posterior"].calibration("posterior")
