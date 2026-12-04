"""The terminal interface from end to end, on the invented text."""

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

import numpy as np

WORK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WORK))

from transformer import cli, corpora, demo, plans
from transformer.render import Style, attention_map, shade, spark


def run(*argv: str, stdin: str = "") -> tuple[int, str]:
    out = io.StringIO()
    with mock.patch.object(sys, "stdin", io.StringIO(stdin)):
        status = cli.main(argv, out)
    return status, out.getvalue()


class SmallPlans(unittest.TestCase):
    """Models of one layer and few steps, saved in a folder that goes away: the commands are tested, not the learning."""

    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        small = {
            key: replace(
                plan,
                width=16,
                heads=2,
                layers=1,
                context=48,
                settings=replace(plan.settings, steps=30, every=15, threads=2),
            )
            for key, plan in plans.PLANS.items()
        }
        for patch in (
            mock.patch.object(plans, "WORK", Path(folder.name)),
            mock.patch.dict(plans.PLANS, small),
        ):
            patch.start()
            cls.addClassCleanup(patch.stop)


class CommandsTest(SmallPlans):
    def test_train_saves_a_model_that_generate_reads(self):
        status, text = run("train", "--corpus", "village", "--steps", "20", "--seed", "3")  # fmt: skip
        self.assertEqual(status, 0)
        for part in ("step     20", "bits per character", "kept", "1 layers of 2 heads"):  # fmt: skip
            self.assertIn(part, text)
        ask = ("generate", "--corpus", "village", "--seed", "5", "--length", "12", "O pato")  # fmt: skip
        status, text = run(*ask)
        self.assertEqual(status, 0)
        self.assertTrue(text.startswith("O pato"))
        self.assertGreater(len(text), len("O pato\n"))
        self.assertEqual(run(*ask), (status, text))

    def test_the_prompt_goes_on_until_an_empty_line(self):
        status, text = run("ask", "--corpus", "village", "--length", "5", stdin="O pato\nA pata\n\nignored\n")  # fmt: skip
        self.assertEqual(status, 0)
        self.assertEqual(text.count("> "), 3)
        self.assertNotIn("ignored", text)

    def test_attention_draws_the_heads_that_were_asked_for(self):
        run("train", "--corpus", "village")
        status, text = run("attention", "--corpus", "village", "O pato nada.")
        self.assertEqual(status, 0)
        self.assertEqual(text.count("layer 1, head"), 2)
        self.assertIn("the last position looks at", text)
        status, text = run("attention", "--corpus", "village", "--head", "3", "O pato")
        self.assertEqual(status, 2)
        self.assertIn("1 layers of 2 heads", text)
        status, text = run("attention", "--corpus", "village", "pato " * 80)
        self.assertEqual(status, 2)
        self.assertIn("the model sees 48", text)

    def test_compare_has_every_model_on_both_kinds_of_tokens(self):
        status, text = run("compare", "--corpus", "village")
        self.assertEqual(status, 0)
        self.assertEqual(text.count("-gram"), 6)
        self.assertEqual(text.count("transformer  "), 2)

    def test_time_gives_the_same_text_with_and_without_the_cache(self):
        status, text = run("time", "--corpus", "village", "--runs", "1")
        self.assertEqual(status, 0)
        self.assertIn("The text was the same", text)

    def test_plot_writes_two_charts(self):
        status, text = run("plot", "--corpus", "village")
        self.assertEqual(status, 0)
        paths = [Path(line.removeprefix("wrote ")) for line in text.splitlines() if line.startswith("wrote ")]  # fmt: skip
        self.assertEqual(len(paths), 2)
        for path in paths:
            self.assertIn("<svg", path.read_text(encoding="utf-8")[:2000])

    def test_errors_say_what_to_do_next(self):
        status, text = run("generate", "--tokens", "characters", "O pato")
        self.assertEqual(status, 2)
        self.assertIn("run train --corpus", text)
        with mock.patch.object(corpora, "ROOT", Path("/nowhere")):
            status, text = run("train")
        self.assertEqual(status, 2)
        self.assertIn("uv run tools/fetch_dataset.py", text)
        status, text = run("train", "--corpus", "village", "--heads", "3")
        self.assertEqual(status, 2)
        self.assertIn("not a multiple", text)
        with self.assertRaises(SystemExit), redirect_stderr(io.StringIO()):
            run("generate", "--top-k", "0")


class RenderTest(unittest.TestCase):
    def test_a_map_has_a_shade_for_each_weight(self):
        self.assertEqual("".join(map(shade, (0, 0.05, 0.2, 0.4, 0.7, 1))), " ░▒▓██")
        weights = np.array([[1.0, 0.0], [0.5, 0.5]])
        self.assertEqual(
            attention_map(weights, ["a", "bc"], ["a", "bc"], Style(False)),
            ["      0", "  0  a██", "  1 bc▓▓▓▓"],
        )

    def test_lines_of_blocks_on_one_scale(self):
        self.assertEqual(spark([0, 1, 2], 0, 2), "▁▅█")
        self.assertEqual(spark([1, 1], 1, 1), "▁▁")


class ProcessTest(unittest.TestCase):
    def python(self, *argv: str, **env: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, "-m", "transformer", *argv],
            check=False,
            cwd=WORK,
            env={**os.environ, "PYTHONIOENCODING": "utf-8", **env},
            capture_output=True,
            encoding="utf-8",
            timeout=600,
        )

    def test_the_demo_plays_to_the_end(self):
        done = self.python("demo")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout.count("checked: "), 7)
        self.assertIn("7 scenes, all checked.", done.stdout)
        self.assertNotIn("\033[", done.stdout)

    def test_the_help_names_every_command(self):
        done = self.python("--help")
        self.assertEqual(done.returncode, 0)
        for name in cli.COMMANDS:
            self.assertIn(name, done.stdout)

    def test_the_end_of_a_bulletin_is_the_owner(self):
        start, end = demo.split(corpora.village_corpus().test[0])
        self.assertTrue(start.endswith(" avise"))
        self.assertIn(end[1:-1], corpora.village.OWNERS)


if __name__ == "__main__":
    unittest.main()
