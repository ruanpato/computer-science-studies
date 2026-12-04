r"""What the scraper prints, and how to read the headlines back from it.

headlines.py of self-study/news-scraper writes for people, not for programs. With "br" as the answer, it prints

    Choose
    -> ______ (110 of them, after the prompt when the answer came from a pipe)

    ESC[31m
                     HEADLINES: G1.GLOBO                    ESC[m     the title, centred in 110 columns
    ______
                                                                      a line with nothing
    -> A headline                                                     one line for each headline
    ->                                                                a headline whose first line was empty
    ______

with a title, a rule and the headlines of each site in turn. Before the first title there may be the lines of
its help, which also start with "->" and are not headlines.

A capture is that text in a file whose name starts with the date it was made: 2026-03-16.txt, or
2026-03-16-0730.txt when there is more than one in a day.
"""

import codecs
import os
import re
import subprocess
import sys
from collections.abc import Sequence
from datetime import date
from pathlib import Path
from typing import NamedTuple

from headline_search import paths

ESCAPES = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
CONTROLS = re.compile(r"[\x00-\x1f\x7f-\x9f]")
TITLE = re.compile(r"\s*HEADLINES: (.*\S)\s*")
RULE = re.compile(r"_{20,}\s*")
NAME = re.compile(r"(\d{4}-\d{2}-\d{2})(?:[-_T][A-Za-z0-9_-]*)?")
ITEM = "->"
TIMEOUT = 120


class CaptureError(Exception):
    """A file that is not the output of the scraper, or a scraper that did not finish."""


class Item(NamedTuple):
    site: str
    headline: str


class Capture(NamedTuple):
    """The headlines of one run of the scraper, in the order it printed them, and what was dropped."""

    name: str
    date: str
    items: list[Item]
    sites: list[str]
    blank: int
    unknown: list[int]
    complete: bool


def clean(text: str) -> str:
    """The text in one line, without colours and other control characters, so that a headline can be shown
    in a terminal whatever the site wrote in it."""
    return " ".join(CONTROLS.sub(" ", ESCAPES.sub("", text)).split())


def date_of(name: str) -> str:
    match = NAME.fullmatch(name)
    try:
        return date.fromisoformat(match.group(1) if match else "").isoformat()
    except ValueError:
        raise CaptureError(
            f'the name "{name}" does not start with a date; use one like 2026-03-16 or 2026-03-16-0730'
        ) from None


def decode(data: bytes) -> str:
    """UTF-8, or the UTF-16 with a mark at the start that Windows PowerShell 5.1 writes with ">"."""
    if data.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        return data.decode("utf-16")
    return data.decode("utf-8-sig")


def parse(text: str, name: str) -> Capture:
    """Only a line feed ends a line: a headline may have other characters that str.splitlines() cuts at."""
    items: list[Item] = []
    sites: list[str] = []
    unknown: list[int] = []
    blank, complete = 0, False
    for number, line in enumerate(text.split("\n"), 1):
        plain = ESCAPES.sub("", line).rstrip("\r")
        title = TITLE.fullmatch(plain)
        if title:
            sites.append(clean(title.group(1)))
            complete = False
        elif not sites or not plain.strip():
            continue
        elif plain.startswith(ITEM):
            headline = clean(plain.removeprefix(ITEM))
            if headline:
                items.append(Item(sites[-1], headline))
            else:
                blank += 1
            complete = False
        elif RULE.fullmatch(plain):
            complete = True
        else:
            unknown.append(number)
    if not sites:
        raise CaptureError(
            f'{name} has no line with "HEADLINES: " and a site, so it is not the output of the scraper'
        )
    return Capture(name, date_of(name), items, sites, blank, unknown, complete)


def read(path: Path) -> Capture:
    try:
        return parse(decode(path.read_bytes()), path.stem)
    except UnicodeDecodeError:
        raise CaptureError(
            f"{path} is not in UTF-8 or UTF-16; make it with the command collect, or set PYTHONUTF8=1 before "
            "running the scraper"
        ) from None


def captures_in(folder: Path) -> list[Path]:
    return sorted(folder.glob("*.txt"))


def run_scraper(recorded: bool = False) -> str:
    """What the scraper prints for "br". With recorded, it reads the invented pages of its own tests, and
    otherwise it downloads the front pages of the two sites."""
    program: Sequence[str] = ("headlines.py",)
    if recorded:
        program = ("tests/offline.py", "headlines.py")
    environment = {
        **os.environ,
        "PYTHONIOENCODING": "utf-8",
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    try:
        done = subprocess.run(
            [sys.executable, *program],
            cwd=paths.SCRAPER,
            env=environment,
            input=b"br\n",
            capture_output=True,
            timeout=TIMEOUT,
            check=False,
        )
    except subprocess.TimeoutExpired:
        raise CaptureError(f"the scraper gave no answer in {TIMEOUT} seconds") from None
    if done.returncode:
        lines = done.stderr.decode("utf-8", "replace").strip().splitlines()
        raise CaptureError(
            f"the scraper stopped with status {done.returncode}: {clean(lines[-1]) if lines else 'no message'}\n"
            "It needs the network, requests and beautifulsoup4; the containers of ./run have no network, so run "
            "collect natively, as the README shows, or add --recorded to read its invented pages."
        )
    return done.stdout.decode("utf-8").replace("\r\n", "\n")


def save(text: str, folder: Path, name: str) -> Path:
    """Keep a capture. A file that is already there is never replaced."""
    date_of(name)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name}.txt"
    try:
        with open(path, "x", encoding="utf-8", newline="") as handle:
            handle.write(text)
    except FileExistsError:
        raise CaptureError(f"{path} is already there; give another --name") from None
    return path
