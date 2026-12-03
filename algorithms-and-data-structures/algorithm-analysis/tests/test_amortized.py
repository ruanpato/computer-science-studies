"""The dynamic array: it holds what was put in it, and the three methods agree about what that cost."""

import random
import unittest

from algorithm_analysis import amortized
from algorithm_analysis.amortized import DynamicArray, potential


class Array(unittest.TestCase):
    def test_holds_the_items(self) -> None:
        """2000 random appends and removals, next to a list of Python, under four rules of growth."""
        rules = (
            amortized.doubling,
            amortized.by_factor(1.5),
            amortized.by_factor(1.01),
            amortized.by_step(3),
        )
        for rule in rules:
            array, model, draw = DynamicArray(rule, 4), [], random.Random(7)
            for item in range(2000):
                if model and draw.random() < 0.4:
                    array.pop()
                    model.pop()
                else:
                    array.append(item)
                    model.append(item)
                self.assertLessEqual(array.size, array.capacity)
            self.assertEqual([array[i] for i in range(array.size)], model)

    def test_outside(self) -> None:
        array = DynamicArray()
        self.assertRaises(IndexError, array.pop)
        array.append("a capybara")
        self.assertRaises(IndexError, lambda: array[1])


class Methods(unittest.TestCase):
    def test_aggregate(self) -> None:
        for step in amortized.appends(5000):
            self.assertEqual(step.total, amortized.total_solved(step.number))
            self.assertLess(step.total, 3 * step.number)

    def test_accounting(self) -> None:
        """A price of 3 never runs out, and a price of 2 does."""
        steps = amortized.appends(5000)
        self.assertTrue(all(step.credit > 0 for step in steps))
        self.assertTrue(any(2 * step.number < step.total for step in steps))

    def test_potential(self) -> None:
        for step in amortized.appends(5000)[1:]:
            self.assertEqual(step.amortized, 3)
            self.assertEqual(step.potential, 2 * step.number - step.capacity)

    def test_potential_with_removals(self) -> None:
        """In any order, an append is at most 3 and a removal at most 2, when it halves at a quarter."""
        for seed in range(30):
            array, draw, before = DynamicArray(shrink_at=4), random.Random(seed), 0.0
            for turn in range(3000):
                adding = not array.size or draw.random() < (0.8, 0.2)[turn // 500 % 2]
                cost = array.append(turn) if adding else array.pop()
                after = potential(array)
                self.assertGreaterEqual(after, 0)
                self.assertLessEqual(cost + after - before, 3 if adding else 2)
                before = after

    def test_halving_at_a_half_is_not_constant(self) -> None:
        """One append and one removal at the edge, 50 times: every one of them copies 64 or more items."""
        array = DynamicArray(shrink_at=2)
        for item in range(64):
            array.append(item)
        for _ in range(50):
            self.assertGreater(array.append(0), 64)
            self.assertGreater(array.pop(), 64)

    def test_growing_by_a_step_is_linear_per_append(self) -> None:
        for step in (1, 16, 64):
            steps = amortized.appends(2000, amortized.by_step(step))
            for one in steps:
                total = amortized.step_total_solved(one.number, step)
                self.assertEqual(one.total, total)
        small, large = (amortized.step_total_solved(n, 16) / n for n in (4096, 8192))
        self.assertAlmostEqual(large / small, 2, places=1)

    def test_any_factor(self) -> None:
        """Up to n, an append costs at most 1 + g / (g - 1), and a little more for the rounded capacities."""
        for factor in (1.25, 1.5, 2, 3):
            steps = amortized.appends(20_000, amortized.by_factor(factor))
            most = max(step.total / step.number for step in steps[500:])
            self.assertLess(most, (1 + factor / (factor - 1)) * 1.02)


if __name__ == "__main__":
    unittest.main()
