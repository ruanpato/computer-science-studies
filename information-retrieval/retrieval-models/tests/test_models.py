"""TF-IDF and BM25: scores worked out by hand, and random collections compared with matrices."""

import math
import random
import unittest

from support import TINY, by_key, index_of

from retrieval.models import Bm25, Statistics, TfIdf, query_terms, rank

try:
    import numpy as np
except ImportError:
    np = None

LN2 = math.log(2)
QUERY = ["pastel", "feira"]


class ByHand(unittest.TestCase):
    """The query "pastel feira" on the four documents of the note."""

    def setUp(self):
        self.index = index_of(TINY)
        self.statistics = Statistics(self.index)

    def test_tf_idf(self):
        """Both words are in two documents of four, so their idf is ln 2. A has "pastel" twice."""
        twice = (1 + LN2) * LN2
        expected = {
            "A": (twice + LN2) / (math.sqrt(2) * math.hypot(twice, LN2)),
            "B": LN2 / (math.sqrt(2) * math.hypot(LN2, LN2)),
            "D": LN2 / (math.sqrt(2) * math.hypot(LN2, (1 + LN2) * math.log(4))),
        }
        found = by_key(self.index, TfIdf(self.statistics).scores(QUERY))
        self.assertEqual(found.keys(), expected.keys())
        for key, value in {"A": 0.968, "B": 0.500, "D": 0.200}.items():
            self.assertAlmostEqual(found[key], expected[key])
            self.assertAlmostEqual(found[key], value, places=3)

    def test_bm25(self):
        """The idf is ln(1 + 2.5 / 2.5) = ln 2, and the average length is 3. A has that length, so its
        discount is k1 = 1.2; B is shorter and has 1.2 (0.25 + 0.75 * 2 / 3) = 0.9."""
        expected = {
            "A": LN2 * (2 * 2.2 / 3.2 + 1),
            "B": LN2 * 2.2 / 1.9,
            "D": LN2,
        }
        found = by_key(self.index, Bm25(self.statistics).scores(QUERY))
        self.assertEqual(found.keys(), expected.keys())
        for key, value in {"A": 1.646, "B": 0.803, "D": 0.693}.items():
            self.assertAlmostEqual(found[key], expected[key])
            self.assertAlmostEqual(found[key], value, places=3)

    def test_the_extremes_of_bm25(self):
        def scores(k1: float, b: float) -> dict[str, float]:
            return by_key(self.index, Bm25(self.statistics, k1, b).scores(QUERY))

        # With k1 = 0 only the presence of a word counts: A has both, B and D have one each.
        self.assertAlmostEqual(scores(0, 0.75)["A"], 2 * LN2)
        self.assertAlmostEqual(scores(0, 0.75)["B"], scores(0, 0.75)["D"])
        # With b = 0 the length of B does not matter.
        self.assertAlmostEqual(scores(1.2, 0)["B"], scores(1.2, 0)["D"])
        for k1, b in ((-1, 0.5), (1, 2)):
            with self.assertRaises(ValueError):
                Bm25(self.statistics, k1, b)

    def test_a_repeated_word_of_the_query_counts_twice_in_bm25(self):
        model = Bm25(self.statistics)
        once, twice = model.scores(["lago"]), model.scores(["lago", "lago"])
        self.assertAlmostEqual(twice[1], 2 * once[1])

    def test_the_explanation_adds_up_to_the_score(self):
        for model in (TfIdf(self.statistics), Bm25(self.statistics)):
            for doc, score in model.scores([*QUERY, "pastel", "jacaré"]).items():
                parts = model.explain([*QUERY, "pastel", "jacaré"], doc)
                self.assertAlmostEqual(sum(part.score for part in parts), score)

    def test_words_that_no_document_has(self):
        for model in (TfIdf(self.statistics), Bm25(self.statistics)):
            self.assertEqual(model.scores(["jacaré"]), {})
            self.assertEqual(model.scores([]), {})

    def test_equal_scores_keep_the_order_of_the_collection(self):
        self.assertEqual(
            rank({3: 1.0, 1: 1.0, 2: 5.0, 0: 0.5}, 3), [(2, 5.0), (1, 1.0), (3, 1.0)]
        )

    def test_query_terms_keep_repetitions(self):
        self.assertEqual(
            query_terms(self.index, "Pastel, feira: PASTEL!"),
            ["pastel", "feira", "pastel"],
        )


@unittest.skipIf(np is None, "NumPy is not installed")
class AgainstMatrices(unittest.TestCase):
    """The same formulas on the whole matrix of terms and documents, with no posting list."""

    def test_random_collections(self):
        rng = random.Random(106)
        for _ in range(40):
            vocabulary = [f"p{i}" for i in range(rng.randint(3, 15))]
            texts = {
                str(n): " ".join(rng.choices(vocabulary, k=rng.randint(1, 30)))
                for n in range(rng.randint(2, 25))
            }
            index = index_of(texts)
            words = sorted(index.terms)
            tf = np.array(
                [[text.split().count(w) for w in words] for text in texts.values()]
            )
            df = (tf > 0).sum(axis=0)
            count = len(texts)
            query = rng.choices(vocabulary, k=rng.randint(1, 5))
            q = np.array([query.count(w) for w in words])
            k1, b = rng.uniform(0, 3), rng.random()
            lengths = tf.sum(axis=1, keepdims=True)
            idf = np.log(1 + (count - df + 0.5) / (df + 0.5))
            part = (
                tf
                * (k1 + 1)
                / (tf + k1 * (1 - b + b * lengths / lengths.mean()) + 1e-300)
            )
            self.same(Bm25(Statistics(index), k1, b).scores(query), (part * idf) @ q)

            def weigh(counts, df=df, count=count):
                return np.where(
                    counts > 0, 1 + np.log(np.maximum(counts, 1)), 0
                ) * np.log(count / df)

            documents, vector = weigh(tf), weigh(q)
            norms = np.linalg.norm(documents, axis=1) * np.linalg.norm(vector)
            cosine = np.divide(
                documents @ vector, norms, out=np.zeros(count), where=norms > 0
            )
            self.same(TfIdf(Statistics(index)).scores(query), cosine)

    def same(self, scores: dict[int, float], expected) -> None:
        for doc, value in enumerate(expected):
            self.assertAlmostEqual(scores.get(doc, 0.0), float(value), places=9)


if __name__ == "__main__":
    unittest.main()
