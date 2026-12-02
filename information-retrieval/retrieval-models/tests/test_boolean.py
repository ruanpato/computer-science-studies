"""Boolean expressions: how they are read, and their answers compared with sets."""

import random
import unittest

from ptindex.query import EmptyQuery
from support import TINY, index_of

from retrieval import boolean
from retrieval.boolean import QueryError, difference, intersect, parse, search, union


class Reading(unittest.TestCase):
    def test_not_binds_tighter_than_and_and_and_tighter_than_or(self):
        for text, read in {
            "a b OR c AND NOT d": "((a AND b) OR (c AND NOT d))",
            "a AND (b OR c) d": "(a AND (b OR c) AND d)",
            "NOT NOT a": "NOT NOT a",
            'lago OU "mão na massa" E NÃO sol': '(lago OR ("mão na massa" AND NOT sol))',
            "NOT (a OR b)": "NOT (a OR b)",
            "and or not": "(and AND or AND not)",
        }.items():
            with self.subTest(text):
                self.assertEqual(str(parse(text)), read)

    def test_what_cannot_be_read_says_why(self):
        for text, said in {
            "(a OR b": "opens and is not closed",
            "a) b": "closes and was not opened",
            "a AND": "ends where a word was expected",
            "OR a": "OR comes where a word was expected",
            'a "b c': "a quote opens",
            "": "ends where a word was expected",
        }.items():
            with self.subTest(text), self.assertRaisesRegex(QueryError, said):
                parse(text)


class Answers(unittest.TestCase):
    def setUp(self):
        self.index = index_of(TINY, frozenset({"de"}))

    def keys(self, text: str) -> str:
        return "".join(self.index.keys[doc] for doc in search(self.index, text))

    def test_each_operator(self):
        for text, found in {
            "pastel": "AB",
            "pastel AND feira": "A",
            "pastel feira": "A",
            "pastel OR feira": "ABD",
            "NOT pastel": "CD",
            "pastel AND NOT feira": "B",
            "NOT pastel AND NOT feira": "C",
            "pastel (lago OR feira)": "AB",
            '"pastel feira"': "A",
            '"feira pastel"': "",
            "jacaré": "",
            "NOT jacaré": "ABCD",
        }.items():
            with self.subTest(text):
                self.assertEqual(self.keys(text), found)

    def test_a_stopword_changes_nothing(self):
        self.assertEqual(self.keys("pastel AND de"), "AB")
        self.assertEqual(self.keys("pastel AND NOT de"), "AB")
        self.assertEqual(self.keys("de OR lago"), "BC")
        with self.assertRaises(EmptyQuery):
            self.keys("NOT de")

    def test_random_expressions_against_sets(self):
        """2,000 random expressions on 20 random collections give the documents that the same expression
        gives with the sets of Python."""
        rng = random.Random(106)
        for _ in range(20):
            words = [f"p{i}" for i in range(rng.randint(2, 8))]
            texts = {
                str(n): " ".join(rng.choices(words, k=rng.randint(1, 5)))
                for n in range(rng.randint(1, 25))
            }
            index = index_of(texts)
            contents = [set(text.split()) for text in texts.values()]
            everything = set(range(len(contents)))

            def expression(depth: int) -> tuple[str, set[int]]:
                kind = rng.choice(("word", "not", "and", "or")) if depth else "word"
                if kind == "word":
                    word = rng.choice([*words, "outra"])  # noqa: B023
                    return word, {d for d in everything if word in contents[d]}  # noqa: B023
                text, docs = expression(depth - 1)
                if kind == "not":
                    return f"NOT ({text})", everything - docs  # noqa: B023
                other, more = expression(depth - 1)
                if kind == "and":
                    return f"({text}) AND ({other})", docs & more
                return f"({text}) OR ({other})", docs | more

            for _ in range(100):
                text, expected = expression(4)
                self.assertEqual(search(index, text), sorted(expected), text)

    def test_the_passes_over_sorted_lists(self):
        rng = random.Random(1)
        for _ in range(500):
            a, b = (sorted(rng.sample(range(12), rng.randint(0, 12))) for _ in range(2))
            self.assertEqual(intersect(a, b), sorted({*a} & {*b}))
            self.assertEqual(union(a, b), sorted({*a} | {*b}))
            self.assertEqual(difference(a, b), sorted({*a} - {*b}))

    def test_the_tree_can_be_made_by_hand(self):
        node = boolean.And((boolean.Leaf("pastel"), boolean.Leaf("feira")))
        self.assertEqual(boolean.evaluate(self.index, node), [0])


if __name__ == "__main__":
    unittest.main()
