"""End-to-end tests of the sorting bench: the program, the recorded measurements and the charts. Run make first.

The tests compare comparisons, which are the same on every machine, and never times. No test needs the bench to be
fast, so a busy machine does not make them fail.
"""

import csv
import io
import os
import resource
import signal
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from collections.abc import Callable
from pathlib import Path

BENCH = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BENCH))

import charts

PROGRAM = BENCH.parent / "build" / "sorting-bench" / "sorting_bench"
SVG = "{http://www.w3.org/2000/svg}"


def run(
    *options: str, before: Callable[[], None] | None = None
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [PROGRAM, *options],
        capture_output=True,
        text=True,
        preexec_fn=before,
        check=False,
    )


def counts(text: str) -> dict[tuple[str, str, int], int]:
    """The comparisons of each algorithm, input and size of a CSV text."""
    return {
        (row["algorithm"], row["input"], int(row["size"])): int(row["comparisons"])
        for row in csv.DictReader(io.StringIO(text))
    }


class Program(unittest.TestCase):
    def test_two_runs_count_the_same(self) -> None:
        """The inputs come from the seed, so the comparisons of two runs are identical."""
        first, second = (run("--largest", "1024", "--runs", n) for n in ("1", "3"))
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(
            len(counts(first.stdout)), 3 * len(charts.ALGORITHMS) * len(charts.INPUTS)
        )
        self.assertEqual(counts(first.stdout), counts(second.stdout))

    def test_the_seed_changes_only_the_random_inputs(self) -> None:
        one, other = (
            counts(
                run("--largest", "512", "--algorithm", "merge", "--seed", seed).stdout
            )
            for seed in ("124", "125")
        )
        changed = {
            kind
            for (name, kind, size) in one
            if one[name, kind, size] != other[name, kind, size]
        }
        self.assertEqual(changed, {"random", "duplicates"})

    def test_the_recorded_measurements_are_the_ones_of_this_program(self) -> None:
        """Every algorithm and input, up to 2048 items, counts again what measurements.csv says. qsort() depends on
        the C library, so it is compared only where it is the one of the recorded run."""
        recorded = counts((BENCH / "measurements.csv").read_text(encoding="utf-8"))
        measured = counts(run("--largest", "2048", "--runs", "1").stdout)
        same_library = (
            os.confstr("CS_GNU_LIBC_VERSION") == "glibc 2.41"
            if ("CS_GNU_LIBC_VERSION" in os.confstr_names)
            else False
        )
        for key, comparisons in measured.items():
            if key[0] != "qsort" or same_library:
                self.assertEqual(recorded[key], comparisons, key)

    def test_the_recorded_measurements_are_complete(self) -> None:
        """The limits that the program prints are the last sizes of the recorded file, and no line is missing."""
        recorded = counts((BENCH / "measurements.csv").read_text(encoding="utf-8"))
        limits = {
            (name, kind): 2**20 for name in charts.ALGORITHMS for kind in charts.INPUTS
        }
        listed = run("--list").stdout
        for line in listed.splitlines():
            if " stops at " in line:
                name, rest = line.split(" stops at ")
                for kind in rest.split(": ")[1].split(", "):
                    limits[name, kind] = int(rest.split()[0])
        self.assertEqual(sum(limit == 2**14 for limit in limits.values()), 21)
        expected = {
            (name, kind, 2**power)
            for (name, kind), limit in limits.items()
            for power in range(8, 21)
            if 2**power <= limit
        }
        self.assertEqual(set(recorded), expected)

    def test_quick_sort_runs_out_of_stack_on_sorted_items(self) -> None:
        """With 256 KiB of stack, 8192 sorted items are too deep for the quick sort, and 8192 random ones are not."""

        def small_stack() -> None:
            resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
            resource.setrlimit(resource.RLIMIT_STACK, (256 * 1024, 256 * 1024))

        options = ("--algorithm", "quick", "--largest", "8192", "--runs", "1")
        self.assertEqual(
            run(*options, "--input", "random", before=small_stack).returncode, 0
        )
        self.assertEqual(
            run(*options, "--input", "sorted", before=small_stack).returncode,
            -signal.SIGSEGV,
        )

    def test_the_stack_of_quick_sort_grows_with_sorted_items(self) -> None:
        """Twice the sorted items take twice the stack, and no other sort takes more than a few kilobytes."""
        rows = charts.read(BENCH / "measurements.csv")
        stack = {(row.algorithm, row.input, row.size): row.stack_bytes for row in rows}
        ratio = stack["quick", "sorted", 16384] / stack["quick", "sorted", 8192]
        self.assertAlmostEqual(ratio, 2, places=2)
        for (algorithm, _, _), size in stack.items():
            self.assertTrue(algorithm == "quick" or size < 8192)

    def test_wrong_options(self) -> None:
        """A wrong option ends with status 2 and a sentence that says what to try."""
        for options in (
            ("--largest", "100"),
            ("--largest",),
            ("--runs", "4"),
            ("--seed", "x"),
            ("--algorithm", "bogo"),
            ("--input", "cooked"),
            ("--fast",),
        ):
            result = run(*options)
            self.assertEqual((result.returncode, result.stdout), (2, ""), options)
            self.assertIn("Try --", result.stderr)


class Charts(unittest.TestCase):
    def setUp(self) -> None:
        self.rows = charts.read(BENCH / "measurements.csv")

    def test_each_chart_has_a_panel_per_algorithm_and_a_mark_per_measurement(
        self,
    ) -> None:
        for metric in charts.METRICS.values():
            for logarithmic in (False, True):
                tree = ET.fromstring(charts.chart(self.rows, metric, logarithmic))
                names = [
                    text.text
                    for text in tree.iter(f"{SVG}text")
                    if text.get("class") == "ink name"
                ]
                self.assertEqual(names, list(charts.ALGORITHMS.values()))
                marks = [
                    mark
                    for mark in tree.iter()
                    if (mark.get("class") or "").startswith("mark ")
                ]
                shown = [row for row in self.rows if logarithmic or row.size <= 16384]
                self.assertEqual(len(marks), len(shown) + len(charts.INPUTS))

    def test_nothing_is_drawn_outside_the_picture(self) -> None:
        for metric in charts.METRICS.values():
            for logarithmic in (False, True):
                tree = ET.fromstring(charts.chart(self.rows, metric, logarithmic))
                width, height = float(tree.get("width")), float(tree.get("height"))
                for line in tree.iter(f"{SVG}polyline"):
                    for point in line.get("points").split():
                        x, y = map(float, point.split(","))
                        self.assertTrue(0 < x < width and 80 < y < height, point)

    def test_the_comparisons_grow_as_expected(self) -> None:
        """The last doubling multiplies the comparisons by what the growth of each algorithm says, within 2%."""
        by_key = {(row.algorithm, row.input, row.size): row for row in self.rows}
        for algorithm, (comparisons, _) in charts.EXPECTED.items():
            for kind, growth in zip(charts.INPUTS, comparisons, strict=True):
                size = max(n for (a, i, n) in by_key if (a, i) == (algorithm, kind))
                measured = (
                    by_key[algorithm, kind, size].comparisons
                    / by_key[algorithm, kind, size // 2].comparisons
                )
                expected = charts.doubling(growth, size)
                self.assertLess(abs(measured / expected - 1), 0.02, (algorithm, kind))

    def test_one_command_writes_the_charts_and_the_table(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            result = subprocess.run(
                [
                    sys.executable,
                    BENCH / "charts.py",
                    BENCH / "measurements.csv",
                    folder,
                ],
                capture_output=True,
                text=True,
                check=False,
                env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                sorted(path.name for path in Path(folder).iterdir()),
                [
                    "comparisons-linear.svg",
                    "comparisons-log-log.svg",
                    "time-linear.svg",
                    "time-log-log.svg",
                ],
            )
        for name in charts.ALGORITHMS.values():
            self.assertIn(f"\n{name} ", result.stdout)

    def test_the_readme_quotes_the_table(self) -> None:
        """Each line of the table in the README, in both languages, is one that charts.py prints."""
        table = charts.growth_table(self.rows).splitlines()
        for name in ("README.md", "README.pt-BR.md"):
            text = (BENCH / name).read_text(encoding="utf-8").splitlines()
            names = tuple(f"{name} " for name in charts.ALGORITHMS.values())
            quoted = [line for line in text if line.startswith(names)]
            self.assertGreater(len(quoted), 8)
            for line in quoted:
                self.assertIn(line, table)

    def test_a_file_that_is_not_a_measurement(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "soup.csv"
            for text in (
                "",
                "soup,spoon\n1,2\n",
                "algorithm,input,size\nmerge,random,8\n",
            ):
                path.write_text(text, encoding="utf-8")
                with self.assertRaises(ValueError):
                    charts.read(path)


if __name__ == "__main__":
    unittest.main()
