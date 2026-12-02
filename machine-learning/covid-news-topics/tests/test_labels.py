"""The labels written by hand, and the words each one is tied to."""

import unittest
from pathlib import Path

from newstopics.labels import Label, labels_for, read_labels


class Labels(unittest.TestCase):
    def test_a_label_is_only_for_its_own_ten_words(self) -> None:
        label = Label("Baths", ("towel", "steam"), "because")
        self.assertEqual(
            labels_for([["steam", "towel"], ["steam", "rind"]], [label]), [label, None]
        )

    def test_the_labels_of_the_work_are_ten_and_complete(self) -> None:
        labels = read_labels()
        self.assertEqual(len(labels), 10)
        self.assertEqual(len({label.label for label in labels}), 10)
        for label in labels:
            self.assertEqual(len(set(label.words)), 10, label.label)
            self.assertTrue(label.why)

    def test_no_file_is_no_labels(self) -> None:
        self.assertEqual(read_labels(Path("nowhere.toml")), [])


if __name__ == "__main__":
    unittest.main()
