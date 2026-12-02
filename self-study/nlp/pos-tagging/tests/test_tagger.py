"""The hidden Markov models: Viterbi against every sequence of tags, and what the tables add up to."""

import unittest
from itertools import pairwise, product

import numpy as np

from postag.corpus import Sentence, tags_of, words_of
from postag.data import load_sample
from postag.tagger import HmmTagger, MostFrequentTag, Settings

PARTS = load_sample()
TRAIN = PARTS.train.sentences
TAGGERS = {order: HmmTagger(TRAIN, Settings(order=order)) for order in (2, 3)}


def pieces(length: int) -> list[Sentence]:
    """The first `length` words of each held-out sentence, some of them never seen in training."""
    return [sentence[:length] for sentence in PARTS.test.sentences]


class AgainstEverySequence(unittest.TestCase):
    def brute_force(self, tagger: HmmTagger, words: list[str]) -> None:
        """Scores each sequence of tags from the definition and compares the best one and the posteriors."""
        sequences = list(product(tagger.tags, repeat=len(words)))
        scores = np.array([tagger.log_score(words, tags) for tags in sequences])
        found = tagger.tag(words, confidence=True)
        best = int(scores.argmax())
        self.assertEqual(found.tags, list(sequences[best]))
        self.assertAlmostEqual(tagger.log_score(words, found.tags), scores[best])
        weights = np.exp(scores - scores.max())
        weights /= weights.sum()
        for t, tag in enumerate(found.tags):
            share = sum(
                w for w, s in zip(weights, sequences, strict=True) if s[t] == tag
            )
            self.assertAlmostEqual(found.confidence[t], share, places=9)

    def test_bigrams_on_three_words_of_each_sentence(self) -> None:
        """13^3 = 2,197 sequences of tags for each of 12 sentences: the same best one, the same posteriors."""
        for piece in pieces(3):
            self.brute_force(TAGGERS[2], words_of(piece))

    def test_trigrams_on_three_words_of_each_sentence(self) -> None:
        """The same for two tags of context, which Viterbi sees as states made of pairs of tags."""
        for piece in pieces(3):
            self.brute_force(TAGGERS[3], words_of(piece))

    def test_four_words_with_both(self) -> None:
        """'Eu canto o canto' has 28,561 sequences of tags."""
        for tagger in TAGGERS.values():
            self.brute_force(tagger, ["Eu", "canto", "o", "canto"])


class Tables(unittest.TestCase):
    def test_every_context_gives_a_distribution_over_the_next_tag_or_the_end(
        self,
    ) -> None:
        for tagger in TAGGERS.values():
            np.testing.assert_allclose(tagger.bigram.sum(axis=1), 1)
            np.testing.assert_allclose(tagger.trigram.sum(axis=2), 1)
            np.testing.assert_allclose(tagger.transition.sum(axis=1) + tagger.final, 1)

    def test_without_smoothing_the_tables_are_the_shares_of_the_counts(self) -> None:
        """After a determiner of the sample come the shares counted by hand over its sentences."""
        tagger = HmmTagger(TRAIN, Settings(order=2, bigram_strength=0))
        follows = [
            b for tags in map(tags_of, TRAIN) for a, b in pairwise(tags) if a == "DET"
        ]
        row = tagger.bigram[tagger.tags.index("DET")]
        for tag in ("NOUN", "PROPN", "DET"):
            self.assertAlmostEqual(
                row[tagger.tags.index(tag)], follows.count(tag) / len(follows)
            )

    def test_a_trigram_with_a_huge_prior_is_the_bigram(self) -> None:
        """With 10^9 imagined observations the context of two tags says nothing new."""
        flat = HmmTagger(TRAIN, Settings(order=3, trigram_strength=1e9))
        for sentence in PARTS.test.sentences:
            words = words_of(sentence)
            self.assertEqual(flat.tag(words).tags, TAGGERS[2].tag(words).tags)


class Sentences(unittest.TestCase):
    def test_o_pato_nao_nada_nada(self) -> None:
        """The context tells the verb from the pronoun; the most frequent tag cannot."""
        words = ["O", "pato", "não", "nada", "nada", "."]
        self.assertEqual(TAGGERS[3].tag(words).tags[3:5], ["VERB", "PRON"])
        self.assertEqual(MostFrequentTag(TRAIN).tag(words).tags[3:5], ["PRON", "PRON"])

    def test_the_baseline_gives_unknown_words_the_most_frequent_tag(self) -> None:
        baseline = MostFrequentTag(TRAIN)
        self.assertEqual(baseline.tag(["xilofone", "Anacleto"]).tags, ["NOUN", "NOUN"])

    def test_an_empty_sentence_has_no_tags(self) -> None:
        self.assertEqual(TAGGERS[2].tag([]).tags, [])

    def test_wrong_settings_are_refused(self) -> None:
        with self.assertRaisesRegex(ValueError, "order must be 2 or 3, not 4"):
            HmmTagger(TRAIN, Settings(order=4))
        with self.assertRaisesRegex(ValueError, "no sentence"):
            HmmTagger([])


if __name__ == "__main__":
    unittest.main()
