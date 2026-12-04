"""The text format: what it means, and what it says about a text that is wrong."""

import unittest
from fractions import Fraction

from programs import written

from lp.cli import find, names
from lp.model import Variable
from lp.reader import Wrong, read
from lp.standard import standardise
from lp.text import expression, with_decimals

EVERYTHING = """
Maximize                    # a comment
  gain: 3/2 x - 0.25 y2 + 2 * z
SUBJECT TO
  2 x + y2 - x <= 10
  second: - x + w = -3
  free_row: 0 >= -1
bounds
  x <= 4
  -1 <= y2 <= 7/2
  z free
  w >= -2
integer
  x, w
binary
  z
"""


class Reader(unittest.TestCase):
    def test_every_part_of_the_format(self) -> None:
        """Fractions, decimals, signs, a variable that appears twice, names of lines, every bound and two kinds of whole."""
        model = read(EVERYTHING, "all")
        self.assertTrue(model.maximise)
        self.assertEqual(model.goal, "gain")
        self.assertEqual(
            model.objective, {"x": Fraction(3, 2), "y2": Fraction(-1, 4), "z": 2}
        )
        self.assertEqual(
            [row.name for row in model.constraints], ["row1", "second", "free_row"]
        )
        self.assertEqual(model.constraints[0].terms, {"x": 1, "y2": 1})
        self.assertEqual(model.constraints[1].right, -3)
        self.assertEqual(model.constraints[2].terms, {})
        self.assertEqual(
            list(model.variables),
            [
                Variable("x", Fraction(0), Fraction(4), True),
                Variable("y2", Fraction(-1), Fraction(7, 2)),
                Variable("z", Fraction(0), Fraction(1), True),
                Variable("w", Fraction(-2), None, True),
            ],
        )

    def test_a_wrong_text_is_refused_with_its_line(self) -> None:
        """Each mistake gives the number of the line and what was expected there."""
        start = "maximise;x + y;subject to;"
        for text, message in (
            ("x + y", "line 1: the first section is 'maximise' or 'minimise'"),
            ("maximise", "there is no objective"),
            ("subject to;x <= 1", "there is no objective"),
            ("maximise;x;minimise;x", "line 3: there is one objective"),
            (
                "maximise;x;x <= 3",
                "line 3: the objective is one line; is 'subject to' missing?",
            ),
            ("maximise;2 x y", "line 2: there is no + or - before y"),
            ("maximise;2 x +", "line 2: expected a term such as 3 x or - y at '+'"),
            ("maximise;x + 3", "expected a term such as 3 x or - y at '+ 3'"),
            ("maximise;x ^ 2", "at '^ 2'"),
            ("maximise;1/0 x", "line 2: 1/0 divides by zero"),
            (f"maximise;{'9' * 31} x", "a number has 30 characters at most"),
            ("maximise;my gain: x", "my gain is not a name"),
            (start + "x < 3", "line 4: a constraint has one of <=, >= and ="),
            (start + "1 <= x <= 3", "line 4: a constraint has one of"),
            (start + "x <= y", "line 4: y is not a number"),
            (start + "x <=", "line 4: nothing is not a number"),
            (
                start + "a: x <= 1;a: y <= 1",
                "line 5: there are two constraints with the name a",
            ),
            (start + "x <= 1;bounds;z <= 1", "line 6: z is in no constraint"),
            (start + "x <= 1;bounds;x < 1", "line 6: a bound is such as"),
            (start + "x <= 1;bounds;3 >= x >= 1", "line 6: a bound is such as"),
            (start + "x <= 1;integer;q", "line 6: q is in no constraint"),
            ("maximise;" + " + ".join(f"x{i}" for i in range(201)), "200 variables"),
        ):
            with self.subTest(text), self.assertRaises(Wrong) as caught:
                written(text)
            self.assertIn(message, str(caught.exception))

    def test_the_examples_and_the_way_back(self) -> None:
        """Every example is read, and the sums that the reports print are read as the same sums."""
        self.assertGreater(len(names()), 5)
        for name in names():
            model = find(name)
            for terms in (model.objective, *(row.terms for row in model.constraints)):
                again = written(f"maximise;{expression(terms)}").objective
                self.assertEqual(again, {n: f for n, f in terms.items() if f})

    def test_numbers_as_text(self) -> None:
        """A fraction that does not end in three decimals is cut and says so, also below zero."""
        for value, text in (
            (Fraction(375, 4), "375/4 = 93.75"),
            (Fraction(13, 3), "13/3 = 4.333..."),
            (Fraction(-1, 3000), "-1/3000 = -0.000..."),
            (Fraction(-7, 3), "-7/3 = -2.333..."),
            (Fraction(1234567, 2), "1234567/2 = 617283.5"),
            (Fraction(-4), "-4"),
        ):
            self.assertEqual(with_decimals(value), text)


class StandardForm(unittest.TestCase):
    def test_each_kind_of_bound_and_row(self) -> None:
        """Four variables with different bounds and the three relations, with the offsets and the columns worked by hand."""
        form = standardise(
            written(
                "maximise;a + b + c + d;subject to;a + b + c + d <= 10;a - d >= -4;b = -2;a + b >= -1;"
                "bounds;b >= -3;c free;c <= 5;d free;a <= 6"
            )
        )
        self.assertEqual(
            [column.name for column in form.columns],
            ["a", "b'", "c'", "d+", "d-", "s1", "s2", "s4", "s5", "a3", "a4"],
        )
        self.assertEqual(form.offsets, {"a": 0, "b": -3, "c": 5, "d": 0})
        self.assertEqual(form.constant, 2)
        self.assertEqual(
            [[int(v) for v in row] for row in form.rows],
            [
                [1, 1, -1, 1, -1, 1, 0, 0, 0, 0, 0],
                [-1, 0, 0, 1, -1, 0, 1, 0, 0, 0, 0],
                [0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0],
                [1, 1, 0, 0, 0, 0, 0, -1, 0, 0, 1],
                [1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0],
            ],
        )
        self.assertEqual(list(form.right), [8, 4, 1, 2, 6])
        self.assertEqual(list(form.flips), [1, -1, 1, 1, 1])
        self.assertEqual(
            [form.columns[j].name for j in form.basis], ["s1", "s2", "a3", "a4", "s5"]
        )

    def test_the_new_names_do_not_meet_the_old_ones(self) -> None:
        """A program may use s1 and a1 itself."""
        form = standardise(written("maximise;s1 + a1;subject to;s1 + a1 = 2;s1 <= 1"))
        self.assertEqual([c.name for c in form.columns], ["s1", "a1", "s2", "a1'"])


if __name__ == "__main__":
    unittest.main()
