"""Perplexity and bits per character: the windows against a slow loop, and the n-grams of the other work."""

import math
import sys
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from transformer import village
from transformer.evaluation import Ngrams, Score, score, stream, surprises
from transformer.model import Config, Transformer
from transformer.tokens import learn

from ngram.evaluate import perplexity  # isort: skip


class SurpriseTest(unittest.TestCase):
    def test_each_token_is_measured_once_with_at_least_half_a_context(self):
        """Against one pass per token, from the start of the window that the token is measured in."""
        for context in (1, 2, 7, 8):
            model = Transformer(Config(9, context, 8, 2, 1)).double().eval()
            half = max(1, context // 2)
            for length in (2, 3, 8, 9, 10, 13, 25, 40):
                generator = torch.Generator().manual_seed(length)
                ids = torch.randint(9, (length,), generator=generator)
                found = surprises(model, ids, batch=3)
                self.assertEqual(len(found), length - 1)
                for place in range(1, length):
                    options = []
                    for start in range(max(0, place - context), place):
                        seen = place - start
                        if start and seen < context - half + 1:
                            continue
                        with torch.no_grad():
                            row = model(ids[None, start:place])[0, -1]
                        options.append(-float(torch.log_softmax(row, 0)[ids[place]]))
                    gap = min(abs(float(found[place - 1]) - x) for x in options)
                    self.assertLess(gap, 1e-5, (context, length, place))

    def test_the_units_of_a_score(self):
        found = Score(nats=20 * math.log(8), tokens=20, characters=60)
        self.assertAlmostEqual(found.perplexity, 8)
        self.assertAlmostEqual(found.bits_per_character, 1)

    def test_the_stream_has_an_end_before_and_after_each_text(self):
        tokens = learn("characters", ["pato", "topa"], 0)
        end = tokens.end_of_text
        self.assertEqual(
            stream(tokens, ["pa", "to"]).tolist(),
            [end, *tokens.encode("pa"), end, *tokens.encode("to"), end],
        )


class NgramTest(unittest.TestCase):
    def setUp(self):
        train, _, test = village.bulletins()
        self.train, self.test = train[:150], test[:10]

    def test_the_perplexity_is_that_of_the_other_work(self):
        for kind in ("characters", "subwords"):
            tokens = learn(kind, self.train, 300)
            ngrams = Ngrams(tokens, self.train, 3)
            found = ngrams.score(self.test)
            sentences = [ngrams.names(text) for text in self.test]
            self.assertAlmostEqual(
                found.perplexity, perplexity(ngrams.model, sentences), places=9
            )

    def test_both_models_share_the_same_tokens_and_characters(self):
        tokens = learn("subwords", self.train, 300)
        model = Transformer(Config(tokens.size, 32, 16, 2, 1))
        ngrams = Ngrams(tokens, self.train, 2)
        one, other = score(model, tokens, self.test), ngrams.score(self.test)
        self.assertEqual(one.tokens, other.tokens)
        self.assertEqual(one.characters, other.characters)
        self.assertEqual(one.characters, sum(len(t) + 1 for t in self.test))
        # Every id has a probability, also those that the training text never shows alone.
        chances = ngrams.model.distribution([str(tokens.encode("pato")[0])])
        self.assertEqual(len(chances), tokens.size)
        self.assertAlmostEqual(chances.sum(), 1)
        self.assertGreater(chances.min(), 0)

    def test_the_discount_chosen_is_the_best_on_the_validation_text(self):
        tokens = learn("subwords", self.train, 300)
        ngrams = Ngrams(tokens, self.train, 3)
        ngrams.choose_discount(self.test, (0.5, 0.9))
        chosen = ngrams.score(self.test).nats
        for value in (0.5, 0.9):
            ngrams.choose_discount(self.test, (value,))
            self.assertLessEqual(chosen, ngrams.score(self.test).nats)


if __name__ == "__main__":
    unittest.main()
