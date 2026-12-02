"""The comparison with the library tokenizers 0.23.3, saved by reference/run_tokenizers.py.

The library is not in the image. The tests compute the merges of this work again and hold them against the file.
"""

import unittest

from bpe.corpus import FETCH, available, load_sample, load_treebank
from bpe.pieces import count_pieces
from bpe.reference import (
    SAMPLE_MERGES,
    TREEBANK_MERGES,
    compare,
    digest,
    load_reference,
    merge_lines,
    random_lines,
    token_lines,
)
from bpe.tokenizer import Tokenizer
from bpe.train import train

SAVED = load_reference()
ORDER = SAVED["byte_order"]


class Reference(unittest.TestCase):
    def test_the_merges_of_the_sample_text_are_equal_one_by_one(self) -> None:
        """With the ties decided in the order of the library, the 313 merges and the test tokens are the same."""
        sample = load_sample()
        pieces = count_pieces(sample.train)
        tokenizer = Tokenizer(train(pieces, SAMPLE_MERGES, byte_order=ORDER))
        self.assertEqual(merge_lines(tokenizer), SAVED["sample"]["merge_lines"])
        self.assertEqual(
            token_lines(tokenizer, sample.test), SAVED["sample"]["test_lines"]
        )

    def test_the_merges_of_500_random_corpora_are_equal(self) -> None:
        """Corpora of few letters, where most steps are ties and runs of one letter overlap."""
        self.assertEqual(digest(random_lines(ORDER)), SAVED["random_sha256"])

    def test_the_order_of_the_bytes_is_the_only_difference_on_the_sample_text(
        self,
    ) -> None:
        """In its own order, this work shares 275 of the 313 merges and needs one token more."""
        row = compare(load_sample(), SAMPLE_MERGES, SAVED["sample"], ORDER)
        self.assertEqual(row[1:], (313, True, 275, 216, 217))

    @unittest.skipUnless(available(), f"the corpus was not fetched: {FETCH}")
    def test_the_merges_of_the_treebank_are_equal(self) -> None:
        """7,935 merges and the tokens of 1,167 test sentences; in its own order, 7,932 merges are shared."""
        row = compare(load_treebank(), TREEBANK_MERGES, SAVED["treebank"], ORDER)
        self.assertEqual(row[1:], (7935, True, 7932, 35301, 35301))


if __name__ == "__main__":
    unittest.main()
