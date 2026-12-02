"""The experiment: what it does with the rankings, and the whole run on JurisTCU."""

import unittest

from ptindex.cli import analyzer_of, build_index
from ptindex.collection import read_documents
from ptindex.paths import available, checked
from support import TINY, index_of

from retrieval import paths
from retrieval.experiment import Sweep, boolean_all, run, sweep, systems
from retrieval.topics import Topic, read_topics


class Small(unittest.TestCase):
    def setUp(self):
        self.index = index_of(TINY)
        self.topics = [
            Topic("1", "pastel feira", "x", {"A": 2, "D": 1, "C": 0}),
            Topic("2", "capivara", "y", {"C": 3, "B": 0}),
        ]

    def test_the_rankings_of_each_system(self):
        found = {s.name: run(s, self.topics).rankings for s in systems(self.index)}
        self.assertEqual(found["boolean and"], [["A"], ["C"]])
        self.assertEqual(found["tf-idf"], [["A", "B", "D"], ["C"]])
        self.assertEqual(found["bm25"], [["A", "B", "D"], ["C"]])

    def test_a_query_of_stopwords_has_an_empty_answer(self):
        index = index_of(TINY, frozenset({"de"}))
        self.assertEqual(boolean_all(index).search("de"), [])

    def test_means_of_all_and_of_a_group(self):
        result = run(systems(self.index)[2], self.topics)
        self.assertAlmostEqual(result.mean("x").ap, (1 + 2 / 3) / 2)
        self.assertAlmostEqual(result.mean("y").ap, 1)
        self.assertAlmostEqual(result.mean().ap, (5 / 6 + 1) / 2)
        self.assertEqual(result.values("retrieved"), [3, 1])

    def test_the_sweep_has_a_value_per_pair_and_query(self):
        found = sweep(self.index, self.topics, (0.5, 1.2), (0.0, 0.75))
        self.assertEqual(len(found.values), 4)
        self.assertEqual({len(values) for values in found.values.values()}, {2})

    def test_parameters_are_measured_on_queries_that_did_not_choose_them(self):
        """The first pair wins on the even places and the second on the odd ones, so each is measured where it
        is bad, and the held-out value is below both means."""
        found = Sweep(
            {(1.0, 0.0): [1.0, 0.2, 0.9, 0.2], (2.0, 0.0): [0.1, 0.8, 0.1, 0.7]}
        )
        chosen, value = found.held_out()
        self.assertEqual(chosen, [(1.0, 0.0), (2.0, 0.0)])
        self.assertAlmostEqual(value, (0.1 + 0.2 + 0.1 + 0.2) / 4)


@unittest.skipUnless(available(*paths.DATASETS), "the data was not fetched")
class JurisTcu(unittest.TestCase):
    """The 150 queries on the statements of the 16,045 documents: the numbers of the README."""

    def test_the_table_of_the_readme(self):
        documents = list(read_documents(checked(paths.COLLECTION)))
        index = build_index(analyzer_of(False), documents, "statement")
        topics = read_topics(checked(paths.QUERIES), checked(paths.JUDGEMENTS))
        self.assertEqual(len(topics), 150)
        self.assertEqual(sum(len(topic.judgements) for topic in topics), 2250)
        for system, expected in zip(
            systems(index),
            ((0.179, 0.258, 0.150), (0.362, 0.449, 0.332), (0.445, 0.543, 0.408)),
            strict=True,
        ):
            mean = run(system, topics).mean()
            for found, value in zip(
                (mean.p10, mean.ndcg10, mean.ap), expected, strict=True
            ):
                self.assertAlmostEqual(found, value, delta=0.00051)


if __name__ == "__main__":
    unittest.main()
