"""The search prompt, the commands and the demo, on the invented gazette."""

import contextlib
import io
import unittest
from pathlib import Path
from unittest import mock
from xml.etree import ElementTree

from ptindex.cli import sample_index
from ptindex.collection import Document, read_rows
from ptindex.paths import SAMPLE_COLLECTION
from ptindex.terminal import Style
from support import WORK, index_of

from retrieval import charts, cli, paths
from retrieval.metrics import RECALL_LEVELS
from retrieval.search import Session, Texts, passage, prompt, read_lines
from retrieval.topics import TopicError, read_topics


def run(*argv: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stderr(err):
        status = cli.main([*argv], out)
    return status, out.getvalue(), err.getvalue()


class Prompt(unittest.TestCase):
    def setUp(self):
        self.out = io.StringIO()
        texts = Texts(lambda: read_rows(SAMPLE_COLLECTION))
        self.session = Session(sample_index(), texts, self.out, Style(False))

    def type(self, *lines: str) -> str:
        self.out.seek(0)
        self.out.truncate()
        prompt(self.session, lines, echo=False)
        return self.out.getvalue()

    def test_a_search_marks_the_matches_and_restores_the_accents(self):
        text = self.type("licitacao de picoles")
        self.assertIn('"licitacao" read as "licitação"', text)
        self.assertIn("1. B-02", text)
        self.assertIn("[licitação]", text)
        self.assertIn("[picolés]", text)

    def test_each_model_answers(self):
        self.assertIn(", tf-idf, ", self.type(":model tf-idf", "capivara"))
        text = self.type(":model boolean", "capivara AND NOT lago")
        self.assertIn("1 document, in the order of the collection", text)
        self.assertNotIn("[lago]", text)
        self.assertIn("The models are", self.type(":model word2vec"))

    def test_show_and_why(self):
        text = self.type(":show 1", "fiscal contrato", ":why 1")
        self.assertIn("1. B-10", text)
        self.assertNotIn("2. ", text)
        self.assertIn("idf", text)
        for line in (":why 9", ":model boolean", ":why 1"):
            text = self.type(line)
        self.assertIn("no such score", text)
        self.assertIn("takes a number", self.type(":show zero"))

    def test_mistakes_do_not_end_the_session(self):
        text = self.type(
            "o que é", ":dance", ":model boolean", "(a", "capivara", ":quit", "pastel"
        )
        self.assertIn("only words that are not indexed", text)
        self.assertIn("There is no :dance", text)
        self.assertIn("opens and is not closed", text)
        self.assertIn("3 documents", text)
        self.assertNotIn("pastel", text)

    def test_the_end_of_the_input_ends_the_session(self):
        answers = iter(["um", "dois"])

        def ask(_: str) -> str:
            try:
                return next(answers)
            except StopIteration:
                raise EOFError from None

        self.assertEqual(list(read_lines(ask)), ["um", "dois"])

    def test_the_passage_is_the_one_with_most_distinct_words(self):
        filler = " ".join(["nada"] * 60)
        text = f"pato pato pato {filler} pato e ganso {filler}"
        index = index_of({"x": text})
        found = passage(index, Document("x", text, ""), ["pato", "ganso"], Style(False))
        self.assertIn("[pato] e [ganso]", found)
        self.assertTrue(found.startswith("...") and found.endswith("..."))
        nothing = passage(index, Document("x", text, ""), ["jacaré"], Style(False))
        self.assertTrue(nothing.startswith("pato pato pato nada"))


class Commands(unittest.TestCase):
    def test_compare(self):
        status, out, _ = run("compare", "--sample")
        self.assertEqual(status, 0)
        self.assertIn("8 queries on 14 documents", out)
        self.assertIn("queries from: letters from readers (4)", out)
        rows = [line.split() for line in out.splitlines() if line.startswith("bm25 ")]
        self.assertEqual(
            rows[0][1:], ["0.163", "0.896", "1.000", "0.953", "0.861", "0.833", "0.837"]
        )

    def test_the_same_run_prints_the_same(self):
        for command in ("compare", "analysis"):
            self.assertEqual(run(command, "--sample"), run(command, "--sample"))

    def test_queries_without_a_relevant_document_are_left_aside(self):
        _, out, _ = run("compare", "--sample", "--relevant", "3")
        self.assertIn("8 queries", out)
        topics = read_topics(paths.SAMPLE_QUERIES, paths.SAMPLE_JUDGEMENTS)
        topics[0].judgements.update(dict.fromkeys(topics[0].judgements, 0))
        self.assertEqual(len(cli.with_relevant(topics, 1)), 7)

    def test_one_search_without_the_prompt(self):
        status, out, _ = run(
            "search", "--sample", "--show", "1", "elevador", "da", "prefeitura"
        )
        self.assertEqual(status, 0)
        self.assertIn("1. B-12", out)

    def test_an_index_that_was_not_built_says_how_to_build_it(self):
        with mock.patch.dict(cli.FOLDERS, {"statement": WORK / "build" / "nowhere"}):
            status, _, err = run("compare")
        self.assertEqual(status, 2)
        self.assertIn("python -m retrieval index", err)

    def test_broken_judgements_are_refused(self):
        folder = WORK / "build"
        folder.mkdir(exist_ok=True)
        path = folder / "broken.csv"
        for text, said in {
            "QUERY_ID,DOC_ID\n": "no column SCORE",
            "QUERY_ID,DOC_ID,SCORE\n99,B-01,1\n": "has no query or no score",
            "QUERY_ID,DOC_ID,SCORE\n1,B-01,good\n": "has no query or no score",
        }.items():
            path.write_text(text, encoding="utf-8")
            with self.subTest(said), self.assertRaisesRegex(TopicError, said):
                read_topics(paths.SAMPLE_QUERIES, path)

    def test_the_demo_plays_to_the_end(self):
        """The whole scripted session, with every check of its scenes; without the fetched files."""
        with mock.patch("retrieval.demo.available", return_value=False):
            status, out, _ = run("demo")
        self.assertEqual(status, 0, out)
        self.assertIn("7 scenes, every check passed.", out)


class Charts(unittest.TestCase):
    def test_both_charts_are_well_formed_and_complete(self):
        out = WORK / "build" / "charts"
        for command, name, shape, count in (
            ("curves", "precision-recall.svg", "circle", 3 * len(RECALL_LEVELS)),
            ("sweep", "bm25-sweep.svg", "rect", 40),
        ):
            status, _, _ = run(command, "--sample", "--out", str(out))
            self.assertEqual(status, 0)
            root = ElementTree.parse(Path(out) / name).getroot()
            marks = [
                element
                for element in root.iter(f"{{http://www.w3.org/2000/svg}}{shape}")
                if element.find("{http://www.w3.org/2000/svg}title") is not None
            ]
            self.assertEqual(len(marks), count)

    def test_a_flat_sweep_can_be_drawn(self):
        values = {(1.0, 0.0): 0.5, (1.0, 1.0): 0.5}
        self.assertIn("0.500", charts.heatmap(values, (1.0, 0.0), "flat"))


if __name__ == "__main__":
    unittest.main()
