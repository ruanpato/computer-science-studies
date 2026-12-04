"""The numbers, the examples and the sections of both READMEs and of both concept notes."""

import math
import re
import unittest

from ptindex.analysis import Analyzer
from ptindex.paths import RULES, SAMPLE_RULES, SAMPLE_STOPWORDS, STOPWORDS, available
from ptindex.rslp import Stemmer, read_rules
from ptindex.stopwords import read_stopwords
from ptindex.terminal import Style
from retrieval.experiment import sweep
from retrieval.metrics import randomization_test
from support import WORK, engine_of, run

from headline_search import cli, collection, paths, similar
from headline_search.engine import Engine
from headline_search.live import Live
from headline_search.measure import measure, precision, shape, ties, weight

NOTES = WORK.parent / "notes"
TEXTS = {
    "A": "pato bravo",
    "B": "pato atravessa avenida movimentada",
    "C": "lago recebe patos",
    "D": "chuva enche lago",
}


def points(text: str) -> str:
    """Decimal commas, also the ones of LaTeX, read as points."""
    return re.sub(r"(\d)(?:\{,\}|,)(\d)", r"\1.\2", text)


def rows(text: str) -> list[list[str]]:
    """The cells of every line of a Markdown table."""
    lines = (line for line in text.splitlines() if line.startswith("|"))
    return [[cell.strip() for cell in line.strip("|").split("|")] for line in lines]


class Documents(unittest.TestCase):
    """A pair of files with the same content in two languages."""

    english: str
    portuguese: str

    def both_say(self, *parts: str) -> None:
        for text in (self.english, self.portuguese):
            for part in parts:
                self.assertIn(part, text)

    def both_have(self, *cells: object) -> None:
        """A row that ends with these cells, whatever its first ones say in each language."""
        expected = [str(cell) for cell in cells]
        for text in (self.english, self.portuguese):
            self.assertIn(expected, [row[-len(expected) :] for row in rows(text)])

    def same_sections(self) -> None:
        marks = [
            [
                len(line.split()[0])
                for line in text.splitlines()
                if re.match("#+ ", line)
            ]
            for text in (self.english, self.portuguese)
        ]
        self.assertEqual(*marks)
        self.assertEqual(*(len(rows(text)) for text in (self.english, self.portuguese)))


class Note(Documents):
    @classmethod
    def setUpClass(cls):
        cls.english = (NOTES / "short-texts.md").read_text("utf-8")
        cls.portuguese = points((NOTES / "short-texts.pt-BR.md").read_text("utf-8"))
        cls.engine = engine_of(*TEXTS.values())

    def test_both_languages_have_the_same_sections(self):
        """The headings have the same levels in the same order, and the tables the same number of rows."""
        self.same_sections()

    def test_the_headlines_of_the_examples(self):
        """The four texts, their lengths and the average of them."""
        for key, text in TEXTS.items():
            self.both_have(key, text, len(text.split()))
        self.assertEqual(shape(self.engine.index).mean_length, 3)

    def test_one_occurrence_of_each_word(self):
        """The factors and the scores of "pato", with and without the length."""
        idf = math.log(1 + 2.5 / 2.5)
        results = self.engine.search("pato", 10).results
        scores = {result.doc: result.score for result in results}
        for doc, length in ((0, 2), (1, 4)):
            factor = weight(1, length, 3, 1.2, 0.75)
            self.assertAlmostEqual(scores[doc], idf * factor)
            self.both_say(f"= {factor:.3f}$ | **{idf * factor:.3f}** | **{idf:.3f}** |")
            for k1 in (0.3, 1.2, 3):
                self.assertAlmostEqual(weight(1, length, 3, k1, 0), 1)
            limit = 1 / (1 - 0.75 + 0.75 * length / 3)
            self.assertAlmostEqual(weight(1, length, 3, 1e9, 0.75), limit)

    def test_a_handful_of_good_answers(self):
        """P@k, its highest value and what was found, with relevant headlines in the places 1 and 3."""
        ranking = [str(place) for place in range(1, 11)]
        for k, right in ((1, 1), (3, 2), (5, 2), (10, 2)):
            p = precision(ranking, {"1", "3"}, k)
            values = (p.value, p.ceiling, p.reached)
            self.both_have(k, right, *(f"{value:.3f}" for value in values))

    def test_a_word_that_is_not_finished(self):
        """The idf of "pato", of "patos" and of both as one term."""
        words = [word for _, word, _ in self.engine.starting_with("pat")]
        self.assertEqual(words, ["pato", "patos"])
        for count, idf in ((2, 0.693), (1, 1.204), (3, 0.357)):
            self.assertEqual(
                round(math.log(1 + (4 - count + 0.5) / (count + 0.5)), 3), idf
            )
            self.both_say(
                f"| {count} | $\\ln(1 + {4.5 - count} / {count + 0.5}) = {idf}$ |"
            )
        groups, _ = self.engine.groups("pat", typing=True)
        self.assertEqual(len(self.engine.frequencies(groups[0])), 3)
        self.assertEqual(round(self.engine.idf(3), 3), 0.357)

    def test_the_same_news_twice(self):
        """The two pairs of the example, read from the note."""
        for text in (self.english, self.portuguese):
            found = re.findall(
                r"^\| \{(.*?)\} \w+ \{(.*?)\} \| (\d) \| (\d) \| (.*?) \|",
                text,
                re.MULTILINE,
            )
            self.assertEqual(len(found), 2)
            for first, second, common, both, value in found:
                a, b = (frozenset(x.split(", ")) for x in (first, second))
                self.assertEqual((len(a & b), len(a | b)), (int(common), int(both)))
                self.assertEqual(similar.jaccard(a, b), float(value))

    def test_the_numbers_of_the_search(self):
        """The values it takes from the README are the ones of the program."""
        engine, topics = cli.sample_engine(), cli.sample_topics()
        without = ties(engine.index, topics, 1.2, 0.0)
        self.both_say(
            f"{without.collection:.3f}",
            f"{ties(engine.index, topics, 1.2, 0.75).collection:.3f}",
            f"{100 * without.tied:.0f}%",
            f"{without.reverse:.3f}",
            f"{without.shuffled:.3f}",
        )


class Readme(Documents):
    @classmethod
    def setUpClass(cls):
        cls.english = (WORK / "README.md").read_text("utf-8")
        cls.portuguese = points((WORK / "README.pt-BR.md").read_text("utf-8"))
        cls.engine, cls.topics = cli.sample_engine(), cli.sample_topics()
        cls.measured = measure(cls.engine.index, cls.topics)

    def test_both_languages_have_the_same_sections(self):
        """The headings have the same levels in the same order, and the tables the same number of rows."""
        self.same_sections()

    def test_the_sessions(self):
        """Every line of a session is a line of what the command prints today, in the same order."""
        live = Live(self.engine, Style(False))
        for key in (*"capivara mul", "tab"):
            live.key(key)
        for text in (self.english, self.portuguese):
            sessions = re.findall(r"```text\n(.*?)```", text, re.DOTALL)
            self.assertEqual(len(sessions), 3)
            for session in sessions:
                first, *shown = session.splitlines()
                if first.startswith("$ "):
                    command = first.removeprefix("$ python -m headline_search ")
                    printed = run(*command.split()).splitlines()
                else:
                    shown.insert(0, first)
                    printed = live.screen(110, 30)
                printed = [points(line.rstrip()) for line in printed]
                cut = shown[-1] == "..."
                shown = shown[:-1] if cut else shown
                expected = printed[: len(shown)] if cut else printed
                self.assertEqual([points(line.rstrip()) for line in shown], expected)

    def test_the_precisions(self):
        """The rows of the queries, the means of the models and the p-value."""
        queries = [row[0] for row in rows(self.english) if " / " in row[-2]]
        self.assertEqual(len(queries), 7)
        bm25 = self.measured[-1]
        for topic, query, values in zip(
            self.topics, bm25.precisions, bm25.result.measured, strict=True
        ):
            if topic.text in queries:
                self.both_have(
                    topic.text,
                    sum(degree > 0 for degree in topic.judgements.values()),
                    *(f"{p.value:.2f} / {p.ceiling:.2f}" for p in query.values()),
                    f"{values.ap:.3f}",
                )
        for model in self.measured:
            mean = model.result.mean()
            values = [model.mean(k).value for k in (1, 3, 5, 10)]
            values += [model.reached(5), model.reached(10), mean.ap, mean.ndcg10]
            self.both_have(*(f"{value:.3f}" for value in values))
        self.both_have(
            *(f"{bm25.mean(k).ceiling:.3f}" for k in (1, 3, 5, 10)), *["1.000"] * 4
        )
        _, tfidf, last = (model.result.values("ndcg10") for model in self.measured)
        self.both_say(f"p = {randomization_test(last, tfidf):.2f}$")

    def test_what_is_left_of_bm25(self):
        """The shape of the headlines, the factors, the sweep and the orders of the ties."""
        index = self.engine.index
        found = shape(index)
        for text, of in ((self.english, "of"), (self.portuguese, "de")):
            once, every = found.frequencies[1], found.frequencies.total()
            self.assertIn(f"{100 * found.once:.1f}%", text)
            self.assertIn(f"({once} {of} {every})", text)
            self.assertIn(f"{found.mean_length:.2f} ", text)
        for words, tf in ((5, 1), (7, 1), (10, 1), (5, 2)):
            self.both_have(
                *(
                    f"{weight(tf, words, found.mean_length, 1.2, b):.3f}"
                    for b in (0, 0.75, 1)
                )
            )
        swept = sweep(index, self.topics)
        for b in cli.B_VALUES:
            self.both_have(
                f"$b = {b:g}$",
                *(f"{swept.mean((k1, b)):.3f}" for k1 in (0, 0.3, 0.6, 1.2, 2, 3)),
            )
        for k1, b in ((0.0, 0.0), (1.2, 0.0), (1.2, 0.25), (1.2, 0.75)):
            orders = ties(index, self.topics, k1, b)
            values = (orders.collection, orders.reverse, orders.shuffled)
            self.both_have(
                "$k_1 = 0$" if not k1 else f"$k_1 = {k1:g}$, $b = {b:g}$",
                f"{100 * orders.tied:.0f}%",
                *(f"{value:.3f}" for value in values),
            )

    def test_the_steps_of_the_analysis(self):
        """One row for each analysis; the last two only with the fetched files."""
        small = read_stopwords(SAMPLE_STOPWORDS)
        analyses = [
            Analyzer(),
            Analyzer(small),
            Analyzer(small, Stemmer(read_rules(SAMPLE_RULES))),
        ]
        if available(RULES, STOPWORDS):
            full = read_stopwords(STOPWORDS.path)
            analyses += [
                Analyzer(full),
                Analyzer(full, Stemmer(read_rules(RULES.path))),
            ]
        headlines = collection.read(paths.SAMPLE_COLLECTION)
        acronym = [topic.text for topic in self.topics].index("SOPA")
        for analyzer in analyses:
            index = Engine.of(headlines, analyzer).index
            bm25 = measure(index, self.topics)[-1]
            mean = bm25.result.mean()
            values = (bm25.mean(5).value, bm25.reached(10), mean.ap, mean.ndcg10)
            self.both_have(len(index.terms), *(f"{value:.3f}" for value in values))
            if analyzer in analyses[:2]:
                self.both_say(f" {bm25.result.values('ndcg10')[acronym]:.3f}")

    def test_the_same_news_twice(self):
        """The thresholds against the marked pairs, and the pair that is wrong."""
        marked = cli.read_marked(self.engine)
        found = similar.pairs(self.engine.index)
        for row in similar.compare(found, marked, (0.3, 0.4, 0.5, 0.6)):
            self.both_have(
                row.threshold,
                row.pairs,
                row.right,
                f"{row.precision:.3f}",
                f"{row.recall:.3f}",
            )
        taken = {pair for pair, value in found.items() if value >= similar.THRESHOLD}
        (wrong,) = taken - marked
        for doc in wrong:
            for text in (self.english, self.portuguese):
                flat = " ".join(text.split())
                self.assertIn(f'"{self.engine.headlines[doc].text}"', flat)


if __name__ == "__main__":
    unittest.main()
