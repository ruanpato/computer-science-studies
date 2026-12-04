"""The collection: a CSV file with one headline per row, made from captures of the scraper.

It has the three columns that ptindex reads (KEY; ENUNCIADO, the headline; EXCERTO, empty, because the scraper
prints no text) and three more: DATE, the day of the first capture with the headline; SITE; and SEEN, the number
of captures that had it. ptindex takes HTML out of the texts, so the headline is written with "&" and "<" as
entities and comes back as it was.
"""

import csv
import html
import re
from collections import Counter
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import NamedTuple

from ptindex.collection import CollectionError, Document, plain_text, read_rows
from ptindex.text import normalize

from headline_search.capture import Capture

COLUMNS = ("KEY", "ENUNCIADO", "EXCERTO", "DATE", "SITE", "SEEN")
DAY = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


class Headline(NamedTuple):
    key: str
    text: str
    date: str
    site: str
    seen: int

    @property
    def document(self) -> Document:
        return Document(self.key, self.text, "")


class Merged(NamedTuple):
    """The headlines of some captures, and how many lines only repeated one of them."""

    headlines: list[Headline]
    repeated: int


def merge(captures: Iterable[Capture]) -> Merged:
    """Each headline of each site once. Two headlines are the same when only capitals, spaces or the way of
    writing an accent change. The captures are taken in the order of their names, which is the order of their
    dates, and the key is the date with a number, so a new capture never changes the keys of the older ones."""
    found: dict[tuple[str, str], Headline] = {}
    numbers: Counter[str] = Counter()
    repeated = 0
    for capture in sorted(captures, key=lambda c: (c.date, c.name)):
        here = set()
        for site, text in capture.items:
            same = (site, normalize(text).casefold())
            if same in found:
                repeated += 1
                if same not in here:
                    found[same] = found[same]._replace(seen=found[same].seen + 1)
            else:
                numbers[capture.date] += 1
                key = f"{capture.date.replace('-', '')}-{numbers[capture.date]:03}"
                found[same] = Headline(key, text, capture.date, site, 1)
            here.add(same)
    return Merged(list(found.values()), repeated)


def write(headlines: Sequence[Headline], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(COLUMNS)
        writer.writerows(
            (h.key, html.escape(h.text, quote=False), "", h.date, h.site, h.seen)
            for h in headlines
        )


def read(path: Path) -> list[Headline]:
    headlines = []
    for row in read_rows(path):
        wrong = [column for column in COLUMNS if row.get(column) is None]
        if not wrong:
            wrong = ["DATE"] * (not DAY.fullmatch(row["DATE"]))
            wrong += ["SEEN"] * (not row["SEEN"].isdecimal())
        if wrong:
            raise CollectionError(
                f"{path} is not a file of headlines: {', '.join(wrong)} is missing or wrong"
            )
        headlines.append(
            Headline(
                row["KEY"],
                plain_text(row["ENUNCIADO"]),
                row["DATE"],
                row["SITE"],
                int(row["SEEN"]),
            )
        )
    if not headlines:
        raise CollectionError(f"{path} has no headlines")
    if len({headline.key for headline in headlines}) < len(headlines):
        raise CollectionError(f"{path} has a repeated key")
    return headlines
