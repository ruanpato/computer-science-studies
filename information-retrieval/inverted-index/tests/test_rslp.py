"""The stemmer: the rule file, known stems with the sample rules, and NLTK as a reference."""

import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ptindex import paths, stats
from ptindex.analysis import Analyzer
from ptindex.collection import read_documents
from ptindex.compare import NltkMissing, compare
from ptindex.rslp import Rule, RuleError, Stemmer, parse_rules, read_rules

EMPTY = "".join(
    f'{{"{name}", 0, 0, {{}}}};\n'
    for name in ("Adverb", "Feminine", "Augmentative", "Noun", "Verb", "Vowel")
)


class RuleFile(unittest.TestCase):
    def test_every_form_of_a_rule_is_read(self):
        text = (
            '# a comment\n{ "Plural", 3, 1, {"s"},\n'
            '  {"ões", 3, "ão"},  # another\n  {"is", 2, "il", {"lápis","cais"}},\n  {"s", 2}};\n'
        )
        step = parse_rules(text + EMPTY)["Plural"]
        self.assertEqual(
            (step.min_word, step.whole_words, step.endings), (3, True, ("s",))
        )
        self.assertEqual(
            step.rules,
            (
                Rule("ões", 3, "ão"),
                Rule("is", 2, "il", ("lápis", "cais")),
                Rule("s", 2),
            ),
        )

    def test_an_error_says_the_line(self):
        for text, said in {
            '{"Plural", 3, 1, {"s"},\n  {"ões" 3}};\n': 'line 2: expected ","',
            '{"Plural", 3, 1, {"s"}': "the file ends",
            '{"Plural", 3, 1, {}};\n\n  ?': "line 3: expected a string",
            '{"Plural", 3, 1, {}};': "no step named Adverb",
        }.items():
            with self.subTest(said), self.assertRaisesRegex(RuleError, said):
                parse_rules(text)


class SampleStems(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.steps = read_rules(paths.SAMPLE_RULES)
        cls.stemmer = Stemmer(cls.steps)

    def test_known_stems(self):
        for word, stem in {
            "capivaras": "capivar",
            "capivara": "capivar",
            "licitações": "licit",
            "licitação": "licit",
            "licitar": "licit",
            "pastéis": "pastel",
            "municipais": "municipal",
            "ônibus": "onibus",
            "corretamente": "corret",
            "feira": "feir",
            "primeira": "primeir",
            "pastelzinho": "pastelz",
            "sol": "sol",
        }.items():
            with self.subTest(word):
                self.assertEqual(self.stemmer.stem(word), stem)

    def test_the_verb_step_waits_for_the_noun_step(self):
        names = [change.step for change in self.stemmer.trace("licitação")]
        self.assertEqual(names[-2:], ["Noun", "Accents"])
        names = [change.step for change in self.stemmer.trace("aplaudiu")]
        self.assertEqual(names[-4:], ["Noun", "Verb", "Vowel", "Accents"])

    def test_an_exception_that_is_an_ending_protects_the_words_that_end_with_it(self):
        text = '{"Plural", 0, 0, {}, {"s", 1, "", {"pis"}}};\n'
        stemmer = Stemmer(parse_rules(text + EMPTY))
        self.assertEqual(stemmer.stem("lápis"), "lapis")
        self.assertEqual(stemmer.stem("patos"), "pato")

    def test_a_rule_never_leaves_less_than_its_shortest_stem(self):
        """On random words, every rule that is applied leaves at least the stem it asks for."""
        rng = random.Random(105)
        endings = [rule.suffix for step in self.steps.values() for rule in step.rules]
        for _ in range(5000):
            word = "".join(rng.choices("abcdeimorsát", k=rng.randint(0, 6)))
            word = (word + rng.choice(endings)) or "a"
            before = word
            for change in self.stemmer.trace(word):
                if change.rule:
                    self.assertGreaterEqual(
                        len(before) - len(change.rule.suffix), change.rule.min_stem
                    )
                before = change.word


class AgainstNltk(unittest.TestCase):
    """NLTK's RSLPStemmer, reading the same rules, gives the same stems."""

    def compare(self, steps, words):
        try:
            return compare(steps, words)
        except NltkMissing:
            self.skipTest("NLTK is not installed")

    def test_sample_rules_on_random_words(self):
        steps = read_rules(paths.SAMPLE_RULES)
        rng = random.Random(105)
        endings = [rule.suffix for step in steps.values() for rule in step.rules]
        exceptions = [
            word
            for step in steps.values()
            for rule in step.rules
            for word in rule.exceptions
        ]
        words = {
            "".join(rng.choices("abcdefgilmnoprstuvzáãçéíõ", k=rng.randint(1, 7)))
            + "".join(rng.choices(endings, k=rng.randint(0, 2)))
            for _ in range(20000)
        }
        result = self.compare(steps, sorted(words | set(exceptions)))
        self.assertEqual(result.same_reading, [])

    @unittest.skipUnless(
        paths.available(paths.RULES, paths.COLLECTION), "the data was not fetched"
    )
    def test_all_rules_on_every_word_of_the_statements(self):
        steps = read_rules(paths.checked(paths.RULES))
        documents = read_documents(paths.checked(paths.COLLECTION))
        written = stats.written_pieces(document.statement for document in documents)
        _, words = stats.vocabulary_steps(written, Analyzer())
        result = self.compare(steps, sorted(word for word in words if word.isalpha()))
        self.assertGreater(result.words, 10_000)
        self.assertEqual(result.same_reading, [])


if __name__ == "__main__":
    unittest.main()
