"""The index: a collection small enough to read, and random ones compared with a linear scan."""

import random
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ptindex import paths
from ptindex.analysis import Analyzer, QueryTerm
from ptindex.check import check
from ptindex.cli import analyzer_of, build_index, sample_index
from ptindex.codes import CODECS
from ptindex.collection import CollectionError, plain_text, read_documents
from ptindex.index import FIELD_GAP, Index, IndexBuilder, accented_forms
from ptindex.query import EmptyQuery, Match, analysed_texts, linear_scan, lookup, phrase


def index_of(
    *texts: str, analyzer: Analyzer | None = None, codec: str = "vbyte"
) -> Index:
    builder = IndexBuilder(analyzer or Analyzer())
    for number, text in enumerate(texts):
        builder.add(f"doc{number}", [text])
    return builder.finish(codec)


class SmallIndex(unittest.TestCase):
    def setUp(self):
        self.index = index_of(
            "o pato viu o gato", "o gato dormiu", "pato, pato, ganso", "silêncio"
        )

    def test_posting_lists(self):
        self.assertEqual(
            [(doc, places) for doc, places in self.index.positional("pato")],
            [(0, [1]), (2, [0, 1])],
        )
        postings = self.index.postings("o")
        self.assertEqual((postings.docs, postings.tfs), ([0, 1], [2, 1]))
        self.assertEqual(self.index.positional("o").positions(0), [0, 3])
        self.assertEqual(self.index.positional("o").positions(3), [])
        self.assertEqual(self.index.lengths, [5, 3, 3, 1])

    def test_bytes_of_a_posting_list(self):
        """The list of "pato" is the gaps and frequencies 1, 1, 2, 2, and its positions the gaps 2, 1, 1."""
        info = self.index.terms["pato"]
        data = self.index.postings_data[info.postings_at :][: info.postings_bytes]
        self.assertEqual(data.hex(), "81818282")
        data = self.index.positions_data[info.positions_at :][: info.positions_bytes]
        self.assertEqual(data.hex(), "828181")

    def test_a_term_that_is_not_there(self):
        self.assertEqual(self.index.postings("ornitorrinco").docs, [])
        self.assertEqual(self.index.df("ornitorrinco"), 0)
        self.assertEqual(lookup(self.index, "ornitorrinco")[1], [])
        self.assertEqual(lookup(self.index, "pato ornitorrinco")[1], [])

    def test_a_phrase_needs_the_words_side_by_side_and_in_order(self):
        self.assertEqual(
            lookup(self.index, "o gato")[1], [Match(0, [3]), Match(1, [0])]
        )
        self.assertEqual(lookup(self.index, "gato o")[1], [])
        self.assertEqual(lookup(self.index, "pato pato")[1], [Match(2, [0])])
        self.assertEqual(lookup(self.index, "pato ganso")[1], [Match(2, [1])])

    def test_every_code_gives_the_same_lists(self):
        for name in CODECS:
            other = self.index.recoded(name)
            for term in self.index.terms:
                self.assertEqual(
                    list(other.positional(term)), list(self.index.positional(term))
                )


class Stopwords(unittest.TestCase):
    def setUp(self):
        self.analyzer = Analyzer(frozenset({"a", "o", "de"}))

    def test_a_stopword_keeps_its_position_in_a_phrase(self):
        index = index_of(
            "restos a pagar",
            "restos pagar",
            "restos, já, pagar",
            analyzer=self.analyzer,
        )
        query, matches = lookup(index, "restos a pagar")
        self.assertEqual(query.terms, (QueryTerm(0, "restos"), QueryTerm(2, "pagar")))
        self.assertEqual([match.doc for match in matches], [0, 2])

    def test_a_query_of_stopwords_is_refused(self):
        with self.assertRaises(EmptyQuery):
            lookup(index_of("o pato", analyzer=self.analyzer), "a, o: de!")

    def test_a_phrase_does_not_cross_from_one_field_to_the_next(self):
        builder = IndexBuilder(Analyzer())
        builder.add("x", ["um pato", "gato só"])
        index = builder.finish()
        self.assertEqual(lookup(index, "pato gato")[1], [])
        self.assertEqual(index.positional("gato").positions(0), [2 + FIELD_GAP])


class Accents(unittest.TestCase):
    def test_the_accented_form_is_restored_only_when_it_dominates(self):
        written = Counter(
            {"Ação": 6, "ação": 5, "acao": 1, "esta": 9, "está": 12, "pato": 3}
        )
        self.assertEqual(accented_forms(written), {"acao": "ação"})

    def test_a_query_without_accents_finds_the_word(self):
        index = sample_index()
        plain, with_accents = lookup(index, "licitacao"), lookup(index, "licitação")
        self.assertEqual(plain[0].restored, (("licitacao", "licitação"),))
        self.assertEqual(with_accents[0].restored, ())
        self.assertEqual(plain[1], with_accents[1])


class AgainstTheLinearScan(unittest.TestCase):
    def test_random_collections(self):
        """On 60 random collections of few words, where phrases repeat, 3,000 random queries get the same
        documents and positions from the index and from a scan of every document."""
        rng = random.Random(105)
        for number in range(60):
            vocabulary = [f"p{i}" for i in range(rng.randint(2, 12))]
            texts = [
                " ".join(rng.choices(vocabulary, k=rng.randint(5, 40)))
                for _ in range(rng.randint(1, 30))
            ]
            analyzer = Analyzer(frozenset(vocabulary[:1]))
            index = index_of(*texts, analyzer=analyzer, codec=list(CODECS)[number % 3])
            scanned = analysed_texts(analyzer, ([text] for text in texts))
            result = check(index, scanned, 50, seed=number)
            self.assertEqual(result.differences, [])
            self.assertGreater(result.with_matches, 0)

    def test_the_scan_itself_on_a_text_that_can_be_read(self):
        scanned = [["a", None, "b", "a", None, "b"], [None, "b"]]
        terms = (QueryTerm(0, "a"), QueryTerm(2, "b"))
        self.assertEqual(linear_scan(scanned, terms), [Match(0, [0, 3])])
        self.assertEqual(
            linear_scan(scanned, terms[1:]), [Match(0, [2, 5]), Match(1, [1])]
        )

    def test_the_sample_collection(self):
        index = sample_index()
        documents = read_documents(paths.SAMPLE_COLLECTION)
        texts = analysed_texts(index.analyzer, (d.texts("both") for d in documents))
        self.assertEqual(check(index, texts, 500, seed=1).differences, [])

    def test_the_terms_repeated_in_a_phrase(self):
        index = index_of("a b a b a", "b a b")
        terms = [QueryTerm(0, "a"), QueryTerm(1, "b"), QueryTerm(2, "a")]
        self.assertEqual(phrase(index, terms), [Match(0, [0, 2])])


class Collection(unittest.TestCase):
    def test_html_is_removed(self):
        html = (
            '<b>Voto:</b></p><p>O <i>pa</i>to &amp; o <x y="1">ganso</x>.</br>Fim 3 < 5'
        )
        self.assertEqual(plain_text(html), "Voto: O pato & o ganso. Fim 3 < 5")

    def test_the_sample_is_read(self):
        documents = list(read_documents(paths.SAMPLE_COLLECTION))
        self.assertEqual(len(documents), 14)
        self.assertNotIn("<", "".join(text for d in documents for text in d))

    def test_files_that_are_not_a_collection_are_refused(self):
        folder = paths.WORK / "build"
        folder.mkdir(exist_ok=True)
        path = folder / "broken.csv"
        for text, said in {
            "KEY,TITLE\n1,x\n": "no column ENUNCIADO, EXCERTO",
            "KEY,ENUNCIADO,EXCERTO\n1,x,y\n1,x,y\n": "repeated",
            "KEY,ENUNCIADO,EXCERTO\n,x,y\n": "empty",
        }.items():
            path.write_text(text, encoding="utf-8")
            with self.subTest(said), self.assertRaisesRegex(CollectionError, said):
                list(read_documents(path))


@unittest.skipUnless(paths.available(*paths.DATASETS), "the data was not fetched")
class JurisTcu(unittest.TestCase):
    """The statements of the whole collection, 16,045 documents, with every rule of RSLP."""

    @classmethod
    def setUpClass(cls):
        cls.analyzer = analyzer_of(False)
        cls.documents = list(read_documents(paths.checked(paths.COLLECTION)))
        cls.index = build_index(cls.analyzer, cls.documents, "statement")

    def test_counts(self):
        index = self.index
        self.assertEqual((len(index), len(index.terms)), (16_045, 6_694))
        self.assertEqual(index.occurrences, 452_541)

    def test_random_queries_against_the_linear_scan(self):
        texts = analysed_texts(
            self.analyzer, (d.texts("statement") for d in self.documents)
        )
        result = check(self.index, texts, 100, seed=105)
        self.assertEqual(result.differences, [])
        self.assertGreater(result.with_matches, 50)


if __name__ == "__main__":
    unittest.main()
