"""The searches of the engine, the measures of retrieval over them, the choice of the weight, and the vectors kept in files."""

import unittest
from unittest import mock

import numpy as np
from retrieval.experiment import run
from retrieval.paths import DATASETS
from retrieval.topics import Topic
from support import needs, paths, temporary_folder, village

from dense import store
from dense.costs import approximate_curve
from dense.demo import cloud
from dense.experiment import WEIGHTS, WeightSweep, sweep
from dense.passages import Collection

TOPICS = [
    Topic("1", "serrote", "words", {"V-01": 3, "V-10": 2}),
    Topic("2", "alicate", "meaning", {"V-01": 3, "V-10": 2}),
    Topic("3", "processo 1987", "numbers", {"V-15": 3}),
    Topic("4", "pudim e paçoca", "words", {"V-03": 3, "V-11": 2}),
]


class SystemsTest(unittest.TestCase):
    def test_bm25_of_the_engine_is_the_one_of_the_other_work(self):
        engine = village()
        for topic in TOPICS:
            scores = engine.term_scores(topic.text)
            found = engine.by_terms(topic.text, 16)
            self.assertEqual(found, [i for i in np.argsort(-scores, kind="stable") if scores[i] > 0])  # fmt: skip

    def test_the_measures_say_which_search_found_what(self):
        engine = village()
        results = [
            run(engine.system("terms", engine.by_terms), TOPICS),
            run(engine.system("idf", lambda t, k: engine.by_vectors("idf", t, k)), TOPICS),
        ]  # fmt: skip
        terms, vectors = (result.values("ndcg10") for result in results)
        self.assertEqual((terms[1], vectors[2]), (0, 0))
        self.assertEqual((terms[2], vectors[1]), (1, 1))

    def test_a_sweep_has_each_search_at_its_ends(self):
        engine = village()
        found = sweep(engine, "idf", TOPICS)
        self.assertEqual(tuple(found.values), WEIGHTS)
        self.assertEqual(found.values[1.0][1], 1)
        self.assertEqual(found.values[0.0][2], 1)

    def test_the_weight_of_one_half_is_measured_on_the_other(self):
        """The even queries like 0.2 and the odd ones like 0.8, so neither gets the weight that suits it."""
        found = WeightSweep({0.2: [0.9, 0.1, 0.7, 0.1], 0.8: [0.3, 0.8, 0.3, 0.6]})
        self.assertEqual((found.chosen(0), found.chosen(1)), (0.2, 0.8))
        self.assertAlmostEqual(found.held_out(), (0.3 + 0.1 + 0.3 + 0.1) / 4)


class StoreTest(unittest.TestCase):
    def test_vectors_are_computed_once_and_never_used_for_other_texts(self):
        folder = temporary_folder(type(self))
        collection = village().collection
        calls = []

        class Counter:
            def embed(self, texts, report):
                calls.append(len(texts))
                return np.full((len(texts), 2), len(texts[0]), dtype=np.float32)

        with mock.patch.object(store, "BUILD", folder):
            rows = [
                store.sentence_rows(collection, Counter(), lambda _: None)
                for _ in range(2)
            ]
            shorter = Collection("village", collection.passages[1:], collection.index)
            other = store.sentence_rows(shorter, Counter(), lambda _: None)
        self.assertEqual(calls, [16, 15])
        np.testing.assert_array_equal(*rows)
        self.assertEqual(len(other), 15)
        self.assertEqual([p.name for p in folder.iterdir()], ["village-sentences.npz"])


class CostsTest(unittest.TestCase):
    def test_the_curve_starts_at_the_exact_search(self):
        rows = cloud(800, 8, 10)
        points, _ = approximate_curve(rows, rows[:5], 8, (1, 8))
        self.assertEqual([p.probes for p in points], [0, 1, 8])
        self.assertEqual((points[0].recall, points[2].recall), (1, 1))
        self.assertLess(points[1].looked, 0.6)
        self.assertEqual(points[2].looked, 1)


@needs(*DATASETS, *paths.SENTENCE)
@unittest.skipUnless(
    (paths.BUILD / "juristcu-sentences.npz").is_file(),
    "the vectors of the collection have not been made (see README.md)",
)
class CollectionTest(unittest.TestCase):
    def test_the_measures_of_the_readme(self):
        """BM25 has the numbers of its own work, and the two kinds of scores together are better than each alone."""
        from dense.cli import every_result, topics_of

        engine = store.open_engine("juristcu", ("sentences",), 4, lambda _: None)
        topics = topics_of()
        terms, vectors, _ = every_result(engine, topics)
        self.assertEqual(round(terms.mean().ndcg10, 3), 0.543)
        self.assertEqual(round(terms.mean().ap, 3), 0.408)
        self.assertAlmostEqual(vectors.mean().ndcg10, 0.461, delta=0.005)
        both = sweep(engine, "sentences", topics).held_out()
        self.assertAlmostEqual(both, 0.594, delta=0.01)


if __name__ == "__main__":
    unittest.main()
