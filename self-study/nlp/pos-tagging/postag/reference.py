"""Two taggers of NLTK trained on the same sentences, for the comparison: its hidden Markov model and its TnT."""

from collections.abc import Sequence

from postag.corpus import Sentence
from postag.lexicon import Lexicon
from postag.tagger import Tagged, tag_set


class NltkHmm:
    """nltk.tag.hmm with its default estimates, 0.1 added to each count. It knows nothing about unknown words:
    a tag gives each of them the share of a count of 0.1."""

    name = "NLTK, bigram HMM"

    def __init__(self, sentences: Sequence[Sentence]) -> None:
        from nltk.tag.hmm import HiddenMarkovModelTagger

        self.lexicon = Lexicon(sentences, tag_set(sentences), longest=0)
        self.model = HiddenMarkovModelTagger.train(sentences)

    def tag(self, words: Sequence[str]) -> Tagged:
        return Tagged([tag for _, tag in self.model.tag(list(words))], None)


class NltkTnt:
    """nltk.tag.tnt: trigrams with deleted interpolation, suffixes for the unknown words, tags that remember a
    capital letter, and a beam in place of the whole trellis."""

    name = "NLTK, TnT trigrams"

    def __init__(self, sentences: Sequence[Sentence]) -> None:
        from nltk.tag.tnt import TnT

        self.lexicon = Lexicon(sentences, tag_set(sentences), longest=0)
        self.model = TnT(C=True)
        self.model.train(sentences)

    def tag(self, words: Sequence[str]) -> Tagged:
        return Tagged([tag for _, tag in self.model.tag(list(words))], None)
