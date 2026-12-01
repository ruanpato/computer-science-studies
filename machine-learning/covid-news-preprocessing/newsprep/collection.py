"""The news collection: one CSV file with a header and seven columns per article.

The columns are an unnamed row number, authors (a Python-style list of names, "[]" when there is none),
title, publish_date ("YYYY-MM-DD H:MM"), description, text and url. A field may hold line breaks inside its
quotes. A row is malformed when its row number is not a number or its date is not a date: in the CBC file
one row has the pieces of a text where the row number and the date should be.

Articles that repeat every field but the row number are duplicates; the pipeline keeps the first of them.
Articles that share only their text (the same story under two addresses or dates) are counted but kept.
"""

import ast
import csv
import re
import statistics
import sys
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

COLUMNS = ("", "authors", "title", "publish_date", "description", "text", "url")
FIELDS = ("title", "description", "text")
DATE = re.compile(r"^(\d{4})-(\d{2})-(\d{2}) (\d{1,2}):(\d{2})$")
WORDS = re.compile(r"\S+")


@dataclass(frozen=True)
class Article:
    row: int  # the position of the row among the data rows of the file, from 0
    key: str  # the first column, the row number the file was saved with
    authors: tuple[str, ...]
    title: str
    publish_date: str
    description: str
    text: str
    url: str

    @property
    def well_formed(self) -> bool:
        return self.key.isdigit() and DATE.match(self.publish_date) is not None

    @property
    def date(self) -> str:
        """The publication date in ISO 8601, "2020-05-03T01:30", or "" when the row is malformed."""
        match = DATE.match(self.publish_date)
        if not match:
            return ""
        year, month, day, hour, minute = match.groups()
        return f"{year}-{month}-{day}T{int(hour):02d}:{minute}"

    def content(self) -> tuple:
        return (
            self.authors,
            self.title,
            self.publish_date,
            self.description,
            self.text,
            self.url,
        )

    def field(self, name: str) -> str:
        return getattr(self, name)


def parse_authors(value: str) -> tuple[str, ...]:
    try:
        names = ast.literal_eval(value)
    except (ValueError, SyntaxError):
        return (value,) if value.strip() else ()
    if isinstance(names, (list, tuple)):
        return tuple(str(name) for name in names)
    return (str(names),)


def read(path: Path) -> list[Article]:
    """Every data row of the file, malformed ones included, in order."""
    csv.field_size_limit(sys.maxsize)
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        header = next(reader, None)
        if header is None or tuple(header) != COLUMNS:
            raise ValueError(
                f"{path.name}: expected the header {','.join(COLUMNS)}, found {header}"
            )
        articles = []
        for row, values in enumerate(reader):
            if len(values) != len(COLUMNS):
                raise ValueError(
                    f"{path.name}: data row {row} has {len(values)} fields, not {len(COLUMNS)}"
                )
            key, authors, title, date, description, text, url = values
            articles.append(
                Article(
                    row,
                    key,
                    parse_authors(authors),
                    title,
                    date,
                    description,
                    text,
                    url,
                )
            )
    return articles


@dataclass(frozen=True)
class Selection:
    kept: list[Article]
    malformed: list[Article]
    duplicates: list[Article]


def select(articles: Iterable[Article], keep_duplicates: bool = False) -> Selection:
    """The articles to process: well-formed ones, and only the first of each group of duplicates."""
    kept, malformed, duplicates = [], [], []
    seen: set[tuple] = set()
    for article in articles:
        if not article.well_formed:
            malformed.append(article)
            continue
        content = article.content()
        if content in seen and not keep_duplicates:
            duplicates.append(article)
            continue
        seen.add(content)
        kept.append(article)
    return Selection(kept, malformed, duplicates)


@dataclass(frozen=True)
class FieldSummary:
    name: str
    empty: int
    distinct: int
    words_min: int
    words_median: float
    words_max: int
    words_total: int


@dataclass(frozen=True)
class Description:
    rows: int
    malformed: int
    duplicates: int
    kept: int
    fields: list[FieldSummary]
    first_date: str
    last_date: str
    months: list[tuple[str, int]]
    same_text: int
    without_authors: int
    without_url: int
    file_bytes: int


def summarise_field(name: str, values: list[str]) -> FieldSummary:
    counts = [len(WORDS.findall(v)) for v in values] or [0]
    return FieldSummary(
        name,
        sum(1 for v in values if not v.strip()),
        len(set(values)),
        min(counts),
        statistics.median(counts),
        max(counts),
        sum(counts),
    )


def describe(path: Path) -> Description:
    """The size of the file and of each field, counted on the articles the pipeline keeps."""
    articles = read(path)
    chosen = select(articles)
    kept = chosen.kept
    dates = sorted(a.date for a in kept)
    months = Counter(d[:7] for d in dates)
    return Description(
        rows=len(articles),
        malformed=len(chosen.malformed),
        duplicates=len(chosen.duplicates),
        kept=len(kept),
        fields=[
            summarise_field(name, [a.field(name) for a in kept]) for name in FIELDS
        ],
        first_date=dates[0] if dates else "",
        last_date=dates[-1] if dates else "",
        months=sorted(months.items()),
        same_text=len(kept) - len({a.text for a in kept}),
        without_authors=sum(1 for a in kept if not a.authors),
        without_url=sum(1 for a in kept if not a.url.strip()),
        file_bytes=path.stat().st_size,
    )
