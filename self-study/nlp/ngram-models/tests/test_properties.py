"""Properties that hold for every corpus: distributions sum to one, smoothing never gives 0, and more.

Each property is checked on the sample text of the work and on corpora drawn at random from small
alphabets of invented words, with fixed seeds so that a failure can be reproduced.
"""

import math
import random
import unittest
from pathlib import Path

import numpy as np

from ngram.counts import UNK, NgramCounts, Vocabulary
from ngram.evaluate import perplexity, split
from ngram.generate import generate
from ngram.models import MLE, AddK, KneserNey, LanguageModel, Laplace
from ngram.text import read_sentences

SAMPLE = Path(__file__).resolve().parent.parent / "samples" / "vila-marreca.txt"
WORDS = [
    "quá",
    "qué",
    "pato",
    "pata",
    "lagoa",
    "pão",
    "milho",
    "bolo",
    "nada",
    "come",
    ".",
]


def random_corpus(seed: int) -> list[list[str]]:
    rng = random.Random(seed)
    alphabet = WORDS[: rng.randint(3, len(WORDS))]
    return [
        [rng.choice(alphabet) for _ in range(rng.randint(1, 8))]
        for _ in range(rng.randint(2, 25))
    ]


def smoothed_models(counts: NgramCounts) -> list[LanguageModel]:
    models: list[LanguageModel] = [
        Laplace(counts),
        AddK(counts, 0.05),
        KneserNey(counts, 0.75),
        KneserNey(counts, 1.0),
        KneserNey(counts, 0.6, backoff=True),
    ]
    return models


def histories(
    sentences: list[list[str]], rng: random.Random, vocab: Vocabulary
) -> list[list[str]]:
    """Every prefix of the given sentences, plus contexts drawn at random, most of them never seen."""
    seen = [sentence[:i] for sentence in sentences for i in range(len(sentence) + 1)]
    words = [w for w in vocab.targets if w != "</s>"]
    unseen = [[rng.choice(words) for _ in range(3)] for _ in range(20)]
    return seen + unseen


class Distributions(unittest.TestCase):
    def check(self, sentences: list[list[str]], seed: int) -> None:
        rng = random.Random(seed)
        vocab = Vocabulary.from_sentences(sentences, min_count=rng.choice([1, 2]))
        for order in (1, 2, 3, 4):
            counts = NgramCounts(sentences, order, vocab)
            contexts = histories(sentences, rng, vocab)
            for model in smoothed_models(counts):
                for history in contexts:
                    p = model.distribution(history)
                    label = (
                        f"seed {seed}, order {order}, {model.name}, history {history}"
                    )
                    if model.size == len(vocab):
                        self.assertAlmostEqual(p.sum(), 1.0, places=12, msg=label)
                    self.assertGreater(p.min(), 0.0, msg=label)
                    word = rng.choice(vocab.targets)
                    self.assertAlmostEqual(
                        model.prob(word, history),
                        p[vocab.index[word]],
                        places=14,
                        msg=label,
                    )

    def test_on_the_sample_text(self) -> None:
        """Every smoothed model of orders 1 to 4 sums to one and gives no zero on the sample text."""
        self.check(read_sentences(SAMPLE), 1)

    def test_on_random_corpora(self) -> None:
        """The same on 25 corpora drawn at random, seen and unseen contexts alike."""
        for seed in range(25):
            with self.subTest(seed=seed):
                self.check(random_corpus(seed), seed)

    def test_plain_kneser_ney_sums_to_one_on_random_corpora(self) -> None:
        """NLTK's form, without the uniform distribution at the bottom, still sums to one."""
        for seed in range(10):
            sentences = random_corpus(seed)
            vocab = Vocabulary.from_sentences(sentences)
            for order in (2, 3):
                model = KneserNey(NgramCounts(sentences, order, vocab), lowest="plain")
                for history in histories(sentences, random.Random(seed), vocab):
                    p = model.distribution(history)
                    self.assertAlmostEqual(p.sum(), 1.0, places=12)
                    self.assertGreaterEqual(p.min(), 0.0)

    def test_maximum_likelihood_sums_to_one_on_every_seen_context(self) -> None:
        sentences = read_sentences(SAMPLE)
        vocab = Vocabulary.from_sentences(sentences)
        for order in (1, 2, 3):
            model = MLE(NgramCounts(sentences, order, vocab))
            for sentence in sentences:
                for i in range(len(sentence) + 1):
                    self.assertAlmostEqual(
                        model.distribution(sentence[:i]).sum(), 1.0, places=12
                    )


class Perplexity(unittest.TestCase):
    def setUp(self) -> None:
        self.data = split(read_sentences(SAMPLE), 73)
        self.vocab = Vocabulary.from_sentences(self.data.train, 2)

    def test_huge_k_tends_to_the_uniform_model_whose_perplexity_is_the_vocabulary_size(
        self,
    ) -> None:
        counts = NgramCounts(self.data.train, 2, self.vocab)
        value = perplexity(AddK(counts, 1e9), self.data.test)
        self.assertAlmostEqual(value, len(self.vocab), delta=1e-3)

    def test_perplexity_is_reproducible(self) -> None:
        counts = NgramCounts(self.data.train, 3, self.vocab)
        first = perplexity(KneserNey(counts), self.data.test)
        again = split(read_sentences(SAMPLE), 73)
        counts_again = NgramCounts(
            again.train, 3, Vocabulary.from_sentences(again.train, 2)
        )
        self.assertEqual(first, perplexity(KneserNey(counts_again), again.test))

    def test_perplexity_on_training_text_falls_with_the_order_for_mle(self) -> None:
        scores = [
            perplexity(
                MLE(NgramCounts(self.data.train, n, self.vocab)), self.data.train
            )
            for n in (1, 2, 3)
        ]
        self.assertTrue(scores[0] > scores[1] > scores[2], scores)

    def test_split_uses_every_sentence_once(self) -> None:
        sentences = [[str(i)] for i in range(101)]
        parts = split(sentences, 5)
        joined = sorted(int(s[0]) for s in parts.train + parts.validation + parts.test)
        self.assertEqual(joined, list(range(101)))
        self.assertEqual((len(parts.train), len(parts.validation)), (81, 10))


class Generation(unittest.TestCase):
    def setUp(self) -> None:
        sentences = read_sentences(SAMPLE)
        self.vocab = Vocabulary.from_sentences(sentences, 2)
        self.model = KneserNey(NgramCounts(sentences, 3, self.vocab))

    def test_the_same_seed_gives_the_same_sentences(self) -> None:
        self.assertEqual(generate(self.model, 7, 5), generate(self.model, 7, 5))
        self.assertNotEqual(generate(self.model, 7, 5), generate(self.model, 8, 5))

    def test_generated_words_are_known_words(self) -> None:
        for sentence in generate(self.model, 11, 20):
            for word in sentence:
                self.assertIn(word, self.vocab)
                self.assertNotEqual(word, UNK)

    def test_maximum_likelihood_only_repeats_seen_trigrams(self) -> None:
        sentences = read_sentences(SAMPLE)
        vocab = Vocabulary.from_sentences(sentences)
        counts = NgramCounts(sentences, 3, vocab)
        for sentence in generate(MLE(counts), 3, 10, max_words=200):
            padded = ["<s>", "<s>", *sentence, "</s>"]
            for i in range(len(padded) - 2):
                self.assertIn(tuple(padded[i : i + 3]), counts.ngrams[3])

    def test_an_unsmoothed_model_writes_unk_when_nothing_else_was_seen(self) -> None:
        sentences = read_sentences(SAMPLE)
        vocab = Vocabulary.from_sentences(sentences, 2)
        model = MLE(NgramCounts(sentences, 3, vocab))
        words = {w for s in generate(model, 4, 20, max_words=100) for w in s}
        self.assertLessEqual(words, set(vocab.targets))
        self.assertIn(UNK, words)

    def test_sampling_follows_the_distribution(self) -> None:
        """Drawing the first word 4000 times gives frequencies within 3 standard errors of P(w | <s> <s>)."""
        rng = np.random.default_rng(2026)
        from ngram.generate import next_word_distribution

        p = next_word_distribution(self.model, [])
        draws = rng.choice(len(p), size=4000, p=p)
        frequency = np.bincount(draws, minlength=len(p)) / 4000
        tolerance = 3 * np.sqrt(p * (1 - p) / 4000) + 1e-9
        self.assertTrue(np.all(np.abs(frequency - p) <= tolerance + 1e-3))
        self.assertFalse(math.isnan(frequency.sum()))


if __name__ == "__main__":
    unittest.main()
