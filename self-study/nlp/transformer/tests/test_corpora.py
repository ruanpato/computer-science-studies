"""The novels: how a file is cleaned, and, when the archive was fetched, what comes out of it."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from transformer.corpora import DatasetMissing, clean, machado_corpus

RAW = """ROMANCE, O Pato,1899

O Pato

Texto-fonte:

Uma estante.

Publicado originalmente
  em folhetins.

Publicado em volume no mesmo ano.

CAPÍTULO PRIMEIRO

Era uma vez um pato que
  nadava na\xa0lagoa.

-- Quem vem lá? --- perguntou
o gato.



FIM
"""


class CleanTest(unittest.TestCase):
    def test_a_file_becomes_one_paragraph_per_line_without_the_edition(self):
        self.assertEqual(
            clean(RAW),
            "CAPÍTULO PRIMEIRO\nEra uma vez um pato que nadava na lagoa.\n— Quem vem lá? — perguntou o gato.",
        )


class NovelsTest(unittest.TestCase):
    def test_eight_novels_teach_one_chooses_and_one_measures(self):
        try:
            corpus = machado_corpus()
        except DatasetMissing:
            self.skipTest("the text was not fetched")
        parts = (corpus.train, corpus.validation, corpus.test)
        self.assertEqual([len(part) for part in parts], [8, 1, 1])
        self.assertIn("Capitu", corpus.train[6])
        self.assertTrue(corpus.validation[0].startswith("CAPÍTULO PRIMEIRO\nANTES"))
        self.assertTrue(corpus.test[0].endswith("a saudade de si mesmos."))
        for text in (text for part in parts for text in part):
            for trace in ("Aguilar, 1994", "Texto-fonte", "Publicado em volume", "  ", "--", "\r"):  # fmt: skip
                self.assertNotIn(trace, text)


if __name__ == "__main__":
    unittest.main()
