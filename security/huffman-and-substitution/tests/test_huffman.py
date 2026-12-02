"""Huffman codes: a word worked out by hand, the edge cases, and properties on random counts."""

import math
import random
import unittest
from collections import Counter
from itertools import combinations_with_replacement, pairwise

from coding.huffman import (
    Branch,
    Leaf,
    build_tree,
    canonical_codes,
    code_lengths,
    count_symbols,
    encoded_bits,
    entropy,
    is_prefix_free,
    tree_codes,
)


def codes_of(text: str) -> dict[str, str]:
    return {
        chr(s): c
        for s, c in tree_codes(build_tree(count_symbols(text.encode()))).items()
    }


def random_counts(source: random.Random) -> dict[int, int]:
    """Counts of one of four shapes, from even to very uneven."""
    n = source.randint(1, 256)
    symbols = source.sample(range(256), n)
    shape = source.choice(["even", "uniform", "heavy", "doubling"])
    if shape == "even":
        return dict.fromkeys(symbols, source.randint(1, 9))
    if shape == "uniform":
        return {s: source.randint(1, 1000) for s in symbols}
    if shape == "heavy":
        return {s: int(source.paretovariate(0.7)) for s in symbols}
    return {s: 2 ** (i % 40) for i, s in enumerate(symbols)}


class WorkedByHand(unittest.TestCase):
    """CAPIVARA: A 3 times, and C, I, P, R and V once; the note of the area follows the same steps."""

    def test_the_tree_joins_the_two_lightest_nodes_each_time(self):
        tree = build_tree(Counter(b"CAPIVARA"))
        ci = Branch(2, Leaf(1, ord("C")), Leaf(1, ord("I")))
        pr = Branch(2, Leaf(1, ord("P")), Leaf(1, ord("R")))
        vci = Branch(3, Leaf(1, ord("V")), ci)
        self.assertEqual(tree, Branch(8, vci, Branch(5, pr, Leaf(3, ord("A")))))

    def test_the_codes_are_the_paths_from_the_root(self):
        expected = {
            "V": "00",
            "C": "010",
            "I": "011",
            "P": "100",
            "R": "101",
            "A": "11",
        }
        self.assertEqual(codes_of("CAPIVARA"), expected)

    def test_the_canonical_code_counts_up_from_zeros(self):
        lengths = code_lengths(tree_codes(build_tree(Counter(b"CAPIVARA"))))
        expected = {
            "A": "00",
            "V": "01",
            "C": "100",
            "I": "101",
            "P": "110",
            "R": "111",
        }
        self.assertEqual(
            {chr(s): c for s, c in canonical_codes(lengths).items()}, expected
        )

    def test_the_word_takes_20_bits(self):
        counts = Counter(b"CAPIVARA")
        self.assertEqual(encoded_bits(counts, tree_codes(build_tree(counts))), 20)

    def test_powers_of_two_give_one_bit_more_to_each_rarer_symbol(self):
        self.assertEqual(
            codes_of("aaaabbcd"), {"a": "0", "b": "10", "c": "110", "d": "111"}
        )

    def test_the_entropy_of_powers_of_two_is_the_average_code(self):
        self.assertAlmostEqual(entropy(Counter(b"aaaabbcd")), 14 / 8)


class EdgeCases(unittest.TestCase):
    def test_no_symbol_has_no_tree_and_no_code(self):
        self.assertIsNone(build_tree({}))
        self.assertEqual(tree_codes(None), {})
        self.assertEqual(canonical_codes({}), {})
        self.assertEqual(entropy({}), 0)

    def test_a_single_symbol_gets_one_bit(self):
        self.assertEqual(codes_of("zzzz"), {"z": "0"})
        self.assertEqual(canonical_codes({122: 1}), {122: "0"})

    def test_a_count_of_zero_is_refused(self):
        with self.assertRaises(ValueError):
            build_tree({65: 3, 66: 0})

    def test_prefix_free_sees_a_code_that_begins_another(self):
        self.assertTrue(is_prefix_free(["0", "10", "11"]))
        self.assertFalse(is_prefix_free(["10", "0", "101"]))
        self.assertFalse(is_prefix_free(["0", "0"]))


def cheapest(weights: list[int]) -> int:
    """The least number of bits of a prefix code, trying every set of lengths that satisfies Kraft."""
    n = len(weights)
    heaviest_first = sorted(weights, reverse=True)
    return min(
        sum(w * length for w, length in zip(heaviest_first, lengths, strict=True))
        for lengths in combinations_with_replacement(range(1, n), n)
        if sum(2 ** (n - length) for length in lengths) <= 2**n
    )


class Properties(unittest.TestCase):
    def setUp(self):
        self.source = random.Random(91)

    def test_both_codes_are_prefix_free_and_complete_for_300_random_counts(self):
        for _ in range(300):
            counts = random_counts(self.source)
            codes = tree_codes(build_tree(counts))
            canonical = canonical_codes(code_lengths(codes))
            self.assertEqual(code_lengths(canonical), code_lengths(codes))
            for table in (codes, canonical):
                self.assertEqual(table.keys(), counts.keys())
                self.assertTrue(is_prefix_free(table.values()))
                if len(table) > 1:
                    longest = max(map(len, table.values()))
                    used = sum(2 ** (longest - len(c)) for c in table.values())
                    self.assertEqual(used, 2**longest)

    def test_the_average_code_is_between_the_entropy_and_one_bit_more(self):
        for _ in range(200):
            counts = random_counts(self.source)
            if len(counts) > 1:
                average = encoded_bits(counts, tree_codes(build_tree(counts))) / sum(
                    counts.values()
                )
                self.assertGreaterEqual(average, entropy(counts) - 1e-9)
                self.assertLess(average, entropy(counts) + 1)

    def test_a_more_frequent_symbol_never_has_a_longer_code(self):
        for _ in range(100):
            counts = random_counts(self.source)
            lengths = code_lengths(tree_codes(build_tree(counts)))
            ordered = sorted(counts, key=lambda s: (-counts[s], lengths[s]))
            for a, b in pairwise(ordered):
                self.assertLessEqual(lengths[a], lengths[b])

    def test_no_prefix_code_is_shorter_by_exhaustive_search_up_to_7_symbols(self):
        for _ in range(60):
            weights = [
                self.source.randint(1, 30) for _ in range(self.source.randint(2, 7))
            ]
            counts = dict(enumerate(weights))
            self.assertEqual(
                encoded_bits(counts, tree_codes(build_tree(counts))), cheapest(weights)
            )

    def test_the_order_of_the_counts_does_not_change_the_tree(self):
        counts = random_counts(self.source)
        shuffled = list(counts.items())
        self.source.shuffle(shuffled)
        self.assertEqual(build_tree(counts), build_tree(dict(shuffled)))

    def test_fibonacci_counts_give_the_deepest_tree(self):
        a, b, counts = 1, 1, {}
        for symbol in range(40):
            counts[symbol] = a
            a, b = b, a + b
        self.assertEqual(max(map(len, tree_codes(build_tree(counts)).values())), 39)

    def test_256_equal_counts_give_bytes_back(self):
        lengths = code_lengths(tree_codes(build_tree(dict.fromkeys(range(256), 5))))
        self.assertEqual(canonical_codes(lengths), {s: f"{s:08b}" for s in range(256)})
        self.assertEqual(entropy(dict.fromkeys(range(256), 5)), math.log2(256))


if __name__ == "__main__":
    unittest.main()
