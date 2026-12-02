"""The log of submissions, submissions.md: one row per file sent to Kaggle, with the date, the model, the
subject of the commit it was made from, the SHA-256 of the file, the cross-validation accuracy and the public
score. The SHA-256 identifies a submission, since predict writes the same bytes from the same code, data and
seed, while the hash of a commit changes when the history is rebased.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from titanic.data import WORK

LOG = WORK / "submissions.md"
HEADER = (
    "#",
    "Date",
    "Model",
    "Commit subject",
    "Submission SHA-256",
    "CV accuracy",
    "Public score",
)
_SHA = re.compile(r"^`?([0-9a-f]{64})`?$")


@dataclass(frozen=True)
class Entry:
    number: int
    date: str
    model: str
    subject: str
    sha256: str
    cv: float
    public: float


class BadLog(ValueError):
    pass


def _cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def parse(text: str) -> list[Entry]:
    """The entries of the table whose header is HEADER; BadLog names the first line that does not fit."""
    lines = text.splitlines()
    try:
        start = next(i for i, line in enumerate(lines) if tuple(_cells(line)) == HEADER)
    except StopIteration:
        raise BadLog(f"no table with the header | {' | '.join(HEADER)} |") from None
    entries = []
    for number, line in enumerate(lines[start + 2 :], start=start + 3):
        if not line.strip().startswith("|"):
            break
        cells = _cells(line)
        if len(cells) != len(HEADER):
            raise BadLog(f"line {number}: {len(cells)} cells, not {len(HEADER)}")
        n, day, model, subject, sha, cv, public = cells
        try:
            date.fromisoformat(day)
        except ValueError:
            raise BadLog(f"line {number}: the date {day!r} is not YYYY-MM-DD") from None
        match = _SHA.match(sha)
        if not match:
            raise BadLog(f"line {number}: {sha!r} is not a SHA-256")
        try:
            entry = Entry(
                int(n), day, model, subject, match.group(1), float(cv), float(public)
            )
        except ValueError:
            raise BadLog(
                f"line {number}: the number, the accuracy or the score is not a number"
            ) from None
        if not (0 <= entry.cv <= 1 and 0 <= entry.public <= 1):
            raise BadLog(f"line {number}: an accuracy outside 0 to 1")
        if entry.number != len(entries) + 1:
            raise BadLog(
                f"line {number}: submission {entry.number}, expected {len(entries) + 1}"
            )
        if not subject:
            raise BadLog(f"line {number}: no commit subject")
        entries.append(entry)
    return entries


def read(path: Path = LOG) -> list[Entry]:
    return parse(path.read_text(encoding="utf-8"))
