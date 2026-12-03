"""The alignment and the word error rate, on pairs worked out by hand and on random sequences."""

import itertools
import math
import random
import unittest
from functools import cache

from recognition import wer
from recognition.wer import Counts, compare


class HandMadePairs(unittest.TestCase):
    """Each row gives the hits, substitutions, deletions and insertions counted on paper."""

    PAIRS = (
        ("o gato comeu o queijo", "o gato comeu o queijo", (5, 0, 0, 0), 0.0),
        ("o gato comeu o queijo", "o pato comeu o queijo", (4, 1, 0, 0), 0.2),
        ("o gato comeu o queijo", "gato comeu queijo", (3, 0, 2, 0), 0.4),
        ("o gato comeu o queijo", "o gato já comeu todo o queijo", (5, 0, 0, 2), 0.4),
        (
            "a capivara atrasou o ônibus",
            "capivara atrasou um ônibus",
            (3, 1, 1, 0),
            0.4,
        ),
        # Two substitutions would cost the same; the alignment that keeps "b" is preferred.
        ("a b", "b c", (1, 0, 1, 1), 1.0),
        ("sim", "não", (0, 1, 0, 0), 1.0),
    )

    def test_the_counts_and_the_rate_of_each_pair(self) -> None:
        for reference, hypothesis, counts, rate in self.PAIRS:
            with self.subTest(reference=reference, hypothesis=hypothesis):
                found = compare(reference, hypothesis)
                self.assertEqual(found, Counts(*counts))
                self.assertAlmostEqual(found.rate, rate)

    def test_an_empty_transcript_deletes_every_word(self) -> None:
        """A recogniser that hears nothing has a rate of 100%."""
        self.assertEqual(compare("dona zuleica chegou", ""), Counts(0, 0, 3, 0))
        self.assertEqual(compare("dona zuleica chegou", "").rate, 1.0)

    def test_an_empty_reference_has_no_finite_rate(self) -> None:
        """Words written over silence are insertions with nothing to divide by."""
        self.assertEqual(compare("", "").rate, 0.0)
        self.assertEqual(compare("", "obrigado por assistir"), Counts(0, 0, 0, 3))
        self.assertEqual(compare("", "obrigado por assistir").rate, math.inf)

    def test_the_rate_can_pass_100_percent(self) -> None:
        """One word said and four written: three insertions and a substitution over one word, 400%."""
        found = compare("alô", "a loja de louças")
        self.assertEqual(found, Counts(0, 1, 0, 3))
        self.assertEqual(found.rate, 4.0)

    def test_the_rate_of_a_collection_weighs_by_words(self) -> None:
        """One error in one word and none in nine is 1/10, not the mean of 100% and 0%."""
        parts = [
            compare("alô", "olá"),
            compare("a b c d e f g h i", "a b c d e f g h i"),
        ]
        self.assertAlmostEqual(wer.total(parts).rate, 0.1)
        self.assertEqual(wer.total([]), Counts())

    def test_the_alignment_is_shown_in_columns(self) -> None:
        steps = wer.align(
            ["a", "capivara", "atrasou", "o", "ônibus"],
            ["capivara", "atrasou", "um", "ônibus", "hoje"],
        )
        self.assertEqual(
            wer.show(steps),
            [
                "ref: a capivara atrasou o  ônibus *",
                "hyp: * capivara atrasou um ônibus hoje",
                "     D                  S         I",
            ],
        )


def recursive_distance(a: tuple[str, ...], b: tuple[str, ...]) -> int:
    """The edit distance from its definition, without the table."""

    @cache
    def distance(i: int, j: int) -> int:
        if i == 0 or j == 0:
            return i + j
        return min(
            distance(i - 1, j) + 1,
            distance(i, j - 1) + 1,
            distance(i - 1, j - 1) + (a[i - 1] != b[j - 1]),
        )

    return distance(len(a), len(b))


class Properties(unittest.TestCase):
    def setUp(self) -> None:
        source = random.Random(120)
        self.pairs = [
            tuple(tuple(source.choices("abcd", k=source.randrange(9))) for _ in "rh")
            for _ in range(400)
        ]

    def test_the_total_is_the_edit_distance(self) -> None:
        for a, b in self.pairs:
            self.assertEqual(
                wer.count(wer.align(a, b)).errors, recursive_distance(a, b)
            )

    def test_the_steps_spell_both_sequences(self) -> None:
        """Dropping the empty cells of each row of the alignment gives the two sequences back."""
        for a, b in self.pairs:
            steps = wer.align(a, b)
            self.assertEqual(tuple(s.reference for s in steps if s.reference), a)
            self.assertEqual(tuple(s.hypothesis for s in steps if s.hypothesis), b)
            for step in steps:
                self.assertEqual(
                    step.kind == wer.HIT, step.reference == step.hypothesis
                )

    def test_swapping_the_texts_swaps_deletions_and_insertions(self) -> None:
        for a, b in self.pairs:
            there, back = wer.count(wer.align(a, b)), wer.count(wer.align(b, a))
            self.assertEqual(
                (there.hits, there.substitutions, there.deletions, there.insertions),
                (back.hits, back.substitutions, back.insertions, back.deletions),
            )

    def test_no_alignment_of_the_same_cost_has_more_hits(self) -> None:
        """Checked against every alignment of short sequences, listed one by one."""

        def alignments(a: tuple[str, ...], b: tuple[str, ...]):
            for k in range(min(len(a), len(b)) + 1):
                for rows in itertools.combinations(range(len(a)), k):
                    for columns in itertools.combinations(range(len(b)), k):
                        hits = sum(
                            a[i] == b[j] for i, j in zip(rows, columns, strict=True)
                        )
                        yield len(a) + len(b) - k - hits, hits

        for a, b in self.pairs:
            if len(a) > 5 or len(b) > 5:
                continue
            found = wer.count(wer.align(a, b))
            best = min((edits, -hits) for edits, hits in alignments(a, b))
            self.assertEqual((found.errors, -found.hits), best)


class Reference(unittest.TestCase):
    def test_the_totals_are_those_of_jiwer(self) -> None:
        """The number of errors of each random pair is the one jiwer, a reference library, counts."""
        try:
            import jiwer
        except ImportError:
            self.skipTest("jiwer is not installed")
        source = random.Random(121)
        for _ in range(300):
            a = " ".join(source.choices("abcde", k=source.randrange(1, 12)))
            b = " ".join(source.choices("abcde", k=source.randrange(12)))
            theirs = jiwer.process_words(a, b)
            mine = compare(a, b)
            self.assertEqual(
                mine.errors, theirs.substitutions + theirs.deletions + theirs.insertions
            )
            self.assertAlmostEqual(mine.rate, theirs.wer)


if __name__ == "__main__":
    unittest.main()
