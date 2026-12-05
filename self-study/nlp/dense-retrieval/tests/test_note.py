"""Every number worked out in the concept note self-study/notes/dense-retrieval.md."""

import math
import unittest

import numpy as np
import torch
from support import village

from dense.cli import passages
from dense.fusion import reciprocal_ranks, scaled, weighted
from dense.qwen import RmsNorm, rotated
from dense.search import Exact


class NoteTest(unittest.TestCase):
    def near(self, found, wanted, places: int = 3) -> None:
        for a, b in zip(found, wanted, strict=True):
            self.assertAlmostEqual(float(a), b, places=places)

    def test_the_workshop_has_no_word_of_the_query(self):
        engine = village()
        self.assertEqual(passages(engine, "terms", 3)("alicate enferrujado"), [])
        found = passages(engine, "idf", 1)("alicate enferrujado")
        self.assertIn("conserta furadeira e serrote", found[0].text)

    def test_three_cosines(self):
        rows = np.array([[1, 0], [0, 1], [0.8, 0.6]])
        found = Exact(rows).search(np.array([0.6, 0.8]), 3)
        self.assertEqual([i for i, _ in found], [2, 1, 0])
        self.near([score for _, score in found], (0.96, 0.8, 0.6))

    def test_the_loss_of_one_question_among_three_passages(self):
        powers = np.exp(np.array([0.8, 0.5, 0.2]) / 0.1)
        right = powers[0] / powers.sum()
        self.near([right, -math.log(right)], (0.950, 0.051))
        self.assertAlmostEqual(right, 1 / (1 + math.exp(-3) + math.exp(-6)))

    def test_the_comparisons_of_the_groups(self):
        self.assertEqual(128 + 8 / 128 * 16_000, 1_128)
        self.assertAlmostEqual(1_128 / 16_000, 0.07, places=3)

    def test_four_passages_joined_in_two_ways(self):
        terms, cosines = np.array([12, 8, 2, 0.0]), np.array([0.7, 0.5, 0.9, 0.6])
        places = [np.argsort(-scores).tolist() for scores in (terms, cosines)]
        self.assertEqual(places, [[0, 1, 2, 3], [2, 0, 3, 1]])
        self.near(reciprocal_ranks(places, 4), (0.0325, 0.0318, 0.0323, 0.0315), 4)
        self.near(scaled(terms), (1, 0.667, 0.167, 0))
        self.near(scaled(cosines), (0.5, 0, 1, 0.25))
        self.near(weighted(terms, cosines, 0.5), (0.75, 0.333, 0.583, 0.125))

    def test_a_rotation_depends_on_the_distance(self):
        def turned(place: int) -> torch.Tensor:
            angle = torch.full((2,), place * math.pi / 4)
            return rotated(torch.tensor([1.0, 0.0]), angle.cos(), angle.sin())

        for a, b in ((4, 1), (10, 7)):
            self.assertAlmostEqual(float(turned(a) @ turned(b)), -0.707, places=3)

    def test_the_norm_without_the_mean(self):
        self.assertAlmostEqual(math.sqrt(50 / 4), 3.536, places=3)
        with torch.no_grad():
            found = RmsNorm(4, 1e-6)(torch.tensor([1.0, 2.0, 3.0, 6.0]))
        self.near(found, (0.283, 0.566, 0.849, 1.697))


if __name__ == "__main__":
    unittest.main()
