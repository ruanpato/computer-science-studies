"""From raw text to sentences of tokens: sentence splitting, tokenisation and the CoNLL-U reader.

A token is a word (letters, with inner hyphens or apostrophes, as in "guarda-chuva" or "disse-lhe"), a
number (with inner dots or commas, as in "3,14" or "1.000") or one punctuation sign. Words are folded to
lower case, so that "Pato" and "pato" count as the same type.
"""

import re
from collections.abc import Iterable, Iterator, Sequence
from pathlib import Path

TOKEN = re.compile(r"[^\W\d_]+(?:[-'’][^\W\d_]+)*|\d+(?:[.,]\d+)*|[^\w\s]")

# A sentence ends at ., ! or ? (or an ellipsis), followed by space and something that can open a sentence.
SENTENCE_END = re.compile(r"(?<=[.!?…])\s+(?=[\"'«“(\-—–]?[A-ZÀ-ÖØ-Þ0-9])")


def tokenize(sentence: str) -> list[str]:
    """The tokens of one sentence, words in lower case: 'O pato, 3,5 kg!' -> o pato , 3,5 kg !"""
    return [token.casefold() for token in TOKEN.findall(sentence)]


def split_sentences(text: str) -> list[str]:
    """Split a paragraph into sentences at final punctuation followed by a capital letter or a digit."""
    text = " ".join(text.split())
    if not text:
        return []
    return [part.strip() for part in SENTENCE_END.split(text) if part.strip()]


def plain_text_sentences(lines: Iterable[str]) -> Iterator[str]:
    """Sentences of a plain text: lines starting with # are comments, and each paragraph is split apart."""
    paragraph: list[str] = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("#"):
            continue
        if stripped:
            paragraph.append(stripped)
            continue
        yield from split_sentences(" ".join(paragraph))
        paragraph = []
    yield from split_sentences(" ".join(paragraph))


def conllu_sentences(lines: Iterable[str]) -> Iterator[str]:
    """The raw text of each sentence of a CoNLL-U file, read from its '# text = ...' comment line."""
    for line in lines:
        if line.startswith("# text = "):
            yield line[len("# text = ") :].strip()


def read_sentences(path: Path) -> list[list[str]]:
    """The tokenised sentences of a .conllu file or of a plain text file, empty sentences left aside."""
    with open(path, encoding="utf-8") as handle:
        reader = conllu_sentences if path.suffix == ".conllu" else plain_text_sentences
        sentences = [tokenize(sentence) for sentence in reader(handle)]
    return [sentence for sentence in sentences if sentence]


def letters(sentence: Sequence[str]) -> list[str]:
    """A tokenised sentence as a sequence of characters, with _ between tokens: the unit of letter models.

    ['o', 'pato'] -> ['o', '_', 'p', 'a', 't', 'o']
    """
    return list("_".join(sentence))
