"""The numbers of the README on the Bosque treebank, which need its two files."""

import unittest

from bpe.corpus import FETCH, available, load_treebank
from bpe.evaluate import by_size, by_unit
from bpe.pieces import count_pieces
from bpe.storage import dumps, loads
from bpe.tokenizer import Tokenizer
from bpe.train import train


@unittest.skipUnless(available(), f"the corpus was not fetched: {FETCH}")
class Treebank(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.parts = load_treebank()
        cls.tokenizer = Tokenizer(train(count_pieces(cls.parts.train), 8192 - 257))

    def test_tokens_per_word_by_vocabulary_size(self) -> None:
        rows = by_size(
            self.tokenizer, [257, 512, 1024, 2048, 4096, 8192], self.parts.test
        )
        self.assertEqual(
            [(row.size, row.tokens, round(row.per_word, 3)) for row in rows],
            [
                (257, 139020, 6.298),
                (512, 67957, 3.079),
                (1024, 54617, 2.474),
                (2048, 46092, 2.088),
                (4096, 39894, 1.807),
                (8192, 35301, 1.599),
            ],
        )

    def test_the_other_units(self) -> None:
        """Characters, tokens and words, with the share of the test text that training never showed."""
        rows = by_unit(
            self.tokenizer.first(4096 - 257), self.parts.train, self.parts.test
        )
        self.assertEqual(
            [(row.vocabulary, row.tokens, round(row.unseen, 4)) for row in rows],
            [
                (256, 139020, 0),
                (114, 134491, 0),
                (4096, 39894, 0),
                (32791, 22072, 0.1727),
            ],
        )

    def test_every_sentence_comes_back_after_saving_and_loading(self) -> None:
        tokenizer = loads(dumps(self.tokenizer))
        for text in self.parts.test:
            ids = tokenizer.encode(text)
            self.assertEqual(ids, self.tokenizer.encode(text))
            self.assertEqual(tokenizer.decode(ids, "strict"), text)


if __name__ == "__main__":
    unittest.main()
