"""The metrics: a ranking worked out by hand, limits, and scikit-learn as a reference."""

import math
import random
import unittest

import support  # noqa: F401  (the paths)

from retrieval import metrics

try:
    from sklearn.metrics import average_precision_score, ndcg_score
except ImportError:
    ndcg_score = None

# The ranking of the note: d4 was not judged, and d9 is relevant and was not found.
RANKING = ["d1", "d2", "d3", "d4", "d5"]
JUDGEMENTS = {"d1": 3, "d2": 0, "d3": 2, "d5": 1, "d9": 3}


class ByHand(unittest.TestCase):
    def setUp(self):
        self.relevant = metrics.relevant_docs(JUDGEMENTS)

    def test_relevant(self):
        self.assertEqual(self.relevant, {"d1", "d3", "d5", "d9"})
        self.assertEqual(metrics.relevant_docs(JUDGEMENTS, 3), {"d1", "d9"})

    def test_precision_and_recall(self):
        self.assertAlmostEqual(metrics.precision(RANKING, self.relevant), 3 / 5)
        self.assertAlmostEqual(metrics.recall(RANKING, self.relevant), 3 / 4)
        self.assertAlmostEqual(metrics.precision_at(RANKING, self.relevant, 3), 2 / 3)
        self.assertAlmostEqual(metrics.precision_at(RANKING, self.relevant, 10), 3 / 10)

    def test_average_precision(self):
        """The relevant documents found are in places 1, 3 and 5, with precisions 1, 2/3 and 3/5; d9 is worth 0."""
        found = metrics.average_precision(RANKING, self.relevant)
        self.assertAlmostEqual(found, (1 + 2 / 3 + 3 / 5) / 4)
        self.assertAlmostEqual(found, 0.567, places=3)

    def test_ndcg(self):
        dcg = 3 + 2 / 2 + 1 / math.log2(6)
        ideal = 3 + 3 / math.log2(3) + 2 / 2 + 1 / math.log2(5)
        found = metrics.ndcg_at(RANKING, JUDGEMENTS, 5)
        self.assertAlmostEqual(found, dcg / ideal)
        self.assertAlmostEqual(found, 0.694, places=3)

    def test_reciprocal_rank(self):
        self.assertEqual(metrics.reciprocal_rank(RANKING, self.relevant), 1)
        self.assertEqual(metrics.reciprocal_rank(RANKING, {"d3", "d5"}), 1 / 3)
        self.assertEqual(metrics.reciprocal_rank(RANKING, {"d9"}), 0)

    def test_interpolated_precision(self):
        """Recall 1/4 has precision 1, 1/2 has 2/3, 3/4 has 3/5, and recall 1 is never reached."""
        self.assertEqual(
            metrics.interpolated_precision(RANKING, self.relevant),
            [1, 1, 1, 2 / 3, 2 / 3, 2 / 3, 3 / 5, 3 / 5, 0, 0, 0],
        )

    def test_documents_that_were_not_judged(self):
        self.assertAlmostEqual(metrics.judged_at(RANKING, JUDGEMENTS, 5), 4 / 5)
        self.assertEqual(
            metrics.condensed(RANKING, JUDGEMENTS), ["d1", "d2", "d3", "d5"]
        )
        self.assertEqual(metrics.judged_at([], JUDGEMENTS, 5), 0)

    def test_bpref(self):
        """Two irrelevant documents were judged, so each one before a relevant one costs a half."""
        judgements = {"r1": 1, "r2": 1, "r3": 1, "n1": 0, "n2": 0}
        ranking = ["r1", "?", "n1", "r2", "?", "n2", "r3"]
        self.assertAlmostEqual(metrics.bpref(ranking, judgements), (1 + 1 / 2 + 0) / 3)
        self.assertAlmostEqual(metrics.bpref(["r3", "r2", "r1"], judgements), 1)
        self.assertEqual(metrics.bpref(["a", "b"], {"a": 1, "b": 2}), 1)


class Limits(unittest.TestCase):
    def test_the_best_order_gives_one_and_nothing_gives_zero(self):
        best = sorted(JUDGEMENTS, key=JUDGEMENTS.get, reverse=True)
        relevant = metrics.relevant_docs(JUDGEMENTS)
        self.assertAlmostEqual(metrics.ndcg_at(best, JUDGEMENTS, 5), 1)
        self.assertAlmostEqual(metrics.average_precision(best, relevant), 1)
        for value in (
            metrics.ndcg_at([], JUDGEMENTS, 5),
            metrics.average_precision([], relevant),
            metrics.precision([], relevant),
            metrics.recall([], relevant),
            metrics.reciprocal_rank([], relevant),
            metrics.bpref([], JUDGEMENTS),
            metrics.ndcg_at(RANKING, {"d1": 0}, 5),
        ):
            self.assertEqual(value, 0)

    def test_moving_a_better_document_up_never_lowers_a_metric(self):
        rng = random.Random(106)
        for _ in range(500):
            docs = [f"d{i}" for i in range(12)]
            judgements = {doc: rng.randint(0, 3) for doc in rng.sample(docs, 8)} | {
                "d0": 1
            }
            rng.shuffle(docs)
            at = rng.randrange(len(docs) - 1)
            if judgements.get(docs[at], 0) >= judgements.get(docs[at + 1], 0):
                continue
            better = [*docs[:at], docs[at + 1], docs[at], *docs[at + 2 :]]
            relevant = metrics.relevant_docs(judgements)
            for metric in (
                lambda r, j=judgements: metrics.ndcg_at(r, j, 10),
                lambda r, rel=relevant: metrics.average_precision(r, rel),
                lambda r, rel=relevant: metrics.precision_at(r, rel, 5),
                lambda r, j=judgements: metrics.bpref(r, j),
            ):
                self.assertGreaterEqual(metric(better) + 1e-12, metric(docs))


class Randomisation(unittest.TestCase):
    def test_equal_systems_and_systems_that_always_differ(self):
        self.assertEqual(metrics.randomization_test([1, 2], [1, 2]), 1)
        a = [0.5] * 20
        self.assertLess(metrics.randomization_test([x + 0.1 for x in a], a), 0.001)

    def test_the_p_value_of_few_queries_can_be_counted(self):
        """With three queries and the same difference, two of the eight choices of signs are as extreme."""
        found = metrics.randomization_test([1, 1, 1], [0, 0, 0], rounds=20_000)
        self.assertAlmostEqual(found, 2 / 8, delta=0.01)


@unittest.skipIf(ndcg_score is None, "scikit-learn is not installed")
class AgainstScikitLearn(unittest.TestCase):
    def test_random_rankings(self):
        rng = random.Random(106)
        for _ in range(300):
            docs = [f"d{i}" for i in range(rng.randint(2, 40))]
            judgements = {doc: rng.randint(0, 3) for doc in docs} | {"d0": 2}
            rng.shuffle(docs)
            degrees = [judgements[doc] for doc in docs]
            scores = [len(docs) - place for place in range(len(docs))]
            k = rng.randint(1, len(docs))
            self.assertAlmostEqual(
                metrics.ndcg_at(docs, judgements, k),
                ndcg_score([degrees], [scores], k=k),
            )
            self.assertAlmostEqual(
                metrics.average_precision(docs, metrics.relevant_docs(judgements)),
                average_precision_score([degree > 0 for degree in degrees], scores),
            )


if __name__ == "__main__":
    unittest.main()
