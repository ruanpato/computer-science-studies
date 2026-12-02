"""The topics of the CBC collection, fitted from the start; runs only when the collection has been processed.

The assertions are counts and the words of labels.toml: no text of an article appears in the tests.
"""

import re
import unittest

import numpy as np

from newstopics import cli, gibbs
from newstopics.documents import read_collection
from newstopics.labels import labels_for, read_labels
from newstopics.model import build, dominant, prepare, weeks
from newstopics.paths import HOW_TO_PROCESS, PROCESSED, WORK, processed_available

README = WORK / "README.md"


@unittest.skipUnless(processed_available(), f"not processed yet: {HOW_TO_PROCESS}")
class CBC(unittest.TestCase):
    """Fitting the 60 topics again gives the sizes, the words and the labels that the README reports."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.corpus = prepare(read_collection(PROCESSED))
        cls.model = build(cls.corpus, gibbs.Settings(cli.TOPICS, cli.SEED))

    def test_the_dictionary_and_the_matrix(self) -> None:
        self.assertEqual(self.corpus.matrix.shape, (5142, 8561))
        self.assertEqual(int(self.corpus.matrix.sum()), 1_554_434)
        self.assertEqual(len(self.corpus.phrases), 1227)

    def test_the_sizes_add_up_to_the_collection(self) -> None:
        self.assertEqual(sum(self.model.sizes), 5142)
        self.assertEqual(self.model.sizes, sorted(self.model.sizes, reverse=True))
        self.assertEqual(len(dominant(self.model.document_topic)), 5142)
        np.testing.assert_allclose(self.model.document_topic.sum(axis=1), 1)

    def test_the_ten_largest_topics_have_their_labels(self) -> None:
        labels = read_labels()
        found = labels_for(self.model.top(), labels)
        self.assertEqual(found[:10], labels)
        self.assertEqual(found[10:], [None] * (cli.TOPICS - 10))

    def test_the_table_of_the_readme(self) -> None:
        rows = re.findall(
            r"^\| (\d+) \| ([^|]+) \| (\d+) \| ([\d.-]+) \| ([^|]+) \|$",
            README.read_text(encoding="utf-8"),
            re.MULTILINE,
        )
        expected = [
            (str(t + 1), label.label, str(n), f"{npmi:.3f}", ", ".join(words))
            for t, (label, n, npmi, words) in enumerate(
                zip(
                    read_labels(),
                    self.model.sizes,
                    self.model.npmi,
                    self.model.top(),
                    strict=False,
                )
            )
        ]
        self.assertEqual(rows, expected)

    def test_the_weeks_hold_the_documents_of_2020(self) -> None:
        table = weeks(self.model.dates, self.model.document_topic)
        in_2020 = sum(date.startswith("2020") for date in self.model.dates)
        self.assertEqual(sum(n for _, n, _ in table), in_2020)


if __name__ == "__main__":
    unittest.main()
