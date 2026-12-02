"""The worked examples of the concept note on the index, in both languages."""

import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ptindex import paths
from ptindex.cli import analyzer_of, sample_index
from ptindex.codes import CODECS
from ptindex.query import Match, lookup
from ptindex.rslp import Stemmer, read_rules

NOTES = paths.WORK.parent / "notes"
SENTENCE = "Licitá-los-ão na caixa d'água, conforme a Lei 1.042/2019."


def table_rows(text: str) -> list[list[str]]:
    return [
        [cell.strip(" `*") for cell in line.strip("|").split("|")]
        for line in text.splitlines()
        if line.startswith("|")
    ]


class Note(unittest.TestCase):
    def setUp(self):
        self.notes = [
            (NOTES / name).read_text(encoding="utf-8")
            for name in ("inverted-index.md", "inverted-index.pt-BR.md")
        ]
        self.index = sample_index()

    def test_the_table_of_the_sentence(self):
        for note in self.notes:
            rows = {row[0]: row for row in table_rows(note) if len(row) == 4}
            self.assertIn(SENTENCE, note)
            analysed = analyzer_of(True).analyse(SENTENCE)
            self.assertEqual(len(analysed), 11)
            for position, (token, term, reason) in enumerate(analysed):
                row = rows[str(position)]
                self.assertEqual(row[2], token.text)
                if term:
                    self.assertEqual(row[3], term)
                else:
                    self.assertIn(row[3], (reason, {"clitic": "clítico"}.get(reason)))

    def test_the_posting_list(self):
        postings = self.index.positional("capivar")
        self.assertEqual(
            [(self.index.keys[doc], doc, places) for doc, places in postings],
            [
                ("B-01", 0, [1, 117, 132]),
                ("B-09", 8, [5, 118]),
                ("B-11", 10, [11, 131]),
            ],
        )
        for note in self.notes:
            rows = table_rows(note)
            for doc, places in postings:
                row = [self.index.keys[doc], str(doc), str(len(places))]
                self.assertIn([*row, ", ".join(map(str, places))], rows)

    def test_the_phrase(self):
        _, matches = lookup(self.index, "restos a pagar")
        self.assertEqual(matches, [Match(5, [1])])
        self.assertEqual(self.index.positional("rest").positions(5), [1, 125])
        self.assertEqual(self.index.positional("pag").positions(5), [3, 10, 129])
        self.assertEqual(self.index.df("rest"), 1)
        self.assertEqual(self.index.df("pag"), 5)

    def test_the_bytes_of_both_codes(self):
        numbers = [1, 3, 8, 2, 2, 2]
        vbyte, gamma = (
            CODECS[name].encode(numbers).hex(" ") for name in ("vbyte", "gamma")
        )
        self.assertEqual((vbyte, gamma), ("81 83 88 82 82 82", "b1 09 20"))
        self.assertEqual(CODECS["vbyte"].encode([824]).hex(" "), "06 b8")
        self.assertEqual(len(CODECS["vbyte"].encode([1000])) * 8, 16)
        self.assertEqual(2 * (1000).bit_length() - 1, 19)
        for note in self.notes:
            for shown in (vbyte, gamma, "06 b8", "**1 3 8 2 2 2**"):
                self.assertIn(shown, note)

    @unittest.skipUnless(paths.available(paths.RULES), "the data was not fetched")
    def test_the_mistakes_of_the_stemmer(self):
        stem = Stemmer(read_rules(paths.checked(paths.RULES))).stem
        for words, expected in {
            "livro livre livrar": "livr",
            "universo universidade": "univers",
            "ação": "acao",
            "ações": "aco",
        }.items():
            self.assertEqual({stem(word) for word in words.split()}, {expected})
            for note in self.notes:
                self.assertIn(f"`{expected}`", note)

    def test_both_languages_have_the_same_sections(self):
        levels = [re.findall(r"^#+", note, re.MULTILINE) for note in self.notes]
        self.assertEqual(*levels)


if __name__ == "__main__":
    unittest.main()
