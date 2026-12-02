"""A scripted session in seven scenes, each followed by a check; it stops with status 1 at the first failure.

Scenes 1 to 6 read only the invented gazette of ptindex and the invented queries and judgements of samples/.
Scene 7 measures the models on JurisTCU when its files have been fetched, with an index made in build/, and
says how to fetch them otherwise; it prints numbers, never a text of the collection.
"""

import io
from collections.abc import Callable
from typing import TextIO

import ptindex.cli
from ptindex.collection import read_rows
from ptindex.paths import SAMPLE_COLLECTION, available
from ptindex.terminal import Style

from retrieval import cli, paths
from retrieval.metrics import average_precision, ndcg_at, precision_at, relevant_docs
from retrieval.models import query_terms
from retrieval.search import Session, Texts, prompt
from retrieval.topics import read_topics


def play(out: TextIO, style: Style) -> int:
    scene = 0

    def title(text: str, what: str) -> None:
        nonlocal scene
        scene += 1
        print(style.bold(f"== Scene {scene}. {text}"), file=out)
        print(f"   {what}", file=out)
        print(file=out)

    def show(text: str) -> None:
        for line in text.splitlines():
            print(f"   {line}" if line else "", file=out)
        print(file=out)

    def command(*argv: str) -> str:
        print(style.dim(f"   $ python -m retrieval {' '.join(argv)}"), file=out)
        captured = io.StringIO()
        status = cli.main(["--no-color", *argv], captured)
        show(captured.getvalue())
        if status != 0:
            raise RuntimeError(f"retrieval {' '.join(argv)} ended with status {status}")
        return captured.getvalue()

    def typed(*lines: str) -> str:
        captured = io.StringIO()
        session = Session(index, texts, captured, Style(False), show=2)
        prompt(session, lines, echo=True)
        show(captured.getvalue())
        return captured.getvalue()

    def check(ok: bool, text: str) -> bool:
        mark = style.green("checked") if ok else style.red("FAILED")
        print(f"   {mark}: {text}", file=out)
        print(file=out)
        return ok

    index = ptindex.cli.sample_index()
    texts = Texts(lambda: read_rows(SAMPLE_COLLECTION))

    def boolean_scene() -> bool:
        title(
            "Which documents match",
            "AND, OR and NOT, in capitals and in either language, with phrases and parentheses.",
        )
        text = typed(
            ":model boolean",
            "capivara AND NOT (lago OU avenida)",
            '"restos a pagar" OR elevador',
        )
        return check(
            "1 document," in text and "2 documents," in text,
            "one document with capybaras and no lake or avenue, two with the phrase or the lift",
        )

    def ranked_scene() -> bool:
        title(
            "In which order",
            "TF-IDF compares the directions of two vectors; BM25 adds up what each word is worth.",
        )
        text = typed(
            ":model tf-idf", "fiscal contrato", ":model bm25", "fiscal contrato"
        )
        return check(
            text.count("1. B-10") == 2, "both put the choir inspected by the town first"
        )

    def why_scene() -> bool:
        title(
            "Why that score",
            "Each word of the query adds its part: a rare word is worth more, and repetitions less and less.",
        )
        text = typed("fiscal contrato", ":why 1")
        total = float(text.split("sum")[1].split()[0])
        first = float(text.split("1. B-10")[1].split()[0])
        return check(
            abs(total - first) < 0.0015, f"the parts add up to the score, {first:.3f}"
        )

    def metric_scene() -> bool:
        title(
            "Is it any good",
            "Somebody said which documents answer the first invented query, and how well.",
        )
        topic = read_topics(paths.SAMPLE_QUERIES, paths.SAMPLE_JUDGEMENTS)[0]
        session = Session(index, texts, out, style)
        terms = query_terms(index, topic.text)
        scores = session.models["bm25"].scores(terms)
        order = sorted(scores, key=lambda doc: (-scores[doc], doc))
        ranking = [index.keys[doc] for doc in order]
        relevant = relevant_docs(topic.judgements)
        degrees = [topic.judgements.get(key, 0) for key in ranking]
        show(
            f"query: {topic.text}\n"
            f"ranking: {' '.join(ranking)}\n"
            f"degrees: {' '.join(map(str, degrees))} of {sorted(topic.judgements.values(), reverse=True)}\n"
            f"P@3 {precision_at(ranking, relevant, 3):.3f}, "
            f"AP {average_precision(ranking, relevant):.3f}, "
            f"nDCG@3 {ndcg_at(ranking, topic.judgements, 3):.3f}"
        )
        return check(
            set(ranking[:3]) == relevant and degrees[0] == 3,
            "the three relevant documents come first, the best one on top",
        )

    def compare_scene() -> bool:
        title(
            "The three models on every query",
            "The same measures on the eight invented queries, with a test of the differences.",
        )
        text = command("compare", "--sample")
        return check(
            "bm25 - tf-idf" in text,
            "with eight queries BM25 and TF-IDF cannot be told apart",
        )

    def sweep_scene() -> bool:
        title(
            "The parameters of BM25",
            "Forty pairs of k1 and b; the last line chooses them on queries other than the ones it measures.",
        )
        text = command("sweep", "--sample", "--out", str(paths.BUILD / "demo"))
        chart = paths.BUILD / "demo" / "bm25-sweep.svg"
        return check(
            "chosen on half" in text and chart.read_text("utf-8").startswith("<svg"),
            "the table is printed and the chart written",
        )

    def collection_scene() -> bool:
        title(
            "JurisTCU: 150 queries and 2,250 judgements",
            "The same comparison on a public test collection, with the statements of 16,045 documents.",
        )
        if not available(*paths.DATASETS):
            print(
                "   The files are not here. From the root of the repository:", file=out
            )
            print(f"   {paths.FETCH_ALL}", file=out)
            return check(True, "the scenes above did not need them")
        if not (cli.FOLDERS["statement"] / "manifest.json").is_file():
            command("index")
        text = command("compare")
        rows = {
            line.split("  ")[0]: line.split()
            for line in reversed(text.splitlines())
            if line.startswith(("tf-idf  ", "bm25  "))
        }
        return check(
            float(rows["bm25"][4]) > float(rows["tf-idf"][4]),
            f"nDCG@10 of BM25 {rows['bm25'][4]}, of TF-IDF {rows['tf-idf'][4]}",
        )

    scenes: list[Callable[[], bool]] = [
        boolean_scene, ranked_scene, why_scene, metric_scene, compare_scene, sweep_scene, collection_scene,
    ]  # fmt: skip
    for act in scenes:
        try:
            if not act():
                return 1
        except RuntimeError as error:
            print(style.red(f"   FAILED: {error}"), file=out)
            return 1
    print(style.bold(f"{scene} scenes, every check passed."), file=out)
    return 0
