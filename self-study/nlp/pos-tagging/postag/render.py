"""Coloured tags, tables and the confusion matrix as lines of text."""

from collections.abc import Sequence

import numpy as np

from postag.corpus import TAGS
from postag.evaluate import Report
from postag.tagger import Tagged

COLOURS = {
    "NOUN": "32",
    "PROPN": "36",
    "VERB": "31",
    "AUX": "91",
    "ADJ": "33",
    "ADV": "35",
    "DET": "34",
    "PRON": "94",
    "NUM": "95",
    "ADP": "90",
    "CCONJ": "90",
    "SCONJ": "90",
    "INTJ": "93",
}


class Style:
    """ANSI colours, or none with --no-color, the NO_COLOR variable or an output that is not a terminal."""

    def __init__(self, enabled: bool) -> None:
        self.enabled = enabled

    def _paint(self, code: str, text: str) -> str:
        return f"\033[{code}m{text}\033[0m" if self.enabled else text

    def bold(self, text: str) -> str:
        return self._paint("1", text)

    def green(self, text: str) -> str:
        return self._paint("32", text)

    def red(self, text: str) -> str:
        return self._paint("31", text)

    def dim(self, text: str) -> str:
        return self._paint("2", text)

    def tag(self, tag: str, text: str) -> str:
        return self._paint(COLOURS[tag], text) if tag in COLOURS else text


def tagged_line(words: Sequence[str], tags: Sequence[str], style: Style) -> str:
    return " ".join(
        style.tag(tag, word) + style.dim("/") + style.tag(tag, tag)
        for word, tag in zip(words, tags, strict=True)
    )


def tagged_table(
    words: Sequence[str], tagged: Tagged, known: Sequence[bool], style: Style
) -> list[str]:
    """One row per word: the tag, what it stands for, its posterior, and whether the word was in training."""
    width = max(4, *(len(word) for word in words)) + 2
    lines = [style.bold(f"{'word':<{width}}{'tag':<7}{'meaning':<27}{'P(tag)':>7}")]
    for t, (word, tag) in enumerate(zip(words, tagged.tags, strict=True)):
        line = f"{word:<{width}}" + style.tag(tag, f"{tag:<7}") + f"{TAGS[tag]:<27}"
        if tagged.confidence is not None:
            share = f"{tagged.confidence[t]:>7.3f}"
            line += style.red(share) if tagged.confidence[t] < 0.9 else share
        lines.append(line + ("" if known[t] else "  new word"))
    return lines


def percent(value: float) -> str:
    return "-" if np.isnan(value) else f"{value:.2%}"


def accuracy_table(
    rows: Sequence[tuple[str, Report]], style: Style, width: int = 26
) -> list[str]:
    """One row per tagger; the highest accuracy of each column in green."""
    columns = (
        ("all words", lambda r: r.accuracy),
        ("known", lambda r: r.known_accuracy),
        ("unknown", lambda r: r.unknown_accuracy),
        ("sentences", lambda r: r.sentence_accuracy),
    )
    lines = [
        style.bold(
            f"{'tagger':<{width}}" + "".join(f"{name:>11}" for name, _ in columns)
        )
    ]
    best = [
        max((value(r) for _, r in rows if not np.isnan(value(r))), default=None)
        for _, value in columns
    ]
    for name, report in rows:
        line = f"{name:<{width}}"
        for (_, value), top in zip(columns, best, strict=True):
            cell = f"{percent(value(report)):>11}"
            line += style.green(cell) if value(report) == top else cell
        lines.append(line)
    return lines


def matrix_table(report: Report, style: Style) -> list[str]:
    """Rows are the real tags and columns the tags given; '.' is zero."""
    width = max(6, len(str(report.matrix.max())) + 1)
    lines = [
        style.bold(f"{'real':<7}" + "".join(f"{tag:>{width}}" for tag in report.tags))
    ]
    for i, tag in enumerate(report.tags):
        real = report.matrix[i].sum()
        line = style.bold(f"{tag:<7}")
        for j, count in enumerate(report.matrix[i]):
            cell = f"{count if count else '.':>{width}}"
            if i == j and count:
                cell = style.green(cell)
            elif count and count >= 0.05 * real:
                cell = style.red(cell)
            line += cell
        lines.append(line)
    return lines


def score_table(report: Report, style: Style) -> list[str]:
    lines = [
        style.bold(f"{'tag':<7}{'words':>7}{'precision':>11}{'recall':>9}{'F1':>9}")
    ]
    for row in report.scores():
        lines.append(
            f"{row.tag:<7}{row.count:>7,}{row.precision:>11.4f}{row.recall:>9.4f}{row.f1:>9.4f}"
        )
    return lines


def confusion_lines(report: Report, top: int, style: Style) -> list[str]:
    lines = [style.bold(f"{'real':<7}{'given':<7}{'times':>6}  seen most in")]
    for real, given, count, words in report.confusions(top):
        lines.append(f"{real:<7}{given:<7}{count:>6}  {', '.join(words)}")
    return lines
