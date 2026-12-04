"""The answers: fixed queries on the invented headlines, unfinished words and headlines that tell the same news."""

import itertools
import random
import unittest

from ptindex.paths import RULES, STOPWORDS, available
from ptindex.query import EmptyQuery
from ptindex.terminal import Style
from ptindex.text import fold_accents
from support import engine_of, keys

from headline_search import similar
from headline_search.cli import sample_engine
from headline_search.engine import SHORTEST_PREFIX
from headline_search.similar import fold, jaccard

PLAIN = Style(False)


class FixedQueries(unittest.TestCase):
    """The whole path, from the file of invented headlines to the order of the results."""

    @classmethod
    def setUpClass(cls):
        cls.engine = sample_engine()
        cls.engine.folding = False

    def expect(self, query: str, *numbers: int) -> None:
        found = keys(self.engine, query, len(numbers))
        self.assertEqual(found, [f"M-{number:03}" for number in numbers])

    def test_rare_words_come_first(self):
        """The two capybaras that gave fines come before the other four, which are in the order of their length."""
        self.expect("capivara multa", 51, 52, 89, 27, 1, 2)

    def test_a_plural_finds_the_singular(self):
        """The few rules know "limões" and not "pães", so one plural finds its singular and the other does not."""
        self.assertEqual(keys(self.engine, "limões"), keys(self.engine, "limão"))
        self.assertNotEqual(keys(self.engine, "pães"), keys(self.engine, "pão"))

    def test_accents_may_be_missing(self):
        """The headlines have only "ônibus" and "água", so the words without accents are read as those."""
        self.assertEqual(keys(self.engine, "onibus"), keys(self.engine, "ônibus"))
        answer = self.engine.search("falta de agua")
        self.assertEqual(answer.restored, (("agua", "água"),))
        self.expect("falta de agua", 20, 53)

    def test_numbers(self):
        """A number is found with and without the dot of the thousands, and not inside another number."""
        self.expect("8666", 42)
        self.expect("8.666", 42)
        self.assertEqual(set(keys(self.engine, "42 graus", 2)), {"M-024", "M-025"})
        self.assertEqual(set(keys(self.engine, "5")), {"M-011", "M-053"})

    def test_an_acronym_and_a_word_are_the_same(self):
        """SOPA and sopa give the same list, with the soup and the society mixed."""
        self.assertEqual(keys(self.engine, "SOPA"), keys(self.engine, "sopa"))
        self.assertEqual(
            set(keys(self.engine, "SOPA")),
            {"M-016", "M-017", "M-018", "M-061", "M-062"},
        )

    def test_a_grandmother_and_a_grandfather_are_the_same(self):
        """Without accents avó and avô are one term, and the shorter headline comes first."""
        self.expect("avó", 79, 80)

    def test_words_that_are_not_there(self):
        """A query with nothing indexed is an error, and one that matches nothing has no results."""
        for text in ("", "   ", "de para com", "?!"):
            with self.subTest(text), self.assertRaises(EmptyQuery):
                self.engine.search(text)
        self.assertEqual(self.engine.search("ornitorrinco").results, [])

    @unittest.skipUnless(available(RULES, STOPWORDS), "the rules were not fetched")
    def test_all_the_rules_of_rslp(self):
        """With the whole stemmer "pães" finds "pão", and "galinha" finds the rooster too."""
        engine = sample_engine(fetched=True)
        engine.folding = False
        self.assertEqual(keys(engine, "pães"), keys(engine, "pão"))
        self.assertIn("M-056", keys(engine, "galinha"))


class Unfinished(unittest.TestCase):
    """The last word while it is being typed."""

    @classmethod
    def setUpClass(cls):
        cls.engine = sample_engine()

    def test_every_beginning_of_every_word(self):
        """What is found while typing is what a scan of all the headlines finds: the ones with a word that starts
        with the letters, or with another form of such a word."""
        analyse = self.engine.index.analyzer.analyse
        scanned = [
            [
                (fold_accents(token.text), term)
                for token, term, _ in analyse(headline.text)
                if term is not None
            ]
            for headline in self.engine.headlines
        ]
        everything = [pair for words in scanned for pair in words]
        prefixes = {
            word[:end]
            for word, _ in everything
            if word.isalpha()
            for end in range(SHORTEST_PREFIX, len(word) + 1)
        }
        self.assertGreater(len(prefixes), 1000)
        for prefix in prefixes:
            terms = {term for word, term in everything if word.startswith(prefix)}
            terms.update(term for _, term, _ in analyse(prefix) if term)
            # A word typed without its accents is also read with them.
            restored = self.engine.index.accents.get(prefix, prefix)
            terms.update(term for _, term, _ in analyse(restored) if term)
            expected = {
                doc
                for doc, words in enumerate(scanned)
                if any(term in terms for _, term in words)
            }
            groups, _ = self.engine.groups(prefix, True)
            self.assertEqual(set(self.engine.group_scores(groups)), expected, prefix)

    def test_a_word_with_one_term_is_ranked_as_if_it_were_finished(self):
        """The formula for a group of terms gives the same numbers as BM25 when the group has one term."""
        compared = 0
        for _, word, _ in self.engine.words:
            groups, _ = self.engine.groups(word, True)
            if len(groups) == 1 and len(groups[0].terms) == 1:
                finished = self.engine.bm25.scores(groups[0].terms)
                self.assertEqual(self.engine.group_scores(groups), finished, word)
                compared += 1
        self.assertGreater(compared, 200)

    def test_a_group_counts_as_one_term(self):
        """Two forms in a headline are two occurrences, and the headlines with any of them are counted once."""
        engine = engine_of("pato patos", "patos na rua", "ganso na rua", "lago")
        (group,), words = engine.groups("pat", True)
        self.assertEqual((group.terms, words), (("pato", "patos"), ["pato", "patos"]))
        self.assertEqual(engine.frequencies(group), {0: 2, 1: 1})
        part = engine.explain([group], 0)[0]
        self.assertEqual((part.df, part.tf), (2, 2))
        self.assertAlmostEqual(part.score, engine.group_scores([group])[0])

    def test_what_is_unfinished(self):
        """A space, a sign, a number or a single letter leaves nothing to complete."""
        engine = engine_of("guarda-chuva chuvoso", "42 chuvas", "chuchu")
        for text in ("chu ", "chu,", "4", "c", "chu 42"):
            with self.subTest(text):
                self.assertEqual(engine.groups(text, True)[1], [])
        for text in ("chu", "CHU", "guarda-chu", "42 chu"):
            with self.subTest(text):
                self.assertEqual(len(engine.groups(text, True)[1]), 4)

    def test_accents_do_not_matter_while_typing(self):
        """The same completions with and without accents, also in the form with a combining accent."""
        expected = self.engine.starting_with("pão")
        self.assertIn("pão", [word for _, word, _ in expected])
        for text in ("pao", "PÃO", "pão"):
            self.assertEqual(self.engine.starting_with(text), expected)

    def test_a_stopword_being_typed(self):
        """The letters "pa" may become "para", which is not indexed: only indexed words are completions."""
        words = [word for _, word, _ in self.engine.starting_with("pa")]
        self.assertNotIn("para", words)
        self.assertIn("pato", words)


class SameNews(unittest.TestCase):
    def test_jaccard_by_hand(self):
        """Two terms in common out of four are one half; nothing in common, or nothing at all, is zero."""
        self.assertEqual(jaccard(frozenset("abc"), frozenset("bcd")), 0.5)
        self.assertEqual(jaccard(frozenset("ab"), frozenset("cd")), 0)
        self.assertEqual(jaccard(frozenset(), frozenset()), 0)
        self.assertEqual(jaccard(frozenset("ab"), frozenset("ba")), 1)

    def test_the_pairs_of_the_index_are_all_the_pairs(self):
        """The pairs found from the posting lists have the values of a comparison of all with all."""
        engine = sample_engine()
        found = similar.pairs(engine.index)
        for a, b in itertools.combinations(range(len(engine.index)), 2):
            value = jaccard(engine.sets[a], engine.sets[b])
            self.assertAlmostEqual(found.get((a, b), 0.0), value)

    def test_folding_by_hand(self):
        """The third is like the second but not like the first, so it stays on its own."""
        sets = [frozenset(text) for text in ("abcd", "bcde", "cdef", "xyz")]
        ranking = [(0, 4.0), (1, 3.0), (2, 2.0), (3, 1.0)]
        self.assertGreaterEqual(jaccard(sets[1], sets[2]), 0.5)
        self.assertEqual(
            [(result.doc, result.similar) for result in fold(ranking, sets, 10)],
            [(0, [1]), (2, []), (3, [])],
        )
        self.assertEqual([result.doc for result in fold(ranking, sets, 1)], [0])

    def test_folding_loses_nothing(self):
        """On random rankings every document is a result or under one, and each is under the first that fits."""
        rng = random.Random(150)
        for _ in range(200):
            count = rng.randint(0, 12)
            sets = [
                frozenset(rng.sample("abcdefg", rng.randint(1, 5)))
                for _ in range(count)
            ]
            docs = rng.sample(range(count), count)
            results = fold([(doc, 1.0) for doc in docs], sets, 100)
            everything = [doc for r in results for doc in (r.doc, *r.similar)]
            self.assertEqual(sorted(everything), list(range(count)))
            leaders = [result.doc for result in results]
            for result in results:
                for doc in result.similar:
                    fits = [x for x in leaders if jaccard(sets[x], sets[doc]) >= 0.5]
                    self.assertEqual(fits[0], result.doc)

    def test_the_search_puts_both_reports_together(self):
        """The same hail from two sites is one result, unless all the headlines are asked for."""
        engine = sample_engine()
        self.assertEqual(keys(engine, "granizo carros"), ["M-008", "M-050"])
        engine.folding = False
        self.assertEqual(keys(engine, "granizo carros"), ["M-008", "M-009", "M-050"])


class Marking(unittest.TestCase):
    def test_the_words_of_the_query(self):
        """A match keeps its capitals and accents, and only the matched word is marked."""
        engine = engine_of("Guarda-chuva: a CHUVA caiu", "Nada")
        self.assertEqual(
            engine.marked(0, {"chuva"}, PLAIN), "Guarda-[chuva]: a [CHUVA] caiu"
        )
        self.assertEqual(engine.marked(1, {"chuva"}, PLAIN), "Nada")
        self.assertIn("\x1b[33mCHUVA\x1b[0m", engine.marked(0, {"chuva"}, Style(True)))

    def test_every_width(self):
        """A cut headline never goes over its width and says that it was cut."""
        engine = engine_of("O pato bravo atravessa a rua do pato manso")
        whole = engine.marked(0, {"pato"}, PLAIN)
        for width in range(5, len(whole) + 3):
            shown = engine.marked(0, {"pato"}, PLAIN, width)
            self.assertLessEqual(len(shown), width)
            self.assertEqual(shown == whole, width >= len(whole))
            self.assertEqual(shown.endswith("..."), width < len(whole))


if __name__ == "__main__":
    unittest.main()
