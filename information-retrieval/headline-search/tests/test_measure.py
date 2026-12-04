"""Precision at k with few relevant headlines, the marks made by hand, and what short texts do to BM25."""

import csv
import unittest

from ptindex.index import Index
from retrieval.models import Bm25, Statistics, query_terms
from retrieval.topics import Topic
from support import engine_of

from headline_search import measure, paths
from headline_search.cli import read_marked, sample_engine, sample_topics
from headline_search.collection import read


class Precision(unittest.TestCase):
    def test_more_places_than_relevant_headlines(self):
        """With two relevant headlines, the best possible precision at five is two fifths."""
        found = measure.precision(["a", "x", "b"], {"a", "b"}, 5)
        self.assertEqual((found.value, found.ceiling, found.reached), (0.4, 0.4, 1.0))
        found = measure.precision(["x", "a"], {"a", "b"}, 1)
        self.assertEqual((found.value, found.ceiling, found.reached), (0.0, 1.0, 0.0))
        found = measure.precision([], {"a"}, 10)
        self.assertEqual((found.value, found.ceiling, found.reached), (0.0, 0.1, 0.0))

    def test_no_value_is_over_its_ceiling(self):
        """It holds for every model, query and k, and each query counts the same in the mean."""
        for model in measure.measure(sample_engine().index, sample_topics()):
            for query in model.precisions:
                for found in query.values():
                    self.assertLessEqual(found.value, found.ceiling)
            parts = [query[5].reached for query in model.precisions]
            self.assertAlmostEqual(model.reached(5), sum(parts) / len(parts))


class Marks(unittest.TestCase):
    def test_every_mark_names_a_headline(self):
        """The queries have an explained need and a relevant headline, and the degrees go from 1 to 3."""
        known = {headline.key for headline in read(paths.SAMPLE_COLLECTION)}
        topics = sample_topics()
        self.assertEqual(len(topics), 18)
        for topic in topics:
            self.assertTrue(topic.judgements)
            self.assertLessEqual(set(topic.judgements), known)
            self.assertLessEqual(set(topic.judgements.values()), {1, 2, 3})
        with open(paths.SAMPLE_QUERIES, encoding="utf-8", newline="") as handle:
            self.assertTrue(all(row["NEED"] for row in csv.DictReader(handle)))

    def test_the_pairs_come_from_both_sites(self):
        """Each of the twelve marked pairs is the same news in both papers."""
        engine = sample_engine()
        marked = read_marked(engine)
        self.assertEqual(len(marked), 12)
        for pair in marked:
            one, other = (engine.headlines[doc] for doc in pair)
            self.assertNotEqual(one.site, other.site)


class ShortTexts(unittest.TestCase):
    def test_a_term_that_is_never_repeated(self):
        """With b = 0 the weight is 1 for every k1; otherwise a short headline weighs more than a long one."""
        for k1 in (0.0, 0.5, 1.2, 3.0):
            for length in (1, 7, 30):
                self.assertAlmostEqual(measure.weight(1, length, 7, k1, 0), 1)
            self.assertAlmostEqual(measure.weight(1, 7, 7, k1, 0.75), 1)
        self.assertGreater(
            measure.weight(1, 4, 7, 1.2, 1), measure.weight(1, 9, 7, 1.2, 1)
        )

    def test_k1_changes_nothing_without_repetition_and_length(self):
        """On headlines without a repeated term, every k1 gives the same scores when b is 0."""
        index = engine_of("pato no lago", "pato bravo na rua", "lago").index
        self.assertEqual(measure.shape(index).once, 1)
        terms = query_terms(index, "pato lago")
        scores = [Bm25(Statistics(index), k1, 0).scores(terms) for k1 in (0, 0.5, 3)]
        for other in scores[1:]:
            for doc, score in scores[0].items():
                self.assertAlmostEqual(other[doc], score)

    def test_the_shape_by_hand(self):
        """Two headlines of two and four words, with one word that is there twice."""
        shape = measure.shape(engine_of("pato bravo", "pato pato no lago").index)
        self.assertEqual(shape.lengths, {2: 1, 4: 1})
        self.assertEqual(shape.frequencies, {1: 4, 2: 1})
        self.assertEqual((shape.mean_length, shape.once), (3, 0.8))

    def ties(self, index: Index, relevant: str) -> measure.Ties:
        topics = [Topic("1", "pato", "", {relevant: 3})]
        return measure.ties(index, topics, 1.2, 0, 2000)

    def test_ties_by_hand(self):
        """Two headlines with the same score: the good one is first in one order, second in the other, and
        half of the time in each place at random."""
        index = engine_of("pato bravo", "pato manso", "lago fundo").index
        second = 0.6309  # 1 / log2(3)
        found = self.ties(index, "1")
        self.assertEqual((found.tied, found.collection), (1, 1))
        self.assertAlmostEqual(found.reverse, second, 4)
        # The standard error is 0.18 / sqrt(2000) = 0.004, and the seed is fixed.
        self.assertAlmostEqual(found.shuffled, (1 + second) / 2, delta=0.02)
        found = self.ties(index, "2")
        self.assertAlmostEqual(found.collection, second, 4)
        self.assertEqual(found.reverse, 1)

    def test_without_ties_every_order_is_the_same(self):
        """A repeated word gives each headline a score of its own."""
        found = self.ties(engine_of("pato pato", "pato manso", "lago").index, "1")
        self.assertEqual(
            (found.tied, found.collection, found.reverse, found.shuffled), (0, 1, 1, 1)
        )


if __name__ == "__main__":
    unittest.main()
