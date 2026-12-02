"""What a model says: the order of the topics, their sizes, the weeks, the files and the choice."""

import tempfile
import unittest
from pathlib import Path

import numpy as np

from newstopics import gibbs
from newstopics.choice import Candidate, best, highest, standard_error, try_numbers
from newstopics.model import (
    build,
    by_size,
    dominant,
    load,
    prepare,
    save,
    sizes,
    top_words,
    weeks,
)
from newstopics.others import match, nmf
from newstopics.synthetic import (
    SAMPLE_GRID,
    SAMPLE_LIMITS,
    SAMPLE_SETTINGS,
    SEED,
    two_subjects,
)

SHARES = np.array([[0.2, 0.8, 0.0], [0.1, 0.5, 0.4], [0.6, 0.3, 0.1], [0.5, 0.5, 0.0]])


class Topics(unittest.TestCase):
    def test_a_document_goes_to_its_largest_share_and_a_tie_to_the_first(self) -> None:
        self.assertEqual(dominant(SHARES).tolist(), [1, 1, 0, 0])

    def test_the_sizes_add_up_even_with_an_empty_topic(self) -> None:
        self.assertEqual(sizes(SHARES).tolist(), [2, 2, 0])
        self.assertEqual(by_size(SHARES[:3]).tolist(), [1, 0, 2])

    def test_a_document_between_two_topics_goes_to_the_larger_and_the_order_holds(
        self,
    ) -> None:
        # Documents per topic: 2, 2 and 3 while the tie counts for the first topic, and 1, 2 and 4 after.
        shares = np.array(
            [
                [0.8, 0.1, 0.1],
                [0.5, 0.0, 0.5],
                [0.1, 0.8, 0.1],
                [0.1, 0.8, 0.1],
                [0.1, 0.1, 0.8],
                [0.1, 0.1, 0.8],
                [0.1, 0.1, 0.8],
            ]
        )
        order = by_size(shares)
        self.assertEqual(order.tolist(), [2, 1, 0])
        self.assertEqual(sizes(shares[:, order]).tolist(), [4, 2, 1])

    def test_top_words_break_ties_by_the_dictionary(self) -> None:
        weights = np.array([[0.2, 0.4, 0.2, 0.2]])
        self.assertEqual(top_words(weights, ["a", "b", "c", "d"], 3), [["b", "a", "c"]])

    def test_weeks_start_on_monday_and_keep_the_main_year(self) -> None:
        dates = [
            "2031-01-06T09:30",
            "2031-01-12T23:59",
            "2031-01-13T00:00",
            "2012-12-11T10:00",
        ]
        table = weeks(dates, SHARES)
        self.assertEqual(
            [row[:2] for row in table], [("2031-01-06", 2), ("2031-01-13", 1)]
        )
        np.testing.assert_allclose(table[0][2], [0.15, 0.65, 0.2])


class TwoSubjects(unittest.TestCase):
    """Sixty invented articles about a hot spring and a cheese rolling split into exactly those two topics."""

    @classmethod
    def setUpClass(cls) -> None:
        collection, cls.subjects = two_subjects()
        cls.corpus = prepare(collection, SAMPLE_LIMITS)
        cls.model = build(cls.corpus, gibbs.Settings(2, 102, **SAMPLE_SETTINGS))

    def test_every_article_about_one_subject_is_in_the_topic_of_it(self) -> None:
        found = dominant(self.model.document_topic)
        groups = {
            subject: {
                int(t)
                for t, s in zip(found, self.subjects, strict=True)
                if s == subject
            }
            for subject in ("hot spring", "cheese rolling")
        }
        self.assertEqual(sorted(map(len, groups.values())), [1, 1])
        self.assertNotEqual(groups["hot spring"], groups["cheese rolling"])

    def test_an_article_about_both_has_a_large_share_of_each(self) -> None:
        shares = self.model.document_topic
        both = [d for d, subject in enumerate(self.subjects) if subject is None]
        self.assertEqual(len(both), 4)
        self.assertGreater(shares[both].min(), 0.25)

    def test_the_bigrams_are_among_the_words_of_the_topics(self) -> None:
        tops = [set(words) for words in self.model.top()]
        self.assertTrue(any({"hot_spring", "capybara"} <= words for words in tops))
        self.assertTrue(any({"cheese_wheel", "runner"} <= words for words in tops))
        self.assertFalse(tops[0] & tops[1])

    def test_the_topics_are_in_order_and_hold_every_document_once(self) -> None:
        self.assertEqual(self.model.sizes, sorted(self.model.sizes, reverse=True))
        self.assertEqual(sum(self.model.sizes), len(self.subjects))

    def test_the_highest_coherence_is_at_two_topics(self) -> None:
        candidates = try_numbers(
            self.corpus, SAMPLE_GRID, (102, 103), jobs=1, **SAMPLE_SETTINGS
        )
        self.assertEqual(best(candidates).topics, 2)

    def test_the_choice_does_not_depend_on_the_number_of_processes(self) -> None:
        one, two = (
            try_numbers(self.corpus, (2, 3), (102, 103), jobs=jobs, **SAMPLE_SETTINGS)
            for jobs in (1, 2)
        )
        self.assertEqual(one, two)

    def test_nmf_finds_the_same_two_groups(self) -> None:
        ours = (self.model.topic_word, self.model.document_topic)
        found = match(ours, nmf(self.corpus.matrix, 2, 102))
        self.assertEqual(sorted(found.pair.tolist()), [0, 1])
        self.assertGreater(found.same_documents, 0.95)

    def test_a_model_matches_itself_in_any_order(self) -> None:
        ours = (self.model.topic_word, self.model.document_topic)
        turned = (self.model.topic_word[::-1], self.model.document_topic[:, ::-1])
        found = match(ours, turned)
        self.assertEqual(found.pair.tolist(), [1, 0])
        self.assertEqual((found.same_documents, found.adjusted_rand), (1.0, 1.0))
        np.testing.assert_allclose(found.affinity, 1)

    def test_the_files_come_back_and_the_same_run_writes_the_same_bytes(self) -> None:
        again = build(self.corpus, gibbs.Settings(2, 102, **SAMPLE_SETTINGS))
        with tempfile.TemporaryDirectory() as folder:
            one, two = Path(folder, "one"), Path(folder, "two")
            save(self.model, one)
            save(again, two)
            names = sorted(p.name for p in one.iterdir())
            self.assertEqual(len(names), 5)
            for name in names:
                self.assertEqual(
                    (one / name).read_bytes(), (two / name).read_bytes(), name
                )
            back = load(one)
        self.assertEqual(back.words, self.model.words)
        self.assertEqual(back.keys, self.model.keys)
        self.assertEqual(back.sizes, self.model.sizes)
        self.assertEqual(back.npmi, self.model.npmi)
        np.testing.assert_array_equal(back.topic_word, self.model.topic_word)
        np.testing.assert_array_equal(back.word_share, self.model.word_share)

    def test_the_sample_is_the_same_every_time(self) -> None:
        self.assertEqual(two_subjects()[0], two_subjects()[0])
        self.assertNotEqual(two_subjects(seed=SEED + 1)[0], two_subjects()[0])


class Choice(unittest.TestCase):
    def candidate(self, topics: int, *npmi: float) -> Candidate:
        return Candidate(topics, npmi, npmi, 1, 2)

    def test_the_fewest_topics_within_one_standard_error(self) -> None:
        # Every pair has a variance of 0.02 between its seeds, so the standard error is sqrt(0.02 / 2) = 0.1.
        low = self.candidate(10, 0.2, 0.4)
        close = self.candidate(20, 0.45, 0.65)
        high = self.candidate(30, 0.5, 0.7)
        candidates = [high, low, close]
        self.assertAlmostEqual(standard_error(candidates), 0.1)
        self.assertIs(highest(candidates), high)
        self.assertIs(best(candidates), close)

    def test_one_seed_leaves_only_the_highest_and_a_tie_takes_fewer(self) -> None:
        a, b, c = (self.candidate(k, v) for k, v in ((30, 0.3), (20, 0.3), (10, 0.29)))
        self.assertIs(best([a, b, c]), b)


if __name__ == "__main__":
    unittest.main()
