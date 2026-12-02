"""The reader of the passenger lists and the checks of the competition files, on hand-written passengers."""

import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

from titanic import data
from titanic.data import (
    BadRow,
    DataChanged,
    DataMissing,
    load_competition,
    load_sample,
    read_passengers,
    sha256_bytes,
    write_passengers,
)

HEADER = (
    "PassengerId,Survived,Pclass,Name,Sex,Age,SibSp,Parch,Ticket,Fare,Cabin,Embarked\n"
)
TEST_HEADER = "PassengerId,Pclass,Name,Sex,Age,SibSp,Parch,Ticket,Fare,Cabin,Embarked\n"
DUCK = '1,1,3,"Quackers, Mr. Waddles",male,3,0,0,POND 1,2.5,,S\n'


class SampleTest(unittest.TestCase):
    def setUp(self):
        self.passengers = {p.passenger_id: p for p in load_sample()}

    def test_sixteen_passengers_with_their_outcomes(self):
        self.assertEqual(len(self.passengers), 16)
        self.assertEqual(sum(p.survived for p in self.passengers.values()), 9)

    def test_empty_fields_become_none(self):
        self.assertIsNone(self.passengers[3].age)  # Miss Fizzwick did not say
        self.assertIsNone(
            self.passengers[8].embarked
        )  # Mlle Quibble came aboard somewhere
        self.assertIsNone(self.passengers[11].fare)  # the captain did not pay
        self.assertIsNone(self.passengers[1].cabin)

    def test_fields_keep_their_types(self):
        p = self.passengers[2]
        self.assertEqual(
            (p.pclass, p.sex, p.age, p.sibsp, p.parch, p.fare, p.cabin, p.embarked),
            (1, "female", 41.0, 1, 0, 82.5, "C23 C25", "C"),
        )
        self.assertAlmostEqual(self.passengers[15].age, 0.83)

    def test_writing_and_reading_again_gives_the_same_passengers(self):
        passengers = load_sample()
        self.assertEqual(
            read_passengers(write_passengers(passengers, labelled=True)), passengers
        )


class BadRowsTest(unittest.TestCase):
    def check(self, text, fragment):
        with self.assertRaises(BadRow) as caught:
            read_passengers(text)
        self.assertIn(fragment, str(caught.exception))

    def test_a_sex_other_than_male_or_female(self):
        self.check(
            HEADER + DUCK.replace("male", "capybara"), "line 2: Sex is 'capybara'"
        )

    def test_an_outcome_other_than_0_or_1(self):
        self.check(HEADER + "1,2" + DUCK[3:], "Survived is 2")

    def test_a_class_other_than_1_2_or_3(self):
        self.check(HEADER + "1,1,4" + DUCK[5:], "Pclass is 4")

    def test_an_age_that_is_not_a_number(self):
        self.check(HEADER + DUCK.replace(",3,0,0,", ",three,0,0,"), "Age is 'three'")

    def test_a_missing_column(self):
        self.check(HEADER.replace(",Ticket", ""), "the header has no Ticket")

    def test_a_repeated_passenger(self):
        self.check(HEADER + DUCK + DUCK, "appears more than once")

    def test_a_row_longer_than_the_header(self):
        self.check(
            HEADER + DUCK.rstrip("\n") + ",extra\n", "more fields than the header"
        )

    def test_a_test_list_has_no_outcome(self):
        test_duck = '7,3,"Quackers, Mr. Waddles",male,3,0,0,POND 1,2.5,,S\n'
        (p,) = read_passengers(TEST_HEADER + test_duck)
        self.assertIsNone(p.survived)


def make_zip(folder, train_text, test_text):
    path = Path(folder) / "titanic.zip"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("train.csv", train_text)
        archive.writestr("test.csv", test_text)
    return path


class CompetitionFilesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name)
        self.train = write_passengers(load_sample(), labelled=True)
        self.test = write_passengers(load_sample()[:4], labelled=False)

    def tearDown(self):
        self.tmp.cleanup()

    def test_a_missing_file_says_how_to_fetch_it(self):
        with self.assertRaises(DataMissing) as caught:
            load_competition(self.folder / "nowhere.zip")
        self.assertIn("fetch.py", str(caught.exception))

    def test_files_with_another_checksum_are_refused(self):
        path = make_zip(self.folder, self.train, self.test)
        with self.assertRaises(DataChanged) as caught:
            load_competition(path)
        self.assertIn("SHA-256", str(caught.exception))

    def test_a_file_that_is_not_a_zip_is_refused(self):
        path = self.folder / "titanic.zip"
        path.write_text("not a zip, just a duck", encoding="utf-8")
        with self.assertRaises(DataChanged):
            load_competition(path)

    def test_files_with_the_registered_checksums_are_read_from_a_zip_or_a_folder(self):
        hashes = {
            "train.csv": sha256_bytes(self.train.encode()),
            "test.csv": sha256_bytes(self.test.encode()),
        }
        with mock.patch.dict(data.MEMBERS, hashes):
            voyage = load_competition(make_zip(self.folder, self.train, self.test))
            (self.folder / "train.csv").write_text(
                self.train, encoding="utf-8", newline=""
            )
            (self.folder / "test.csv").write_text(
                self.test, encoding="utf-8", newline=""
            )
            again = load_competition(self.folder)
        self.assertEqual((len(voyage.train), len(voyage.test)), (16, 4))
        self.assertEqual(voyage.train, again.train)
        self.assertTrue(voyage.competition)


if __name__ == "__main__":
    unittest.main()
