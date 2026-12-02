"""The worked examples of the concept note on ranking and measuring, in both languages."""

import math
import re
import unittest

from ptindex.paths import available
from support import TINY, WORK, by_key, index_of

from retrieval import cli, metrics, paths
from retrieval.boolean import search
from retrieval.models import Bm25, Statistics, TfIdf

NOTES = WORK.parent / "notes"
LN2 = math.log(2)
RANKING = ["d1", "d2", "d3", "d4", "d5"]
JUDGEMENTS = {"d1": 3, "d2": 0, "d3": 2, "d5": 1, "d9": 3}


class Note(unittest.TestCase):
    def setUp(self):
        self.english = (NOTES / "ranking-and-measuring.md").read_text("utf-8")
        portuguese = (NOTES / "ranking-and-measuring.pt-BR.md").read_text("utf-8")
        # Decimal commas are read as points, also the ones of LaTeX.
        self.portuguese = re.sub(r"(\d)(?:\{,\}|,)(\d)", r"\1.\2", portuguese)
        self.index = index_of(TINY)

    def both_say(self, *parts: str) -> None:
        for note in (self.english, self.portuguese):
            for part in parts:
                self.assertIn(part, note)

    def test_the_collection(self):
        for key, text in TINY.items():
            self.both_say(f"| {key} | {text} | {len(text.split())} |")

    def test_the_boolean_answers(self):
        for expression, answer in {
            "pastel AND feira": "A",
            "pastel OR feira": "A, B, D",
            "pastel AND NOT feira": "B",
            "NOT pastel AND NOT feira": "C",
        }.items():
            found = search(self.index, expression)
            self.assertEqual(", ".join(self.index.keys[doc] for doc in found), answer)
            for note in (self.english, self.portuguese):
                line = next(
                    x for x in note.splitlines() if x.startswith(f"| `{expression}` |")
                )
                self.assertTrue(line.endswith(f" {answer} |"))

    def test_the_scores(self):
        statistics = Statistics(self.index)
        cosine = by_key(self.index, TfIdf(statistics).scores(["pastel", "feira"]))
        bm25 = by_key(self.index, Bm25(statistics).scores(["pastel", "feira"]))
        for key in "ABD":
            self.both_say(f"**{cosine[key]:.3f}** |", f"**{bm25[key]:.3f}** |")
            self.both_say(f" {statistics.norms[self.index.keys.index(key)]:.3f} |")
        self.assertEqual(sorted(cosine, key=cosine.get), sorted(bm25, key=bm25.get))
        second = LN2 * (4.4 / 3.2 - 1)
        self.both_say(
            f"{second:.3f}", f"{(1 + LN2) * LN2:.3f}", f"{(1 + LN2) * math.log(4):.3f}"
        )

    def test_the_measures(self):
        relevant = metrics.relevant_docs(JUDGEMENTS)
        self.both_say(
            f"= {metrics.average_precision(RANKING, relevant):.3f}\n",
            f"= {metrics.dcg([JUDGEMENTS.get(doc, 0) for doc in RANKING]):.3f}\n",
            f"= {metrics.ndcg_at(RANKING, JUDGEMENTS, 5):.3f}\n",
        )

    @unittest.skipUnless(
        available(*paths.DATASETS)
        and (cli.FOLDERS["statement"] / "manifest.json").is_file(),
        "the data was not fetched or the index was not built",
    )
    def test_the_numbers_of_the_collection(self):
        args = cli.parser().parse_args(["compare"])
        index, topics = cli.open_index(args), cli.open_topics(args)
        _, tfidf, bm25 = (
            cli.run(system, topics).mean() for system in cli.systems(index)
        )
        for mean in (tfidf, bm25):
            self.both_say(
                f"{mean.ndcg10:.3f}", f"{mean.bpref:.3f}", f"{100 * mean.judged10:.0f}%"
            )
        self.both_say(f"{10 * bm25.judged10:.1f}")
        found = cli.sweep(index, topics)
        self.both_say(f"{found.mean(found.best()):.3f}", f"{found.held_out()[1]:.3f}")
        empty = sum(
            not ranking
            for topic, ranking in zip(
                topics, cli.run(cli.systems(index)[0], topics).rankings, strict=True
            )
            if topic.source == "LLM"
        )
        self.assertGreater(empty, 25)

    def test_both_languages_have_the_same_sections(self):
        levels = [
            re.findall(r"^#+", n, re.MULTILINE) for n in (self.english, self.portuguese)
        ]
        self.assertEqual(*levels)


if __name__ == "__main__":
    unittest.main()
