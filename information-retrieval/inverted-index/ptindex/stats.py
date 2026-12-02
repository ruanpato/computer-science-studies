"""Figures about an index and about the words of a collection."""

import math
from collections import Counter
from collections.abc import Iterable, Sequence
from typing import NamedTuple

from ptindex.analysis import Analyzer
from ptindex.codes import CODECS
from ptindex.index import Index
from ptindex.text import PIECE, fold_accents, normalize, split_piece


class Step(NamedTuple):
    """The tokens and the distinct words (types) of a collection after a step of the analysis."""

    name: str
    tokens: int
    types: int


def written_pieces(texts: Iterable[str]) -> Counter[str]:
    written: Counter[str] = Counter()
    for text in texts:
        written.update(PIECE.findall(normalize(text)))
    return written


def vocabulary_steps(
    written: Counter[str], analyzer: Analyzer
) -> tuple[list[Step], Counter[str]]:
    """The vocabulary after each step, and the number of times each lower-case word occurs."""
    words: Counter[str] = Counter()
    kept: Counter[str] = Counter()
    for piece, count in written.items():
        for word, _, _, clitic in split_piece(piece):
            words[word] += count
            if not clitic and word not in analyzer.stopwords:
                kept[word] += count
    folded: Counter[str] = Counter()
    stems: Counter[str] = Counter()
    for word, count in kept.items():
        folded[fold_accents(word)] += count
        stems[analyzer.analyse_word(word)[0] or ""] += count
    return [
        Step("pieces as written", written.total(), len(written)),
        Step("tokens in lower case", words.total(), len(words)),
        Step("without stopwords and clitics", kept.total(), len(kept)),
        Step("  folding the accents only", folded.total(), len(folded)),
        Step("  stemming, then folding: the terms", stems.total(), len(stems)),
    ], words


class Zipf(NamedTuple):
    """The line log10(frequency) = log10(scale) - exponent * log10(rank)."""

    exponent: float
    scale: float

    def at(self, rank: float) -> float:
        return self.scale / rank**self.exponent


def log_ranks(count: int, points: int = 60) -> list[int]:
    """Ranks from 1 to count, at about the same distance on a logarithmic axis."""
    top = math.log(count)
    return sorted({round(math.exp(top * i / (points - 1))) for i in range(points)})


def fit_zipf(frequencies: Sequence[int]) -> Zipf:
    """The least-squares line over the frequencies at ranks evenly spaced on the logarithmic axis, so that
    the many words that occur once do not decide it."""
    ranks = log_ranks(len(frequencies))
    xs = [math.log10(rank) for rank in ranks]
    ys = [math.log10(frequencies[rank - 1]) for rank in ranks]
    mean_x, mean_y = sum(xs) / len(xs), sum(ys) / len(ys)
    spread = sum((x - mean_x) ** 2 for x in xs)
    slope = (
        sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys, strict=True)) / spread
        if spread
        else 0.0
    )
    return Zipf(-slope, 10 ** (mean_y - slope * mean_x))


def zipf_plot(
    frequencies: Sequence[int], line: Zipf, width: int = 64, height: int = 16
) -> list[str]:
    """Rank against frequency on logarithmic axes: * is a word of the collection, . is the fitted line."""
    top_x = math.log10(max(len(frequencies), 10))
    top_y = math.log10(max(frequencies[0], 10))
    grid = [[" "] * width for _ in range(height)]

    def put(rank: float, frequency: float, mark: str) -> None:
        if frequency < 1:
            return
        column = round(math.log10(rank) / top_x * (width - 1))
        row = height - 1 - round(math.log10(frequency) / top_y * (height - 1))
        if 0 <= row < height and 0 <= column < width:
            grid[row][column] = mark

    for column in range(width):
        rank = 10 ** (column / (width - 1) * top_x)
        put(rank, line.at(rank), ".")
    for column in range(width):
        rank = min(
            len(frequencies), max(1, round(10 ** (column / (width - 1) * top_x)))
        )
        put(rank, frequencies[rank - 1], "*")
    label = len(f"{frequencies[0]:,}")
    lines = []
    for row, cells in enumerate(grid):
        name = f"{frequencies[0]:,}" if row == 0 else "1" if row == height - 1 else ""
        lines.append(f"{name:>{label}} |{''.join(cells)}".rstrip())
    lines.append(" " * label + " +" + "-" * width)
    last = f"{len(frequencies):,}"
    lines.append(" " * (label + 2) + "1" + last.rjust(width - 1))
    return lines


def list_lengths(index: Index) -> list[tuple[str, int, int]]:
    """How many terms, and how many of the postings, have a posting list of each size."""
    bounds = [1, 10, 100, 1_000, 10_000, 100_000_000]
    names = ["1", "2 to 10", "11 to 100", "101 to 1,000", "1,001 to 10,000", "more"]
    terms, postings = [0] * len(bounds), [0] * len(bounds)
    for info in index.terms.values():
        bucket = next(i for i, bound in enumerate(bounds) if info.df <= bound)
        terms[bucket] += 1
        postings[bucket] += info.df
    return [row for row in zip(names, terms, postings, strict=True) if row[1]]


class Size(NamedTuple):
    codec: str
    postings: int
    positions: int

    @property
    def total(self) -> int:
        return self.postings + self.positions


def sizes(index: Index) -> list[Size]:
    """The bytes of both kinds of lists in each code."""
    found = []
    for name in ("raw", "vbyte", "gamma"):
        other = index if name == index.codec_name else index.recoded(name)
        found.append(Size(name, len(other.postings_data), len(other.positions_data)))
    assert set(CODECS) == {size.codec for size in found}
    return found
