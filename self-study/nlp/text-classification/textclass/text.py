"""Tokens and n-grams of a text, with an optional mark on the words that follow a negation.

A token is a run of letters, which may hold an apostrophe or a hyphen between letters ("don't", "diz-lhe"),
a number ("2,5" or "3.14"), or one of the marks "!" and "?", which carry tone in reviews. Every token is
folded to lower case. Other punctuation is dropped, but it still ends the scope of a negation.
"""

import re
from dataclasses import dataclass

PIECE = re.compile(
    r"(?P<word>[^\W\d_]+(?:['’-][^\W\d_]+)*)|(?P<number>\d+(?:[.,]\d+)*)|(?P<mark>[!?])|(?P<stop>[.,;:])"
)

NEGATIONS = frozenset(
    {
        # English
        "not",
        "no",
        "never",
        "nothing",
        "nobody",
        "none",
        "nor",
        "neither",
        "cannot",
        "without",
        # Portuguese
        "não",
        "nunca",
        "nem",
        "jamais",
        "nada",
        "ninguém",
        "nenhum",
        "nenhuma",
        "sem",
    }
)

BARE_CONTRACTIONS = frozenset(
    {
        "dont",
        "doesnt",
        "didnt",
        "isnt",
        "wasnt",
        "werent",
        "arent",
        "cant",
        "couldnt",
        "wont",
        "wouldnt",
        "shouldnt",
        "havent",
        "hasnt",
        "hadnt",
        "aint",
    }
)

NEGATED = "not_"


def is_negation(token: str) -> bool:
    """A word that turns the meaning of what follows: "not", "não", or an English contraction in n't, also
    when it is written without the apostrophe ("dont")."""
    return (
        token in NEGATIONS
        or token in BARE_CONTRACTIONS
        or token.endswith(("n't", "n’t"))
    )


def tokenize(text: str, negation: bool = False) -> list[str]:
    """The tokens of text, in lower case.

    With negation, every word after a negation word and before the next punctuation mark gets the prefix
    "not_", as in "not good" -> "not", "not_good"; this lets "good" and "not good" weigh differently.
    """
    tokens: list[str] = []
    negated = False
    for match in PIECE.finditer(text.lower()):
        kind, piece = match.lastgroup, match.group()
        if kind in ("stop", "mark"):
            negated = False
            if kind == "mark":
                tokens.append(piece)
            continue
        if negation and negated:
            tokens.append(NEGATED + piece)
            continue
        tokens.append(piece)
        if negation and kind == "word" and is_negation(piece):
            negated = True
    return tokens


def ngrams(tokens: list[str], low: int = 1, high: int = 2) -> list[str]:
    """Every n-gram of tokens for n from low to high, in order of n, each one the words joined by a space."""
    if not 1 <= low <= high:
        raise ValueError(
            f"the n-gram range must have 1 <= low <= high, not ({low}, {high})"
        )
    grams: list[str] = []
    for n in range(low, high + 1):
        grams.extend(" ".join(tokens[i : i + n]) for i in range(len(tokens) - n + 1))
    return grams


@dataclass(frozen=True)
class Analyzer:
    """Text to the list of its terms: tokens, then n-grams. scikit-learn's vectorisers accept it as their
    analyzer, so both libraries see the same terms."""

    low: int = 1
    high: int = 2
    negation: bool = False

    def __call__(self, text: str) -> list[str]:
        return ngrams(tokenize(text, self.negation), self.low, self.high)
