"""The comparison with NLTK: its hidden Markov model with the same tables, and its estimates from the same text."""

import math
import unittest

import numpy as np

try:
    from nltk.probability import DictionaryConditionalProbDist, DictionaryProbDist
    from nltk.tag.hmm import HiddenMarkovModelTagger, HiddenMarkovModelTrainer
except ImportError:
    raise unittest.SkipTest(
        "NLTK is not installed; the container image has it"
    ) from None

from postag.corpus import words_of
from postag.data import load_sample
from postag.evaluate import evaluate
from postag.reference import NltkHmm, NltkTnt
from postag.tagger import HmmTagger, MostFrequentTag, Settings

PARTS = load_sample()
TRAIN = PARTS.train.sentences
END = "</s>"


def in_nltk(tagger: HmmTagger, words: list[str]) -> HiddenMarkovModelTagger:
    """NLTK's model with the tables of this one for a sentence. NLTK has no end of sentence, so the end is a
    last state with its own last word; the emissions are the scores P(tag | word) / P(tag)."""
    states = [*tagger.tags, END]
    transitions = {
        tag: DictionaryProbDist(
            dict(zip(states, [*tagger.transition[i], tagger.final[i]], strict=True))
        )
        for i, tag in enumerate(tagger.tags)
    }
    transitions[END] = DictionaryProbDist({END: 1.0})
    symbols = [f"{t} {word}" for t, word in enumerate(words)]
    scores = tagger.scores(words)
    outputs = {
        tag: DictionaryProbDist(dict(zip(symbols, scores[:, i], strict=True)))
        for i, tag in enumerate(tagger.tags)
    }
    outputs[END] = DictionaryProbDist({END: 1.0})
    return HiddenMarkovModelTagger(
        [*symbols, END],
        states,
        DictionaryConditionalProbDist(transitions),
        DictionaryConditionalProbDist(outputs),
        DictionaryProbDist(dict(zip(tagger.tags, tagger.initial, strict=True))),
    )


class SameModel(unittest.TestCase):
    def test_the_same_tables_give_the_same_tags_and_the_same_score(self) -> None:
        """Every sentence kept apart, its unknown words included, for bigrams of tags."""
        tagger = HmmTagger(TRAIN, Settings(order=2))
        for sentence in PARTS.test.sentences:
            words = words_of(sentence)
            reference = in_nltk(tagger, words)
            symbols = [*(f"{t} {word}" for t, word in enumerate(words)), END]
            path = reference.best_path_simple(symbols)
            mine = tagger.tag(words).tags
            self.assertEqual([*mine, END], path)
            score = reference.log_probability(list(zip(symbols, path, strict=True)))
            self.assertAlmostEqual(tagger.log_score(words, mine), score * math.log(2))


class SameCounts(unittest.TestCase):
    def test_without_smoothing_the_estimates_are_those_of_nltk(self) -> None:
        """Maximum likelihood on the sample: transitions and emissions agree for every tag and every word."""
        tagger = HmmTagger(TRAIN, Settings(order=2, word_strength=0, bigram_strength=0))
        entries = [
            [
                (tagger.lexicon.entry(word, t), tag)
                for t, (word, tag) in enumerate(sentence)
            ]
            for sentence in TRAIN
        ]
        ended = [[*sentence, (END, END)] for sentence in entries]
        reference = HiddenMarkovModelTrainer().train_supervised(ended)
        outcomes = [*tagger.tags, END]
        for i, tag in enumerate(tagger.tags):
            expected = [reference._transitions[tag].prob(other) for other in outcomes]
            np.testing.assert_allclose(tagger.bigram[i], expected, atol=1e-12)
        total = sum(len(sentence) for sentence in TRAIN)
        for word, counts in tagger.lexicon.counts.items():
            # P(word | tag) = [P(tag | word) / P(tag)] P(word)
            row = counts / counts.sum() / tagger.unigram * counts.sum() / total
            expected = [reference._outputs[tag].prob(word) for tag in tagger.tags]
            np.testing.assert_allclose(row, expected, atol=1e-12)


class OtherTaggers(unittest.TestCase):
    def test_the_two_taggers_of_nltk_run_on_the_same_sentences(self) -> None:
        """Both are more accurate than the most frequent tag on the sentences kept apart."""
        baseline = evaluate(MostFrequentTag(TRAIN), PARTS.test.sentences).accuracy
        for make in (NltkHmm, NltkTnt):
            report = evaluate(make(TRAIN), PARTS.test.sentences)
            self.assertGreater(report.accuracy, baseline)


if __name__ == "__main__":
    unittest.main()
