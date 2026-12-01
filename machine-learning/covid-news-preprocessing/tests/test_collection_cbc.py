"""The CBC collection from end to end; runs only when the collection and WordNet have been fetched.

The assertions are counts: no text of an article appears in the tests.
"""

import re
import tempfile
import unittest
from pathlib import Path

from newsprep.collection import describe, read
from newsprep.lexicon import Lemmatizer, read_wordnet
from newsprep.output import (
    Source,
    process_collection,
    read_documents,
    read_manifest,
    read_vocabulary,
)
from newsprep.paths import COLLECTION, WORDNET, WORK, available, checked
from newsprep.pipeline import STEPS, Pipeline

FETCHED = available(COLLECTION) and available(WORDNET)


@unittest.skipUnless(
    FETCHED, f"fetch both first: {COLLECTION.fetch} and {WORDNET.fetch}"
)
class CBC(unittest.TestCase):
    """Reading, describing and processing the whole collection gives the counts the README reports."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.path = checked(COLLECTION)
        cls.folder = tempfile.TemporaryDirectory()
        cls.out = Path(cls.folder.name) / "processed"
        source = Source(
            COLLECTION.name,
            cls.path.name,
            COLLECTION.sha256,
            WORDNET.what,
            WORDNET.sha256,
        )
        cls.report = process_collection(
            read(cls.path), Pipeline(Lemmatizer(read_wordnet())), cls.out, source
        )

    @classmethod
    def tearDownClass(cls) -> None:
        cls.folder.cleanup()

    def test_the_description_of_the_file(self) -> None:
        d = describe(self.path)
        self.assertEqual(
            (d.rows, d.malformed, d.duplicates, d.kept, d.same_text),
            (6788, 1, 1645, 5142, 102),
        )
        self.assertEqual(
            (d.first_date[:10], d.last_date[:10]), ("2012-12-11", "2020-05-03")
        )
        self.assertEqual([f.empty for f in d.fields], [0, 2, 0])

    def test_every_kept_article_is_one_document_with_three_lists(self) -> None:
        documents = list(read_documents(self.out))
        self.assertEqual(len(documents), 5142)
        self.assertTrue(
            all(
                isinstance(d[f], list)
                for d in documents
                for f in ("title", "description", "text")
            )
        )
        self.assertEqual(len({d["id"] for d in documents}), 5142)
        self.assertTrue(
            all(
                re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d", d["date"]) for d in documents
            )
        )

    def test_the_manifest_and_the_vocabulary_agree(self) -> None:
        manifest = read_manifest(self.out)
        self.assertEqual(
            manifest["dropped"], {"malformed_rows": [577], "duplicates": 1645}
        )
        self.assertEqual([row["step"] for row in manifest["vocabulary"]], list(STEPS))
        lemmas = manifest["vocabulary"][-1]
        rows = read_vocabulary(self.out)
        self.assertEqual(len(rows), lemmas["types"])
        self.assertEqual(sum(count for _, _, count in rows), lemmas["tokens"])

    def test_the_table_of_the_concept_note(self) -> None:
        note = (WORK.parent / "notes" / "text-preprocessing.md").read_text(
            encoding="utf-8"
        )
        rows = re.findall(
            r"^\| ([a-z ]+) \| ([\d,]+) \| ([\d,]+) \|", note, re.MULTILINE
        )
        table = [
            (step, int(n.replace(",", "")), int(v.replace(",", "")))
            for step, n, v in rows
        ]
        self.assertEqual(table, self.report.vocabulary.rows())

    def test_each_step_shrinks_the_vocabulary(self) -> None:
        types = [types for _, _, types in self.report.vocabulary.rows()]
        self.assertEqual(types, sorted(types, reverse=True))


if __name__ == "__main__":
    unittest.main()
