"""The submission file and the check of its format, on a test list of four invented passengers."""

import tempfile
import unittest
from pathlib import Path

from titanic import submission
from titanic.data import sha256_bytes

IDS = [892, 893, 894, 895]
GOOD = "PassengerId,Survived\n892,0\n893,1\n894,0\n895,1\n"


class RenderTest(unittest.TestCase):
    def test_header_then_one_row_per_passenger(self):
        self.assertEqual(submission.render(IDS, [0, 1, 0, 1]), GOOD)

    def test_a_prediction_other_than_0_or_1_is_refused(self):
        with self.assertRaisesRegex(ValueError, "passenger 893: the prediction 7"):
            submission.render(IDS, [0, 7, 0, 1])

    def test_write_returns_the_sha256_of_the_bytes_written(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "out" / "submission.csv"
            digest = submission.write(path, IDS, [0, 1, 0, 1])
            self.assertEqual(digest, sha256_bytes(path.read_bytes()))
            self.assertEqual(path.read_bytes(), GOOD.encode())


class ValidateTest(unittest.TestCase):
    def problems(self, text):
        return submission.validate(text, IDS)

    def test_a_valid_file_has_no_problem(self):
        self.assertEqual(self.problems(GOOD), [])

    def test_rows_in_any_order_and_a_byte_order_mark_are_accepted(self):
        self.assertEqual(
            self.problems(
                "﻿PassengerId,Survived\r\n895,1\r\n892,0\r\n894,0\r\n893,1\r\n"
            ),
            [],
        )

    def test_every_problem_is_listed(self):
        cases = {
            "": "the file is empty",
            GOOD.replace("Survived", "Lived"): "the header is 'PassengerId,Lived'",
            GOOD.replace("893,1", "893,yes"): "line 3: Survived is 'yes', not 0 or 1",
            GOOD.replace("893,1", "893,1,1"): "line 3 has 3 fields, not 2",
            GOOD.replace(
                "893,1", "duck,1"
            ): "the PassengerId 'duck' is not a whole number",
            GOOD.replace("893,1", "892,1"): "passenger 892 also on line 2",
            GOOD.replace("893,1", "1912,1"): "passenger 1912 is not in the test list",
            GOOD.replace("895,1\n", ""): "1 passenger of the test list has no row: 895",
            GOOD + "896,0\n": "5 rows under the header, not 4",
        }
        for text, expected in cases.items():
            found = self.problems(text)
            self.assertTrue(
                any(expected in p for p in found), f"{expected!r} not in {found}"
            )

    def test_a_missing_file(self):
        self.assertIn(
            "there is no file",
            submission.validate_file(Path("no-such-file.csv"), IDS)[0],
        )


if __name__ == "__main__":
    unittest.main()
