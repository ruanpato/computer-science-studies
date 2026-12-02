"""Bigrams: the NPMI of a pair by hand and by NLTK, which pairs become one token, and how they are joined."""

import math
import unittest

from nltk.metrics import BigramAssocMeasures

from newstopics.documents import Document
from newstopics.phrases import Phrase, find_phrases, join, join_documents, npmi
from newstopics.synthetic import SAMPLE_LIMITS, two_subjects


def document(*parts: str) -> Document:
    return Document(1, "2031-01-06T09:30", tuple(tuple(p.split()) for p in parts))


class Npmi(unittest.TestCase):
    def test_by_hand(self) -> None:
        # 16 tokens, the pair twice, its words 2 and 4 times: PMI = log2(2 * 16 / 8) = 2, over log2(16 / 2) = 3.
        self.assertAlmostEqual(npmi(2, 2, 4, 16), 2 / 3)

    def test_the_ends_and_the_middle_of_the_scale(self) -> None:
        self.assertAlmostEqual(npmi(4, 4, 4, 64), 1.0)
        self.assertAlmostEqual(npmi(1, 4, 16, 64), 0.0)
        self.assertEqual(npmi(0, 4, 4, 64), -1.0)
        self.assertEqual(npmi(8, 8, 8, 8), 1.0)

    def test_the_pmi_under_it_is_the_one_of_nltk(self) -> None:
        for pair, first, second, total in ((3, 5, 9, 200), (20, 41, 33, 5000)):
            pmi = BigramAssocMeasures.pmi(pair, (first, second), total)
            self.assertAlmostEqual(
                npmi(pair, first, second, total) * math.log2(total / pair), pmi
            )


class FindPhrases(unittest.TestCase):
    def test_a_compound_is_found_and_a_chance_pair_is_not(self) -> None:
        text = "hot spring duck hot spring towel towel duck hot spring duck towel"
        found = find_phrases([document(text)], min_count=2, threshold=0.9)
        self.assertEqual(
            [(p.token, p.count) for p in found], [("hot_spring", 3)], found
        )
        self.assertAlmostEqual(found[0].npmi, 1.0)

    def test_the_minimum_count_is_included(self) -> None:
        documents = [document("hot spring")] * 3
        self.assertEqual(len(find_phrases(documents, 3, 0.1)), 1)
        self.assertEqual(find_phrases(documents, 4, 0.1), [])

    def test_no_pair_crosses_the_title_and_the_text(self) -> None:
        documents = [document("brass", "band")] * 5
        self.assertEqual(find_phrases(documents, 1, -1), [])

    def test_the_compounds_of_the_sample(self) -> None:
        limits = SAMPLE_LIMITS
        found = find_phrases(
            two_subjects()[0].documents, limits.phrase_count, limits.phrase_npmi
        )
        self.assertEqual(
            {p.token for p in found if p.npmi > 0.99},
            {"hot_spring", "cheese_wheel", "rubber_duck", "finish_line", "brass_band"},
        )


SCORES = {("hot", "spring"): 0.9, ("spring", "towel"): 0.6, ("towel", "rack"): 0.8}


class Join(unittest.TestCase):
    def test_the_stronger_of_two_overlapping_phrases_wins(self) -> None:
        self.assertEqual(
            join(["hot", "spring", "towel", "rack"], SCORES),
            ["hot_spring", "towel_rack"],
        )
        self.assertEqual(
            join(["spring", "towel", "rack"], SCORES), ["spring", "towel_rack"]
        )
        self.assertEqual(join(["a", "spring", "towel"], SCORES), ["a", "spring_towel"])

    def test_a_tie_goes_to_the_left(self) -> None:
        scores = {("a", "b"): 0.7, ("b", "c"): 0.7}
        self.assertEqual(join(["a", "b", "c"], scores), ["a_b", "c"])

    def test_joining_keeps_every_lemma_in_order(self) -> None:
        documents = two_subjects()[0].documents
        joined = join_documents(documents, find_phrases(documents, 10, 0.5))
        for before, after in zip(documents, joined, strict=True):
            self.assertEqual((before.key, before.date), (after.key, after.date))
            for part, new in zip(before.parts, after.parts, strict=True):
                self.assertEqual("_".join(part).split("_"), "_".join(new).split("_"))
                self.assertLessEqual(len(new), len(part))

    def test_the_token_of_a_phrase(self) -> None:
        self.assertEqual(Phrase("hot", "spring", 3, 1.0).token, "hot_spring")


if __name__ == "__main__":
    unittest.main()
