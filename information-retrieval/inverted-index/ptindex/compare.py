"""The stemmer of this work against NLTK's RSLPStemmer, both reading the same rules.

NLTK reads its rules from seven files with tabs. write_nltk_rules() writes the steps of a rule file in that
format into a temporary folder, so nothing of NLTK's own data is needed.
"""

import tempfile
from collections.abc import Iterable, Iterator, Mapping
from contextlib import contextmanager
from pathlib import Path
from typing import NamedTuple

from ptindex.rslp import Stemmer, Step, nltk_style
from ptindex.text import fold_accents

# The number of each step in the names of NLTK's files.
NLTK_FILES = (
    "Plural",
    "Feminine",
    "Adverb",
    "Augmentative",
    "Noun",
    "Verb",
    "Vowel",
)


class NltkMissing(Exception):
    def __init__(self) -> None:
        super().__init__(
            "NLTK is not installed; it is in the python image, so run this in the container"
        )


class Comparison(NamedTuple):
    words: int
    same_reading: list[tuple[str, str, str]]
    """Words where the two programs differ when both read the rules as NLTK does: word, ours, NLTK's."""
    file_reading: list[tuple[str, str, str]]
    """Words where the order and the exceptions of the rule file give another stem than NLTK's."""


def write_nltk_rules(steps: Mapping[str, Step], folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for number, name in enumerate(NLTK_FILES):
        lines = [
            "\t".join(
                (
                    f'"{rule.suffix}"',
                    str(rule.min_stem),
                    f'"{rule.replacement}"',
                    ",".join(f'"{word}"' for word in rule.exceptions),
                )
            )
            for rule in steps[name].rules
        ]
        (folder / f"step{number}.pt").write_text(
            "\n".join(lines) + "\n", encoding="utf-8", newline="\n"
        )


@contextmanager
def nltk_stemmer(steps: Mapping[str, Step]) -> Iterator:
    """NLTK's RSLPStemmer with these rules. NLTK remembers the files it read by their name, so its memory is
    cleared before and after."""
    try:
        import nltk
        from nltk.stem import RSLPStemmer
    except ImportError as error:
        raise NltkMissing from error
    with tempfile.TemporaryDirectory() as folder:
        write_nltk_rules(steps, Path(folder) / "stemmers" / "rslp")
        nltk.data.clear_cache()
        nltk.data.path.insert(0, folder)
        try:
            yield RSLPStemmer()
        finally:
            nltk.data.path.remove(folder)
            nltk.data.clear_cache()


def compare(steps: Mapping[str, Step], words: Iterable[str]) -> Comparison:
    """Stem every word with both programs. The accents are left out of the second comparison: NLTK keeps
    them."""
    ours, as_nltk = Stemmer(steps), nltk_style(steps)
    same, file = [], []
    count = 0
    with nltk_stemmer(steps) as theirs:
        for word in words:
            count += 1
            expected = theirs.stem(word)
            if (found := as_nltk.stem(word)) != expected:
                same.append((word, found, expected))
            if (found := ours.stem(word)) != fold_accents(expected):
                file.append((word, found, expected))
    return Comparison(count, same, file)
