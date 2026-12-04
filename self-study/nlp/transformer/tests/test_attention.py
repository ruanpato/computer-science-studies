"""Attention in NumPy and in PyTorch: by hand, against a slow loop and against the library."""

import math
import sys
import unittest
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from transformer import attention as by_hand
from transformer.model import Config, SelfAttention, attend, causal_mask


class NumPyTest(unittest.TestCase):
    def setUp(self):
        self.random = np.random.default_rng(160)

    def test_softmax_is_a_distribution_even_with_huge_scores(self):
        weights = by_hand.softmax(np.array([[0.0, math.log(3)], [1e4, 1e4 - 800]]))
        np.testing.assert_allclose(weights, [[0.25, 0.75], [1, 0]], atol=1e-12)

    def test_attention_is_the_double_loop_of_its_definition(self):
        query, key = self.random.normal(size=(2, 5, 4))
        value = self.random.normal(size=(5, 3))
        mixed, _ = by_hand.attention(query, key, value, by_hand.causal_mask(5))
        for i in range(5):
            scores = [math.exp(query[i] @ key[j] / 2) for j in range(i + 1)]
            mean = sum(s * value[j] for j, s in enumerate(scores)) / sum(scores)
            np.testing.assert_allclose(mixed[i], mean)

    def test_a_masked_place_has_no_weight_and_no_effect(self):
        query, key, value = self.random.normal(size=(3, 6, 4))
        mask = by_hand.causal_mask(6)
        mixed, weights = by_hand.attention(query, key, value, mask)
        self.assertTrue((weights[~mask] == 0).all())
        np.testing.assert_allclose(weights.sum(axis=-1), 1)
        key[4:], value[4:] = 1e3, -1e3
        changed, _ = by_hand.attention(query, key, value, mask)
        np.testing.assert_array_equal(changed[:4], mixed[:4])

    def test_the_division_keeps_the_scores_at_the_same_size(self):
        """Products of vectors with d independent numbers of variance 1 have variance d, and variance 1 after it."""
        for d in (4, 64, 1024):
            query, key = self.random.normal(size=(2, 20_000, d))
            products = (query * key).sum(axis=1)
            self.assertAlmostEqual(products.var() / d, 1, delta=0.1)

    def test_splitting_into_heads_and_joining_gives_the_same_numbers(self):
        x = self.random.normal(size=(2, 5, 12))
        heads = by_hand.split_heads(x, 3)
        self.assertEqual(heads.shape, (2, 3, 5, 4))
        np.testing.assert_array_equal(heads[1, 2, 4], x[1, 4, 8:])
        np.testing.assert_array_equal(by_hand.join_heads(heads), x)


class LibraryTest(unittest.TestCase):
    def setUp(self):
        self.random = np.random.default_rng(161)

    def test_numpy_and_pytorch_agree_with_scaled_dot_product_attention(self):
        for masked in (False, True):
            query, key, value = self.random.normal(size=(3, 2, 3, 7, 8))
            mask = by_hand.causal_mask(7) if masked else None
            tensors = [torch.from_numpy(x) for x in (query, key, value)]
            library = F.scaled_dot_product_attention(*tensors, is_causal=masked)
            mixed, weights = by_hand.attention(query, key, value, mask)
            np.testing.assert_allclose(mixed, library.numpy(), atol=1e-12)
            torch_mixed, torch_weights = attend(
                *tensors, causal_mask(7) if masked else None
            )
            np.testing.assert_allclose(torch_mixed.numpy(), library, atol=1e-12)
            np.testing.assert_allclose(torch_weights.numpy(), weights, atol=1e-12)

    def test_the_heads_of_numpy_and_of_the_model_agree_with_the_library(self):
        """The same matrices in the NumPy function, in SelfAttention and in nn.MultiheadAttention."""
        t, width, heads = 9, 12, 3
        own = SelfAttention(Config(5, t, width, heads)).double()
        library = nn.MultiheadAttention(width, heads, bias=False, batch_first=True)
        library.double()
        matrices = [own.query, own.key, own.value]
        with torch.no_grad():
            library.in_proj_weight.copy_(torch.cat([m.weight for m in matrices]))
            library.out_proj.weight.copy_(own.output.weight)
        x = torch.from_numpy(self.random.normal(size=(2, t, width)))
        with torch.no_grad():
            mixed, weights, _ = own(x)
            expected, expected_weights = library(
                x, x, x, attn_mask=~causal_mask(t), average_attn_weights=False
            )
            numpy_mixed, numpy_weights = by_hand.multi_head(
                x.numpy(),
                *(m.weight.numpy().T for m in (*matrices, own.output)),
                heads,
                by_hand.causal_mask(t),
            )
        np.testing.assert_allclose(mixed, expected, atol=1e-12)
        np.testing.assert_allclose(weights, expected_weights, atol=1e-12)
        np.testing.assert_allclose(numpy_mixed, expected, atol=1e-12)
        np.testing.assert_allclose(numpy_weights, expected_weights, atol=1e-12)


if __name__ == "__main__":
    unittest.main()
