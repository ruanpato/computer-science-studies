"""fetch.py, without the network: a zip is checked by the SHA-256 of the files inside it."""

import importlib.util
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

from titanic import data
from titanic.data import DataChanged, sha256_bytes

SPEC = importlib.util.spec_from_file_location("fetch", data.WORK / "fetch.py")
fetch = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(fetch)

TRAIN = b"PassengerId,Survived\n1,1\n"
TEST = b"PassengerId\n2\n"


class CheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "titanic.zip"
        with zipfile.ZipFile(self.path, "w") as archive:
            archive.writestr("train.csv", TRAIN)
            archive.writestr("test.csv", TEST)

    def tearDown(self):
        self.tmp.cleanup()

    def test_a_zip_with_other_files_is_refused(self):
        with self.assertRaises(DataChanged):
            fetch.check(self.path)

    def test_a_zip_with_the_registered_files_is_accepted_even_if_the_zip_differs(self):
        hashes = {"train.csv": sha256_bytes(TRAIN), "test.csv": sha256_bytes(TEST)}
        with mock.patch.dict(data.MEMBERS, hashes):
            lines = fetch.check(self.path)
        self.assertIn("train.csv: 25 bytes, SHA-256 ok", lines)
        self.assertTrue(lines[-1].endswith("but the files inside it are the same"))

    def test_the_kaggle_client_is_pinned(self):
        self.assertEqual(fetch.KAGGLE, "kaggle==2.2.5")


if __name__ == "__main__":
    unittest.main()
