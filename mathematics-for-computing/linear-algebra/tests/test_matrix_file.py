"""The text format of the examples, and the messages for files that do not follow it."""

import unittest
from pathlib import Path

import numpy as np

from linear_algebra.matrix_file import (
    MatrixFileError,
    parse_matrix_text,
    read_matrix_file,
)

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


class Format(unittest.TestCase):
    def test_a_system_with_comments(self) -> None:
        data = parse_matrix_text(
            "# two lines\n# of description\n1 2 | 3\n\n4 5 | 6  # a row\n"
        )
        np.testing.assert_array_equal(data.matrix, [[1, 2], [4, 5]])
        np.testing.assert_array_equal(data.right_side, [3, 6])
        self.assertEqual(data.description, ("two lines", "of description"))

    def test_a_matrix_without_a_right_side(self) -> None:
        data = parse_matrix_text("1 0\n0 1\n")
        self.assertIsNone(data.right_side)

    def test_several_right_sides(self) -> None:
        data = parse_matrix_text("1 0 | 1 2\n0 1 | 3 4\n")
        self.assertEqual(data.right_side.shape, (2, 2))

    def test_every_example_reads(self) -> None:
        files = sorted(EXAMPLES.glob("*.txt"))
        self.assertGreaterEqual(len(files), 6)
        for path in files:
            data = read_matrix_file(path)
            self.assertTrue(data.description, msg=path.name)


class Mistakes(unittest.TestCase):
    def test_each_mistake_names_the_line_and_the_fix(self) -> None:
        cases = [
            ("1 2\n3 x\n", "line 2: 'x' is not a number"),
            ("1 2\n3\n", "line 2: this row has 1 entries, the first row has 2"),
            ("1 2 | 3\n4 5\n", "line 2: either every row has a right side"),
            ("1 2 |\n", "line 1: the right side after '|'"),
            ("# only a comment\n", "no matrix found"),
        ]
        for text, message in cases:
            with self.assertRaisesRegex(MatrixFileError, message):
                parse_matrix_text(text)

    def test_a_missing_file_points_to_the_examples(self) -> None:
        with self.assertRaisesRegex(MatrixFileError, "examples/ folder"):
            read_matrix_file(EXAMPLES / "no-such-file.txt")


if __name__ == "__main__":
    unittest.main()
