"""The terminal interface from end to end, run as a program, with the pocket text as the model."""

import argparse
import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from breaker import CIPHER_WORK, WORK, cli
from breaker.corpus import REPORT
from coding.substitution import Key, in_groups, prepare

EXPECTED = WORK / "tests" / "expected"


def run(
    *args: object, stdin: bytes = b"", folder: Path = WORK, package: str = "breaker"
):
    return subprocess.run(
        [sys.executable, "-m", package, *map(str, args)],
        cwd=folder,
        input=stdin,
        capture_output=True,
        check=False,
    )


class Interface(unittest.TestCase):
    def ok(self, *args: object, stdin: bytes = b"") -> str:
        result = run(*args, stdin=stdin)
        self.assertEqual((result.returncode, result.stderr.decode()), (0, ""))
        return result.stdout.decode()

    def fails(self, words: str, *args: object, stdin: bytes = b"") -> None:
        result = run(*args, stdin=stdin)
        self.assertEqual((result.returncode, result.stdout), (1, b""))
        self.assertRegex(result.stderr.decode(), words)

    def same_as_file(self, name: str, printed: str) -> None:
        path = EXPECTED / name
        if os.environ.get("UPDATE_EXPECTED"):
            path.write_text(printed, encoding="utf-8", newline="\n")
        self.assertEqual(printed, path.read_text(encoding="utf-8"))

    def test_the_frequencies(self):
        self.same_as_file("tables-pocket.txt", self.ok("tables", "--model", "pocket"))

    def test_the_cipher_work_encrypts_the_attack_finds_the_key_and_the_key_decrypts(
        self,
    ):
        """The two programs together: coding encrypt, breaker attack, coding decrypt."""
        secret = Key.generate(1905).letters
        options = ("--key", secret, "--accents", "strip")
        result = run("encrypt", REPORT, *options, folder=CIPHER_WORK, package="coding")
        with tempfile.TemporaryDirectory() as folder:
            intercepted = Path(folder) / "intercepted.txt"
            intercepted.write_bytes(result.stdout)
            printed = self.ok(
                "attack", intercepted, "--model", "pocket", "--check-key", secret
            )
        self.same_as_file("attack-report.txt", printed)
        key = next(
            line.split()[1] for line in printed.splitlines() if line.startswith("key ")
        )
        result = run(
            "decrypt",
            "--key",
            key,
            stdin=result.stdout,
            folder=CIPHER_WORK,
            package="coding",
        )
        self.assertEqual(
            result.stdout.decode(),
            prepare(REPORT.read_text(encoding="utf-8"), accents="strip"),
        )

    def test_a_telegram_is_read_without_its_spaces_and_shows_the_climb(self):
        text = prepare(
            REPORT.read_text(encoding="utf-8"), accents="strip", others="drop"
        )
        telegram = in_groups(Key.generate(10).encrypt(text[:500]))
        printed = self.ok(
            "attack", "--trace", "--model", "pocket", stdin=telegram.encode()
        )
        self.assertIn("500 letters, read without the spaces", printed)
        self.same_as_file("attack-telegram.txt", printed)

    def test_the_pairs_alone_and_the_spaces_can_be_chosen(self):
        line = ("attack", "--model", "pocket", "--text", "xyz xy zyx")
        self.assertIn("bits per pair", self.ok(*line, "--pairs-only"))
        self.assertIn("read without the spaces", self.ok(*line, "--spaces", "no"))

    def test_the_table_of_the_measure(self):
        printed = self.ok(
            "measure", "--model", "pocket", "--lengths", 400, "--trials", 2
        )
        self.assertIn("with spaces", printed)
        self.assertIn("without spaces", printed)
        self.assertEqual(printed.count("\n    400 "), 2)

    def test_what_cannot_be_attacked_says_why(self):
        self.fails(
            "at least two letters", "attack", "--model", "pocket", "--text", "7!"
        )
        self.fails("not UTF-8", "attack", "--model", "pocket", stdin=b"\xe3")
        self.fails("No such file", "attack", "--model", "pocket", "ghost.txt")
        self.fails(
            "the key must have",
            "attack",
            "--model",
            "pocket",
            "--text",
            "abc",
            "--check-key",
            "abc",
        )

    def test_without_the_corpus_the_program_says_how_to_fetch_it(self):
        with mock.patch("breaker.corpus.CORPUS", WORK / "ghost.conllu"):
            with self.assertRaisesRegex(
                cli.UserError, "fetch_dataset.py ud-portuguese-bosque"
            ):
                cli.chosen_source(argparse.Namespace(model="corpus"))
            with contextlib.redirect_stderr(io.StringIO()) as said:
                source = cli.chosen_source(argparse.Namespace(model=None))
        self.assertEqual(source.name, "the pocket text")
        self.assertIn("using the pocket text", said.getvalue())

    def test_the_demo_plays_to_the_end(self):
        printed = self.ok("demo", "--model", "pocket")
        self.assertEqual(printed.count("checked:"), 7)
        self.assertTrue(printed.endswith("All the checks of the demo passed.\n"))


if __name__ == "__main__":
    unittest.main()
