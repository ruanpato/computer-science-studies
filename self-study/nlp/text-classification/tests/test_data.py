"""The readers of the sample and of the UCI archive; the archive itself is read only when it was fetched."""

import io
import tempfile
import unittest
import zipfile
from pathlib import Path

from textclass.data import (
    DATASET,
    DatasetChanged,
    DatasetMissing,
    load,
    read_tsv,
    read_uci,
)


class Sample(unittest.TestCase):
    def test_the_sample_has_120_reviews_of_three_places_balanced_by_class(self) -> None:
        documents = read_tsv()
        self.assertEqual(len(documents), 120)
        for place in ("padaria", "cinema", "pousada"):
            for label in ("positive", "negative"):
                with self.subTest(place=place, label=label):
                    self.assertEqual(
                        sum(d.source == place and d.label == label for d in documents),
                        20,
                    )

    def test_a_line_without_three_fields_names_its_line(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "broken.tsv"
            path.write_text(
                "# comment\npositive\tpadaria\tbom\npositive bom\n", encoding="utf-8"
            )
            with self.assertRaisesRegex(ValueError, "broken.tsv:3"):
                read_tsv(path)

    def test_load_reads_a_tsv_given_as_data(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "two.tsv"
            path.write_text("positive\ta\tbom\nnegative\tb\truim\n", encoding="utf-8")
            name, documents = load(path)
            self.assertEqual(name, "the file two.tsv")
            self.assertEqual([d.label for d in documents], ["positive", "negative"])


class Archive(unittest.TestCase):
    def test_a_missing_archive_raises_its_own_error(self) -> None:
        with self.assertRaises(DatasetMissing):
            read_uci(Path(tempfile.gettempdir()) / "no-such-archive.zip")

    def test_an_archive_with_another_checksum_is_refused(self) -> None:
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            archive.writestr(
                "sentiment labelled sentences/yelp_labelled.txt", "Bom.\t1\n"
            )
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "fake.zip"
            path.write_bytes(buffer.getvalue())
            with self.assertRaises(DatasetChanged):
                read_uci(path)

    @unittest.skipUnless(DATASET.is_file(), "the dataset has not been fetched")
    def test_the_fetched_archive_holds_1000_balanced_sentences_per_site(self) -> None:
        documents = read_uci()
        self.assertEqual(len(documents), 3000)
        for source in ("amazon_cells", "imdb", "yelp"):
            for label in ("positive", "negative"):
                with self.subTest(source=source, label=label):
                    self.assertEqual(
                        sum(d.source == source and d.label == label for d in documents),
                        500,
                    )
        self.assertTrue(all(d.text and "\t" not in d.text for d in documents))


if __name__ == "__main__":
    unittest.main()
