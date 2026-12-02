"""Normalisation and tokenisation of Portuguese text.

normalize() applies NFKC, so that a letter followed by a combining accent becomes one accented letter and
"1º" becomes "1o", removes invisible characters and turns every hyphen and apostrophe into the plain one.

A text is then cut into pieces, runs of characters without a space, and each piece into tokens:

- a word is lower case and loses nothing else: "Licitação" -> "licitação";
- a compound word is cut at its hyphens: "guarda-chuva" -> "guarda", "chuva";
- a pronoun attached to a verb is a token of its own, marked as a clitic, and the verb gets back what the
  pronoun took from it: "aplicá-lo" -> "aplicar" + "lo", "aplicar-se-á" -> "aplicará" + "se";
- "d'" before a vowel is the preposition: "d'água" -> "de", "água";
- a number loses the dots of its thousands and keeps its decimal comma: "8.666/93" -> "8666", "93",
  "1.250,75" -> "1250,75";
- punctuation and currency signs are dropped.

The tokens of a piece depend on nothing around it, which is what lets the analyser remember each piece.
"""

import re
import unicodedata
from typing import NamedTuple

INVISIBLE = dict.fromkeys(
    map(
        ord,
        "\N{SOFT HYPHEN}\N{ZERO WIDTH SPACE}\N{ZERO WIDTH NON-JOINER}\N{ZERO WIDTH JOINER}"
        "\N{WORD JOINER}\N{ZERO WIDTH NO-BREAK SPACE}",
    )
)
MARKS = str.maketrans(
    {
        "\N{HYPHEN}": "-",
        "\N{NON-BREAKING HYPHEN}": "-",
        "\N{LEFT SINGLE QUOTATION MARK}": "'",
        "\N{RIGHT SINGLE QUOTATION MARK}": "'",
        "\N{MODIFIER LETTER APOSTROPHE}": "'",
    }
)

PIECE = re.compile(
    r"""
    [A-Z]{1,3}\$                                # a currency sign, dropped
  | [Dd]'(?=[^\W\d_])                           # an elided "de"
  | \d{1,3}(?:\.\d{3})+(?:,\d+)?(?![^\W_])      # a number with dots between thousands
  | \d+(?:,\d+)?(?![^\W_])                      # any other number
  | [^\W_]+(?:-[^\W_]+)*                        # a word, with its hyphens
    """,
    re.VERBOSE,
)

ACCUSATIVE = frozenset({"lo", "la", "los", "las"})
CLITICS = ACCUSATIVE | {
    "me",
    "te",
    "se",
    "nos",
    "vos",
    "lhe",
    "lhes",
    "o",
    "a",
    "os",
    "as",
    "no",
    "na",
    "nas",
}
# The endings that a pronoun inside the verb separates from it, in the future and in the conditional.
FUTURE_ENDINGS = frozenset(
    {"ei", "ás", "á", "emos", "eis", "ão", "ia", "ias", "íamos", "íeis", "iam"}
)
# The final vowel of a verb that lost its -r before lo, la, los or las.
INFINITIVES = {"á": "ar", "ê": "er", "ô": "or", "i": "ir", "í": "ir"}


class Token(NamedTuple):
    """A token, its place in the normalised text, and whether it is a pronoun attached to a verb."""

    text: str
    start: int
    end: int
    clitic: bool


def normalize(text: str) -> str:
    return (
        unicodedata.normalize("NFKC", text.translate(INVISIBLE))
        .translate(MARKS)
        .translate(INVISIBLE)
    )


def fold_accents(text: str) -> str:
    """The text without accents and cedillas: "licitação" -> "licitacao"."""
    if text.isascii():
        return text
    decomposed = unicodedata.normalize("NFD", text)
    return "".join(c for c in decomposed if not unicodedata.combining(c))


def restore_infinitive(verb: str) -> str:
    """The verb before lo, la, los or las with the -r it lost: "aplicá" -> "aplicar", "fazê" -> "fazer"."""
    ending = INFINITIVES.get(verb[-1])
    return verb[:-1] + ending if ending and len(verb) > 1 else verb


def split_word(word: str) -> list[tuple[str, int, int, bool]]:
    """The tokens of a lower-case word with hyphens, each with its place in the word."""
    parts: list[tuple[str, int, int, bool]] = []
    at = 0
    for part in word.split("-"):
        parts.append((part, at, at + len(part), False))
        at += len(part) + 1
    tokens = [parts[0]]
    i = 1
    while i < len(parts):
        part, start, end, _ = parts[i]
        if part not in CLITICS or tokens[-1][3] or tokens[-1][0].isdigit():
            tokens.append(parts[i])
            i += 1
            continue
        verb, verb_start, verb_end, _ = tokens[-1]
        if part in ACCUSATIVE:
            verb = restore_infinitive(verb)
        if i + 1 < len(parts) and parts[i + 1][0] in FUTURE_ENDINGS:
            verb, verb_end = verb + parts[i + 1][0], parts[i + 1][2]
            i += 1
        tokens[-1] = (verb, verb_start, verb_end, False)
        tokens.append((part, start, end, True))
        i += 1
    return tokens


def split_piece(piece: str) -> list[tuple[str, int, int, bool]]:
    """The tokens of one piece, in lower case, each with its place in the piece."""
    if piece.endswith("$"):
        return []
    if piece.endswith("'"):
        return [("de", 0, len(piece), False)]
    if piece[0].isdigit() and piece.replace(".", "").replace(",", "").isdigit():
        return [(piece.replace(".", ""), 0, len(piece), False)]
    lower = piece.lower()
    if "-" in lower:
        return split_word(lower)
    return [(lower, 0, len(piece), False)]


def tokenize(text: str) -> list[Token]:
    """The tokens of a normalised text, in order."""
    return [
        Token(token, match.start() + start, match.start() + end, clitic)
        for match in PIECE.finditer(text)
        for token, start, end, clitic in split_piece(match.group())
    ]
