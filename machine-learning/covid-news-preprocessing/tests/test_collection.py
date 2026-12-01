"""The CSV reader, the malformed row, the duplicates and the description, on the Capybara Courier."""

import tempfile
import unittest
from pathlib import Path

from newsprep.collection import describe, parse_authors, read, select
from newsprep.paths import SAMPLE_COLLECTION
from newsprep.stopwords import STOPWORDS, is_stopword


class Reading(unittest.TestCase):
    def setUp(self) -> None:
        self.articles = read(SAMPLE_COLLECTION)

    def test_every_data_row_is_read_in_order(self) -> None:
        self.assertEqual([a.row for a in self.articles], list(range(8)))
        self.assertEqual(self.articles[1].authors, ("Penny Quill", "Otto Ferret"))
        self.assertEqual(self.articles[2].authors, ())

    def test_dates_become_iso_8601_with_two_digit_hours(self) -> None:
        self.assertEqual(self.articles[0].date, "2020-03-23T09:15")
        self.assertEqual(self.articles[1].date, "2020-03-27T14:02")

    def test_quoted_fields_keep_their_commas_and_quotes(self) -> None:
        self.assertTrue(self.articles[0].text.endswith("say it is safe."))
        self.assertIn("\"They don't panic", self.articles[0].text)

    def test_a_row_with_text_in_place_of_number_and_date_is_malformed(self) -> None:
        malformed = [a.row for a in self.articles if not a.well_formed]
        self.assertEqual(malformed, [6])
        self.assertEqual(self.articles[6].date, "")

    def test_the_selection_drops_the_malformed_row_and_the_repeat(self) -> None:
        chosen = select(self.articles)
        self.assertEqual([a.row for a in chosen.kept], [0, 1, 2, 3, 4, 7])
        self.assertEqual([a.row for a in chosen.malformed], [6])
        self.assertEqual([a.row for a in chosen.duplicates], [5])

    def test_duplicates_can_be_kept(self) -> None:
        self.assertEqual(len(select(self.articles, keep_duplicates=True).kept), 7)

    def test_authors_written_as_a_list_or_not(self) -> None:
        self.assertEqual(
            parse_authors("['A. Duck', 'B. Goose']"), ("A. Duck", "B. Goose")
        )
        self.assertEqual(parse_authors("[]"), ())
        self.assertEqual(parse_authors("Pond staff"), ("Pond staff",))
        self.assertEqual(parse_authors(""), ())

    def test_a_file_with_another_header_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "other.csv"
            path.write_text("title,text\nDucks,Quack\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "expected the header"):
                read(path)

    def test_a_row_with_missing_fields_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "short.csv"
            path.write_text(
                ",authors,title,publish_date,description,text,url\n0,[],Ducks\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "data row 0 has 3 fields"):
                read(path)


class Description(unittest.TestCase):
    def test_counts_dates_and_words_of_the_sample(self) -> None:
        d = describe(SAMPLE_COLLECTION)
        self.assertEqual((d.rows, d.malformed, d.duplicates, d.kept), (8, 1, 1, 6))
        self.assertEqual(
            (d.first_date, d.last_date), ("2020-03-23T09:15", "2020-04-14T16:45")
        )
        self.assertEqual(d.months, [("2020-03", 2), ("2020-04", 4)])
        self.assertEqual((d.same_text, d.without_authors, d.without_url), (0, 1, 0))
        title = d.fields[0]
        self.assertEqual(
            (title.name, title.empty, title.words_min, title.words_max),
            ("title", 0, 6, 10),
        )


class Stopwords(unittest.TestCase):
    def test_the_list_is_scikit_learn_and_seven_clitics(self) -> None:
        self.assertEqual(len(STOPWORDS), 318 + 7)
        for word in ("the", "would", "n't", "'s"):
            self.assertIn(word, STOPWORDS)

    def test_single_letters_and_any_case_are_stopwords(self) -> None:
        self.assertTrue(is_stopword("x"))
        self.assertTrue(is_stopword("The"))
        self.assertFalse(is_stopword("capybara"))

    def test_the_list_holds_some_content_words(self) -> None:
        # Documented in the README: these go too.
        for word in ("fire", "bill", "system", "call", "interest"):
            self.assertIn(word, STOPWORDS)


if __name__ == "__main__":
    unittest.main()
