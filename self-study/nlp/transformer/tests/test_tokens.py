"""The two kinds of tokens, the invented text, and a model that goes to a file and comes back."""

import math
import sys
import tempfile
import unittest
from itertools import product
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from transformer import village
from transformer.generation import generate
from transformer.model import Config, Transformer
from transformer.storage import load, save
from transformer.tokens import KINDS, learn, loads, visible
from transformer.training import Run

TRAIN, VALIDATION, TEST = village.bulletins()


class TokensTest(unittest.TestCase):
    def test_a_text_comes_back_and_the_end_is_not_text(self):
        for kind in KINDS:
            tokens = learn(kind, TRAIN, 300)
            for text in TEST:
                ids = tokens.encode(text)
                self.assertLess(max(ids), tokens.size)
                self.assertNotIn(tokens.end_of_text, ids)
                self.assertEqual(tokens.decode([*ids, tokens.end_of_text]), text)
                self.assertEqual(loads(kind, tokens.dumps()).encode(text), ids)

    def test_a_character_that_the_training_text_lacks_has_an_id_of_its_own(self):
        tokens = learn("characters", ["pato\n"], 0)
        self.assertEqual(tokens.size, 5 + 2)
        self.assertEqual(tokens.encode("xp"), [tokens.unknown, tokens.ids["p"]])
        self.assertEqual(tokens.decode(tokens.encode("oxp")), "o�p")
        self.assertEqual(loads("characters", tokens.dumps()).ids, tokens.ids)

    def test_a_token_on_one_line(self):
        tokens = learn("characters", ["a \n"], 0)
        shown = [visible(tokens, i) for i in (*tokens.encode("a \n"), tokens.end_of_text)]  # fmt: skip
        self.assertEqual(shown, ["a", "␣", "↵", "■"])

    def test_a_vocabulary_that_cannot_exist_is_refused(self):
        for kind, size in (("subwords", 256), ("syllables", 300)):
            with self.assertRaises(ValueError):
                learn(kind, TRAIN, size)


class VillageTest(unittest.TestCase):
    def test_the_parts_have_every_bulletin_once(self):
        every = [*TRAIN, *VALIDATION, *TEST]
        self.assertEqual(len(every), 8 * 8 * 6 * 4)
        self.assertEqual(
            set(every),
            {village.bulletin(*draws) for draws in product(*village.DRAWS)},
        )
        self.assertEqual((len(VALIDATION), len(TEST)), (100, 100))

    def test_the_surprise_is_that_of_one_bulletin_among_all(self):
        self.assertAlmostEqual(village.surprise(), math.log(len(TRAIN) + 200))


class StorageTest(unittest.TestCase):
    def test_a_model_comes_back_from_its_file(self):
        with tempfile.TemporaryDirectory() as folder:
            for kind in KINDS:
                tokens = learn(kind, TRAIN[:50], 300)
                model = Transformer(Config(tokens.size, 16, 8, 2, 1), seed=4)
                run = Run([(10, 2.0, 1.5), (20, 1.0, math.nan)], 3.5, 10)
                path = Path(folder) / "new" / f"{kind}.pt"
                save(path, model, tokens, run)
                again, tokens_again, run_again = load(path)
                self.assertEqual(again.config, model.config)
                self.assertEqual(tokens_again.encode(TEST[0]), tokens.encode(TEST[0]))
                self.assertEqual(run_again.best, 10)
                self.assertEqual(run_again.curve[0], (10, 2.0, 1.5))
                ids = torch.tensor([tokens.encode(TEST[0])[:16]])
                torch.testing.assert_close(again(ids), model(ids))
                self.assertEqual(
                    list(generate(again, [1], 20)), list(generate(model, [1], 20))
                )


if __name__ == "__main__":
    unittest.main()
