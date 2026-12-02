"""Reading the format of covid-news-preprocessing, from files that work writes."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

from newstopics.documents import digest_of, read_collection
from newstopics.paths import ROOT, CollectionMissing

PREPROCESSING = ROOT / "machine-learning" / "covid-news-preprocessing"


def newsprep_sample(out: Path) -> None:
    """The invented articles of covid-news-preprocessing, processed by its own command."""
    sys.path.insert(0, str(PREPROCESSING))
    try:
        from newsprep.cli import main
    finally:
        sys.path.remove(str(PREPROCESSING))
    with open(out.parent / "log.txt", "w", encoding="utf-8") as log:
        status = main(
            ["process", "--sample", "--lexicon", "sample", "--out", str(out)], log
        )
    assert status == 0


class Reading(unittest.TestCase):
    """What the preprocessing writes is what the topics read: the title and the text, and not the description."""

    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.out = Path(folder.name) / "processed"
        newsprep_sample(self.out)

    def test_the_six_articles_of_the_capybara_courier(self) -> None:
        collection = read_collection(self.out)
        self.assertEqual(len(collection.documents), 6)
        first = collection.documents[0]
        self.assertEqual((first.key, first.date), (0, "2020-03-23T09:15"))
        self.assertEqual(
            first.parts[0],
            (
                "capybara",
                "valley",
                "close",
                "hot",
                "spring",
                "covid-19",
                "case",
                "rise",
            ),
        )
        lines = (self.out / "documents.jsonl").read_text(encoding="utf-8").splitlines()
        records = [json.loads(line) for line in lines]
        self.assertEqual(
            [d.parts for d in collection.documents],
            [(tuple(r["title"]), tuple(r["text"])) for r in records],
        )
        self.assertEqual(collection.digest, digest_of(collection.documents))

    def test_another_format_is_refused(self) -> None:
        path = self.out / "manifest.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        path.write_text(json.dumps({**manifest, "format": "newsprep/9"}), "utf-8")
        with self.assertRaisesRegex(ValueError, "newsprep/9"):
            read_collection(self.out)

    def test_a_cut_file_is_refused(self) -> None:
        path = self.out / "documents.jsonl"
        lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
        path.write_text("".join(lines[:-1]), "utf-8")
        with self.assertRaisesRegex(ValueError, "5 documents, but the manifest says 6"):
            read_collection(self.out)

    def test_a_missing_folder_says_how_to_make_it(self) -> None:
        with self.assertRaisesRegex(CollectionMissing, "run process"):
            read_collection(self.out / "nothing")


if __name__ == "__main__":
    unittest.main()
