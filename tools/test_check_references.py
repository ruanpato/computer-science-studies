#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Tests tools/check_references.py on small trees made in a temporary folder.

The books of these trees are made up: their ISBNs only have a right or a wrong check digit.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "check_references.py"
spec = importlib.util.spec_from_file_location("check_references", SCRIPT)
check_references = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_references)

GOOD_LIST = """\
# Example area: references

## Books

| Key | Reference | ISBN-13 | Checked | Used for |
|---|---|---|---|---|
| `example2020` | EXAMPLE, Author. A book made up for the tests. 1. ed. Nowhere: Nobody, 2020. | 978-0-00-000000-2 | 2026-11-29, a test | nothing |

## Papers

| Key | Reference | DOI | Checked | Used for |
|---|---|---|---|---|
| `paper2021` | EXAMPLE, Author. A paper made up for the tests. Journal, 1(1), 1-2, 2021. | 10.1234/example.2021 | 2026-11-29, a test | nothing |

## Standards, manuals and documentation

| Key | Reference | URL and version | Checked | Used for |
|---|---|---|---|---|
| `manual` | EXAMPLE. A manual. | <https://example.org/manual>, version 1 | 2026-11-29 | nothing |

## Datasets

Datasets are listed in [`docs/datasets.md`](../datasets.md), with licence and checksum.

## Not verified yet

- EXAMPLE, Author. A book with no ISBN. 1990.
"""
LINK = "See the [references](../docs/references/example-area.md).\n"


class CheckReferencesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "docs" / "references").mkdir(parents=True)
        (self.root / "example-area").mkdir()
        self.write("docs/references/example-area.md", GOOD_LIST)
        self.write("example-area/README.md", LINK)
        self.write("example-area/README.pt-BR.md", LINK)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name: str, text: str) -> None:
        (self.root / name).write_text(text, encoding="utf-8")

    def replace(self, old: str, new: str) -> None:
        self.write("docs/references/example-area.md", GOOD_LIST.replace(old, new))

    def run_check(self) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            status = check_references.main(["--root", str(self.root), "--today", "2026-11-29"])
        return status, out.getvalue()

    def assert_error(self, text: str) -> None:
        status, out = self.run_check()
        self.assertEqual(status, 1, out)
        self.assertIn(text, out)

    def test_the_check_digit_of_known_isbns(self):
        self.assertTrue(check_references.isbn13_is_valid("978-85-216-1747-1"))
        self.assertTrue(check_references.isbn13_is_valid("9780000000002"))
        self.assertFalse(check_references.isbn13_is_valid("978-85-216-1747-2"))
        self.assertFalse(check_references.isbn13_is_valid("977-0-00-000000-2"))
        self.assertFalse(check_references.isbn13_is_valid("85-216-1747-1"))

    def test_a_list_in_the_format_of_the_template_passes(self):
        status, out = self.run_check()
        self.assertEqual(status, 0, out)
        self.assertIn("1 books, 1 papers, 1 standards and manuals", out)
        self.assertIn("0 error(s), 0 warning(s)", out)

    def test_a_wrong_check_digit_is_an_error(self):
        self.replace("978-0-00-000000-2", "978-0-00-000000-3")
        self.assert_error("978-0-00-000000-3 is not an ISBN-13 with a right check digit")

    def test_a_doi_without_its_prefix_is_an_error(self):
        self.replace("10.1234/example.2021", "doi:example.2021")
        self.assert_error("doi:example.2021 is not a DOI")

    def test_a_manual_without_a_url_is_an_error(self):
        self.replace("<https://example.org/manual>, version 1", "version 1")
        self.assert_error("the standard or manual has no URL")

    def test_a_date_later_than_today_is_an_error(self):
        self.replace("| 2026-11-29, a test | nothing |\n\n## Papers", "| 2026-12-01, a test | nothing |\n\n## Papers")
        self.assert_error("the date 2026-12-01 is later than today")

    def test_a_checked_cell_without_a_date_is_an_error(self):
        self.replace("| 2026-11-29 | nothing |", "| last week | nothing |")
        self.assert_error("the Checked cell does not start with a date")

    def test_a_key_used_twice_is_an_error(self):
        self.replace("`paper2021`", "`example2020`")
        self.assert_error("the key `example2020` is used twice")

    def test_a_placeholder_of_the_template_is_an_error(self):
        self.replace("nothing |\n\n## Papers", "{{topics and links}} |\n\n## Papers")
        self.assert_error("a placeholder or a comment of the template is left")

    def test_a_missing_section_is_an_error(self):
        self.replace("## Datasets\n", "")
        self.assert_error("the sections are")

    def test_a_readme_of_the_area_that_does_not_link_the_list_is_an_error(self):
        self.write("example-area/README.pt-BR.md", "No link here.\n")
        self.assert_error("example-area/README.pt-BR.md does not link to ../docs/references/example-area.md")

    def test_an_area_without_a_readme_is_a_warning(self):
        (self.root / "example-area" / "README.md").unlink()
        status, out = self.run_check()
        self.assertEqual(status, 0, out)
        self.assertIn("WARNING docs/references/example-area.md: example-area/README.md does not exist", out)

    def test_a_list_without_a_folder_is_an_error(self):
        self.write("docs/references/no-such-area.md", GOOD_LIST)
        self.assert_error("there is no folder no-such-area/ for this list")

    def test_a_wrong_isbn_in_any_markdown_file_is_an_error(self):
        self.write("example-area/notes.md", "The book has ISBN 978-0-00-000000-9.\n")
        self.assert_error("example-area/notes.md:1: 978-0-00-000000-9 is not an ISBN-13")


if __name__ == "__main__":
    unittest.main(verbosity=2)
