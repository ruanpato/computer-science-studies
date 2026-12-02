"""The index on disk: what is written is read back, and a damaged folder is refused."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ptindex import paths
from ptindex.cli import sample_index
from ptindex.codes import CODECS
from ptindex.query import lookup
from ptindex.storage import StorageError, load, save


class Folder(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name) / "index"
        self.index = sample_index()

    def save(self, index=None):
        return save(
            index or self.index, self.folder, paths.SAMPLE_RULES, paths.SAMPLE_STOPWORDS,
            {"file": "brejo-gazette.csv", "sha256": ""},
        )  # fmt: skip

    def test_an_index_comes_back_the_same_in_every_code(self):
        for name in CODECS:
            with self.subTest(name):
                index = self.index.recoded(name)
                self.save(index)
                loaded = load(self.folder)
                self.assertEqual(loaded.codec_name, name)
                for field in (
                    "keys",
                    "lengths",
                    "terms",
                    "postings_data",
                    "positions_data",
                    "accents",
                ):
                    self.assertEqual(getattr(loaded, field), getattr(index, field))
                for query in ("licitacao", "restos a pagar", "comprá-los"):
                    self.assertEqual(lookup(loaded, query), lookup(index, query))

    def test_the_manifest_counts_what_was_written(self):
        counts = self.save()["counts"]
        self.assertEqual(counts["documents"], 14)
        self.assertEqual(
            counts["positions"], sum(i.cf for i in self.index.terms.values())
        )

    def test_writing_twice_gives_the_same_bytes(self):
        self.assertEqual(self.save(), self.save())

    def test_a_changed_file_is_refused(self):
        self.save()
        path = self.folder / "positions.bin"
        data = bytearray(path.read_bytes())
        data[10] ^= 1
        path.write_bytes(data)
        with self.assertRaisesRegex(StorageError, "positions.bin is missing or is not"):
            load(self.folder)

    def test_a_folder_without_an_index_is_refused(self):
        with self.assertRaisesRegex(StorageError, "there is no index"):
            load(self.folder)

    def test_another_version_is_refused(self):
        self.save()
        path = self.folder / "manifest.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        path.write_text(json.dumps(manifest | {"version": 99}), encoding="utf-8")
        with self.assertRaisesRegex(StorageError, "version 99"):
            load(self.folder)


if __name__ == "__main__":
    unittest.main()
