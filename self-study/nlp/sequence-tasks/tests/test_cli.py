"""The terminal interface from end to end, with small trainings."""

import io
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from dataclasses import replace
from pathlib import Path
from unittest import mock

from support import WORK

from seqtasks import cli, models, runs


def run(*argv: str, stdin: str = "") -> tuple[int, str]:
    out = io.StringIO()
    with mock.patch.object(sys, "stdin", io.StringIO(stdin)):
        status = cli.main(argv, out)
    return status, out.getvalue()


class CommandsTest(unittest.TestCase):
    """Models of a few steps, saved in a folder that goes away: the commands are tested, not the learning."""

    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        small = {name: replace(size, width=16, heads=2, steps=20) for name, size in models.SIZES.items()}  # fmt: skip
        for patch in (
            mock.patch.object(runs, "BUILD", Path(folder.name)),
            mock.patch.dict(models.SIZES, small),
        ):
            patch.start()
            cls.addClassCleanup(patch.stop)

    def test_train_saves_a_model_that_the_prompt_reads(self):
        status, text = run("train", "copy", "--seed", "2")
        self.assertEqual(status, 0)
        self.assertIn("right answers:", text)
        self.assertTrue(runs.path_of("copy", "learned").is_file())
        status, text = run("ask", stdin="copy pato\n12 + 345\nnada pato\ncopy patopatopatopato\n\nignored\n")  # fmt: skip
        self.assertEqual(status, 0)
        self.assertIn("pato> ", text)
        self.assertIn("012+345= ", text)
        self.assertIn("read from the units is 357", text)
        self.assertIn("write `copy` or `reverse`", text)
        self.assertIn("room for 12 letters, and this has 16", text)
        self.assertNotIn("ignored", text)

    def test_maps_draw_one_head_and_switch_each_one_off(self):
        status, text = run("maps", "reverse pato")
        self.assertEqual(status, 0)
        self.assertEqual(text.count("layer "), 1 + 4)
        self.assertEqual(text.count("without it"), 1)
        self.assertIn(" on o (3)", text)

    def test_lengths_have_every_model_beside_a_bar(self):
        status, text = run("lengths", "copy")
        self.assertEqual(status, 0)
        for name in cli.NAMES.values():
            self.assertIn(name, text)
        self.assertEqual(text.count("  |"), 5)

    def test_watch_draws_a_map_each_few_steps(self):
        status, text = run("watch", "copy abc", "--steps", "6", "--every", "3")
        self.assertEqual(status, 0)
        self.assertEqual(text.count(" of 6"), 2)

    def test_errors_say_what_is_accepted(self):
        status, text = run("maps", "copy 123")
        self.assertEqual(status, 2)
        self.assertIn("letters from a to z", text)
        with self.assertRaises(SystemExit), redirect_stderr(io.StringIO()):
            run("train", "sing")


class ProcessTest(unittest.TestCase):
    def python(self, *argv: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, "-m", "seqtasks", *argv],
            check=False,
            cwd=WORK,
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            capture_output=True,
            encoding="utf-8",
            timeout=900,
        )

    def test_the_demo_plays_to_the_end(self):
        done = self.python("demo")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout.count("checked: "), 6)
        self.assertNotIn("\033[", done.stdout)

    def test_the_help_names_every_command(self):
        done = self.python("--help")
        self.assertEqual(done.returncode, 0)
        for name in cli.COMMANDS:
            self.assertIn(name, done.stdout)


if __name__ == "__main__":
    unittest.main()
