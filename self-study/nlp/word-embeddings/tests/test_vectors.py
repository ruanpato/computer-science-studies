"""Neighbours, analogies, the file of vectors and the measures."""

import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from sklearn.neighbors import NearestNeighbors

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from wordvec.evaluation import (
    chance_purity,
    group_cosines,
    purity,
    questions,
    read_relations,
    solve,
    total,
)
from wordvec.runs import SAMPLES, groups_of
from wordvec.vectors import UnknownWord, Vectors

# A plane where the young are one step to the right of the animals, and the pond is close to both animals.
PLANE = Vectors(
    ("pato", "patinho", "gato", "gatinho", "pudim", "lagoa"),
    np.array([[0.0, 1], [1, 1], [0, 2], [1, 2], [-3, -1], [0.1, 1]]),
)


def random_vectors(words: int = 60, size: int = 7) -> Vectors:
    matrix = np.random.default_rng(6).normal(size=(words, size)).astype(np.float32)
    return Vectors(tuple(f"w{i}" for i in range(words)), matrix)


class NeighboursTest(unittest.TestCase):
    def test_the_neighbours_are_those_of_scikit_learn(self):
        vectors = random_vectors()
        reference = NearestNeighbors(metric="cosine").fit(vectors.matrix)
        distance, place = reference.kneighbors(vectors.matrix, n_neighbors=9)
        for i, word in enumerate(vectors.words):
            found = vectors.neighbours(word, 8)
            self.assertEqual(
                [other for other, _ in found], [f"w{j}" for j in place[i, 1:]]
            )
            np.testing.assert_allclose(
                [cosine for _, cosine in found], 1 - distance[i, 1:], atol=1e-5
            )

    def test_asking_for_more_words_than_there_are_gives_all_the_others(self):
        self.assertEqual(len(PLANE.neighbours("pato", 100)), 5)

    def test_a_word_without_a_vector_is_named(self):
        with self.assertRaisesRegex(UnknownWord, "'ganso' is not one of the words"):
            PLANE.neighbours("ganso")

    def test_the_analogy_adds_the_difference_and_leaves_the_question_out(self):
        self.assertEqual(PLANE.analogy("gato", "gatinho", "pato")[0][0], "patinho")
        answers = [word for word, _ in PLANE.analogy("gato", "gatinho", "pato", 10)]
        self.assertEqual(set(answers), {"patinho", "pudim", "lagoa"})


class FileTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "vectors.txt"

    def test_every_number_comes_back_exactly(self):
        vectors = random_vectors()
        vectors.matrix[0] *= 1e-12
        vectors.matrix[1] *= 1e12
        vectors.save(self.path)
        back = Vectors.load(self.path)
        self.assertEqual(back.words, vectors.words)
        self.assertEqual(back.matrix.dtype, np.float32)
        np.testing.assert_array_equal(back.matrix, vectors.matrix)

    def test_the_format_is_a_header_and_a_line_per_word(self):
        Vectors(("água", "pão"), np.array([[0.5, -2], [0.1, 3e-9]])).save(self.path)
        self.assertEqual(
            self.path.read_bytes().decode("utf-8"),
            "2 2\nágua 0.5 -2\npão 0.100000001 3.00000003e-09\n",
        )

    def test_a_broken_file_is_refused_with_the_line(self):
        for text, message in (
            ("pato 1 2\n", "vectors.txt:1: expected the number of words"),
            ("2 2\npato 1 2\ngato 1\n", "vectors.txt:3: expected 2 lines"),
            ("1 2\npato 1 2\ngato 1 2\n", "vectors.txt:3: expected 1 lines"),
            ("3 2\npato 1 2\n", "the first line says 3 words, and there are 1"),
            ("2 1\npato 1\npato 2\n", "a word appears twice"),
        ):
            self.path.write_text(text, encoding="utf-8")
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, message):
                Vectors.load(self.path)


class MeasuresTest(unittest.TestCase):
    def test_every_ordered_couple_of_pairs_is_a_question(self):
        pairs = [("a", "b"), ("c", "d"), ("e", "f")]
        asked = questions(pairs)
        self.assertEqual(len(asked), 6)
        self.assertIn(("e", "f", "a", "b"), asked)

    def test_the_batch_solves_what_the_single_analogy_solves(self):
        vectors = random_vectors()
        pairs = [(f"w{i}", f"w{i + 1}") for i in range(0, 60, 2)]
        score = solve(vectors, {"random": [*pairs, ("w0", "unseen")]}, batch=7)[0]
        answers = [
            ([w for w, _ in vectors.analogy(a, b, c, 5)], d)
            for a, b, c, d in questions(pairs)
        ]
        self.assertEqual((score.asked, score.total), (30 * 29, 31 * 30))
        self.assertEqual(score.solved, sum(found[0] == d for found, d in answers))
        self.assertEqual(score.within, sum(d in found for found, d in answers))

    def test_the_baseline_looks_at_the_third_word_only(self):
        # Without the words of the question, 'lagoa' is the closest to 'pato' and to 'gato', and it is never the answer.
        score = solve(PLANE, {"young": [("pato", "patinho"), ("gato", "gatinho")]})[0]
        self.assertEqual((score.asked, score.solved, score.baseline), (2, 2, 0))
        self.assertEqual(total([score, score]).solved, 4)

    def test_groups_by_hand(self):
        vectors = Vectors(
            ("a", "b", "c", "d"), np.array([[1.0, 0], [1, 0], [0, 1], [0, 2]])
        )
        groups = {"x": ("a", "b"), "y": ("c", "d")}
        self.assertEqual(group_cosines(vectors, groups), (1.0, 0.0))
        self.assertEqual(purity(vectors, groups), 1.0)
        self.assertAlmostEqual(chance_purity(groups), 1 / 3)
        mixed = {"x": ("a", "c"), "y": ("b", "d")}
        self.assertEqual(purity(vectors, mixed), 0.0)


class SamplesTest(unittest.TestCase):
    def test_the_files_have_no_repeated_pair_and_no_capital_letter(self):
        relations = read_relations(SAMPLES / "analogies.txt")
        self.assertEqual(len(relations), 6)
        for pairs in relations.values():
            self.assertEqual(len(pairs), len(set(pairs)))
            self.assertEqual(len(pairs), len({b for _, b in pairs}))
            for word in (word for pair in pairs for word in pair):
                self.assertEqual(word, word.casefold())
        groups = groups_of("wikipedia")
        self.assertEqual({len(group) for group in groups.values()}, {8})

    def test_a_pair_without_a_relation_is_refused_with_its_line(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "pairs.txt"
            path.write_text("# comment\npato patinho\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "pairs.txt:2"):
                read_relations(path)


if __name__ == "__main__":
    unittest.main()
