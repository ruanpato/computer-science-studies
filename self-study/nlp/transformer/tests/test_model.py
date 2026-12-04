"""The transformer: its parts against the library, its gradients, its mask and its cache."""

import math
import sys
import unittest
from pathlib import Path

import torch
from torch import nn

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from transformer.model import (
    POSITIONS,
    Config,
    LayerNorm,
    Transformer,
    attend,
    causal_mask,
    next_token_loss,
    sinusoids,
)


def small(positions: str = "learned", layers: int = 2, seed: int = 0) -> Transformer:
    """A model with double precision, where an error of 1e-10 is not rounding."""
    config = Config(11, 12, 16, 4, layers, positions=positions)
    return Transformer(config, seed).double().eval()


def some_ids(rows: int = 2, columns: int = 12, seed: int = 0) -> torch.Tensor:
    generator = torch.Generator().manual_seed(seed)
    return torch.randint(11, (rows, columns), generator=generator)


class PartsTest(unittest.TestCase):
    def test_layer_normalisation_is_that_of_the_library(self):
        own, library = LayerNorm(8).double(), nn.LayerNorm(8).double()
        with torch.no_grad():
            own.scale.copy_(torch.arange(1.0, 9.0))
            own.shift.copy_(torch.arange(8.0))
            library.weight.copy_(own.scale)
            library.bias.copy_(own.shift)
        x = 5 + 3 * torch.randn(4, 6, 8, dtype=torch.double)
        torch.testing.assert_close(own(x), library(x))

    def test_the_model_is_the_one_of_the_library_layers(self):
        """The same weights in nn.TransformerEncoderLayer, which is a decoder block when it has a causal mask."""
        model = small()
        c = model.config
        ids = some_ids()
        x = model.embedding(ids) + model.position
        for block in model.blocks:
            layer = nn.TransformerEncoderLayer(
                *(c.width, c.heads, 4 * c.width),
                dropout=0.0,
                activation="gelu",
                batch_first=True,
                norm_first=True,
                dtype=torch.double,
            ).eval()
            own = block.attention
            values = {
                "self_attn.in_proj_weight": torch.cat(
                    [own.query.weight, own.key.weight, own.value.weight]
                ),
                "self_attn.in_proj_bias": torch.zeros(3 * c.width),
                "self_attn.out_proj.weight": own.output.weight,
                "self_attn.out_proj.bias": torch.zeros(c.width),
                "linear1.weight": block.feed_forward.widen.weight,
                "linear1.bias": block.feed_forward.widen.bias,
                "linear2.weight": block.feed_forward.narrow.weight,
                "linear2.bias": block.feed_forward.narrow.bias,
                "norm1.weight": block.attention_norm.scale,
                "norm1.bias": block.attention_norm.shift,
                "norm2.weight": block.feed_forward_norm.scale,
                "norm2.bias": block.feed_forward_norm.shift,
            }
            layer.load_state_dict({name: v.detach() for name, v in values.items()})
            x = layer(x, src_mask=~causal_mask(c.context))
        norm = nn.LayerNorm(c.width, dtype=torch.double)
        norm.load_state_dict(
            {"weight": model.norm.scale.detach(), "bias": model.norm.shift.detach()}
        )
        expected = norm(x) @ model.embedding.weight.T
        torch.testing.assert_close(model(ids), expected)

    def test_the_sinusoids_by_their_formula(self):
        table = sinusoids(6, 8)
        for place in range(6):
            for i in range(4):
                angle = place / 10_000 ** (2 * i / 8)
                self.assertAlmostEqual(float(table[place, 2 * i]), math.sin(angle), 5)
                self.assertAlmostEqual(
                    float(table[place, 2 * i + 1]), math.cos(angle), 5
                )

    def test_the_number_of_parameters_by_hand(self):
        v, t, d, layers = 11, 12, 16, 2
        block = 4 * d * d + (4 * d * d + 4 * d) + (4 * d * d + d) + 2 * 2 * d
        self.assertEqual(
            small().parameters_count, v * d + t * d + layers * block + 2 * d
        )
        self.assertEqual(small("none").parameters_count, v * d + layers * block + 2 * d)

    def test_a_new_model_knows_nothing(self):
        loss = next_token_loss(small()(some_ids()), some_ids(seed=1))
        self.assertAlmostEqual(loss.item(), math.log(11), delta=0.15)

    def test_the_seed_gives_the_weights_and_leaves_the_random_state_alone(self):
        torch.manual_seed(5)
        expected = torch.rand(3)
        torch.manual_seed(5)
        first, second, other = small(), small(), small(seed=1)
        torch.testing.assert_close(torch.rand(3), expected)
        torch.testing.assert_close(first.position, second.position)
        self.assertFalse(torch.equal(first.position, other.position))

    def test_sizes_that_make_no_model_are_refused(self):
        for config in (
            lambda: Config(11, 12, 15, 4),
            lambda: Config(11, 0),
            lambda: Config(11, 12, positions="roman"),
        ):
            with self.assertRaises(ValueError):
                config()
        with self.assertRaisesRegex(ValueError, "13 positions do not fit"):
            small()(some_ids(columns=13))


class GradientTest(unittest.TestCase):
    def test_the_gradient_of_attention_against_finite_differences(self):
        torch.manual_seed(1)
        tensors = [
            torch.randn(2, 4, 3, dtype=torch.double, requires_grad=True)
            for _ in range(3)
        ]
        self.assertTrue(
            torch.autograd.gradcheck(
                lambda q, k, v: attend(q, k, v, causal_mask(4))[0], tensors
            )
        )

    def test_the_gradient_of_every_kind_of_weight_of_the_model(self):
        """Three numbers of each tensor are moved by a little, and the loss moves as the gradient says."""
        model = small()
        ids, targets = some_ids(), some_ids(seed=1)
        next_token_loss(model(ids), targets).backward()
        step = 1e-5
        generator = torch.Generator().manual_seed(2)
        for name, weight in model.named_parameters():
            flat, gradient = weight.data.view(-1), weight.grad.view(-1)
            for i in torch.randint(len(flat), (3,), generator=generator).tolist():
                kept, losses = float(flat[i]), []
                for move in (step, -step):
                    flat[i] = kept + move
                    with torch.no_grad():
                        losses.append(float(next_token_loss(model(ids), targets)))
                flat[i] = kept
                slope = (losses[0] - losses[1]) / (2 * step)
                self.assertAlmostEqual(slope, float(gradient[i]), delta=1e-8, msg=name)


class MaskTest(unittest.TestCase):
    def test_a_later_token_never_changes_an_earlier_output(self):
        for positions in POSITIONS:
            model, ids = small(positions), some_ids(1)
            with torch.no_grad():
                before = model(ids)
                for place in range(12):
                    other = ids.clone()
                    other[0, place] = (other[0, place] + 1) % 11
                    after = model(other)
                    torch.testing.assert_close(
                        after[0, :place], before[0, :place], rtol=0, atol=1e-12
                    )
                    self.assertFalse(
                        torch.allclose(after[0, place:], before[0, place:])
                    )

    def test_the_outputs_do_not_depend_on_the_tokens_that_come_after(self):
        """The scores of a text are those of its beginnings: one pass trains on every position."""
        model, ids = small(), some_ids(1)
        with torch.no_grad():
            whole = model(ids)
            for t in range(1, 13):
                torch.testing.assert_close(model(ids[:, :t]), whole[:, :t])

    def test_without_positions_one_layer_sees_a_bag(self):
        """The last position gives the same scores for any order of the tokens before it, and positions end that."""
        ids = torch.tensor([[1, 2, 3, 4, 5]])
        swapped = torch.tensor([[4, 2, 1, 3, 5]])
        with torch.no_grad():
            for positions in POSITIONS:
                model = small(positions, layers=1)
                same = torch.allclose(model(ids)[0, -1], model(swapped)[0, -1])
                self.assertEqual(same, positions == "none")


class CacheTest(unittest.TestCase):
    def test_the_cache_gives_the_scores_of_the_whole_text(self):
        for positions in POSITIONS:
            model, ids = small(positions), some_ids()
            with torch.no_grad():
                whole, maps, _ = model.run(ids)
                for cuts in ([12], [5, 7], [1] * 12, [3, 1, 8]):
                    caches, at, scores = None, 0, []
                    for size in cuts:
                        part, weights, caches = model.run(
                            ids[:, at : at + size], caches
                        )
                        torch.testing.assert_close(
                            weights[1], maps[1][:, :, at : at + size, : at + size]
                        )
                        scores.append(part)
                        at += size
                    torch.testing.assert_close(torch.cat(scores, dim=1), whole)

    def test_the_attention_maps_share_one_hundred_per_cent_with_the_past(self):
        model = Transformer(Config(11, 12, 16, 4, 2, dropout=0.5)).train()
        maps = model.attention_maps(some_ids())
        self.assertEqual(maps.shape, (2, 2, 4, 12, 12))
        torch.testing.assert_close(maps.sum(-1), torch.ones(2, 2, 4, 12))
        self.assertEqual(float(maps.triu(1).max()), 0)
        self.assertTrue(model.training)


if __name__ == "__main__":
    unittest.main()
