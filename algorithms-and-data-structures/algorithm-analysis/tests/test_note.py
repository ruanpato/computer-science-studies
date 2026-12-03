"""Every formula, number, tree and chart of the concept note algorithms-and-data-structures/notes/algorithm-analysis.md,
in both languages, computed again."""

import math
import re
import unittest
from itertools import pairwise
from pathlib import Path

from algorithm_analysis import amortized, growth, measurements, predictions
from algorithm_analysis import recurrences as r
from algorithm_analysis.figures import figures
from algorithm_analysis.master import Recurrence, master

NOTES = Path(__file__).resolve().parents[2] / "notes"
ENGLISH = (NOTES / "algorithm-analysis.md").read_text(encoding="utf-8")
PORTUGUESE = (NOTES / "algorithm-analysis.pt-BR.md").read_text(encoding="utf-8")
BOTH = (ENGLISH, PORTUGUESE)


def portuguese(number: str) -> str:
    """1,048,576 and 3.5 are 1.048.576 and 3,5."""
    return number.translate(str.maketrans(",.", ".,"))


def row(text: str, start: str) -> list[str]:
    """The cells of the first line of a table that starts with `start`, without it."""
    for line in text.splitlines():
        if line.startswith(f"| {start} |"):
            return [cell.strip() for cell in line.strip("|").split(" | ")[1:]]
    raise AssertionError(f"no row {start}")


def section(text: str, title: str) -> str:
    """From a heading to the next one of any level."""
    found = re.search(rf"(?m)^#+ {re.escape(title)}\n(.*?)(?=^#+ |\Z)", text, re.DOTALL)
    assert found, title
    return found.group(1)


def formulas(text: str) -> tuple[list[str], list[str]]:
    """The blocks of formulas in order, without their words, and the formulas inside the text sorted."""
    text = text.replace("{,}", ".")
    blocks = re.findall(r"(?ms)^(?:\$\$|```math)\n(.*?)^(?:\$\$|```)$", text)
    blocks = [re.sub(r"\\text\{[^}]*\}", "", block) for block in blocks]
    plain = re.sub(r"(?ms)^```.*?^```$|^\$\$$.*?^\$\$$", "", text)
    plain = plain.replace("\n", " ")
    return blocks, sorted(re.findall(r"\$[^$]+\$", plain))


def flowchart(text: str) -> tuple[dict[str, tuple[int, int]], list[tuple[str, str]]]:
    """The nodes of a Mermaid chart, such as a["8 items: 7"], and its arrows."""
    nodes = {
        name: (int(size), int(cost))
        for name, size, cost in re.findall(r'(\w)\["(\d+)[^:"]*: (\d+)"\]', text)
    }
    arrows = []
    for line in text.splitlines():
        ends = re.sub(r'\["[^"]*"\]', "", line).split("-->")
        for parents, children in pairwise(ends):
            for child in children.split("&"):
                arrows.append((parents.split("&")[-1].strip(), child.strip()))
    return nodes, arrows


class Note(unittest.TestCase):
    def assert_says(self, *numbers: str) -> None:
        """The English note has each number, and the Portuguese one has it in its own form, in or out of a formula."""
        for number in numbers:
            self.assertIn(number, ENGLISH)
            formula = number.replace(".", "{,}")
            here = portuguese(number) in PORTUGUESE or formula in PORTUGUESE
            self.assertTrue(here, number)

    def assert_formula(self, *formulas: str) -> None:
        """Both notes have the formula, which the test then evaluates."""
        for text in BOTH:
            for formula in formulas:
                self.assertIn(formula, text.replace("{,}", "."))

    def test_the_two_languages_have_the_same_parts(self) -> None:
        for pattern in (
            r"(?m)^#+ ",
            r"(?m)^\|",
            r"(?m)^```\w*$",
            r"(?m)^\$\$$",
            r"(?m)^- ",
            r"(?m)^\d\. ",
        ):
            counts = [len(re.findall(pattern, text)) for text in BOTH]
            self.assertEqual(*counts, pattern)
        self.assertEqual(*(formulas(text) for text in BOTH))
        tables = [
            [line.count("|") for line in text.splitlines() if line.startswith("|")]
            for text in BOTH
        ]
        self.assertEqual(*tables)

    def test_charts(self) -> None:
        """The six charts of the note are the ones of `run figures`, from the CSV file of the bench."""
        made = figures(measurements.read())
        for text in BOTH:
            charts = re.findall(r"```mermaid\nxychart-beta\n(.*?)```", text, re.DOTALL)
            self.assertEqual(len(charts), len(made))
            for chart, figure in zip(charts, made, strict=True):
                lines = chart.splitlines()
                numbers = [line for line in lines if re.match(r" +(bar|line) ", line)]
                self.assertEqual(numbers, figure.mermaid(), figure.name)
                axis = re.search(r'x-axis "[^"]+" \[(.*)\]', chart).group(1)
                self.assertEqual(axis, ", ".join(map(str, figure.ticks)))
                low, high = map(
                    int, re.search(r"y-axis .* (\d+) --> (\d+)", chart).groups()
                )
                drawn = [v for values in figure.bars + figure.lines for v in values]
                self.assertTrue(low <= min(drawn) and max(drawn) <= high)

    def test_counting(self) -> None:
        formula = predictions.pairs
        self.assert_formula(r"\frac{n(n-1)}{4} + n - H_n")
        for n in (1, 2, 7, 500):
            total = math.fsum(i / 2 + 1 - 1 / (i + 1) for i in range(1, n))
            self.assertAlmostEqual(total, formula(n) / 2 + n - r.harmonic(n))
        n = 16384
        average = formula(n) / 2 + n - r.harmonic(n)
        ((_, measured),) = [
            point
            for point in measurements.read()["insertion random"].points
            if point[0] == n
        ]
        self.assert_says(f"{average:,.0f}", f"{measured:,.0f}")
        self.assert_says(f"{100 * (1 - measured / average):.2f}%")
        self.assert_says(f"{100 * formula(n) / 2 / average:.2f}%")
        self.assertTrue(0.577 < r.harmonic(10**5) - math.log(10**5) < 0.578)

    def test_worked_cases_of_the_notation(self) -> None:
        """Each inequality holds from its n0 on, and not at the size before it."""

        def starts(holds, n0: int) -> None:
            self.assertFalse(n0 > 1 and holds(n0 - 1))
            self.assertTrue(all(holds(n) for n in range(n0, n0 + 2000)))

        self.assert_formula("$3n^2 + 10n + 5 = \\Theta(n^2)$", "$n_0 = 11$")
        starts(lambda n: 3 * n * n + 10 * n + 5 <= 4 * n * n, 11)
        starts(lambda n: 3 * n * n + 10 * n + 5 >= 3 * n * n, 1)
        self.assertEqual((10 * 10 + 5, 10**2, 10 * 11 + 5, 11**2), (105, 100, 115, 121))
        self.assert_says("105", "100", "115", "121")
        starts(lambda n: n * (n - 1) / 2 >= n * n / 4, 2)
        starts(lambda n: n * (n - 1) / 2 <= n * n / 2, 1)
        for c in range(1, 60):
            self.assertLessEqual(math.log2(2**c), c)
            self.assertGreater(math.log2(2 ** (c + 1)), c)
        starts(lambda n: n < 17 or math.log2(n) ** 2 <= math.sqrt(n), 65536)
        self.assertEqual((math.log2(65536) ** 2, math.sqrt(65536)), (256, 256))
        self.assertEqual((math.log2(16) ** 2, math.sqrt(16)), (16, 4))
        self.assert_formula("$n = 65536$")

    def test_table_of_growths(self) -> None:
        for text in BOTH:
            for n in (16, 1024, 1048576):
                name = f"{n:,}" if text is ENGLISH else portuguese(f"{n:,}")
                cells = row(text, name)
                numbers = [f"{n * math.log2(n):,.0f}", f"{n**2:,}"]
                if text is PORTUGUESE:
                    numbers = [portuguese(number) for number in numbers]
                self.assertEqual(cells[0], f"{math.log2(n):.0f}")
                self.assertEqual(cells[1], numbers[0])
                if n < 10**6:
                    self.assertEqual(cells[2], numbers[1])
        self.assert_says("1.1", f"{2**16:,}")
        self.assertEqual(f"{1048576**2:.1e}", "1.1e+12")
        self.assertEqual(len(str(2**1024)), 309)
        digits = math.floor(1048576 * math.log10(2)) + 1
        self.assert_says("309", f"{digits:,}")

    def test_table_of_fits(self) -> None:
        counts, times = measurements.read(), measurements.read(metric="time")
        rows = {
            "insertion": ("Insertion sort", "Inserção"),
            "binary-insertion": ("Binary insertion sort", "Inserção binária"),
            "merge": ("Merge sort", "Merge sort"),
            "quick": ("Quick sort", "Quick sort"),
            "heap": ("Heap sort", "Heap sort"),
            "list-insertion": ("Insertion sort of the list", "Inserção da lista"),
        }
        for name, titles in rows.items():
            count = growth.fits(counts[f"{name} random"].points)[0]
            time = growth.fits(times[f"{name} random"].points)[0]
            wanted = [
                f"${count.constant:.3f} {count.growth.replace('lg', r'\lg')}$",
                f"{100 * count.spread:.1f}%",
                f"${time.growth.replace('lg', r'\lg')}$",
                f"{100 * time.spread:.1f}%",
            ]
            for text, title in zip(BOTH, titles, strict=True):
                part = section(
                    text,
                    "Finding the growth of a measurement"
                    if text is ENGLISH
                    else "Achar o crescimento de uma medida",
                )
                cells = [cell.replace("{,}", ".") for cell in row(part, title)]
                if text is PORTUGUESE:
                    cells = [cell.replace(",", ".") for cell in cells]
                self.assertEqual(cells, wanted)
        self.assertEqual(len(growth.CANDIDATES), 9)

    def test_trees(self) -> None:
        """Each call of a tree is split as the recurrence says, and costs what it says."""
        for text in BOTH:
            charts = re.findall(r"```mermaid\nflowchart \w+\n(.*?)```", text, re.DOTALL)
            merge, search, quick, quarter = map(flowchart, charts)

            nodes, arrows = merge
            self.assertEqual(len(nodes), 15)
            levels: dict[int, int] = {}
            for name, (size, cost) in nodes.items():
                self.assertEqual(cost, size - 1)
                levels[size] = levels.get(size, 0) + cost
                children = [
                    nodes[child][0] for parent, child in arrows if parent == name
                ]
                self.assertEqual(children, [size // 2] * 2 if size > 1 else [])
            self.assertEqual(levels, {8: 7, 4: 6, 2: 4, 1: 0})
            self.assertEqual(sum(levels.values()), r.merge_worst(8))

            nodes, arrows = search
            self.assertEqual(sum(cost for _, cost in nodes.values()), r.search_worst(8))
            for parent, child in arrows:
                self.assertEqual(nodes[child][0], nodes[parent][0] // 2)

            nodes, arrows = quick
            self.assertEqual(sum(cost for _, cost in nodes.values()), r.quick_worst(5))
            for parent, child in arrows:
                self.assertEqual(nodes[child][0], nodes[parent][0] - 1)
                self.assertEqual(nodes[parent][1], nodes[parent][0] - 1)

            sizes = {
                name: int(top or 1) / int(under or 1)
                for name, top, under in re.findall(
                    r'(\w)\["(\d*)n(?:/(\d+))?"\]', charts[3]
                )
            }
            self.assertEqual(len(sizes), 7)
            for parent, child in zip(quarter[1][::2], quarter[1][1::2], strict=True):
                self.assertEqual(sizes[parent[1]], sizes[parent[0]] / 4)
                self.assertEqual(sizes[child[1]], sizes[child[0]] * 3 / 4)
        self.assertEqual(r.merge_best(8), 12)
        self.assert_says("17", "12", "10")

    def test_solutions_of_the_recurrences(self) -> None:
        self.assert_formula(
            r"n \lceil \lg n \rceil - 2^{\lceil \lg n \rceil} + 1",
            r"\lfloor \lg n \rfloor + 1",
            r"\frac{n(n-1)}{2}",
            "2(n + 1)H_n - 4n",
        )
        averages = r.quick_averages(400)
        for n in range(1, 400):
            power = 2 ** math.ceil(math.log2(n))
            lg = math.ceil(math.log2(n))
            self.assertEqual(r.merge_worst(n), n * lg - power + 1)
            self.assertEqual(r.search_worst(n), math.floor(math.log2(n)) + 1)
            self.assertEqual(r.quick_worst(n), n * (n - 1) / 2)
            self.assertAlmostEqual(
                averages[n], 2 * (n + 1) * r.harmonic(n) - 4 * n, places=6
            )

    def test_substitution(self) -> None:
        """The steps of the proofs, as equalities between their two sides, and the integral as a ceiling."""
        for n in (2, 8, 1024, 2**20):
            half = n / 2 * math.log2(n / 2) - n / 2 + 1
            self.assertEqual(2 * half + n - 1, n * math.log2(n) - n + 1)
        averages = r.quick_averages(1000)
        for n in range(1, 1000):
            total = math.fsum(i * math.log(i) for i in range(1, n))
            integral = n * n / 2 * math.log(n) - n * n / 4 + 1 / 4
            self.assertLessEqual(total, integral + 1e-9)
            step = n - 1 + 4 / n * integral
            self.assertAlmostEqual(step, 2 * n * math.log(n) - 1 + 1 / n, places=6)
            self.assertLessEqual(averages[n], 2 * n * math.log(n) + 1e-9)
            lg = math.floor(math.log2(n))
            if n > 1:
                self.assertEqual(math.floor(math.log2(n // 2)), lg - 1)
            self.assertAlmostEqual(
                n * averages[n] - (n - 1) * averages[n - 1],
                2 * averages[n - 1] + 2 * (n - 1),
                places=5,
            )
            self.assertAlmostEqual(2 * (n - 1) / (n * (n + 1)), 4 / (n + 1) - 2 / n)
            self.assertAlmostEqual(
                averages[n] / (n + 1), 2 * r.harmonic(n) + 4 / (n + 1) - 4
            )
        self.assert_says(f"{2 * math.log(2):.3f}", "39%")
        n = 10**6
        rest = 2 * math.log(n) - r.quick_average_solved(n) / n
        self.assert_says(f"{rest:.3f}", f"{r.quarter_split(2**20) / 2**20 / 20:.2f}")

    def test_master_theorem(self) -> None:
        """The table of examples: each line is solved by `master`, and n^(log_b a) is what the line says."""
        answers = {
            r"\Theta(n \log n)": "n lg n",
            r"\Theta(\log n)": "lg n",
            r"\Theta(n)": "n",
            r"\Theta(n^{1.585})": "n^1.585",
            r"\Theta(n^2)": "n^2",
        }
        works = {"n": (1, 0), "1": (0, 0), r"\lg n": (0, 1), "n^2": (2, 0)}
        for text in BOTH:
            lines = re.findall(
                r"(?m)^\| [^|]*\$(\d?) ?T\(\\frac\{n\}\{2\}\) \+ ([^$]+)\$ \| \$([^$]+)\$ \| (\d) \| \$([^$]+)\$ \|$",
                text.replace("{,}", "."),
            )
            self.assertEqual(len(lines), 6)
            for calls, work, leaves, case, answer in lines:
                recurrence = Recurrence(int(calls or 1), 2, *works[work])
                found = master(recurrence)
                self.assertEqual(
                    (found.case, found.growth), (int(case), answers[answer])
                )
                critical = {"n": 1.0, "n^0 = 1": 0.0, "n^{1.585}": 1.585}[leaves]
                self.assertAlmostEqual(recurrence.critical, critical, places=3)

    def test_where_the_master_theorem_does_not_apply(self) -> None:
        recurrence = Recurrence(2, 2, 1, 1)
        self.assertIsNone(master(recurrence).case)
        for k in (1, 5, 20, 40):
            n = 2.0**k
            self.assertEqual(recurrence.solve(k), n + n * k * (k + 1) / 2)
            for level, cost in enumerate(recurrence.levels(k)[:-1]):
                self.assertAlmostEqual(cost / n, k - level)
            harmonic = Recurrence(2, 2, 1, -1).solve(k) / n
            self.assertAlmostEqual(harmonic, 1 + r.harmonic(k))
        for power, starts in (
            (1, (r"$2 T(\frac{n}{2}) + n \lg n$, divided by $n \lg n$",)),
            (2, (r"the same, divided by $n \lg^2 n$",)),
        ):
            ratios = [
                f"{recurrence.solve(k) / (2.0**k * k**power):.3f}"
                for k in (5, 10, 20, 40)
            ]
            self.assertEqual(row(ENGLISH, *starts), ratios)
            line = " | ".join(portuguese(ratio) for ratio in ratios)
            self.assertIn(f"| {line} |", PORTUGUESE)

    def test_measured_sorts(self) -> None:
        measured = measurements.read()
        n = 2**20
        self.assert_says(
            f"{r.merge_average(n):,.0f}",
            f"{measured['merge random'].values[-1]:,.0f}",
            f"{measured['merge sorted'].values[-1]:,.0f}",
            f"{n:,}",
        )
        self.assertEqual(measured["merge sorted"].values[-1], n / 2 * 20)
        for k in range(1, 20):
            half = r.merge_average(2 ** (k - 1))
            average = 2 * half + 2**k - 2 * 2**k / (2**k + 2)
            self.assertAlmostEqual(average, r.merge_average(2**k), places=4)
        self.assert_says(f"{20 - r.merge_average(n) / n:.2f}")
        reversed_items = measured["binary-insertion reversed"]
        self.assert_says(f"{reversed_items.values[-1]:,.0f}")
        for size, value in reversed_items.points:
            self.assertEqual(r.binary_insertion_worst(size), value)
            self.assertEqual(r.merge_worst_solved(size), value)
        worst = measured["quick sorted"].values[-1]
        same = measured["quick random"].values[
            measured["quick random"].sizes.index(16384)
        ]
        self.assert_says(f"{worst:,.0f}", f"{same:,.0f}")
        distances = predictions.quick_distances(measured["quick random"])
        self.assertEqual(len(distances), 13)
        self.assert_says(f"{-min(distances):.2f}", f"{max(distances):.2f}")
        self.assert_formula(
            r"7n^2 - 4(n+1)^2 \sum_{i=1}^{n} \frac{1}{i^2} - 2(n+1)H_n + 13n"
        )
        self.assertEqual(f"{r.quick_deviation_solved(n) / n:.2f}", "0.65")
        self.assert_says("0.65")

    def test_amortised_table(self) -> None:
        steps = amortized.appends(9)
        for text, names in zip(
            BOTH,
            (
                ("Capacity after it", "Cost", "Total"),
                ("Capacidade depois dele", "Custo", "Total"),
            ),
            strict=True,
        ):
            for name, values in zip(
                names,
                (
                    [step.capacity for step in steps],
                    [step.cost for step in steps],
                    [step.total for step in steps],
                ),
                strict=True,
            ):
                self.assertEqual(row(text, name), [str(value) for value in values])

    def test_amortised_methods(self) -> None:
        """The formulas of the three methods, for every number of appends up to 2000."""
        self.assert_formula(r"n + 2^{\lceil \lg n \rceil} - 1 < n + 2n = 3n")
        self.assert_formula(r"2n - 2^{\lceil \lg n \rceil} + 1")
        for step in amortized.appends(2000):
            n = step.number
            power = 2 ** math.ceil(math.log2(n))
            self.assertEqual(step.total, n + power - 1)
            self.assertEqual(step.credit, 2 * n - power + 1)
            self.assertLess(power, 2 * n)
            self.assertEqual(step.potential, 2 * n - step.capacity)
            self.assertEqual(step.amortized, 3 if n > 1 else 2)
        totals = [step.total for step in amortized.appends(5)]
        self.assertEqual((totals[2], totals[4]), (6, 12))

    def test_growing_by_a_step_or_by_a_factor(self) -> None:
        sizes = (17, 65, 257, 1025, 4097)
        for titles, total in (
            (
                ("Twice the capacity", "O dobro da capacidade"),
                amortized.total_solved,
            ),
            (
                ("16 places more", "16 lugares a mais"),
                lambda n: amortized.step_total_solved(n, 16),
            ),
        ):
            numbers = [f"{total(n) / n:.2f}" for n in sizes]
            self.assertEqual(row(ENGLISH, titles[0]), numbers)
            self.assertEqual(row(PORTUGUESE, titles[1]), list(map(portuguese, numbers)))
        for n in (10**4, 10**5):
            copies = amortized.step_total_solved(n, 16) - n
            self.assertAlmostEqual(copies / (n * n / 32), 1, places=2)
        for factor, cost in ((2, 3), (1.5, 4), (1.25, 6)):
            self.assertAlmostEqual(1 + factor / (factor - 1), cost)

    def test_questions(self) -> None:
        """The answers that the questions lead to."""
        self.assertFalse(any(n * n + 100 * n <= n * n for n in range(1, 1000)))
        self.assertTrue(all(n * n + 100 * n <= 2 * n * n for n in range(100, 1000)))
        self.assertEqual(r.merge_worst(5), 8)
        self.assertEqual(r.merge_worst_solved(5), 8)
        self.assertEqual(master(Recurrence(4, 2, 1)).growth, "n^2")
        self.assertEqual(master(Recurrence(4, 2, 2)).growth, "n^2 lg n")
        triple = amortized.appends(1000, amortized.by_factor(3))
        self.assertLess(max(step.total / step.number for step in triple), 2.51)
        times = measurements.read(metric="time")["quick duplicates"]
        best, second = growth.fits(times.points)[:2]
        self.assertEqual((best.growth, second.growth), ("n^1.5", "n^2"))
        self.assert_says(f"{100 * best.spread:.0f}%", f"{100 * second.spread:.0f}%")


if __name__ == "__main__":
    unittest.main()
