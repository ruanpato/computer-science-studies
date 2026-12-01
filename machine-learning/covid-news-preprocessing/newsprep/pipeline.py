"""The preprocessing pipeline: from a field of an article to the list of its lemmas.

1. tokens: normalise the text and cut it into tokens (newsprep.text);
2. lower case: fold every token to lower case, acronyms included ("WHO" -> "who");
3. words: keep words, acronyms and clitics; drop punctuation, numbers, abbreviations, URLs, e-mail
   addresses and handles;
4. no stopwords: drop stopwords and single letters (newsprep.stopwords), except acronyms, so that "WHO" and
   "US" stay while "who" and "us" go;
5. lemmas: replace each word by its lemma (newsprep.lexicon) and drop a lemma that is a stopword, as "be"
   from "been"; acronyms are not lemmatised.

Each step is kept in a Trace, so that the manual check and the vocabulary statistics see every stage.
"""

from collections import Counter
from dataclasses import dataclass, field

from newsprep.lexicon import Lemmatizer
from newsprep.stopwords import STOPWORDS, is_stopword
from newsprep.text import Token, normalize, tokenize

STEPS = ("tokens", "lower case", "words", "no stopwords", "lemmas")
KEPT_KINDS = frozenset({"word", "acronym", "clitic"})


@dataclass(frozen=True)
class Trace:
    original: str
    normalized: str
    tokens: list[Token]
    lowered: list[Token]
    words: list[Token]
    content: list[Token]
    lemmas: list[str]

    def steps(self) -> dict[str, list[str]]:
        """The token texts after each step, by the name of the step."""
        return {
            "tokens": [t.text for t in self.tokens],
            "lower case": [t.text for t in self.lowered],
            "words": [t.text for t in self.words],
            "no stopwords": [t.text for t in self.content],
            "lemmas": list(self.lemmas),
        }


class Pipeline:
    def __init__(
        self, lemmatizer: Lemmatizer, stopwords: frozenset[str] = STOPWORDS
    ) -> None:
        self.lemmatizer = lemmatizer
        self.stopwords = stopwords

    def trace(self, text: str) -> Trace:
        normalized = normalize(text)
        tokens = tokenize(normalized)
        lowered = [Token(t.text.lower(), t.kind) for t in tokens]
        words = [t for t in lowered if t.kind in KEPT_KINDS]
        content = [
            t
            for t in words
            if t.kind == "acronym" or not is_stopword(t.text, self.stopwords)
        ]
        lemmas = []
        for token in content:
            if token.kind == "acronym":
                lemmas.append(token.text)
                continue
            lemma = self.lemmatizer.lemma(token.text)
            if not is_stopword(lemma, self.stopwords):
                lemmas.append(lemma)
        return Trace(text, normalized, tokens, lowered, words, content, lemmas)

    def process(self, text: str) -> list[str]:
        return self.trace(text).lemmas


@dataclass
class StepCount:
    tokens: int = 0
    types: Counter = field(default_factory=Counter)


class Vocabulary:
    """Tokens and distinct types after each step, summed over every field of every article processed."""

    def __init__(self) -> None:
        self.counts = {step: StepCount() for step in STEPS}

    def add(self, trace: Trace) -> None:
        for step, tokens in trace.steps().items():
            count = self.counts[step]
            count.tokens += len(tokens)
            count.types.update(tokens)

    def rows(self) -> list[tuple[str, int, int]]:
        """(step, tokens, distinct types) in the order of the steps."""
        return [(step, c.tokens, len(c.types)) for step, c in self.counts.items()]

    def top(self, step: str, n: int) -> list[tuple[str, int]]:
        return self.counts[step].types.most_common(n)
