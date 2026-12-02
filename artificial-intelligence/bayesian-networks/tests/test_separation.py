"""Conditional independence: the arrows against the definition, and against the numbers."""

import unittest
from itertools import pairwise

import numpy as np
from helpers import random_network

from bayesnet import library
from bayesnet.cli import dependence
from bayesnet.network import NetworkError
from bayesnet.separation import closed_by, connected, draw, separated, trails


class Separation(unittest.TestCase):
    def test_the_three_shapes(self) -> None:
        """A chain and a fork close when their middle is observed. A collider opens, and so it does when only something
        below it is."""
        cat = library.load("cat")
        self.assertFalse(separated(cat, "Crash", "Breakfast", ["Walk"]))
        self.assertTrue(separated(cat, "Rug", "Memo", ["Crash"]))  # fork
        self.assertFalse(separated(cat, "Rug", "Memo", []))
        alarm = library.load("alarm")
        self.assertTrue(separated(alarm, "Burglary", "JohnCalls", ["Alarm"]))  # chain
        self.assertFalse(separated(alarm, "Burglary", "JohnCalls", []))
        self.assertTrue(separated(alarm, "Burglary", "Earthquake", []))  # collider
        for seen in ("Alarm", "JohnCalls", "MaryCalls"):
            self.assertFalse(separated(alarm, "Burglary", "Earthquake", [seen]))

    def test_the_fast_search_is_the_definition(self) -> None:
        """On 150 random networks with random observations, two variables are connected exactly when some trail between
        them has no closed variable."""
        rng = np.random.default_rng(7)
        both = [0, 0]
        for k in range(150):
            network = random_network(rng, 7)
            names = [str(name) for name in rng.permutation(network.names)]
            start, given = names[0], names[1 : 1 + k % 4]
            found = connected(network, start, given)
            for other in names[1 + k % 4 :]:
                paths = trails(network, start, other)
                is_open = any(not closed_by(network, p, given) for p in paths)
                self.assertEqual(other in found, is_open)
                both[is_open] += 1
                if is_open:
                    trail = found[other]
                    self.assertIn(trail, paths)
                    self.assertEqual(closed_by(network, trail, given), "")
        self.assertGreater(min(both), 50)

    def test_the_arrows_and_the_numbers(self) -> None:
        """Separated variables are independent to rounding. With random tables, connected ones are not."""
        rng = np.random.default_rng(8)
        for k in range(60):
            network = random_network(rng, 6)
            names = [str(name) for name in rng.permutation(network.names)]
            given = names[2 : 2 + k % 3]
            gap = dependence(network, names[0], names[1], given)
            if separated(network, names[0], names[1], given):
                self.assertEqual(gap, 0)
            else:
                self.assertGreater(gap, 1e-9)

    def test_numbers_can_hide_a_dependence(self) -> None:
        """The switches of the lamp are connected given the moth. With fair switches, one alone says nothing about the
        lamp, and the arrow is still there."""
        from bayesnet.network import Network, Variable

        lamp = library.load("lamp")
        coin = np.array([0.5, 0.5])
        fair = [
            Variable(v.name, v.states, v.parents, v.table if v.parents else coin)
            for v in lamp.variables
        ]
        fair_lamp = Network("fair", fair)
        self.assertFalse(separated(fair_lamp, "Upstairs", "Lamp", []))
        self.assertEqual(dependence(fair_lamp, "Upstairs", "Lamp", []), 0)

    def test_a_trail_is_drawn_with_its_arrows(self) -> None:
        cat = library.load("cat")
        paths = trails(cat, "Mood", "Mug")
        self.assertIn("Mood <- Breakfast <- Day -> Mug", [draw(cat, p) for p in paths])
        for path in paths:
            for one, other in pairwise(path):
                self.assertTrue(one in cat[other].parents or other in cat[one].parents)

    def test_unknown_names(self) -> None:
        with self.assertRaisesRegex(NetworkError, "no variable 'Dog'"):
            separated(library.load("cat"), "Mood", "Dog", [])


if __name__ == "__main__":
    unittest.main()
