"""Formulas typed at the terminal: their values, their derivatives, and what is not a formula."""

import math
import unittest

import numpy as np

from numerical_methods.expression import FUNCTIONS, Expression, ExpressionError


class Values(unittest.TestCase):
    def test_it_computes_as_python_does(self) -> None:
        cases = {
            "x**3 - 3*x**2 + 1": lambda x: x**3 - 3 * x**2 + 1,
            "-x**2": lambda x: -(x**2),
            "2**-x": lambda x: 2**-x,
            "+x / (1 + x) - pi": lambda x: x / (1 + x) - math.pi,
            "exp(-x) * log(x)": lambda x: math.exp(-x) * math.log(x),
            "sqrt(x) - atan(x)": lambda x: math.sqrt(x) - math.atan(x),
            "e**abs(-x) - sin(x)": lambda x: math.e**x - math.sin(x),
        }
        for text, f in cases.items():
            self.assertAlmostEqual(
                float(Expression(text)(0.7)), f(0.7), places=14, msg=text
            )

    def test_it_takes_arrays_and_several_variables(self) -> None:
        f = Expression("t * y", ("t", "y"))
        np.testing.assert_array_equal(f(2, np.array([1.0, 3.0])), [2, 6])
        self.assertEqual(float(Expression("2*pi", ())()), 2 * math.pi)

    def test_outside_the_domain_there_is_no_number(self) -> None:
        """No exception and no complex number: nan or infinity, which the methods recognise."""
        self.assertTrue(np.isnan(Expression("sqrt(x)")(-1)))
        self.assertTrue(np.isnan(Expression("x**(1/3)")(-8)))
        self.assertTrue(np.isinf(Expression("1/x")(0)))


class Derivatives(unittest.TestCase):
    def test_by_hand(self) -> None:
        f = Expression("x**3 - 3*x**2 + 1")
        self.assertEqual(float(f.derivative(2)), 0)
        self.assertEqual(float(f.derivative(-1)), 9)
        self.assertEqual(float(Expression("x**2").derivative(0)), 0)
        self.assertEqual(float(Expression("pi").derivative(5)), 0)

    def test_against_central_differences(self) -> None:
        """Every function, operator and combination of them, at random points."""
        rng = np.random.default_rng(1)
        texts = [f"{name}(x*x + 0.5)" for name in FUNCTIONS]
        texts += ["x**x", "2**x", "x**-1.5", "1/(1 + x) - x/3", "-(x*sin(x))", "+x"]
        texts += ["exp(x)/x**2", "abs(x - 9)", "(x + 1)**(2*x)"]
        h = 1e-5
        for text in texts:
            f = Expression(text)
            for x in rng.uniform(0.2, 0.9, 5):
                estimate = (f(x + h) - f(x - h)) / (2 * h)
                self.assertAlmostEqual(
                    float(f.derivative(x) / estimate), 1, places=6, msg=(text, x)
                )


class Refusals(unittest.TestCase):
    def test_each_message_says_what_to_write(self) -> None:
        cases = {
            "x^2": r"x\*\*2",
            "y + 1": "Unknown name 'y'",
            "foo(x)": "Unknown function 'foo'",
            "x +": "is not a formula",
            "": "is not a formula",
            "x; 1": "is not a formula",
            "sin(x, 2)": "Only numbers",
            "x if x else 1": "Only numbers",
            "'a' * 3": "Only numbers",
            "True + x": "Only numbers",
            "(1).real": "Only numbers",
            "__import__('os')": "Unknown function",
            "[1][0]": "Only numbers",
            "-" * 60 + "x": "nested",
        }
        for text, message in cases.items():
            with self.assertRaisesRegex(ExpressionError, message, msg=text):
                Expression(text)

    def test_the_number_of_values_must_match(self) -> None:
        with self.assertRaisesRegex(ExpressionError, "t, y"):
            Expression("t + y", ("t", "y"))(1)


if __name__ == "__main__":
    unittest.main()
