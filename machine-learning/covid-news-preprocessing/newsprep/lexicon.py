"""Lemmatisation with the morphy algorithm of WordNet, read from the WordNet 3.0 archive.

WordNet lists the lemmas of English nouns, verbs, adjectives and adverbs in its index files, and the
irregular inflections ("mice" -> "mouse", "went" -> "go") in one exception list per part of speech. morphy
finds the lemmas of a word for one part of speech:

1. if the word is in the exception list of that part of speech, the candidates are the word and its base
   forms there; otherwise they are the word and what each detachment rule makes of it, a rule being a
   suffix and what replaces it ("-ies" -> "-y", "-ing" -> "-e");
2. the lemmas are the candidates that the index lists for that part of speech, in order, without repeats.

This is the part of WordNet's morphy for single words, with the rules applied once, as NLTK 3.10 implements
it in WordNetCorpusReader._morphy; the tests compare the two on more than 300,000 pairs of a word and a part
of speech.

The lemmatiser has no part-of-speech tagger, so it looks at the four parts of speech and picks the lemma
whose sense in WordNet was tagged most often in the SemCor corpus (the tagsense_cnt field of the index); a
tie goes to noun, then verb, adjective and adverb, and then to the shorter lemma. A hyphenated word that
WordNet does not list keeps its head and has its last part lemmatised ("care-workers" -> "care-worker").
"""

import tarfile
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from pathlib import Path

from newsprep.paths import WORDNET, checked

POS = ("n", "v", "a", "r")
POS_NAMES = {"n": "noun", "v": "verb", "a": "adjective", "r": "adverb"}
FILE_POS = {"n": "noun", "v": "verb", "a": "adj", "r": "adv"}

RULES: dict[str, tuple[tuple[str, str], ...]] = {
    "n": (
        ("s", ""),
        ("ses", "s"),
        ("ves", "f"),
        ("xes", "x"),
        ("zes", "z"),
        ("ches", "ch"),
        ("shes", "sh"),
        ("men", "man"),
        ("ies", "y"),
    ),
    "v": (
        ("s", ""),
        ("ies", "y"),
        ("es", "e"),
        ("es", ""),
        ("ed", "e"),
        ("ed", ""),
        ("ing", "e"),
        ("ing", ""),
    ),
    "a": (("er", ""), ("est", ""), ("er", "e"), ("est", "e")),
    "r": (),
}


@dataclass(frozen=True)
class Candidate:
    pos: str
    lemma: str
    tagged: int
    via: str  # "itself", "exception" or "rule"


@dataclass(frozen=True)
class Decision:
    word: str
    lemma: str
    candidates: tuple[Candidate, ...]
    reason: str
    chosen: Candidate | None = None


@dataclass
class Lexicon:
    """The lemmas of each part of speech with their tagged sense counts, and the exception lists."""

    name: str
    tagged: dict[str, dict[str, int]] = field(default_factory=dict)
    exceptions: dict[str, dict[str, tuple[str, ...]]] = field(
        default_factory=lambda: {pos: {} for pos in POS}
    )

    def add(self, lemma: str, pos: str, tagged: int = 0) -> None:
        self.tagged.setdefault(lemma, {})[pos] = tagged

    def has(self, lemma: str, pos: str) -> bool:
        return pos in self.tagged.get(lemma, ())

    def size(self) -> dict[str, int]:
        counts = dict.fromkeys(POS, 0)
        for by_pos in self.tagged.values():
            for pos in by_pos:
                counts[pos] += 1
        return counts

    def morphy(self, word: str, pos: str) -> list[str]:
        """The lemmas of word for one part of speech, in the order WordNet's morphy finds them."""
        return [lemma for lemma, _ in self._morphy(word, pos)]

    def _morphy(self, word: str, pos: str) -> list[tuple[str, str]]:
        bases = self.exceptions[pos].get(word)
        if bases is not None:
            forms = [(word, "itself")] + [(base, "exception") for base in bases]
        else:
            forms = [(word, "itself")] + [
                (word[: -len(old)] + new, "rule")
                for old, new in RULES[pos]
                if word.endswith(old)
            ]
        found, seen = [], set()
        for form, via in forms:
            if form not in seen and self.has(form, pos):
                seen.add(form)
                found.append((form, via))
        return found

    def candidates(self, word: str) -> list[Candidate]:
        return [
            Candidate(pos, lemma, self.tagged[lemma][pos], via)
            for pos in POS
            for lemma, via in self._morphy(word, pos)
        ]


def best(candidates: Iterable[Candidate]) -> Candidate | None:
    """The candidate tagged most often; then noun, verb, adjective, adverb; then the shorter lemma."""
    return min(
        candidates,
        key=lambda c: (-c.tagged, POS.index(c.pos), len(c.lemma), c.lemma),
        default=None,
    )


class Lemmatizer:
    """The lemma of a lower-case word, with a cache: a collection repeats its words many times."""

    def __init__(self, lexicon: Lexicon) -> None:
        self.lexicon = lexicon
        self._cache: dict[str, str] = {}

    def lemma(self, word: str) -> str:
        lemma = self._cache.get(word)
        if lemma is None:
            lemma = self._cache[word] = self.decide(word).lemma
        return lemma

    def decide(self, word: str) -> Decision:
        candidates = tuple(self.lexicon.candidates(word))
        chosen = best(candidates)
        if chosen is not None:
            others = {c.lemma for c in candidates} - {chosen.lemma}
            reason = (
                f"{POS_NAMES[chosen.pos]} {chosen.lemma!r}"
                + (" (from the exception list)" if chosen.via == "exception" else "")
                + (" (by a detachment rule)" if chosen.via == "rule" else "")
                + f", {chosen.tagged} tagged senses"
                + (f"; also possible: {', '.join(sorted(others))}" if others else "")
            )
            return Decision(word, chosen.lemma, candidates, reason, chosen)
        head, dash, last = word.rpartition("-")
        if dash and head and last:
            inner = self.decide(last)
            if inner.lemma != last:
                return Decision(
                    word,
                    f"{head}-{inner.lemma}",
                    inner.candidates,
                    f"not in {self.lexicon.name}; its last part: {inner.reason}",
                    inner.chosen,
                )
        return Decision(word, word, (), f"not in {self.lexicon.name}; kept as it is")


def parse_index(lines: Iterable[str]) -> Iterator[tuple[str, str, int]]:
    """(lemma, part of speech, tagged sense count) for each entry of a WordNet index file.

    An entry is: lemma pos synset_cnt p_cnt [ptr_symbol...] sense_cnt tagsense_cnt synset_offset...; the
    licence at the top of the file is indented by two spaces and is skipped.
    """
    for line in lines:
        if not line.strip() or line.startswith("  "):
            continue
        parts = line.split()
        pointers = int(parts[3])
        yield parts[0], parts[1], int(parts[5 + pointers])


def parse_exceptions(lines: Iterable[str]) -> dict[str, tuple[str, ...]]:
    """inflected form -> base forms, from a WordNet exception file: one form and its bases per line."""
    table: dict[str, tuple[str, ...]] = {}
    for line in lines:
        parts = line.split()
        if len(parts) >= 2:
            table[parts[0]] = tuple(parts[1:])
    return table


def read_wordnet(path: Path | None = None) -> Lexicon:
    """The lexicon of WordNet 3.0, read from the archive without unpacking it."""
    path = checked(WORDNET, path)
    lexicon = Lexicon("WordNet 3.0")
    wanted = {f"WordNet-3.0/dict/index.{FILE_POS[pos]}": pos for pos in POS}
    wanted |= {f"WordNet-3.0/dict/{FILE_POS[pos]}.exc": pos for pos in POS}
    with tarfile.open(path, "r:gz") as archive:
        for member in archive:
            pos = wanted.get(member.name)
            if pos is None:
                continue
            handle = archive.extractfile(member)
            assert handle is not None
            lines = handle.read().decode("utf-8").splitlines()
            if "/index." in member.name:
                for lemma, _, tagged in parse_index(lines):
                    lexicon.add(lemma, pos, tagged)
            else:
                lexicon.exceptions[pos] = parse_exceptions(lines)
    return lexicon


def read_sample(path: Path) -> Lexicon:
    """A small lexicon written by hand, for the tests and the demo when WordNet has not been fetched.

    Lines are "lemma <pos> <lemma> <tagged senses>" or "exception <pos> <form> <base>..."; # starts a
    comment.
    """
    lexicon = Lexicon(f"the sample lexicon {path.name}")
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        parts = line.split("#", 1)[0].split()
        if not parts:
            continue
        if parts[0] == "lemma" and len(parts) == 4 and parts[1] in POS:
            lexicon.add(parts[2], parts[1], int(parts[3]))
        elif parts[0] == "exception" and len(parts) >= 4 and parts[1] in POS:
            lexicon.exceptions[parts[1]][parts[2]] = tuple(parts[3:])
        else:
            raise ValueError(
                f"{path.name}:{number}: expected 'lemma <pos> <lemma> <count>' or "
                f"'exception <pos> <form> <base>...', with pos one of n, v, a, r"
            )
    return lexicon
