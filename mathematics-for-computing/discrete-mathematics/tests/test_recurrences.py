"""Recurrences: against lists, closed forms, generating functions and the recorded outputs of the RISC-V programs."""

import itertools
import math
import re
import unittest
from collections import Counter

from randomised import quicksort

from discrete import REPOSITORY, counting, recurrences, report, series

TRIANGLES = REPOSITORY / "computer-organization/stirling-triangles/tests"


class Stirling(unittest.TestCase):
    def test_the_splits_and_the_tables(self) -> None:
        """Every split of up to 8 things, and every permutation of up to 7, counted by the number of groups."""
        second = recurrences.stirling_second(9)
        for n, row in enumerate(second):
            groups = Counter(map(len, counting.set_partitions(range(n))))
            self.assertEqual(row, [groups[k] for k in range(n + 1)])
        for n, row in enumerate(recurrences.stirling_first(8)):
            orders = counting.permutations(range(n))
            tables = Counter(len(counting.cycles(order)) for order in orders)
            self.assertEqual(row, [tables[k] for k in range(n + 1)])

    def test_the_outputs_of_the_risc_v_programs(self) -> None:
        """Each triangle that stirling-triangles recorded, line by line: both kinds, up to the last row of 64 bits."""
        sizes = Counter()
        for path in sorted((TRIANGLES / "expected").glob("triangle.*.txt")):
            text = path.read_text(encoding="utf-8")
            kind = re.search("Stirling numbers of the (first|second) kind", text)
            if not kind:
                continue
            lines = [line for line in text.splitlines() if re.match(r" ?\d+ \|", line)]
            rows = report.KINDS[kind[1]][1](len(lines) + 1)[1:]
            with self.subTest(file=path.name):
                self.assertEqual(report.triangle_lines([r[1:] for r in rows]), lines)
            sizes[kind[1]] = max(sizes[kind[1]], len(lines))
        self.assertEqual(sizes, {"first": 21, "second": 26})

    def test_the_values_alone(self) -> None:
        """The program words, which prints one value in each line, and the published rows that both works are checked with."""
        for name, kind in (
            ("words.first", "first"),
            ("words.second", "second"),
            ("words.second-largest", "second"),
        ):
            text = (TRIANGLES / f"expected/{name}.txt").read_text(encoding="utf-8")
            found = [int(line) for line in text.splitlines() if line.isdigit()]
            rows = round((math.isqrt(8 * len(found) + 1) - 1) / 2)
            table = report.KINDS[kind][1](rows + 1)
            expected = itertools.chain(*(row[1:] for row in table))
            self.assertEqual(found, list(expected), name)
        known = (TRIANGLES / "known-rows.txt").read_text(encoding="utf-8")
        published = re.findall(r"^([12]) (\d+) (.+)$", known, re.MULTILINE)
        self.assertEqual(len(published), 12)
        for kind, n, values in published:
            build = recurrences.stirling_first, recurrences.stirling_second
            row = build[int(kind) - 1](int(n) + 1)[int(n)]
            self.assertEqual(row[1:], [int(value) for value in values.split()])

    def test_the_closed_forms(self) -> None:
        """Every S(n, k) up to row 40, and the first three columns of the first kind."""
        for n, row in enumerate(recurrences.stirling_second(41)):
            found = [recurrences.stirling_second_closed(n, k) for k in range(n + 1)]
            self.assertEqual(row, found)
        for n, row in enumerate(recurrences.stirling_first(41)):
            for k in range(1, min(n, 3) + 1):
                self.assertEqual(row[k], recurrences.stirling_first_column(n, k))

    def test_each_kind_undoes_the_other(self) -> None:
        """The triangle of the second kind times the one of the first kind with signs is the identity, for 15 rows."""
        second, first = recurrences.stirling_second(15), recurrences.stirling_first(15)
        for n in range(15):
            for k in range(n + 1):
                total = sum(
                    second[n][j] * (-1) ** (j - k) * first[j][k]
                    for j in range(k, n + 1)
                )
                self.assertEqual(total, int(n == k))

    def test_a_power_in_falling_products(self) -> None:
        """x^n is the sum of S(n, k) x (x - 1) ... (x - k + 1), for n up to 10 and x up to 12."""
        for n, row in enumerate(recurrences.stirling_second(11)):
            for x in range(13):
                total = sum(s * counting.falling(x, k) for k, s in enumerate(row))
                self.assertEqual(total, x**n)


class ClosedForms(unittest.TestCase):
    def test_every_recurrence(self) -> None:
        """80 terms of each of the six, by the rule and by the formula."""
        for name, one in recurrences.RECURRENCES.items():
            with self.subTest(name=name):
                terms = one.terms(80)
                self.assertEqual(terms, [one.closed(n) for n in range(80)])
                self.assertEqual(one.terms(1), terms[:1])

    def test_what_they_count(self) -> None:
        """The first terms against the things themselves, counted without a rule."""

        def discs(n: int, source: int, target: int) -> list[tuple[int, int, int]]:
            if n == 0:
                return []
            spare = 3 - source - target
            first, last = discs(n - 1, source, spare), discs(n - 1, spare, target)
            return [*first, (n, source, target), *last]

        def stairs(n: int) -> int:
            return sum(
                sum(steps) == n
                for size in range(n + 1)
                for steps in itertools.product((1, 2), repeat=size)
            )

        def brackets(n: int) -> int:
            return sum(
                sum(row) == 0 and min(itertools.accumulate(row), default=0) == 0
                for row in itertools.product((1, -1), repeat=2 * n)
            )

        terms = {name: one.terms(9) for name, one in recurrences.RECURRENCES.items()}
        for n in range(1, 9):
            self.assertEqual(terms["hanoi"][n], len(discs(n, 0, 2)))
            self.assertEqual(terms["fibonacci"][n], stairs(n - 1))
            # The cuts y = ax + a^2 for a = 1 to n cross at x = -(a + b), y = -ab: no two pairs at the same point.
            pairs = itertools.combinations(range(1, n + 1), 2)
            crossings = {(a + b, a * b) for a, b in pairs}
            self.assertEqual(terms["pizza"][n], 1 + n + len(crossings))
        for n in range(7):
            self.assertEqual(terms["catalan"][n], brackets(n))
            orders = itertools.permutations(range(n))
            wrong = sum(all(i != x for i, x in enumerate(one)) for one in orders)
            self.assertEqual(terms["derangements"][n], wrong)

    def test_the_moves_of_the_tower_are_legal(self) -> None:
        """Following the rule of Hanoi with 6 discs never puts a disc on a smaller one, and moves all of them."""
        pegs = [[6, 5, 4, 3, 2, 1], [], []]
        moves = 0

        def move(n: int, source: int, target: int) -> None:
            nonlocal moves
            if n == 0:
                return
            spare = 3 - source - target
            move(n - 1, source, spare)
            disc = pegs[source].pop()
            self.assertTrue(not pegs[target] or pegs[target][-1] > disc)
            pegs[target].append(disc)
            moves += 1
            move(n - 1, spare, target)

        move(6, 0, 2)
        self.assertEqual(pegs, [[], [], [6, 5, 4, 3, 2, 1]])
        self.assertEqual(moves, recurrences.RECURRENCES["hanoi"].closed(6))

    def test_merge_sort(self) -> None:
        """The most comparisons over all the orders of up to 7 items."""

        def merge(items: list[int]) -> tuple[list[int], int]:
            if len(items) < 2:
                return items, 0
            (a, x), (b, y) = (
                merge(items[: len(items) // 2]),
                merge(items[len(items) // 2 :]),
            )
            merged, count = [], x + y
            while a and b:
                count += 1
                merged.append((a if a[0] < b[0] else b).pop(0))
            return merged + a + b, count

        for n in range(8):
            orders = itertools.permutations(range(n))
            worst = max(merge(list(order))[1] for order in orders)
            self.assertEqual(worst, recurrences.RECURRENCES["merge"].closed(n))

    def test_the_derangements_in_floating_point(self) -> None:
        """n! / e in floating point is right up to 18 hats and wrong at 19, where the whole numbers go on."""
        closed = recurrences.derangements_closed
        right = [recurrences.derangements_rounded(n) == closed(n) for n in range(1, 25)]
        self.assertEqual(right.index(False) + 1, 19)

    def test_a_term_without_the_ones_before(self) -> None:
        """Square-and-multiply on the rule gives the terms of the rule, for three linear recurrences, and the term 5,000."""
        rules = [((1, 1), (0, 1)), ((2,), (1,)), ((3, -1, 4), (2, 0, 5))]
        for coefficients, first in rules:
            size = len(first)
            terms = list(first)
            for _n in range(size, 60):
                back = zip(coefficients, reversed(terms[-size:]), strict=True)
                terms.append(sum(c * t for c, t in back))
            found = [recurrences.linear_term(coefficients, first, n) for n in range(60)]
            self.assertEqual(found, terms)
        large = recurrences.linear_term((1, 1), (0, 1), 5000)
        self.assertEqual(large, recurrences.golden_power(5000)[1])
        self.assertEqual(len(str(large)), 1045)

    def test_quicksort_has_a_closed_form_too(self) -> None:
        """The note solves E(n) = n - 1 + 2 (E(0) + ... + E(n - 1)) / n. The closed form is the one that the work on
        randomised algorithms compares its sorts with."""
        terms = [quicksort.expected_comparisons(n) for n in range(40)]
        for n in range(1, 40):
            self.assertEqual(n * terms[n], n * (n - 1) + 2 * sum(terms[:n]))


class GeneratingFunctions(unittest.TestCase):
    def test_the_series_are_the_recurrences(self) -> None:
        for name in ("fibonacci", "hanoi", "catalan"):
            terms = recurrences.RECURRENCES[name].terms(30)
            self.assertEqual(getattr(series, name)(30), terms, name)
            self.assertEqual(getattr(series, name)(0), [])

    def test_the_stirling_numbers(self) -> None:
        """The columns of the second kind are quotients, and the rows of the first kind are products."""
        second, first = recurrences.stirling_second(20), recurrences.stirling_first(20)
        for k in range(8):
            column = [row[k] if k < len(row) else 0 for row in second]
            self.assertEqual(series.stirling_second_column(k, 20), column)
        for n, row in enumerate(first):
            self.assertEqual(series.stirling_first_row(n), row)

    def test_a_quotient_undoes_a_product(self) -> None:
        a, b = [3, -1, 4, 1, -5], [1, 2, -7, 1]
        self.assertEqual(series.quotient(series.product(a, b, 12), b, 5), a)
        with self.assertRaisesRegex(ValueError, "start with 1"):
            series.quotient([1], [2, 1], 3)


if __name__ == "__main__":
    unittest.main()
