"""The terminal interface from end to end: each test says in its docstring what it demonstrates."""

import io
import os
import re
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path
from unittest import mock
from xml.etree import ElementTree

from lp import demo
from lp.cli import find, main
from lp.plots import path, region
from lp.simplex import solve

WORK = Path(__file__).resolve().parents[1]
EXPECTED = WORK / "tests" / "expected"

SESSIONS = (
    ("workshop-steps", "solve workshop --steps"),
    ("workshop-tree", "tree workshop"),
    ("circus", "solve circus"),
    ("circus-tree", "tree circus"),
    ("circus-stopped", "solve circus --nodes 4"),
    ("circus-sensitivity", "sensitivity circus"),
    ("beale-circles", "solve beale --rule largest --steps"),
    ("beale", "solve beale"),
    ("picnic-steps", "solve picnic --steps"),
    ("picnic-sensitivity", "sensitivity picnic"),
    ("castle-steps", "solve castle --steps"),
    ("kettle-relaxed", "solve kettle --relax --steps"),
    ("kettle", "solve kettle"),
    ("socks", "solve socks --nodes 30"),
    ("socks-tree", "tree socks --nodes 30 --lines 12"),
    ("compare", "compare workshop circus beale picnic castle kettle"),
    ("tour", "tour ../travelling-salesman/examples/cafes.tsp"),
    ("list", "list"),
)


def run(command: str) -> tuple[int, str]:
    """Runs a command of the README, in the folder of the work."""
    out, before = io.StringIO(), Path.cwd()
    os.chdir(WORK)
    try:
        return main(["--no-color", *command.split()], out), out.getvalue()
    finally:
        os.chdir(before)


class Screen(io.StringIO):
    """An output that says it is a terminal."""

    def isatty(self) -> bool:
        return True


class Terminal(unittest.TestCase):
    def test_the_sessions(self) -> None:
        """Every command on the examples, line by line."""
        for name, command in SESSIONS:
            with self.subTest(command):
                status, text = run(command)
                self.assertEqual(status, 0)
                saved = (EXPECTED / f"{name}.txt").read_text(encoding="utf-8")
                self.assertEqual(text, saved)
                self.assertTrue(text.isascii())

    def test_wrong_values_are_refused_with_what_to_type(self) -> None:
        """A name, a file or a number that does not exist exits with 2 and a hint."""
        with tempfile.TemporaryDirectory() as folder:
            broken = Path(folder) / "broken.lp"
            broken.write_text("maximise\nx +\n", encoding="utf-8")
            binary = Path(folder) / "binary.lp"
            binary.write_bytes(b"\xff\xfe\x00")
            large = Path(folder) / "large.lp"
            large.write_text("#" * 100_001, encoding="utf-8")
            map_ = Path(folder) / "map.tsp"
            map_.write_text("EDGE_WEIGHT_TYPE : GEO\n", encoding="utf-8")
            for command, message in (
                (
                    "solve narnia",
                    "there is no file narnia, and the examples are beale, castle,",
                ),
                (f"solve {broken.as_posix()}", "line 2: expected a term such as 3 x"),
                (f"solve {binary.as_posix()}", "binary.lp is not a text in UTF-8."),
                (f"solve {large.as_posix()}", "more than 100,000 bytes."),
                (
                    "solve socks --nodes 0",
                    "--nodes must be between 1 and 100,000, not 0.",
                ),
                ("tree socks --lines 0", "--lines must be between 1"),
                ("cost 61", "a size must be between 1 and 60, not 61."),
                ("plot circus", "a chart needs two variables, and circus has 4."),
                ("plot castle", "castle has no feasible point"),
                ("tour nowhere.tsp", "there is no file nowhere.tsp."),
                (
                    f"tour {map_.as_posix()}",
                    "not a TSPLIB file with the edge weights EUC_2D.",
                ),
                (
                    "tour ../travelling-salesman/examples/lakes.tsp",
                    "from 3 to 14 cities, and lakes.tsp has 100.",
                ),
            ):
                with self.subTest(command):
                    status, text = run(command)
                    self.assertEqual(status, 2)
                    self.assertIn(message, text)

    def test_colours(self) -> None:
        """Colours only go to a terminal, and NO_COLOR and --no-color turn them off."""
        for argv, variable, coloured in (
            (["solve", "castle"], "", True),
            (["solve", "castle"], "1", False),
            (["--no-color", "solve", "castle"], "", False),
        ):
            with mock.patch.dict(os.environ, {"NO_COLOR": variable}):
                screen = Screen()
                main(argv, screen)
                self.assertEqual("\033[" in screen.getvalue(), coloured)

    def test_the_demonstration(self) -> None:
        """Ten scenes pass, and a scene that does not show what it says makes the command fail."""
        status, text = run("demo")
        self.assertEqual(status, 0, text)
        self.assertEqual(text.count("checked:"), 10)
        with mock.patch.object(
            demo, "find", lambda name: find("picnic" if name == "castle" else name)
        ):
            status, text = run("demo")
        self.assertEqual(status, 1)
        self.assertIn("1 of the 10 scenes did not show what they say.", text)

    def test_the_cost(self) -> None:
        """One line for each size, and the two rules, the fractions and HiGHS on the same programs."""
        status, text = run("cost 3 8")
        self.assertEqual(status, 0)
        lines = text.splitlines()
        self.assertEqual([line.split()[0] for line in lines[1:3]], ["3", "8"])
        for line in lines[1:3]:
            self.assertLess(float(line.split()[-1]), 1e-9)

    def test_without_the_packages(self) -> None:
        """Without SciPy or matplotlib two commands say what is missing, and solving needs neither."""
        start = "import sys; sys.modules.update(scipy=None, matplotlib=None, numpy=None); from lp.cli import main; "
        for command, status, message in (
            ("compare castle", 3, "which is not installed"),
            ("plot workshop", 3, "needs matplotlib, which is not installed"),
            ("solve workshop", 0, "The best acorns is 90"),
        ):
            with self.subTest(command):
                done = subprocess.run(
                    [sys.executable, "-c", f"{start}sys.exit(main({command.split()}))"],
                    cwd=WORK,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(done.returncode, status, done.stderr)
                self.assertIn(message, done.stdout)


class Charts(unittest.TestCase):
    def test_the_shapes(self) -> None:
        """The region of the workshop has the five corners worked by hand, and the path is the one of the tableaux."""
        model = find("workshop")
        wide = ((Fraction(-9), Fraction(-9)), (Fraction(99), Fraction(99)))
        self.assertEqual(
            set(region(model.relaxed(), wide)),
            {
                (2, 0),
                (10, 0),
                (Fraction(37, 4), Fraction(3, 2)),
                (0, Fraction(23, 3)),
                (0, 2),
            },
        )
        self.assertEqual(
            path(model), [(0, 0), (2, 0), (10, 0), (Fraction(37, 4), Fraction(3, 2))]
        )
        self.assertEqual(region(find("castle"), wide), [])

    def test_the_best_point_is_a_corner_of_the_region(self) -> None:
        """What the simplex method finds is the best of the corners, which are computed without it."""
        wide = ((Fraction(-99), Fraction(-99)), (Fraction(99), Fraction(99)))
        model = find("workshop").relaxed()
        corners = [
            dict(zip(model.names, corner, strict=True))
            for corner in region(model, wide)
        ]
        self.assertEqual(
            max(model.value(corner) for corner in corners), solve(model).value
        )

    def test_the_files(self) -> None:
        """Two SVG files for a program in whole numbers, and one when there is no best point."""
        with tempfile.TemporaryDirectory() as folder:
            for name, files in (("workshop", 2), ("kettle", 1), ("socks", 2)):
                status, text = run(f"plot {name} --out {Path(folder).as_posix()}")
                self.assertEqual((status, text.count("wrote ")), (0, files))
            made = sorted(Path(folder).glob("*.svg"))
            self.assertEqual(len(made), 5)
            for one in made:
                self.assertTrue(ElementTree.parse(one).getroot().tag.endswith("svg"))


class Documents(unittest.TestCase):
    def test_the_blocks_of_the_documents_are_what_the_commands_print(self) -> None:
        """Each block of the READMEs and of the notes that starts with a command is run again, and both languages have the same."""
        notes = WORK.parent / "notes"
        for name, folder in (
            ("README", WORK),
            ("linear-and-integer-programming", notes),
        ):
            found = []
            for ending in (".md", ".pt-BR.md"):
                text = (folder / (name + ending)).read_text(encoding="utf-8")
                blocks = re.findall(
                    r"```text\n\$ python -m lp ([^\n]*)\n(.*?)```", text, re.DOTALL
                )
                self.assertEqual(len(blocks), text.count("$ python -m lp "))
                self.assertGreater(len(blocks), 1)
                found.append(blocks)
                for command, shown in blocks:
                    with self.subTest(name + ending, command=command):
                        self.assertEqual(run(command)[1], shown)
            self.assertEqual(found[0], found[1])


if __name__ == "__main__":
    unittest.main()
