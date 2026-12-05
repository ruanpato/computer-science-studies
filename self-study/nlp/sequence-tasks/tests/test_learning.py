"""What each small model learns, what it loses without positions, and the same scores from a transformer of PyTorch."""

import unittest

import torch
from support import small_model
from torch import nn

from seqtasks.demo import THRESHOLDS
from seqtasks.models import Recurrent, accuracy, answer, right
from seqtasks.tasks import SMALL, sample


def inside(name: str, kind: str = "learned") -> float:
    """The mean accuracy on test examples of the lengths of the training."""
    task = SMALL[name]
    found = accuracy(small_model(name, kind), task, range(task.train[0], task.train[1] + 1))  # fmt: skip
    return sum(found) / len(found)


class AccuracyTest(unittest.TestCase):
    def test_each_task_is_learned_at_a_small_size(self):
        for name, least in THRESHOLDS.items():
            with self.subTest(task=name):
                self.assertGreaterEqual(inside(name), least)

    def test_without_positions_the_longest_words_are_not_reversed(self):
        """The short ones are: each position sees one letter more than the one before, which says something about its place."""
        task = SMALL["reverse"]
        longest = range(task.train[1], task.train[1] + 1)
        (blind,), (sighted,) = (
            accuracy(small_model("reverse", kind), task, longest)
            for kind in ("none", "learned")
        )
        self.assertLess(blind, sighted - 0.2)

    def test_a_length_that_was_never_seen_is_not_answered(self):
        for name, task in SMALL.items():
            with self.subTest(task=name):
                found = accuracy(small_model(name), task, range(task.longer, task.longer + 1))  # fmt: skip
                self.assertLess(found[0], 0.5)

    def test_one_pass_says_what_writing_symbol_by_symbol_says(self):
        """Also for a model that makes mistakes, which is the one without positions."""
        task = SMALL["reverse"]
        for kind in ("learned", "none"):
            model, length = small_model("reverse", kind), 4
            found = right(model, task, length, 60, seed=1)
            rows = sample(task, length, 60, torch.Generator().manual_seed(1004), True)
            for row, expected in zip(rows.tolist(), found.tolist(), strict=True):
                start = row.index(task.asks) + 1
                written = answer(model, task, row[:start], len(row))
                self.assertEqual(written == row[start:], expected)


class LibraryTest(unittest.TestCase):
    def test_a_transformer_of_pytorch_with_the_same_weights_gives_the_same_scores(self):
        """nn.TransformerEncoderLayer with a causal mask is a decoder-only block. Its attention has biases, set to zero here,
        and one matrix for the queries, the keys and the values."""
        task = SMALL["add"]
        model = small_model("add")
        c = model.config
        x = sample(task, 2, 50, torch.Generator().manual_seed(0), testing=True)[:, :-1]
        mask = nn.Transformer.generate_square_subsequent_mask(x.shape[1])
        with torch.no_grad():
            state = model.embedding(x) + model.position[: x.shape[1]]
            for block in model.blocks:
                layer = nn.TransformerEncoderLayer(
                    *(c.width, c.heads, 4 * c.width, 0.0, "gelu"),
                    batch_first=True,
                    norm_first=True,
                )
                ours = block.attention
                joined = torch.cat([part.weight for part in (ours.query, ours.key, ours.value)])  # fmt: skip
                layer.self_attn.in_proj_weight.copy_(joined)
                layer.self_attn.in_proj_bias.zero_()
                layer.self_attn.out_proj.weight.copy_(ours.output.weight)
                layer.self_attn.out_proj.bias.zero_()
                for theirs, mine in (
                    (layer.linear1, block.feed_forward.widen),
                    (layer.linear2, block.feed_forward.narrow),
                ):
                    theirs.load_state_dict(mine.state_dict())
                for theirs, mine in (
                    (layer.norm1, block.attention_norm),
                    (layer.norm2, block.feed_forward_norm),
                ):
                    theirs.weight.copy_(mine.scale)
                    theirs.bias.copy_(mine.shift)
                state = layer.eval()(state, src_mask=mask, is_causal=True)
            scores = nn.functional.linear(model.norm(state), model.embedding.weight)
            torch.testing.assert_close(scores, model(x), atol=1e-3, rtol=1e-4)


class RecurrentTest(unittest.TestCase):
    def test_it_reads_in_order_and_does_not_look_ahead(self):
        model = Recurrent(8, 16, 2).eval().requires_grad_(False)
        ids = torch.randint(8, (1, 10), generator=torch.Generator().manual_seed(0))
        other = ids.clone()
        other[0, 6] = (other[0, 6] + 1) % 8
        change = (model(ids) - model(other)).abs().amax(dim=-1)[0]
        self.assertLess(float(change[:6].max()), 1e-6)
        self.assertGreater(float(change[6:].min()), 1e-6)


if __name__ == "__main__":
    unittest.main()
