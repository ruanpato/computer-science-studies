"""The log of submissions: the file of the repository follows its format, and a broken row is named."""

import unittest

from titanic import log

SHA = "a" * 64
TABLE = (
    "# Submissions\n\n"
    "| # | Date | Model | Commit subject | Submission SHA-256 | CV accuracy | Public score |\n"
    "|---|---|---|---|---|---|---|\n"
)


def row(
    n=1,
    day="2026-12-01",
    sha=f"`{SHA}`",
    cv="0.75",
    public="0.5",
    subject="feat: add it",
):
    return f"| {n} | {day} | boosting | {subject} | {sha} | {cv} | {public} |\n"


class LogTest(unittest.TestCase):
    def test_the_log_of_the_repository_follows_the_format(self):
        entries = log.read()
        self.assertEqual([e.number for e in entries], list(range(1, len(entries) + 1)))

    def test_a_row_is_read(self):
        (entry,) = log.parse(TABLE + row())
        self.assertEqual(
            (entry.date, entry.model, entry.sha256, entry.cv, entry.public),
            ("2026-12-01", "boosting", SHA, 0.75, 0.5),
        )

    def test_broken_rows_are_named(self):
        cases = {
            row(day="1/12/2026"): "is not YYYY-MM-DD",
            row(sha="`abc`"): "is not a SHA-256",
            row(public="77.75"): "an accuracy outside 0 to 1",
            row(n=2): "submission 2, expected 1",
            row(subject=""): "no commit subject",
            row().replace(" boosting |", ""): "6 cells, not 7",
        }
        for text, message in cases.items():
            with self.assertRaisesRegex(log.BadLog, message):
                log.parse(TABLE + text)

    def test_a_file_without_the_table(self):
        with self.assertRaisesRegex(log.BadLog, "no table"):
            log.parse("# Nothing here\n")


if __name__ == "__main__":
    unittest.main()
