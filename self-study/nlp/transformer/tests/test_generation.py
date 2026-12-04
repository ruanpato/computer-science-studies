"""Text from a model: the cache, the window that moves, temperature and top-k."""

import sys
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from transformer.generation import distribution, generate, window_start
from transformer.model import POSITIONS, Config, Transformer

SCORES = torch.tensor([2.0, 1.0, 0.0, -1.0])


def small(positions: str = "learned") -> Transformer:
    """Larger weights than those of a new model, so that the choices are not all alike."""
    model = Transformer(Config(11, 12, 16, 4, 2, positions=positions)).double()
    with torch.no_grad():
        for weight in model.parameters():
            weight.mul_(4)
    return model


class CacheTest(unittest.TestCase):
    def test_the_text_is_the_same_with_and_without_the_cache(self):
        """Also when it grows to four times the context, and with each kind of positions."""
        for positions in POSITIONS:
            model = small(positions)
            for prompt in ([1], [3, 1, 4, 1, 5], list(range(11)) * 2):
                for temperature, top_k in ((0.0, None), (1.0, None), (0.8, 4)):
                    texts = [
                        list(
                            generate(
                                *(model, prompt, 48),
                                temperature=temperature,
                                top_k=top_k,
                                seed=7,
                                cache=cache,
                            )
                        )
                        for cache in (True, False)
                    ]
                    self.assertEqual(len(texts[0]), 48)
                    self.assertEqual(texts[0], texts[1])

    def test_the_cache_reads_each_token_once_until_the_window_moves(self):
        model, read = small(), []
        run = model.run
        model.run = lambda ids, caches=None: (read.append(ids.shape[1]), run(ids, caches))[1]  # fmt: skip
        list(generate(model, [1, 2, 3], 12))
        # 3 tokens, then one at a time up to the context of 12; with 13, the last 7 are read again.
        self.assertEqual(read, [3, *[1] * 9, 7, 1])

    def test_the_window_holds_half_a_context_or_more_and_moves_rarely(self):
        for context in (1, 2, 7, 12):
            starts = [window_start(length, context) for length in range(1, 60)]
            for length, start in enumerate(starts, 1):
                self.assertLessEqual(length - start, context)
                if start:
                    self.assertGreater(length - start, (context - 1) // 2)
            self.assertEqual(starts, sorted(starts))
            self.assertEqual(len(set(starts) - {0}), len(range(context, 59, max(1, context // 2))))  # fmt: skip


class DrawTest(unittest.TestCase):
    def test_temperature_by_hand(self):
        powers = torch.exp(SCORES)
        torch.testing.assert_close(distribution(SCORES), powers / powers.sum())
        squares = powers**2
        torch.testing.assert_close(distribution(SCORES, 0.5), squares / squares.sum())
        self.assertEqual(distribution(SCORES, 0).tolist(), [1, 0, 0, 0])

    def test_top_k_shares_the_chances_among_k_tokens(self):
        chances = distribution(SCORES, top_k=2)
        self.assertEqual(chances[2:].tolist(), [0, 0])
        self.assertAlmostEqual(float(chances[0] / chances[1]), float(torch.e), places=5)
        ties = distribution(torch.zeros(9), top_k=4)
        self.assertEqual(sorted(ties.tolist()), [0.0] * 5 + [0.25] * 4)
        torch.testing.assert_close(distribution(SCORES, top_k=99), distribution(SCORES))

    def test_the_first_token_follows_the_distribution(self):
        """The frequencies of 3,000 texts of one token, with fixed seeds, beside the probabilities."""
        model = small()
        with torch.no_grad():
            chances = distribution(model(torch.tensor([[5]]))[0, -1], 0.9, 6)
        counts = torch.zeros(11, dtype=torch.double)
        for seed in range(3000):
            counts[next(generate(model, [5], 1, 0.9, 6, seed))] += 1
        self.assertLess(float((counts / 3000 - chances).abs().max()), 0.035)

    def test_the_text_ends_at_the_stop_and_at_the_count(self):
        model = small()
        whole = list(generate(model, [1], 30, seed=3))
        self.assertEqual(whole, list(generate(model, [1], 30, seed=3)))
        stop = whole[10]
        self.assertEqual(
            list(generate(model, [1], 30, seed=3, stop=stop)),
            whole[: whole.index(stop)],
        )

    def test_impossible_requests_are_refused(self):
        for ask in (
            lambda: distribution(SCORES, -1),
            lambda: distribution(SCORES, top_k=0),
            lambda: next(generate(small(), [], 3)),
        ):
            with self.assertRaises(ValueError):
                ask()


if __name__ == "__main__":
    unittest.main()
