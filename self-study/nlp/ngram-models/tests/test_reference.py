"""The models of this work compared with NLTK's nltk.lm on the same n-grams.

Both sides read the same n-grams: the windows of each sentence padded with n - 1 <s> and one </s> that end
in a target. Two definitions differ, and the comparison sets them to NLTK's:

- NLTK counts <s> and its <UNK> in |V|, so the models of this work receive NLTK's size as vocab_size;
- NLTK's KneserNeyInterpolated goes from the bigrams straight to the uniform distribution, without the
  unigram level of continuation counts, so the Kneser-Ney model of this work runs with lowest="uniform".

With these two settings every probability must agree to 12 decimal places, for every context seen in
training, for contexts never seen, and for the perplexity of held-out sentences.
"""

import random
import unittest
from pathlib import Path

from ngram.counts import NgramCounts, Vocabulary, pad, windows
from ngram.evaluate import perplexity, split
from ngram.models import MLE, KneserNey, LanguageModel, Laplace
from ngram.text import read_sentences

try:
    import nltk
    from nltk.lm import MLE as NltkMLE
    from nltk.lm import KneserNeyInterpolated
    from nltk.lm import Laplace as NltkLaplace
except ImportError:  # pragma: no cover - the python image installs NLTK
    nltk = None

SAMPLE = Path(__file__).resolve().parent.parent / "samples" / "vila-marreca.txt"


def nltk_fit(model, sentences: list[list[str]], order: int):
    text = [
        [
            gram
            for size in range(1, order + 1)
            for gram in windows(sentence, order, size)
        ]
        for sentence in sentences
    ]
    model.fit(text, [token for sentence in sentences for token in pad(sentence, order)])
    return model


def contexts(counts: NgramCounts, rng: random.Random) -> list[tuple[str, ...]]:
    """Every context of the training n-grams, and 30 contexts drawn from the vocabulary."""
    n = counts.order
    seen = sorted(counts.raw(n).followers)
    if n == 1:
        return seen
    words = [w for w in counts.vocab.targets if w != "</s>"]
    drawn = [tuple(rng.choice(words) for _ in range(n - 1)) for _ in range(30)]
    return seen + drawn


@unittest.skipIf(nltk is None, "NLTK is not installed")
class AgainstNltk(unittest.TestCase):
    def setUp(self) -> None:
        data = split(read_sentences(SAMPLE), 73)
        self.train = data.train
        known = {word for sentence in data.train for word in sentence}
        self.held_out = [s for s in data.validation + data.test if set(s) <= known]
        self.vocab = Vocabulary.from_sentences(self.train, open_vocabulary=False)
        self.rng = random.Random(73)

    def compare(self, mine: LanguageModel, theirs) -> None:
        n = mine.order
        for context in contexts(mine.counts, self.rng):
            for word in self.vocab.targets:
                self.assertAlmostEqual(
                    mine.prob(word, context),
                    theirs.score(word, context or None),
                    places=12,
                    msg=f"{mine.name}, order {n}, P({word} | {' '.join(context)})",
                )
        held_out = [gram for s in self.held_out for gram in windows(s, n, n)]
        self.assertAlmostEqual(
            perplexity(mine, self.held_out) / theirs.perplexity(held_out),
            1.0,
            places=12,
        )

    def test_maximum_likelihood_orders_1_to_3(self) -> None:
        """MLE gives NLTK's probabilities; perplexity is compared on order 1, the only finite one."""
        for order in (1, 2, 3):
            counts = NgramCounts(self.train, order, self.vocab)
            theirs = nltk_fit(NltkMLE(order), self.train, order)
            for context in contexts(counts, self.rng):
                for word in self.vocab.targets:
                    self.assertAlmostEqual(
                        MLE(counts).prob(word, context),
                        theirs.score(word, context or None),
                        places=12,
                    )
        unigram = NgramCounts(self.train, 1, self.vocab)
        theirs = nltk_fit(NltkMLE(1), self.train, 1)
        held_out = [gram for s in self.held_out for gram in windows(s, 1, 1)]
        self.assertAlmostEqual(
            perplexity(MLE(unigram), self.held_out) / theirs.perplexity(held_out),
            1.0,
            places=12,
        )

    def test_laplace_orders_1_to_3(self) -> None:
        """Laplace gives NLTK's probabilities and perplexities once |V| is counted the same way."""
        for order in (1, 2, 3):
            theirs = nltk_fit(NltkLaplace(order), self.train, order)
            counts = NgramCounts(self.train, order, self.vocab)
            self.compare(Laplace(counts, vocab_size=len(theirs.vocab)), theirs)

    def test_kneser_ney_interpolated_orders_2_to_4(self) -> None:
        """Interpolated Kneser-Ney gives NLTK's probabilities with d = 0.75 and d = 0.5."""
        for order in (2, 3, 4):
            for d in (0.75, 0.5):
                theirs = nltk_fit(
                    KneserNeyInterpolated(order, discount=d), self.train, order
                )
                counts = NgramCounts(self.train, order, self.vocab)
                mine = KneserNey(
                    counts, d, lowest="uniform", vocab_size=len(theirs.vocab)
                )
                self.compare(mine, theirs)

    def test_the_vocabulary_sizes_differ_by_the_start_marker_and_unk(self) -> None:
        """NLTK's |V| is the targets of this work plus <s> and <UNK>."""
        theirs = nltk_fit(NltkLaplace(2), self.train, 2)
        self.assertEqual(len(theirs.vocab), len(self.vocab) + 2)


if __name__ == "__main__":
    unittest.main()
