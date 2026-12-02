"""The merges: a case worked out by hand, the ties, and the two trainings against each other."""

import random
import unittest

from bpe.corpus import load_sample
from bpe.pieces import count_pieces
from bpe.tokenizer import Tokenizer
from bpe.train import Merge, count_pairs, merge_pair, train, train_naive

P, A, T, O, SPACE = b"pato "
BOTH = (train, train_naive)


class ByHand(unittest.TestCase):
    """'papa pata pato' has the pieces 'papa', ' pata' and ' pato'."""

    pieces = count_pieces(["papa pata pato"])

    def test_the_pairs_before_any_merge(self) -> None:
        """p+a twice in 'papa', once in ' pata' and once in ' pato'; a+t and space+p in the last two."""
        expected = {
            (P, A): 4,
            (SPACE, P): 2,
            (A, T): 2,
            (A, P): 1,
            (T, A): 1,
            (T, O): 1,
        }
        self.assertEqual(count_pairs(list(self.pieces.items())), expected)

    def test_the_three_merges(self) -> None:
        """'pa' (4 times); then ' pa' and 'pa'+t are both seen twice and ' pa' has the lower left id; then ' pat'."""
        expected = [Merge(P, A, 4), Merge(SPACE, 256, 2), Merge(257, T, 2)]
        for training in BOTH:
            self.assertEqual(training(self.pieces, 10), expected)

    def test_it_stops_at_the_number_asked_or_when_no_pair_is_frequent_enough(
        self,
    ) -> None:
        for training in BOTH:
            self.assertEqual(len(training(self.pieces, 2)), 2)
            self.assertEqual(len(training(self.pieces, 10, min_count=3)), 1)
            self.assertEqual(training({}, 10), [])
            self.assertEqual(training({b"a": 9}, 10), [])
            # With a lowest count of 1, 'papa', ' pata' and ' pato' end up as one token each.
            self.assertEqual(len(training(self.pieces, 99, min_count=1)), 6)


class Rules(unittest.TestCase):
    def test_a_run_is_merged_from_left_to_right(self) -> None:
        self.assertEqual(merge_pair([1, 1, 1], (1, 1), 9), [9, 1])
        self.assertEqual(merge_pair([1, 1, 1, 1, 2, 1], (1, 1), 9), [9, 9, 2, 1])

    def test_a_tie_goes_to_the_lowest_left_id_and_then_to_the_lowest_right_id(
        self,
    ) -> None:
        for training in BOTH:
            self.assertEqual(
                training({b"ca": 5, b"bz": 5, b"by": 5}, 1), [Merge(98, 121, 5)]
            )

    def test_a_tie_follows_the_order_given_to_the_bytes(self) -> None:
        """With the bytes numbered backwards, 'ca' wins over 'bz' and 'by'."""
        backwards = list(reversed(range(256)))
        merges = train({b"ca": 5, b"bz": 5, b"by": 5}, 1, byte_order=backwards)
        self.assertEqual(merges, [Merge(99, 97, 5)])

    def test_wrong_arguments_are_refused(self) -> None:
        for training in BOTH:
            with self.assertRaises(ValueError):
                training({}, -1)
            with self.assertRaises(ValueError):
                training({}, 1, min_count=0)
        with self.assertRaises(ValueError):
            train({}, 1, byte_order=[0] * 256)


class TwoTrainings(unittest.TestCase):
    def test_they_agree_on_the_sample_text_until_no_pair_is_left(self) -> None:
        pieces = count_pieces(load_sample().train)
        merges = train(pieces, 10_000)
        self.assertEqual(merges, train_naive(pieces, 10_000))
        self.assertLess(len(merges), 10_000)

    def test_they_agree_on_random_pieces_and_never_make_a_string_twice(self) -> None:
        """1,500 small corpora of one to four letters, where ties and runs of one letter are common."""
        generator = random.Random(119)
        for _ in range(1500):
            letters = "abcé"[: generator.randint(1, 4)]
            pieces = {
                "".join(
                    generator.choices(letters, k=generator.randint(1, 14))
                ).encode(): (generator.randint(1, 5))
                for _ in range(generator.randint(1, 8))
            }
            merges = train(pieces, 40, min_count=1)
            self.assertEqual(merges, train_naive(pieces, 40, min_count=1))
            Tokenizer(merges)  # which refuses a repeated token
            counts = [merge.count for merge in merges]
            self.assertEqual(counts, sorted(counts, reverse=True))


if __name__ == "__main__":
    unittest.main()
