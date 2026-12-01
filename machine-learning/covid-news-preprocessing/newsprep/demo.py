"""A scripted session in seven scenes, each followed by a check; it stops with status 1 at the first failure.

Scenes 1 to 6 read only the invented articles and the sample lexicon of samples/, so they run the same way
with or without the fetched files. Scene 7 describes the CBC collection and lemmatises with WordNet when
both have been fetched, and says how to fetch them otherwise; it prints counts, never the text of an article.
"""

import io
from collections.abc import Callable
from typing import TextIO

from newsprep import cli
from newsprep.lexicon import Lemmatizer, read_sample, read_wordnet
from newsprep.output import read_documents, read_manifest
from newsprep.paths import COLLECTION, SAMPLE_LEXICON, WORDNET, WORK, available
from newsprep.pipeline import Pipeline
from newsprep.terminal import Style

OUT = WORK / "build" / "demo"
SENTENCE = "The WHO said U.S. cases weren't rising\u2026 but the hospitals\u2019 nurses were testing 1,250 masks!"


def run(out: TextIO, style: Style) -> int:
    scene = 0

    def title(text: str, what: str) -> None:
        nonlocal scene
        scene += 1
        print(style.bold(f"== Scene {scene}. {text}"), file=out)
        print(f"   {what}", file=out)
        print(file=out)

    def command(*argv: str) -> str:
        print(style.dim(f"   $ python -m newsprep {' '.join(argv)}"), file=out)
        captured = io.StringIO()
        status = cli.main(["--no-color", *argv], captured)
        text = captured.getvalue()
        for line in text.splitlines():
            print(f"   {line}" if line else "", file=out)
        if status != 0:
            raise RuntimeError(f"newsprep {' '.join(argv)} ended with status {status}")
        return text

    def check(ok: bool, text: str) -> bool:
        print(
            style.green(f"   checked: {text}")
            if ok
            else style.red(f"   FAILED: {text}"),
            file=out,
        )
        print(file=out)
        return ok

    sample = Pipeline(Lemmatizer(read_sample(SAMPLE_LEXICON)))
    scenes: list[Callable[[], bool]] = []

    def describe() -> bool:
        title(
            "The collection and its fields",
            "Eight invented articles of the Capybara Courier, in the columns of the CBC file: one row is "
            "malformed and one repeats another.",
        )
        text = command("describe", "--sample")
        return check(
            "malformed" in text and " 6  the articles the pipeline processes" in text,
            "8 rows: 1 malformed and 1 duplicate dropped, 6 kept",
        )

    def steps() -> bool:
        title(
            "One sentence through the five steps",
            "Acronyms survive the stopwords, contractions split, numbers and punctuation go, words become lemmas.",
        )
        command("text", "--lexicon", "sample", SENTENCE)
        lemmas = sample.process(SENTENCE)
        return check(
            lemmas
            == [
                "who",
                "say",
                "us",
                "case",
                "rise",
                "hospital",
                "nurse",
                "testing",
                "mask",
            ],
            "lemmas: who say us case rise hospital nurse testing mask",
        )

    def lemmas() -> bool:
        title(
            "Why each lemma",
            "morphy looks at each part of speech; the lemma with the most tagged senses wins.",
        )
        command(
            "lemma",
            "--lexicon",
            "sample",
            "went",
            "mice",
            "springs",
            "leaves",
            "care-workers",
            "sourdough",
        )
        lemmatizer = Lemmatizer(read_sample(SAMPLE_LEXICON))
        got = [
            lemmatizer.lemma(w)
            for w in ("went", "mice", "springs", "leaves", "care-workers", "sourdough")
        ]
        return check(
            got == ["go", "mouse", "spring", "leave", "care-worker", "sourdough"],
            "went->go and mice->mouse by the exception lists, springs->spring (noun), leaves->leave (verb)",
        )

    def process() -> bool:
        title(
            "The processed collection on disk",
            "documents.jsonl, vocabulary.tsv and manifest.json, the input of the topic extraction.",
        )
        command("process", "--sample", "--lexicon", "sample", "--out", str(OUT))
        manifest = read_manifest(OUT)
        first = next(read_documents(OUT))
        print(f"   first line of documents.jsonl: {first}", file=out)
        print(file=out)
        return check(
            manifest["documents"] == 6
            and manifest["dropped"] == {"malformed_rows": [6], "duplicates": 1}
            and first["title"]
            == [
                "capybara",
                "valley",
                "close",
                "hot",
                "spring",
                "covid-19",
                "case",
                "rise",
            ],
            "6 documents, row 6 malformed, 1 duplicate; the first title is lemmatised",
        )

    def manual() -> bool:
        title(
            "A sample for the check by hand",
            "Raw beside processed, the tokens dropped by kind, the words lemmatised and those not in the lexicon.",
        )
        text = command(
            "check", "--sample", "--lexicon", "sample", "-n", "2", "--seed", "7"
        )
        return check(
            text.count("Article ") == 2
            and "lemmatised" in text
            and "not in the lexicon" in text,
            "two articles, each with what changed and what the lexicon does not know",
        )

    def vocabulary() -> bool:
        title(
            "The vocabulary after each step",
            "Each step can only remove tokens; folding case, dropping stopwords and lemmatising merge types.",
        )
        command("stats", "--sample", "--lexicon", "sample", "--top", "8")
        manifest = read_manifest(OUT)
        tokens = [row["tokens"] for row in manifest["vocabulary"]]
        types = [row["types"] for row in manifest["vocabulary"]]
        return check(
            tokens == sorted(tokens, reverse=True)
            and types[1] < types[0]
            and types[4] < types[3],
            "tokens never grow; lower case and lemmas both shrink the vocabulary",
        )

    def real() -> bool:
        title(
            "The CBC collection and WordNet",
            "Counts only, when both have been fetched; no text of an article is printed.",
        )
        missing = [d for d in (COLLECTION, WORDNET) if not available(d)]
        if missing:
            for dataset in missing:
                print(
                    f"   {dataset.what} has not been fetched: {dataset.fetch}", file=out
                )
            print(file=out)
            return check(True, "skipped: the scene needs the fetched files")
        text = command("describe")
        command(
            "lemma",
            "--lexicon",
            "wordnet",
            "cases",
            "died",
            "children",
            "lives",
            "testing",
        )
        lemmatizer = Lemmatizer(read_wordnet())
        return check(
            "6,788" in text
            and [lemmatizer.lemma(w) for w in ("cases", "died", "children")]
            == ["case", "die", "child"],
            "6,788 rows; cases->case, died->die, children->child with WordNet 3.0",
        )

    scenes = [describe, steps, lemmas, process, manual, vocabulary, real]
    for play in scenes:
        if not play():
            return 1
    print(style.bold(f"All {len(scenes)} scenes passed."), file=out)
    return 0
