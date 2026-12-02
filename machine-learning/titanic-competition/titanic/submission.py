"""The submission file: written from predictions, and checked against the format the competition asks.

The file is CSV with the header PassengerId,Survived and one row for each passenger of the test list, in
any order, with Survived equal to 0 or 1. validate lists every problem it finds, so a file is sent only
when the list is empty; the SHA-256 of a file identifies it in submissions.md.
"""

from __future__ import annotations

import csv
import io
from collections.abc import Sequence
from pathlib import Path

from titanic.data import sha256_bytes

HEADER = ("PassengerId", "Survived")


def render(ids: Sequence[int], predictions: Sequence[int]) -> str:
    """The text of a submission: the header, then one row per passenger in the order given, with Unix
    line ends."""
    if len(ids) != len(predictions):
        raise ValueError(f"{len(ids)} passengers and {len(predictions)} predictions")
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(HEADER)
    for passenger, survived in zip(ids, predictions, strict=True):
        if int(survived) not in (0, 1):
            raise ValueError(
                f"passenger {passenger}: the prediction {survived} is not 0 or 1"
            )
        writer.writerow((int(passenger), int(survived)))
    return out.getvalue()


def write(path: Path, ids: Sequence[int], predictions: Sequence[int]) -> str:
    """Writes the submission and returns its SHA-256."""
    data = render(ids, predictions).encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return sha256_bytes(data)


def validate(text: str, test_ids: Sequence[int]) -> list[str]:
    """Every way in which text differs from a valid submission for the passengers test_ids; empty when it
    is valid."""
    problems: list[str] = []
    rows = list(csv.reader(io.StringIO(text.lstrip("﻿"))))
    if not rows:
        return ["the file is empty"]
    header = tuple(cell.strip() for cell in rows[0])
    if header != HEADER:
        problems.append(f"the header is {','.join(header)!r}, not {','.join(HEADER)!r}")
    expected = set(test_ids)
    seen: dict[int, int] = {}
    for line, row in enumerate(rows[1:], start=2):
        if not row:
            problems.append(f"line {line} is empty")
            continue
        if len(row) != 2:
            problems.append(f"line {line} has {len(row)} fields, not 2")
            continue
        try:
            passenger = int(row[0])
        except ValueError:
            problems.append(
                f"line {line}: the PassengerId {row[0]!r} is not a whole number"
            )
            continue
        if passenger in seen:
            problems.append(
                f"line {line}: passenger {passenger} also on line {seen[passenger]}"
            )
        seen.setdefault(passenger, line)
        if passenger not in expected:
            problems.append(
                f"line {line}: passenger {passenger} is not in the test list"
            )
        if row[1].strip() not in ("0", "1"):
            problems.append(f"line {line}: Survived is {row[1]!r}, not 0 or 1")
    missing = sorted(expected - set(seen))
    if missing:
        shown = ", ".join(str(m) for m in missing[:5])
        more = f" and {len(missing) - 5} more" if len(missing) > 5 else ""
        problems.append(
            f"{len(missing)} {'passenger' if len(missing) == 1 else 'passengers'} of the test "
            f"list {'has' if len(missing) == 1 else 'have'} no row: {shown}{more}"
        )
    data_rows = sum(1 for r in rows[1:] if r)
    if data_rows != len(expected):
        problems.append(f"{data_rows} rows under the header, not {len(expected)}")
    return problems


def validate_file(path: Path, test_ids: Sequence[int]) -> list[str]:
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return [f"there is no file {path}"]
    except UnicodeDecodeError:
        return [f"{path} is not UTF-8 text"]
    return validate(text, test_ids)
