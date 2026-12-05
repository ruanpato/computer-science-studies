"""Every number worked out in the concept note self-study/notes/three-small-tasks.md."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from seqtasks.maps import needed
from seqtasks.tasks import TASKS


def softmax(scores: list[float]) -> list[float]:
    powers = [math.exp(score) for score in scores]
    return [power / sum(powers) for power in powers]


def near(angle: float, n: int, p: int, turn) -> list[float]:
    """The scores of the place p against the places 0 to n, with the places on a circle and the query moved by `turn`."""
    point = [(math.cos(j * angle), math.sin(j * angle)) for j in range(n + 1)]
    query = turn(math.cos(p * angle), math.sin(p * angle))
    return [query[0] * x + query[1] * y for x, y in point]


class NoteTest(unittest.TestCase):
    def test_a_rotation_copies_and_a_mirror_reverses(self):
        n, p, angle = 3, 4, math.pi / 4
        c, s = math.cos(n * angle), math.sin(n * angle)
        back = near(angle, n, p, lambda x, y: (c * x + s * y, c * y - s * x))
        c, s = math.cos((2 * n - 1) * angle), math.sin((2 * n - 1) * angle)
        mirror = near(angle, n, p, lambda x, y: (c * x + s * y, s * x - c * y))
        for scores in (back, mirror):
            for found, wanted in zip(scores, (0.707, 1, 0.707, 0), strict=True):
                self.assertAlmostEqual(found, wanted, places=3)
            weights = softmax([10 * score for score in scores])
            for found, wanted in zip(weights, (0.048, 0.903, 0.048, 0), strict=True):
                self.assertAlmostEqual(found, wanted, places=3)

    def test_the_places_of_the_table(self):
        for n in range(2, 9):
            for i, (row, places) in enumerate(needed(TASKS["copy"], n)):
                self.assertEqual((row, places), (n + i, [row - n]))
            for i, (row, places) in enumerate(needed(TASKS["reverse"], n)):
                self.assertEqual((row, places), (n + i, [2 * n - 1 - row]))

    def test_the_carry_is_in_two_digits_unless_they_add_to_nine(self):
        for a in range(10):
            for b in range(10):
                for carry in (0, 1):
                    written = (a + b + carry) % 10
                    read = a + b >= 10 or (a + b == 9 and written == 0)
                    self.assertEqual(read, a + b + carry >= 10)

    def test_the_weight_of_the_sign_without_positions(self):
        found = [softmax([0.0] * (p + 1))[3] for p in range(3, 7)]
        for weight, wanted in zip(found, (0.25, 0.2, 0.167, 0.143), strict=True):
            self.assertAlmostEqual(weight, wanted, places=3)

    def test_answers_of_nine_symbols_and_thirty_seeds(self):
        self.assertAlmostEqual(0.99**9, 0.914, places=3)
        self.assertEqual(26**2, 676)
        self.assertAlmostEqual(1 - 0.05 ** (1 / 30), 0.095, places=3)


if __name__ == "__main__":
    unittest.main()
