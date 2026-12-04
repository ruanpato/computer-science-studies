"""Every number of the worked examples of self-study/notes/attention-and-transformers.md."""

import math
import sys
import unittest
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from transformer import attention as by_hand
from transformer.evaluation import Score
from transformer.generation import distribution
from transformer.model import Config, LayerNorm, Transformer, attend


class NoteTest(unittest.TestCase):
    def test_one_query_and_three_positions(self):
        query = np.array([[1.0, 0.0]])
        key = np.array([[2.0, 0.0], [0.0, 2.0], [1.0, 1.0]])
        value = np.array([[10.0], [20.0], [30.0]])
        products = (key @ query[0]).tolist()
        self.assertEqual(products, [2, 0, 1])
        scores = np.array(products) / math.sqrt(2)
        np.testing.assert_allclose(scores, [1.414, 0, 0.707], atol=5e-4)
        np.testing.assert_allclose(np.exp(scores), [4.113, 1, 2.028], atol=5e-4)
        self.assertAlmostEqual(np.exp(scores).sum(), 7.141, places=3)
        mixed, weights = by_hand.attention(query, key, value)
        np.testing.assert_allclose(weights[0], [0.576, 0.140, 0.284], atol=5e-4)
        self.assertAlmostEqual(mixed[0, 0], 17.08, places=2)

    def test_the_gradient_of_a_weight(self):
        scores = torch.tensor([2.0, 0.0, 1.0]) / math.sqrt(2)
        jacobian = torch.autograd.functional.jacobian(
            lambda s: torch.softmax(s, 0), scores
        )
        weights = torch.softmax(scores, 0)
        by_formula = torch.diag(weights) - torch.outer(weights, weights)
        torch.testing.assert_close(jacobian, by_formula)
        self.assertAlmostEqual(float(jacobian[0, 0]), 0.244, places=3)

    def test_the_mask_on_three_positions(self):
        scores = torch.tensor(
            [[1, 9, 9], [0, math.log(3), 9], [0, 0, math.log(2)]], dtype=torch.double
        )
        mask = torch.ones(3, 3, dtype=torch.bool).tril()
        # With keys of one number equal to a unit matrix, the scores are the queries.
        unit = torch.eye(3, dtype=torch.double)
        _, weights = attend(scores * math.sqrt(3), unit, unit, mask)
        expected = [[1, 0, 0], [0.25, 0.75, 0], [0.25, 0.25, 0.5]]
        torch.testing.assert_close(weights, torch.tensor(expected, dtype=torch.double))

    def test_one_layer_without_positions_does_not_see_the_order(self):
        words = {
            word: i for i, word in enumerate(["o", "gato", "viu", "pato", "ontem"])
        }
        model = Transformer(Config(5, 6, 8, 2, 1, positions="none")).double()
        ends = [
            model(torch.tensor([[words[word] for word in text.split()]]))[0, -1]
            for text in ("o gato viu o pato ontem", "o pato viu o gato ontem")
        ]
        torch.testing.assert_close(*ends)

    def test_layer_normalisation_of_four_numbers(self):
        found = LayerNorm(4, epsilon=0.0)(torch.tensor([1.0, 2.0, 3.0, 6.0]))
        np.testing.assert_allclose(
            found.detach(), [-1.069, -0.535, 0, 1.604], atol=5e-4
        )

    def test_the_parameters_of_the_table(self):
        v, t, d, layers = 2048, 128, 192, 4
        parts = [v * d, t * d, 4 * d * d, 8 * d * d + 5 * d, 4 * d, 2 * d]
        self.assertEqual(parts, [393216, 24576, 147456, 295872, 768, 384])
        total = sum(parts[:2]) + layers * sum(parts[2:5]) + parts[5]
        model = Transformer(Config(v, t, d, 6, layers))
        self.assertEqual((total, model.parameters_count), (2194560, 2194560))

    def test_the_first_loss_and_the_bits_per_character(self):
        self.assertAlmostEqual(math.log(2048), 7.62, places=2)
        found = Score(nats=3.5 * 100, tokens=100, characters=300)
        self.assertAlmostEqual(found.bits_per_character, 1.68, places=2)

    def test_temperature_and_top_k_on_four_scores(self):
        scores = torch.tensor([2.0, 1.0, 0.0, -1.0])
        for chances, expected in (
            (distribution(scores), [0.644, 0.237, 0.087, 0.032]),
            (distribution(scores, 0.5), [0.865, 0.117, 0.016, 0.002]),
            (distribution(scores, top_k=2), [0.731, 0.269, 0, 0]),
        ):
            np.testing.assert_allclose(chances, expected, atol=5e-4)


if __name__ == "__main__":
    unittest.main()
