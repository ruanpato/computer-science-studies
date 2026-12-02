"""Random walks on a grid: the exact probabilities against every path, and the simulation against both."""

import math
import unittest
from itertools import product

import numpy as np

from markov.compare import mean, proportion
from markov.walks import (
    first_return_probabilities,
    origin_probabilities,
    simulate,
    trajectory,
)


class Exact(unittest.TestCase):
    def test_against_every_path(self) -> None:
        """Every walk of 8 steps on a line, 6 on a plane and 6 in space: at the origin, and for the first time."""
        for dimension, steps in ((1, 8), (2, 6), (3, 6)):
            at_origin = np.zeros(steps // 2 + 1)
            first = np.zeros(steps // 2 + 1)
            at_origin[0] = 1
            moves = [
                tuple(sign * (axis == k) for k in range(dimension))
                for axis in range(dimension)
                for sign in (1, -1)
            ]
            weight = 1 / len(moves) ** steps
            for path in product(moves, repeat=steps):
                place = (0,) * dimension
                back = False
                for step, move in enumerate(path, 1):
                    place = tuple(a + b for a, b in zip(place, move, strict=True))
                    if not any(place):
                        at_origin[step // 2] += weight
                        first[step // 2] += 0 if back else weight
                        back = True
            found = origin_probabilities(dimension, steps // 2)
            np.testing.assert_allclose(found, at_origin, atol=1e-12)
            returns = first_return_probabilities(found)
            np.testing.assert_allclose(returns, first, atol=1e-12)

    def test_the_line_has_a_closed_form(self) -> None:
        """In one dimension, no return by step 2k is as likely as being at the origin at step 2k."""
        at_origin = origin_probabilities(1, 400)
        back = first_return_probabilities(at_origin).cumsum()
        np.testing.assert_allclose(1 - back, at_origin, atol=1e-12)

    def test_in_space_a_third_of_the_walks_return(self) -> None:
        """The visits to the origin in space add up to a finite number, and the probability of ever coming back is
        1 - 1 / sum(u). The terms go like 2 (3 / (4 pi k))^(3/2), which gives the rest of the sum, and the integral of
        Watson gives the exact sum with Gamma functions."""
        terms = 2000
        rest = 4 * (3 / (4 * math.pi)) ** 1.5 / math.sqrt(terms + 0.5)
        total = origin_probabilities(3, terms).sum() + rest
        gammas = math.prod(math.gamma(k / 24) for k in (1, 5, 7, 11))
        watson = math.sqrt(6) / (32 * math.pi**3) * gammas
        self.assertAlmostEqual(total, watson, places=5)
        self.assertAlmostEqual(1 - 1 / watson, 0.340537, places=6)

    def test_other_dimensions_are_refused(self) -> None:
        with self.assertRaisesRegex(ValueError, "1, 2 or 3 dimensions, not 4"):
            origin_probabilities(4, 3)


class Simulated(unittest.TestCase):
    def test_returns_agree_with_the_exact_probabilities(self) -> None:
        """10,000 walks of 400 steps in each dimension, with a fixed seed, within 4.5 standard errors."""
        rng = np.random.default_rng(2026)
        for dimension in (1, 2, 3):
            at_origin = origin_probabilities(dimension, 200)
            back = first_return_probabilities(at_origin).cumsum()
            first, returns = simulate(dimension, 400, 10_000, rng)
            for step in (2, 20, 400):
                seen = (first > 0) & (first <= step)
                exact = float(back[step // 2])
                self.assertTrue(proportion("back", exact, seen).agrees)
            expected = float(at_origin[1:].sum())
            self.assertTrue(mean("returns", expected, returns).agrees)
            self.assertTrue((first % 2 == 0).all())

    def test_a_trajectory_moves_one_step_at_a_time(self) -> None:
        places = trajectory(3, 500, np.random.default_rng(1))
        self.assertEqual(places.shape, (501, 3))
        self.assertFalse(places[0].any())
        self.assertTrue((np.abs(np.diff(places, axis=0)).sum(axis=1) == 1).all())


if __name__ == "__main__":
    unittest.main()
