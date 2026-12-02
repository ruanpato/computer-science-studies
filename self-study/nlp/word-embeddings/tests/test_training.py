"""The examples of an epoch against slow loops, and the training on the text with planted groups."""

import sys
import unittest
from collections import Counter
from dataclasses import replace
from itertools import pairwise
from math import log
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from wordvec import village
from wordvec.evaluation import chance_purity, group_cosines, purity, solve
from wordvec.runs import PLANS, learn, relations_of
from wordvec.training import Settings, cbow_examples, chunks, skipgram_examples, train
from wordvec.vocabulary import Encoded, Vocabulary, encode


def random_text(rng: np.random.Generator, sentences: int = 30) -> Encoded:
    lengths = rng.integers(0, 12, size=sentences)
    return Encoded(
        rng.integers(20, size=lengths.sum()).astype(np.int32),
        np.repeat(np.arange(sentences), lengths),
    )


def slow_contexts(text: Encoded, window: int, seed: int) -> list[tuple[int, list[int]]]:
    """Each centre and its neighbours, with the same random reach as the fast versions: the first draw of the seed."""
    reach = np.random.default_rng(seed).integers(1, window + 1, size=len(text))
    contexts = []
    for i in range(len(text)):
        around = range(max(0, i - reach[i]), min(len(text), i + reach[i] + 1))
        near = [
            int(text.ids[j])
            for j in around
            if j != i and text.sentence[j] == text.sentence[i]
        ]
        contexts.append((int(text.ids[i]), near))
    return contexts


class ExamplesTest(unittest.TestCase):
    def setUp(self):
        self.text = random_text(np.random.default_rng(5))

    def test_skipgram_pairs_every_centre_with_the_neighbours_in_its_reach(self):
        for window in (1, 2, 5):
            centres, neighbours = skipgram_examples(
                self.text.ids, self.text.sentence, window, np.random.default_rng(9)
            )
            slow = Counter(
                (centre, other)
                for centre, near in slow_contexts(self.text, window, 9)
                for other in near
            )
            fast = Counter(zip(centres.tolist(), neighbours.tolist(), strict=True))
            self.assertEqual(fast, slow)

    def test_cbow_gathers_the_same_neighbours_in_one_row(self):
        for window in (1, 2, 5):
            rows, centres = cbow_examples(
                self.text.ids, self.text.sentence, window, np.random.default_rng(9)
            )
            slow = [
                (centre, sorted(near))
                for centre, near in slow_contexts(self.text, window, 9)
                if near
            ]
            fast = [
                (int(centre), sorted(row[row >= 0].tolist()))
                for centre, row in zip(centres, rows, strict=True)
            ]
            self.assertEqual(fast, slow)

    def test_a_chunk_ends_with_a_sentence(self):
        parts = list(chunks(self.text.ids, self.text.sentence, 20))
        self.assertGreater(len(parts), 3)
        np.testing.assert_array_equal(
            np.concatenate([ids for ids, _ in parts]), self.text.ids
        )
        for (_, before), (_, after) in pairwise(parts):
            self.assertLess(before[-1], after[0])


class PlantedGroupsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        plan = PLANS["village"]
        cls.learned = {
            model: learn(
                replace(plan, settings=replace(plan.settings, model=model)),
                checkpoints=2,
            )
            for model in ("skipgram", "cbow")
        }

    def test_words_of_a_group_end_up_closer_than_words_of_different_groups(self):
        for model, (vectors, _) in self.learned.items():
            same, different = group_cosines(vectors, village.GROUPS)
            with self.subTest(model=model):
                self.assertGreater(same, 0.9)
                self.assertLess(different, 0.6)
                self.assertEqual(purity(vectors, village.GROUPS), 1.0)
        self.assertLess(chance_purity(village.GROUPS), 0.25)

    def test_planted_analogies_are_solved_and_the_baseline_solves_none(self):
        for model, (vectors, _) in self.learned.items():
            score = solve(vectors, relations_of("village"))[0]
            with self.subTest(model=model):
                self.assertEqual(
                    (score.asked, score.solved, score.baseline), (56, 56, 0)
                )

    def test_the_loss_starts_at_that_of_ignorance_and_falls(self):
        for model, (_, run) in self.learned.items():
            with self.subTest(model=model):
                self.assertLessEqual(run.curve[0][1], 6 * log(2) + 0.05)
                self.assertLess(run.curve[-1][1], 0.6 * 6 * log(2))
                self.assertEqual(run.curve[-1][0], 1.0)
                self.assertEqual(len(run.analogies), 2)

    def test_without_training_the_groups_are_not_apart(self):
        plan = PLANS["village"]
        lazy = replace(plan, settings=replace(plan.settings, epochs=1, rate=1e-9))
        vectors, _ = learn(lazy, checkpoints=0)
        same, different = group_cosines(vectors, village.GROUPS)
        self.assertLess(abs(same - different), 0.1)
        self.assertLess(purity(vectors, village.GROUPS), 0.6)


class RepeatTest(unittest.TestCase):
    def setUp(self):
        sentences = village.text(400)
        self.vocabulary = Vocabulary.build(sentences, 1)
        self.text = encode(sentences, self.vocabulary)

    def test_the_same_seed_gives_the_same_vectors_and_another_seed_others(self):
        settings = Settings(size=8, epochs=1, subsample=0)
        one, two, other = (
            train(self.text, self.vocabulary, replace(settings, seed=seed)).input
            for seed in (1, 1, 2)
        )
        np.testing.assert_array_equal(one, two)
        self.assertGreater(np.abs(one - other).max(), 0.01)

    def test_settings_that_make_no_sense_are_refused(self):
        with self.assertRaisesRegex(ValueError, "the model must be one of"):
            Settings(model="glove")
        with self.assertRaisesRegex(ValueError, "'window' must be 1 or more"):
            Settings(window=0)


if __name__ == "__main__":
    unittest.main()
