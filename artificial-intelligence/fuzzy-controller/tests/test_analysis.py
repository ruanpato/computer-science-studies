"""Where the output goes against the rules, the error of sampling, the check of the rules, and the stall."""

import math
import unittest
from dataclasses import replace
from fractions import Fraction as F
from itertools import pairwise, product

import numpy as np
from helpers import controller

from fuzzy import stall
from fuzzy.analysis import exact_centroid, largest_fall, largest_rise, sampling_errors, surface
from fuzzy.check import check, describe, uncovered
from fuzzy.inference import Grid, infer
from fuzzy.language import parse_controller
from fuzzy.model import And, Is, Rule, evaluate

STALL = controller("brigadeiro-stall")
SPLIT = controller("brigadeiro-split")
EVEN = controller("brigadeiro-even")
CAT = controller("cat-and-keyboard")


def fan(c, temperature, humidity) -> F:
    return exact_centroid(infer(c, {"temperature": F(temperature), "humidity": F(humidity)}))


class Scaled(Grid):
    """The product for 'and', and output sets scaled by the strength of their rules instead of cut."""

    def curves(self, readings):
        arrays = dict(zip(readings, np.broadcast_arrays(*readings.values()), strict=True))
        degrees = {
            (v.name, item.name): item.sample(arrays[v.name])
            for v in self.controller.inputs
            for item in v.sets
        }
        curves = 0
        for rule in self.controller.rules:
            strength = evaluate(rule.condition, degrees, np.multiply, np.maximum)
            curves = np.maximum(curves, strength[..., None] * self.samples[rule.output])
        return curves


class Monotone(unittest.TestCase):
    """Every rule of the stall says 'the same or faster' when the air gets hotter or damper."""

    def lines(self, c, name):
        """The exact outputs along one input, for each value of the other."""
        hot, damp = [F(i, 2) for i in range(30, 91)], [F(5 * i, 2) for i in range(41)]
        if name == "temperature":
            return [[fan(c, t, h) for t in hot] for h in damp]
        return [[fan(c, t, h) for h in damp] for t in hot]

    def worst(self, c, name) -> F:
        return max(a - b for line in self.lines(c, name) for a, b in pairwise(line))

    def test_the_rules_never_ask_for_less(self):
        order = [item.name for item in STALL.output.sets]
        for c in (STALL, SPLIT, EVEN):
            table = {}
            heats, damps = (v.sets for v in c.inputs)
            for heat, damp in product(heats, damps):
                middle = {"temperature": heat.corners[2], "humidity": damp.corners[2]}
                (one,) = [f for f in infer(c, middle).firings if f.strength > 0]
                table[heat.name, damp.name] = order.index(one.rule.output)
            for (a, b), speed in table.items():
                for (d, e), other in table.items():
                    if [s.name for s in heats].index(a) <= [s.name for s in heats].index(d) and [
                        s.name for s in damps
                    ].index(b) <= [s.name for s in damps].index(e):
                        self.assertLessEqual(speed, other)

    def test_the_fan_never_slows_when_it_gets_hotter(self):
        for c in (STALL, SPLIT, EVEN):
            self.assertLessEqual(self.worst(c, "temperature"), 0)

    def test_with_an_even_table_it_never_slows_when_it_gets_damper_either(self):
        self.assertLessEqual(self.worst(EVEN, "humidity"), 0)

    def test_the_stall_slows_a_little_when_it_gets_damper(self):
        worst = self.worst(STALL, "humidity")
        self.assertGreater(worst, 0)
        self.assertLess(worst, F(1, 2))

    def test_the_same_table_with_a_rule_split_in_two_slows_more(self):
        # 27.25 °C is 19/24 warm and 5/24 hot. At 40 % the two rules for slow hold to 1/2 each, so slow is
        # cut at 1/2; at 50 % one of them holds to 19/24, and the curve leans to the slow side.
        before, after = fan(SPLIT, F("27.25"), 40), fan(SPLIT, F("27.25"), 50)
        self.assertAlmostEqual(float(before), 41.927, places=3)
        self.assertAlmostEqual(float(after), 39.034, places=3)
        # 'not sticky' holds to 1 at both, so slow stays at 19/24 and almost nothing is lost.
        self.assertEqual(fan(STALL, F("27.25"), 50), after)
        self.assertLess(abs(fan(STALL, F("27.25"), 40) - after), F(1, 2))

    def test_small_steps_alone_are_not_enough_and_the_product_is(self):
        # The measurements of the concept note: the largest fall of any input, with the minimum everywhere,
        # and with the product for 'and' and to scale the output sets.
        rows = ("still still slow", "still slow brisk", "slow brisk fast")
        words = [(h, d, s) for h, row in zip(("cool", "warm", "hot"), rows, strict=True)
                 for d, s in zip(("dry", "pleasant", "sticky"), row.split(), strict=True)]  # fmt: skip
        rules = [
            Rule(And((Is("temperature", h), Is("humidity", d))), speed) for h, d, speed in words
        ]
        small = replace(EVEN, rules=tuple(rules))
        for c, cut, scaled in (
            (small, 2.26, 0),
            (STALL, 0.42, 0),
            (SPLIT, 2.89, 3.74),
            (EVEN, 0, 0),
        ):
            for grid, expected in ((Grid(c), cut), (Scaled(c), scaled)):
                axes, values = surface(grid, {"temperature": 241, "humidity": 241})
                worst = max(largest_fall(axes, values, name).size for name in axes)
                self.assertAlmostEqual(worst, expected, delta=0.005)

    def test_the_search_for_the_largest_fall_is_the_plain_one(self):
        rng = np.random.default_rng(147)
        axes = {"a": np.arange(5.0), "b": np.arange(7.0)}
        for _ in range(200):
            values = rng.integers(0, 10, (5, 7)).astype(float)
            values[rng.random((5, 7)) < 0.1] = np.nan
            pairs = [
                (values[i, j] - values[i, k])
                for i in range(5)
                for j in range(7)
                for k in range(j, 7)
                if np.isfinite(values[i, j] - values[i, k])
            ]
            move = largest_fall(axes, values, "b")
            self.assertEqual(move.size, max(pairs))
            if move.size:
                row = int(move.at["a"])
                self.assertEqual(values[row, int(move.at["b"])], move.before)
                self.assertEqual(values[row, int(move.until)], move.after)
                self.assertLess(move.at["b"], move.until)
            self.assertEqual(largest_rise(axes, -values, "b").size, move.size)

    def test_the_surface_is_made_of_the_single_readings(self):
        axes, values = surface(Grid(STALL), {"temperature": 7, "humidity": 9})
        for (i, heat), (j, damp) in product(*(enumerate(axes[k]) for k in axes)):
            one = infer(STALL, {"temperature": heat, "humidity": damp}).output
            self.assertAlmostEqual(values[i, j], one, places=9)


class Sampling(unittest.TestCase):
    def test_the_error_falls_with_the_square_of_the_step(self):
        # At 15 °C and 0 % the curve is one right triangle over 0..25, and every number of points here puts
        # one on its corner, so the error of the trapezoidal rule is exactly proportional to the square.
        result = infer(STALL, {"temperature": 15, "humidity": 0})
        rows = sampling_errors(result, (21, 41, 81, 161))
        for (_, one, _), (_, two, _) in pairwise(rows):
            self.assertAlmostEqual(one / two, 4, places=6)

    def test_the_plain_sums_lose_half_a_step_there(self):
        # A sum without half weights at 0 counts the high end of the triangle twice over half a step.
        result = infer(STALL, {"temperature": 15, "humidity": 0})
        for _, trapezoidal, plain in sampling_errors(result, (21, 201, 2001)):
            self.assertLess(abs(trapezoidal), abs(plain))
            self.assertLess(plain, 0)


class Rules(unittest.TestCase):
    def test_the_gap_of_the_cat_is_found_exactly(self):
        self.assertEqual(uncovered(CAT), [{"distance": (90, 110, True, True)}])
        for distance, fires in (
            (F(8999, 100), True),
            (90, False),
            (110, False),
            (F(11001, 100), True),
        ):
            self.assertEqual(not infer(CAT, {"distance": distance}).by_default, fires)

    def test_the_stalls_are_covered(self):
        for c in (STALL, SPLIT, EVEN):
            self.assertEqual(check(c), [])

    def test_a_gap_in_two_inputs(self):
        text = """input x from 0 to 10
a is triangle 0 0 4
b is triangle 2 10 10
input y from 0 to 10
c is trapezoid 0 0 5 5
d is trapezoid 5 5 10 10
output z from 0 to 1
e is triangle 0 1 1
f is triangle 0 0 1
rule if x is a and y is c then z is e
rule if y is c and x is a then z is f
rule if x is b then z is e
rule if x is a and x is b then z is e
"""
        c = parse_controller(text)
        # x is at most 2, so b is zero, and y is above 5, so c is zero.
        self.assertEqual(uncovered(c), [{"x": (0, 2, True, True), "y": (5, 10, False, True)}])
        self.assertEqual(describe(uncovered(c)[0]), "x from 0 to 2 and y above 5 up to 10")
        texts = [finding.text for finding in check(c)]
        self.assertTrue(any("says e where this one says f" in t for t in texts), texts)
        self.assertTrue(any("asks x to be two things at once" in t for t in texts), texts)
        self.assertTrue(any("no rule uses 'y is d'" in t for t in texts), texts)
        self.assertEqual(sum(finding.serious for finding in check(c)), 1)


class Stall(unittest.TestCase):
    def test_without_sources_the_air_becomes_the_one_of_the_street(self):
        run = stall.simulate(stall.fixed(100), temperature=40, humidity=90, minutes=240)
        # From 17:20 on there is no pot, and the sun is almost gone.
        self.assertAlmostEqual(run.temperature[-1], stall.street_temperature(239.5), delta=0.2)
        self.assertAlmostEqual(run.humidity[-1], stall.STREET_HUMIDITY, delta=0.01)

    def test_the_balance_of_a_fixed_fan_by_hand(self):
        # With a pot on and the fan at 60 %, k = 0.05 + 0.25 * 0.6 = 0.2, and the humidity settles at
        # 50 + 2.4 / 0.2 = 62.
        run = stall.simulate(stall.fixed(60))
        self.assertAlmostEqual(run.humidity[run.minutes == 119.5].item(), 62, delta=0.02)

    def test_a_shorter_step_gives_the_same_afternoon(self):
        one = stall.simulate(stall.fixed(60), step=0.5)
        two = stall.simulate(stall.fixed(60), step=0.125)
        np.testing.assert_allclose(one.temperature, two.temperature[::4], atol=2e-3)

    def test_the_thermostat_waits_between_its_two_temperatures(self):
        control = stall.thermostat()
        self.assertEqual(
            [control(t, 50) for t in (29, 30, 29, 28.1, 28, 29, 31)], [0, 100, 100, 100, 0, 0, 100]
        )

    def test_the_numbers_of_an_afternoon_by_hand(self):
        run = stall.Afternoon(
            np.array([0, 0.5, 1]),
            np.array([30, 33, 34]),
            np.array([50, 70, 60]),
            np.array([0, 100, 50]),
        )
        self.assertEqual(run.time(run.temperature >= stall.MELTS), 1)
        self.assertEqual(run.travel, 150)
        self.assertAlmostEqual(run.energy, (0 + 1 + 1 / 8) / 3 * 100)

    def test_what_the_fuzzy_fan_does_better_and_worse(self):
        fuzzy = stall.simulate(stall.fuzzy_control(Grid(STALL)))
        switch = stall.simulate(stall.thermostat())
        self.assertLess(fuzzy.energy, switch.energy / 2)
        self.assertEqual(fuzzy.time(fuzzy.fan >= stall.WINDY), 0)
        self.assertLess(fuzzy.temperature.max(), stall.MELTS)
        self.assertGreater(fuzzy.temperature.max(), switch.temperature.max())
        self.assertTrue(math.isfinite(fuzzy.energy))


if __name__ == "__main__":
    unittest.main()
