#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Checks the reference lists of the areas, in docs/references/<area>.md.

For every list it checks:

  * the sections of templates/references.md are there, in order, and no placeholder ({{...}}) or template
    comment is left;
  * each row of a table has a key in backticks, unique in the list, and five cells;
  * each book has an ISBN-13 that starts with 978 or 979 and whose check digit is right;
  * each paper has a DOI with the syntax 10.<registrant>/<suffix>;
  * each standard or manual has a URL;
  * the "Checked" cell starts with a real date, no later than today;
  * the list is named after a folder of the repository, and the README of that folder, in English and in
    Portuguese, links to it. An area without a README is reported as a warning.

It also checks the check digit of every ISBN-13 written in the Markdown files of the repository.

Usage:
    tools/check_references.py            # the repository this script is in
    tools/check_references.py --root DIR # another tree with the same layout

Exits with 1 when there is an error. It only reads and needs no network.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

SECTIONS = [
    "Books",
    "Papers",
    "Standards, manuals and documentation",
    "Datasets",
    "Not verified yet",
]
TABLES = {
    "Books": "ISBN-13",
    "Papers": "DOI",
    "Standards, manuals and documentation": "URL and version",
}
ISBN = re.compile(r"\b97[89](?:[- ]?\d){10}\b")
DOI = re.compile(r"^10\.\d{4,9}/\S+$")
KEY = re.compile(r"^`[a-z0-9][a-z0-9-]*`$")
DATE = re.compile(r"^(\d{4}-\d{2}-\d{2})\b")
URL = re.compile(r"https?://\S+")
SKIP_DIRS = {".git", "build", "node_modules", ".run-test", "data"}


def isbn13_is_valid(text: str) -> bool:
    """True when text, without hyphens or spaces, is an ISBN-13 with a right check digit."""
    digits = re.sub(r"[- ]", "", text)
    if not re.fullmatch(r"97[89]\d{10}", digits):
        return False
    total = sum(int(d) * (1 if i % 2 == 0 else 3) for i, d in enumerate(digits[:12]))
    return (10 - total % 10) % 10 == int(digits[12])


def cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, where: str, text: str) -> None:
        self.errors.append(f"{where}: {text}")

    def warning(self, where: str, text: str) -> None:
        self.warnings.append(f"{where}: {text}")


def check_list(path: Path, root: Path, today: dt.date, report: Report) -> dict[str, int]:
    name = path.relative_to(root).as_posix()
    lines = path.read_text(encoding="utf-8").splitlines()
    counts = {"Books": 0, "Papers": 0, "Standards, manuals and documentation": 0}
    if "{{" in "\n".join(lines) or "<!--" in "\n".join(lines):
        report.error(name, "a placeholder or a comment of the template is left")
    headings = [line[3:].strip() for line in lines if line.startswith("## ")]
    if headings != SECTIONS:
        report.error(name, f"the sections are {headings}, expected {SECTIONS}")
    section = None
    keys: set[str] = set()
    for number, line in enumerate(lines, 1):
        where = f"{name}:{number}"
        if line.startswith("## "):
            section = line[3:].strip()
            continue
        if section not in TABLES or not line.startswith("|"):
            continue
        row = cells(line)
        if row[0] == "Key" or set(line) <= set("|- "):
            continue
        if len(row) != 5:
            report.error(where, f"the row has {len(row)} cells, expected 5")
            continue
        key, _reference, identifier, checked, _used = row
        counts[section] += 1
        if not KEY.match(key):
            report.error(where, f"the key {key} is not a lower-case name in backticks")
        elif key in keys:
            report.error(where, f"the key {key} is used twice")
        keys.add(key)
        if section == "Books" and not isbn13_is_valid(identifier):
            report.error(where, f"{identifier} is not an ISBN-13 with a right check digit")
        if section == "Papers" and not DOI.match(identifier):
            report.error(where, f"{identifier} is not a DOI (10.<registrant>/<suffix>)")
        if section == "Standards, manuals and documentation" and not URL.search(identifier):
            report.error(where, "the standard or manual has no URL")
        match = DATE.match(checked)
        if not match:
            report.error(where, "the Checked cell does not start with a date (YYYY-MM-DD)")
        else:
            try:
                date = dt.date.fromisoformat(match.group(1))
            except ValueError:
                report.error(where, f"{match.group(1)} is not a date")
            else:
                if date > today:
                    report.error(where, f"the date {date} is later than today")
    check_link(path, root, report)
    return counts


def check_link(path: Path, root: Path, report: Report) -> None:
    name = path.relative_to(root).as_posix()
    area = root / path.stem
    if not area.is_dir():
        report.error(name, f"there is no folder {path.stem}/ for this list")
        return
    for readme in ("README.md", "README.pt-BR.md"):
        file = area / readme
        if not file.exists():
            report.warning(name, f"{path.stem}/{readme} does not exist, so nothing links the list from it")
        elif f"../docs/references/{path.name}" not in file.read_text(encoding="utf-8"):
            report.error(name, f"{path.stem}/{readme} does not link to ../docs/references/{path.name}")


def check_isbns_in_markdown(root: Path, report: Report) -> int:
    found = 0
    for file in sorted(root.rglob("*.md")):
        if SKIP_DIRS & set(file.relative_to(root).parts):
            continue
        for number, line in enumerate(file.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            for match in ISBN.finditer(line):
                found += 1
                if not isbn13_is_valid(match.group(0)):
                    where = f"{file.relative_to(root).as_posix()}:{number}"
                    report.error(where, f"{match.group(0)} is not an ISBN-13 with a right check digit")
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today(), help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    root = args.root.resolve()
    report = Report()
    totals = {"Books": 0, "Papers": 0, "Standards, manuals and documentation": 0}
    lists = sorted((root / "docs" / "references").glob("*.md"))
    for path in lists:
        for section, count in check_list(path, root, args.today, report).items():
            totals[section] += count
    isbns = check_isbns_in_markdown(root, report)
    for line in report.warnings:
        print(f"WARNING {line}")
    for line in report.errors:
        print(f"ERROR   {line}")
    print(
        f"checked {len(lists)} lists: {totals['Books']} books, {totals['Papers']} papers, "
        f"{totals['Standards, manuals and documentation']} standards and manuals; "
        f"{isbns} ISBNs in the Markdown files | {len(report.errors)} error(s), {len(report.warnings)} warning(s)"
    )
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main())
