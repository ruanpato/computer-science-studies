"""The search by vectors against the definition and against scikit-learn, the groups, and the two ways of joining scores."""

import unittest
from itertools import pairwise

import numpy as np
from sklearn.neighbors import NearestNeighbors
from support import village

from dense.demo import cloud
from dense.fusion import reciprocal_ranks, scaled, weighted
from dense.search import Approximate, Exact, best, loops, recall
from dense.vectors import unit


class BestTest(unittest.TestCase):
    def test_equal_scores_follow_the_order_of_the_passages(self):
        scores = np.array([1.0, 3.0, 2.0, 3.0, 2.0, 3.0])
        self.assertEqual(best(scores, 2).tolist(), [1, 3])
        self.assertEqual(best(scores, 4).tolist(), [1, 3, 5, 2])
        self.assertEqual(best(scores, 99).tolist(), [1, 3, 5, 2, 4, 0])
        self.assertEqual(best(np.empty(0), 3).tolist(), [])


class ExactTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = cloud(600, 16, 12)
        cls.queries = unit(np.random.default_rng(1).normal(size=(20, 16)))

    def test_the_search_is_equal_to_the_loops_of_the_definition(self):
        for query in self.queries:
            found = Exact(self.rows).search(query, 15)
            right = loops(self.rows, query, 15)
            self.assertEqual([i for i, _ in found], [i for i, _ in right])
            np.testing.assert_allclose(
                [c for _, c in found], [c for _, c in right], atol=1e-6
            )

    def test_the_search_is_equal_to_the_one_of_scikit_learn(self):
        library = NearestNeighbors(n_neighbors=10, metric="cosine", algorithm="brute")
        distances, numbers = library.fit(self.rows).kneighbors(self.queries)
        for query, row, apart in zip(self.queries, numbers, distances, strict=True):
            found = Exact(self.rows).search(query, 10)
            self.assertEqual([i for i, _ in found], row.tolist())
            np.testing.assert_allclose([1 - c for _, c in found], apart, atol=1e-6)


class ApproximateTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = cloud(1500, 16, 20)
        cls.exact = Exact(cls.rows)
        cls.grouped = Approximate(cls.rows, 16)
        cls.queries = cls.rows[::30]

    def found(self, probes: int) -> list[float]:
        self.grouped.probes = probes
        return [
            recall(self.grouped.search(q, 10), self.exact.search(q, 10))
            for q in self.queries
        ]

    def test_every_passage_is_in_one_group(self):
        self.assertEqual(sorted(self.grouped.order.tolist()), list(range(1500)))
        self.assertEqual(self.grouped.starts[0], 0)
        self.assertEqual(self.grouped.starts[-1], 1500)
        np.testing.assert_array_equal(self.grouped.rows, self.rows[self.grouped.order])

    def test_looking_into_every_group_is_the_exact_search(self):
        self.grouped.probes = 16
        for query in self.queries:
            found, right = self.grouped.search(query, 10), self.exact.search(query, 10)
            self.assertEqual([i for i, _ in found], [i for i, _ in right])

    def test_more_groups_never_find_less_and_one_group_misses_some(self):
        shares = [self.found(probes) for probes in (1, 2, 4, 8, 16)]
        for fewer, more in pairwise(shares):
            self.assertTrue(all(a <= b for a, b in zip(fewer, more, strict=True)))
        self.assertLess(np.mean(shares[0]), 1)
        self.assertGreater(np.mean(shares[0]), 0.2)

    def test_a_group_smaller_than_the_answer_gives_what_it_has(self):
        few = Approximate(self.rows[:40], 10)
        self.assertLess(len(few.search(self.queries[0], 30)), 30)


class FusionTest(unittest.TestCase):
    def test_the_scale_goes_from_0_to_1(self):
        np.testing.assert_allclose(scaled(np.array([2.0, 4.0, 3.0])), [0, 1, 0.5])
        np.testing.assert_allclose(scaled(np.array([7.0, 7.0])), [0, 0])

    def test_the_ends_of_the_weight_are_each_search_alone(self):
        rng = np.random.default_rng(0)
        terms, cosines = rng.random(50) * 20, rng.random(50)
        for weight, alone in ((0.0, terms), (1.0, cosines)):
            joined = weighted(terms, cosines, weight)
            self.assertEqual(best(joined, 50).tolist(), best(alone, 50).tolist())

    def test_reciprocal_ranks_worked_by_hand(self):
        """Passage 2 is second and first, and passage 0 is first in one list alone."""
        found = reciprocal_ranks([[0, 2], [2, 3]], 5)
        np.testing.assert_allclose(
            found, [1 / 61, 0, 1 / 62 + 1 / 61, 1 / 62, 0], rtol=1e-12
        )


class VillageTest(unittest.TestCase):
    def keys(self, numbers: list[int]) -> list[str]:
        return [village().collection.passages[i].key for i in numbers]

    def test_the_vectors_find_a_notice_without_a_word_in_common(self):
        text = "alicate enferrujado"
        self.assertEqual(village().by_terms(text, 3), [])
        found = self.keys(village().by_vectors("idf", text, 2))
        self.assertEqual(set(found), {"V-01", "V-10"})

    def test_the_terms_find_a_number_that_no_vector_knows(self):
        text = "processo 1987"
        self.assertEqual(self.keys(village().by_terms(text, 1)), ["V-15"])
        self.assertEqual(village().by_vectors("idf", text, 3), [])

    def test_the_joined_list_has_both(self):
        for text, key in (("serrote", "V-01"), ("processo 1987", "V-15")):
            self.assertEqual(self.keys(village().by_ranks("idf", text, 1)), [key])


if __name__ == "__main__":
    unittest.main()
