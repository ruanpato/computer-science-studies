"""The terminal interface from end to end: each test says in its docstring what it demonstrates."""

import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from bpe.cli import main
from bpe.corpus import WORK

EXPECTED = Path(__file__).resolve().parent / "expected"


def run(*argv: str, stdin: str | None = None) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.ExitStack() as stack:
        stack.enter_context(contextlib.redirect_stderr(err))
        if stdin is not None:
            stack.enter_context(mock.patch("sys.stdin", io.StringIO(stdin)))
        status = main(argv, out)
    return status, out.getvalue(), err.getvalue()


def pipe(data: bytes, *argv: str) -> bytes:
    """The program as a process of its own, with bytes in and bytes out."""
    command = [sys.executable, "-m", "bpe", *argv]
    return subprocess.run(
        command, input=data, stdout=subprocess.PIPE, cwd=WORK, check=True
    ).stdout


class Terminal(unittest.TestCase):
    def assert_prints(self, name: str, *argv: str) -> None:
        status, text, _ = run(*argv)
        self.assertEqual(status, 0)
        self.assertEqual(text, (EXPECTED / name).read_text(encoding="utf-8"))

    def test_explain_prints_the_worked_case(self) -> None:
        """'papa pata pato', merge by merge: the pairs counted, the one chosen and the pieces that are left."""
        self.assert_prints("explain-papa.txt", "explain", "papa pata pato")

    def test_sizes_prints_the_table_of_the_sample_text(self) -> None:
        """More ids, fewer tokens per word, until the sample text has no repeated pair left."""
        self.assert_prints("sizes-sample.txt", "sizes", "--sample")

    def test_units_prints_the_baselines_of_the_sample_text(self) -> None:
        """The tokens lie between characters and words, and a quarter of the new words is in no vocabulary."""
        self.assert_prints("units-sample.txt", "units", "--sample")

    def test_show_puts_a_bar_between_tokens_when_there_are_no_colours(self) -> None:
        """Known words come out whole, and a new one in parts."""
        status, text, _ = run("show", "--sample", "O pato Quincas", "gargalhou")
        self.assertEqual(status, 0)
        self.assertTrue(text.startswith("O|␣pato|␣Quincas|␣"), text)
        self.assertIn("for 4 words", text)

    def test_without_a_command_the_arguments_go_to_show(self) -> None:
        """'python -m bpe --sample o pato' shows the tokens of 'o pato'."""
        self.assertEqual(
            run("--sample", "o", "pato"), run("show", "--sample", "o", "pato")
        )

    def test_the_prompt_reads_a_sentence_per_line_and_stops_at_an_empty_line(
        self,
    ) -> None:
        status, text, _ = run("--sample", stdin="O pato\nA lagoa\n\nnever read\n")
        self.assertEqual(status, 0)
        self.assertEqual(text.count("tokens for 2 words"), 2)

    def test_encode_and_decode_give_back_the_bytes_of_the_input(self) -> None:
        """A text with emoji, tabs, CRLF and no line end goes through a saved file and two processes unchanged."""
        data = "Pão de milho 🍞👩🏽‍🌾\r\n\r\n\tpão  \n  fim".encode()
        with tempfile.TemporaryDirectory() as folder:
            model = str(Path(folder) / "sample.bpe")
            pipe(b"", "train", "--sample", "--size", "400", "--out", model)
            ids = pipe(data, "encode", "--model", model)
            self.assertEqual(pipe(ids, "decode", "--model", model), data)

    def test_train_reads_text_files(self) -> None:
        """A file of one's own: 'papa pata pato' gives a file with the three merges."""
        with tempfile.TemporaryDirectory() as folder:
            corpus, model = Path(folder) / "corpus.txt", Path(folder) / "small.bpe"
            corpus.write_text("papa pata pato", encoding="utf-8")
            status, text, _ = run("train", "--corpus", str(corpus), "--out", str(model))
            self.assertEqual((status, "3 merges, 260 ids" in text), (0, True))
            self.assertEqual(
                model.read_text(encoding="utf-8"),
                "bpe 1\nspecial <|endoftext|>\nmerges 3\np a\n\\s pa\n\\spa t\n",
            )

    def test_encode_reads_special_tokens_only_when_asked(self) -> None:
        """The name of the end of text is several ids, and one with --special."""
        _, plain, _ = run("encode", "--sample", "<|endoftext|>")
        _, special, _ = run("encode", "--sample", "--special", "<|endoftext|>")
        self.assertGreater(len(plain.split()), 1)
        self.assertEqual(special, "569\n")

    def test_errors_say_what_to_do(self) -> None:
        """Each wrong call ends with status 2 and one line that names the problem."""
        with tempfile.TemporaryDirectory() as folder:
            broken = Path(folder) / "broken.bpe"
            broken.write_text("bpe 9\n", encoding="utf-8")
            for argv, message in (
                (("show", "--sample", "--size", "100", "pato"), "at least 257 ids"),
                (("show", "--model", "no-such-file", "pato"), "no-such-file"),
                (
                    ("show", "--model", str(broken), "pato"),
                    "first line must be 'bpe 1'",
                ),
                (("decode", "--sample", "pato"), "decode takes ids"),
                (("decode", "--sample", "99999"), "not between 0 and"),
            ):
                with self.subTest(argv):
                    status, _, err = run(*argv)
                    self.assertEqual(status, 2)
                    self.assertIn(message, err)

    def test_a_missing_corpus_says_how_to_fetch_it(self) -> None:
        """Without the treebank, the program names the command that fetches it and the option that avoids it."""
        nowhere = {"train": WORK.parents[2] / "data" / "no-such-corpus"}
        with mock.patch("bpe.corpus.TREEBANK", nowhere):
            status, _, err = run("sizes")
        self.assertEqual(status, 2)
        self.assertIn("tools/fetch_dataset.py ud-portuguese-bosque", err)
        self.assertIn("--sample", err)

    def test_reference_reports_the_comparison(self) -> None:
        """The table beside the library tokenizers says that every merge is equal, and how many are shared."""
        with mock.patch("bpe.reference.available", return_value=False):
            status, text, _ = run("reference")
        self.assertEqual(status, 0)
        self.assertIn("tokenizers 0.23.3", text)
        self.assertRegex(text, r"313 +all equal +275 +217 / 216")

    def test_time_prints_a_row_for_each_size_of_the_corpus(self) -> None:
        status, text, _ = run("time", "--sample", "--size", "300", "--few", "10")
        self.assertEqual((status, len(text.splitlines())), (0, 6))

    def test_the_demo_passes_its_own_checks(self) -> None:
        """Eight scenes on the sample text, each one checked, without a FAILED line."""
        status, text, _ = run("demo", "--sample")
        self.assertEqual(status, 0)
        self.assertEqual(text.count("checked:"), 8)
        self.assertNotIn("\033", text)


class Colours(unittest.TestCase):
    class Screen(io.StringIO):
        def isatty(self) -> bool:
            return True

    def show(self, *argv: str) -> str:
        screen = self.Screen()
        main([*argv, "show", "--sample", "O pato"], screen)
        return screen.getvalue()

    def test_a_terminal_gets_one_background_per_token(self) -> None:
        with mock.patch.dict("os.environ", clear=True):
            self.assertIn("\033[30;42mO\033[0m\033[30;43m␣pato\033[0m", self.show())

    def test_no_color_turns_them_off(self) -> None:
        """Both the option and the NO_COLOR variable print the bars instead."""
        with mock.patch.dict("os.environ", clear=True):
            self.assertIn("O|␣pato", self.show("--no-color"))
        with mock.patch.dict("os.environ", {"NO_COLOR": "1"}, clear=True):
            self.assertIn("O|␣pato", self.show())


if __name__ == "__main__":
    unittest.main()
