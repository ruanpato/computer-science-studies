"""Tagged sentences, from the CoNLL-U files of Universal Dependencies or from the sample text of the work."""

from collections import Counter, defaultdict
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from pathlib import Path

TAGS = {
    "ADJ": "adjective",
    "ADP": "preposition",
    "ADV": "adverb",
    "AUX": "auxiliary verb",
    "CCONJ": "coordinating conjunction",
    "DET": "determiner or article",
    "INTJ": "interjection",
    "NOUN": "noun",
    "NUM": "number",
    "PART": "particle",
    "PRON": "pronoun",
    "PROPN": "proper noun",
    "PUNCT": "punctuation",
    "SCONJ": "subordinating conjunction",
    "SYM": "symbol",
    "VERB": "verb",
    "X": "other",
}

Sentence = list[tuple[str, str]]  # words with their tags


@dataclass
class Corpus:
    """Sentences split into syntactic words, and how the written words that hold two or more were split."""

    sentences: list[Sentence]
    splits: dict[str, Counter[tuple[str, ...]]] = field(default_factory=dict)

    @property
    def tokens(self) -> int:
        return sum(len(sentence) for sentence in self.sentences)


def check_tag(tag: str, place: str) -> str:
    if tag not in TAGS:
        raise ValueError(f"{place}: {tag!r} is not a universal part-of-speech tag")
    return tag


def read_conllu(lines: Iterable[str], name: str = "corpus") -> Corpus:
    """The FORM and UPOS columns. A line 4-5 holds the written word, whose parts are lines 4 and 5."""
    sentences: list[Sentence] = []
    splits: dict[str, Counter[tuple[str, ...]]] = defaultdict(Counter)
    sentence: Sentence = []
    written, parts, last = "", [], 0
    for number, line in enumerate([*lines, ""], 1):
        line = line.rstrip("\r\n")
        if not line:
            if sentence:
                sentences.append(sentence)
            sentence, last = [], 0
            continue
        if line.startswith("#"):
            continue
        columns = line.split("\t")
        if len(columns) != 10:
            raise ValueError(
                f"{name}, line {number}: expected 10 columns separated by tabs"
            )
        index, form, tag = columns[0], columns[1], columns[3]
        if "." in index:  # an empty node, which is not a word of the sentence
            continue
        if "-" in index:
            written, parts, last = form.lower(), [], int(index.split("-")[1])
            continue
        sentence.append((form, check_tag(tag, f"{name}, line {number}")))
        if int(index) <= last:
            parts.append(form.lower())
            if int(index) == last:
                splits[written][tuple(parts)] += 1
    return Corpus(sentences, dict(splits))


def read_sample(lines: Iterable[str], name: str = "sample") -> Corpus:
    """One sentence a line, word/TAG separated by spaces; da=de/ADP+a/DET is one written word with two parts."""
    sentences: list[Sentence] = []
    splits: dict[str, Counter[tuple[str, ...]]] = defaultdict(Counter)
    for number, line in enumerate(lines, 1):
        if not line.strip() or line.startswith("#"):
            continue
        sentence: Sentence = []
        for item in line.split():
            written, _, rest = item.rpartition("=")
            pieces = (rest or item).split("+") if written else [item]
            for piece in pieces:
                word, _, tag = piece.rpartition("/")
                sentence.append((word, check_tag(tag, f"{name}, line {number}")))
            if written:
                words = tuple(piece.rpartition("/")[0].lower() for piece in pieces)
                splits[written.lower()][words] += 1
        sentences.append(sentence)
    return Corpus(sentences, dict(splits))


def read_corpus(path: Path) -> Corpus:
    reader = read_conllu if path.suffix == ".conllu" else read_sample
    with open(path, encoding="utf-8") as lines:
        corpus = reader(lines, path.name)
    if not corpus.sentences:
        raise ValueError(f"{path} has no tagged sentence")
    return corpus


def words_of(sentence: Sentence) -> list[str]:
    return [word for word, _ in sentence]


def tags_of(sentence: Sentence) -> list[str]:
    return [tag for _, tag in sentence]


def tag_counts(sentences: Iterable[Sentence]) -> Iterator[tuple[str, int]]:
    """Each tag with its count, the most frequent first."""
    yield from Counter(tag for s in sentences for _, tag in s).most_common()
