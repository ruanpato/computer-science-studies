"""A typed sentence as the words of the corpus: "Da lagoa, vê-lo." becomes De, a, lagoa, ",", vê, lo, "."."""

import re
from collections.abc import Sequence

from postag.corpus import Corpus

TOKEN = re.compile(
    r"\d+(?:[.,:/]\d+)*"  # 48, 1.000, 4,5, 12:30
    r"|(?:[^\W\d_]\.){2,}"  # S.A.
    r"|[^\W_]+(?:[-'’][^\W_]+)*"  # words, with hyphens and apostrophes inside
    r"|\.\.\.|[^\w\s]|_"
)
CLITIC = re.compile(
    r"^(.*\w)-(me|te|se|lhes?|nos|vos|[oa]s?|l[oa]s?|n[oa]s?)$", re.IGNORECASE
)


def written_words(text: str) -> list[str]:
    return TOKEN.findall(text)


class Splitter:
    """Undoes contractions (na = em + a) and separates pronouns joined by a hyphen, as the corpus does.

    The contractions are the ones that the training text splits more often than it keeps whole, each with its
    most frequent parts. "nos" is always em + os here, although it may also be a pronoun.
    """

    def __init__(self, corpus: Corpus) -> None:
        whole: dict[str, int] = {}
        for sentence in corpus.sentences:
            for word, _ in sentence:
                whole[word.lower()] = whole.get(word.lower(), 0) + 1
        self.table = {
            written: parts.most_common(1)[0][0]
            for written, parts in corpus.splits.items()
            if parts.total() > whole.get(written, 0)
        }

    def split(self, word: str) -> Sequence[str]:
        parts = self.table.get(word.lower())
        if parts is None:
            joined = CLITIC.match(word)
            return joined.groups() if joined else (word,)
        if len(word) > 1 and word.isupper():
            return [part.upper() for part in parts]
        if word[0].isupper():
            return [parts[0][0].upper() + parts[0][1:], *parts[1:]]
        return parts

    def words(self, text: str) -> list[str]:
        return [part for word in written_words(text) for part in self.split(word)]
