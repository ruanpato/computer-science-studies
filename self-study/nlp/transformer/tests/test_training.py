"""The training loop: the rate, the batches, the loss that falls, and the weights that are kept."""

import math
import sys
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from transformer.model import Config, Transformer, next_token_loss
from transformer.training import Settings, fit, optimiser, rate_at, windows

SETTINGS = Settings(steps=60, batch=8, rate=1e-2, warmup=5, every=20, threads=2)


def counting(generator: torch.Generator) -> tuple[torch.Tensor, torch.Tensor]:
    """Rows that count up modulo 7 from a random start: the next token is the last one plus 1."""
    starts = torch.randint(7, (8, 1), generator=generator)
    rows = (starts + torch.arange(9)) % 7
    return rows[:, :-1], rows[:, 1:]


def repeating(generator: torch.Generator) -> tuple[torch.Tensor, torch.Tensor]:
    """Rows with five random tokens and the same five again. Only the second time can be predicted."""
    word = torch.randint(8, (32, 5), generator=generator)
    rows = torch.cat((word, word), dim=1)
    targets = rows[:, 1:].clone()
    targets[:, :4] = -100
    return rows[:, :-1], targets


def fresh() -> Transformer:
    return Transformer(Config(7, 8, 16, 2, 1))


class FitTest(unittest.TestCase):
    def test_the_loss_falls_with_a_fixed_seed_and_the_rule_is_learned(self):
        model = fresh()
        run = fit(model, counting, SETTINGS)
        self.assertEqual([step for step, _, _ in run.curve], [20, 40, 60])
        self.assertLess(run.curve[-1][1], 0.1 * math.log(7))
        ids, targets = counting(torch.Generator().manual_seed(9))
        self.assertTrue(torch.equal(model(ids).argmax(-1), targets))

    def test_positions_of_either_kind_are_used_to_repeat_what_was_seen(self):
        """Chance is ln 8 = 2.08, and the same model without positions stays above 1.1 after these steps."""
        for positions in ("learned", "sinusoidal"):
            with self.subTest(positions=positions):
                model = Transformer(Config(8, 9, 32, 4, 2, positions=positions))
                settings = Settings(300, 32, 5e-3, every=50, threads=2)
                run = fit(model, repeating, settings)
                self.assertLess(run.curve[-1][1], 1.1)

    def test_the_same_seed_repeats_the_training_and_another_does_not(self):
        runs = [
            fit(fresh(), counting, Settings(20, batch=8, every=10, seed=s, threads=1))
            for s in (3, 3, 4)
        ]
        for a, b in zip(runs[0].curve, runs[1].curve, strict=True):
            self.assertAlmostEqual(a[1], b[1], places=5)
        self.assertNotAlmostEqual(runs[0].curve[0][1], runs[2].curve[0][1], places=5)

    def test_the_weights_kept_are_those_of_the_lowest_measure(self):
        """The measure says that the second of three points was the best, whatever the model learned."""
        answers = iter([3.0, 1.0, 2.0])
        states = []

        def measure(model: Transformer) -> float:
            states.append(model.embedding.weight.detach().clone())
            return next(answers)

        model = fresh()
        run = fit(model, counting, SETTINGS, measure)
        self.assertEqual(run.best, 40)
        self.assertTrue(torch.equal(model.embedding.weight, states[1]))
        self.assertFalse(torch.equal(states[1], states[2]))

    def test_a_target_of_minus_100_is_not_learned_from(self):
        scores = torch.randn(2, 3, 7)
        targets = torch.tensor([[-100, 4, 2], [-100, -100, 6]])
        losses = torch.log_softmax(scores, -1)
        expected = -(losses[0, 1, 4] + losses[0, 2, 2] + losses[1, 2, 6]) / 3
        torch.testing.assert_close(next_token_loss(scores, targets), expected)


class SettingsTest(unittest.TestCase):
    def test_the_rate_rises_and_then_falls_to_a_tenth(self):
        settings = Settings(steps=100, rate=1.0, warmup=10)
        rates = [rate_at(step, settings) for step in range(101)]
        self.assertAlmostEqual(rates[0], 0.1)
        self.assertAlmostEqual(rates[4], 0.5)
        self.assertEqual(rates[10], max(rates))
        self.assertAlmostEqual(rates[55], 0.55)
        self.assertAlmostEqual(rates[100], 0.1)
        self.assertEqual(rates[10:], sorted(rates[10:], reverse=True))

    def test_only_the_matrices_decay(self):
        model = fresh()
        matrices, others = optimiser(model, SETTINGS).param_groups
        self.assertEqual((matrices["weight_decay"], others["weight_decay"]), (0.01, 0))
        self.assertEqual(
            sum(weight.numel() for weight in matrices["params"] + others["params"]),
            model.parameters_count,
        )

    def test_a_window_and_its_targets_are_one_token_apart(self):
        stream = torch.arange(50)
        draw = windows(stream, 8, 100)
        ids, targets = draw(torch.Generator().manual_seed(0))
        self.assertTrue(torch.equal(ids + 1, targets))
        self.assertTrue(torch.equal(ids, ids[:, :1] + torch.arange(8)))
        self.assertEqual((int(ids.min()), int(targets.max())), (0, 49))
        with self.assertRaisesRegex(ValueError, "8 tokens, and a window needs 9"):
            windows(torch.arange(8), 8, 1)


if __name__ == "__main__":
    unittest.main()
