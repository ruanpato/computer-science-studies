"""Normalisation and tokenisation of English news text.

normalize() folds the characters that only change how a text looks: NFKC turns the no-break space into a
space and the ellipsis into three dots, zero-width characters and soft hyphens are removed, and curly
quotes become straight ones, so that "Canada’s" and "Canada's" give the same tokens.

tokenize() cuts the text into tokens, each with a kind:

- word: letters and digits joined by inner hyphens or apostrophes, with at least one letter ("mask",
  "covid-19", "o'neill", "n95", "19-year-old");
- acronym: a word whose letters are all capitals, at least two of them ("WHO", "PPE", "COVID-19"), or
  capital initials with dots, which lose the dots ("U.S." -> "US", "Canada-U.S." -> "Canada-US");
- abbreviation: lower-case initials with dots ("p.m.", "e.g.");
- clitic: the part of a contraction or possessive split from its word ("n't", "'s", "'re", "'ll", ...);
- number: digits, with inner points, commas or colons and an optional percent sign ("2020", "3.5", "40%");
- url, email and handle (an @name), kept whole so they are not cut into words;
- punct: any other character that is not a space.
"""

import re
import unicodedata
from dataclasses import dataclass

INVISIBLE = dict.fromkeys(
    map(ord, "\u00ad\u200b\u200c\u200d\u2060\ufeff\ufe0e\ufe0f"), None
)
QUOTES = str.maketrans(
    {
        "\u2018": "'",
        "\u2019": "'",
        "\u02bc": "'",
        "\u2032": "'",
        "\u201c": '"',
        "\u201d": '"',
    }
)
SPACES = re.compile(r"\s+")

PIECE = re.compile(
    r"""
    (?P<url>(?:https?://|www\.)[^\s"<>]*[^\s"<>.,;:!?)\]'])
  | (?P<email>[\w.+-]+@[\w-]+(?:\.[\w-]+)+)
  | (?P<handle>@\w+)
  | (?P<initials>(?:[^\W\d_]\.){2,})
  | (?P<number>\d+(?:[.,:]\d+)+%?|\d+%)
  | (?P<word>[^\W_]+(?:['-](?:(?:[^\W\d_]\.){2,}|[^\W_]+))*)
  | (?P<punct>\S)
    """,
    re.VERBOSE,
)

CLITICS = ("'s", "'re", "'ve", "'ll", "'d", "'m")
NEGATIVE = "n't"
# Contractions whose first part is not the word with n't removed.
IRREGULAR_NEGATIVES = {"can't": "can", "won't": "will", "shan't": "shall"}

KINDS = (
    "word",
    "acronym",
    "abbreviation",
    "clitic",
    "number",
    "url",
    "email",
    "handle",
    "punct",
)


@dataclass(frozen=True)
class Token:
    text: str
    kind: str


def normalize(text: str) -> str:
    """The text with compatibility characters folded, invisible ones removed, straight quotes and single
    spaces."""
    text = unicodedata.normalize("NFKC", text)
    text = text.translate(INVISIBLE).translate(QUOTES)
    return SPACES.sub(" ", text).strip()


def is_acronym(word: str) -> bool:
    letters = [c for c in word if c.isalpha()]
    return len(letters) >= 2 and all(c.isupper() for c in letters)


def split_clitic(word: str) -> list[Token]:
    """A word with an English contraction or possessive at its end, as two tokens: "don't" -> "do", "n't";
    "Canada's" -> "Canada", "'s". Other words come back whole."""
    lower = word.lower()
    if lower in IRREGULAR_NEGATIVES:
        head = IRREGULAR_NEGATIVES[lower]
        if word[0].isupper():
            head = head.capitalize()
        return [Token(head, "word"), Token(NEGATIVE, "clitic")]
    if lower.endswith(NEGATIVE) and len(word) > len(NEGATIVE):
        return [Token(word[: -len(NEGATIVE)], "word"), Token(NEGATIVE, "clitic")]
    for clitic in CLITICS:
        if lower.endswith(clitic) and len(word) > len(clitic):
            return [
                Token(word[: -len(clitic)], "word"),
                Token(clitic, "clitic"),
            ]
    return [Token(word, "word")]


def tokenize(text: str) -> list[Token]:
    """The tokens of a normalised text, in order, with their kinds and their original case."""
    tokens: list[Token] = []
    for match in PIECE.finditer(text):
        kind, piece = match.lastgroup, match.group()
        if kind == "initials":
            if is_acronym(piece):
                tokens.append(Token(piece.replace(".", ""), "acronym"))
            else:
                tokens.append(Token(piece, "abbreviation"))
        elif kind != "word":
            tokens.append(Token(piece, kind))
        elif "." in piece:
            # A compound with initials, as "Canada-U.S.": the initials lose their dots.
            piece = piece.replace(".", "")
            tokens.append(Token(piece, "acronym" if is_acronym(piece) else "word"))
        elif not any(c.isalpha() for c in piece):
            tokens.append(Token(piece, "number"))
        else:
            for token in (
                split_clitic(piece) if "'" in piece else [Token(piece, "word")]
            ):
                if token.kind == "word" and is_acronym(token.text):
                    token = Token(token.text, "acronym")
                tokens.append(token)
    return tokens
