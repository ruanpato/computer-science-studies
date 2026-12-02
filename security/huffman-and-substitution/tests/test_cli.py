"""The terminal interface from end to end, run as a program, against the files of tests/expected/."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

WORK = Path(__file__).resolve().parent.parent
EXPECTED = WORK / "tests" / "expected"
SAMPLE = WORK / "samples" / "pamonha-affair.txt"
KEYBOARD = "qwertyuiopasdfghjklzxcvbnm"


def run(*args: object, stdin: bytes = b"") -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "coding", *map(str, args)],
        cwd=WORK,
        input=stdin,
        capture_output=True,
        check=False,
    )


class Interface(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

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

    def test_a_file_is_compressed_and_restored(self):
        packed, restored = self.folder / "report.huf", self.folder / "report"
        self.assertIn("2,212 bytes", self.ok("compress", SAMPLE, "-o", packed))
        self.assertLess(packed.stat().st_size, SAMPLE.stat().st_size)
        self.assertIn("checksum ok", self.ok("decompress", packed))
        self.assertEqual(restored.read_bytes(), SAMPLE.read_bytes())

    def test_a_file_is_not_replaced_without_force(self):
        target = self.folder / "precious.huf"
        target.write_bytes(b"the only copy of the canjica recipe")
        self.fails("already exists", "compress", SAMPLE, "-o", target)
        self.assertIn(b"canjica", target.read_bytes())
        self.ok("compress", SAMPLE, "-o", target, "--force")

    def test_a_file_that_is_not_huf_is_refused_and_nothing_is_written(self):
        target = self.folder / "out"
        self.fails("does not start with HUF1", "decompress", SAMPLE, "-o", target)
        self.fails("say where to write with -o", "decompress", SAMPLE)
        self.fails("No such file", "compress", self.folder / "ghost")
        self.assertFalse(target.exists())

    def test_the_report_of_a_word(self):
        self.same_as_file("report-capivara.txt", self.ok("report", stdin=b"CAPIVARA"))

    def test_the_report_of_an_empty_file(self):
        self.same_as_file("report-empty.txt", self.ok("report"))

    def test_the_tree_of_a_word(self):
        self.same_as_file("tree-capivara.txt", self.ok("tree", "--text", "CAPIVARA"))

    def test_a_text_is_encrypted_and_decrypted_through_files_byte_by_byte(self):
        windows = self.folder / "windows.txt"
        windows.write_bytes("Ação às 7h.\r\nCâmbio.\r\n".encode())
        key = self.folder / "key.txt"
        key.write_text(self.ok("keygen"), encoding="utf-8")
        for source in (SAMPLE, windows):
            secret, clear = self.folder / "secret.txt", self.folder / "clear.txt"
            self.ok("encrypt", source, "--key-file", key, "-o", secret, "--force")
            self.assertNotEqual(secret.read_bytes(), source.read_bytes())
            self.ok("decrypt", secret, "--key-file", key, "-o", clear, "--force")
            self.assertEqual(clear.read_bytes(), source.read_bytes())

    def test_the_options_for_what_is_outside_the_alphabet(self):
        line = ("encrypt", "--key", KEYBOARD, "--text", "Não há pão.")
        self.assertEqual(self.ok(*line), "Fãg iá hãg.\n")
        self.assertEqual(self.ok(*line, "--accents", "strip"), "Fqg iq hqg.\n")
        self.assertEqual(
            self.ok(*line, "--accents", "strip", "--groups"), "FQGIQ HQG\n"
        )
        self.fails("outside the alphabet: 'ã'", *line, "--others", "reject")

    def test_the_portuguese_alphabet(self):
        key = self.ok("keygen", "--seed", 1, "--alphabet", "portuguese").strip()
        options = ("--alphabet", "portuguese", "--key", key)
        secret = self.ok("encrypt", "--text", "Pão", *options)
        self.assertEqual(self.ok("decrypt", *options, stdin=secret.encode()), "Pão\n")

    def test_the_key_of_a_seed_and_of_a_keyword(self):
        self.assertEqual(self.ok("keygen", "--seed", 7), self.ok("keygen", "--seed", 7))
        self.assertEqual(self.ok("keygen", "--keyword", "pamonha")[:6], "pamonh")
        self.assertIn("plain   a b c", self.ok("keygen", "--table"))

    def test_a_bad_key_and_a_text_that_is_not_utf8_say_what_to_fix(self):
        self.fails(
            "lacks z and repeats a",
            "encrypt",
            "--text",
            "a",
            "--key",
            KEYBOARD.replace("z", "a"),
        )
        self.fails("not UTF-8: byte 1", "encrypt", "--key", KEYBOARD, stdin=b"p\xe3o")

    def test_the_demo_plays_to_the_end(self):
        printed = self.ok("demo")
        self.assertEqual(printed.count("checked:"), 8)
        self.assertTrue(printed.endswith("All the checks of the demo passed.\n"))


if __name__ == "__main__":
    unittest.main()
