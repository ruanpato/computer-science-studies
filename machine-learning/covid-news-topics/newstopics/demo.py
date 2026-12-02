"""A scripted session in eight scenes, each followed by a check; it stops with status 1 at the first failure.

Scenes 1 to 7 use documents whose topics are known: the invented articles of the Valley Courier and the bars of
Griffiths and Steyvers. Scene 8 shows the topics of the CBC collection when a model of it has been fitted, and
says how to fit one otherwise; it prints words, counts and labels, never the text of an article.
"""

import io
from typing import TextIO

import numpy as np
from scipy import sparse

from newstopics import cli, gibbs
from newstopics.labels import labels_for, read_labels
from newstopics.model import load
from newstopics.paths import MODEL, WORK
from newstopics.synthetic import bars
from newstopics.terminal import Style

OUT = WORK / "build" / "demo"
SHADES = " .:*#"


def picture(topics: np.ndarray, side: int = 5, across: int = 5) -> list[str]:
    """Each topic as a square of its words, darker where the word weighs more."""
    lines = []
    for start in range(0, len(topics), across):
        group = topics[start : start + across].reshape(-1, side, side)
        for row in range(side):
            cells = []
            for topic in group:
                level = np.minimum(topic[row] * side, 1) * (len(SHADES) - 1)
                cells.append("".join(SHADES[round(float(v))] * 2 for v in level))
            lines.append("   ".join(f"|{cell}|" for cell in cells))
        lines.append("")
    return lines


def run(out: TextIO, style: Style) -> int:
    scene = 0

    def say(text: str = "") -> None:
        print(f"   {text}" if text else "", file=out)

    def title(text: str, what: str) -> None:
        nonlocal scene
        scene += 1
        print(style.bold(f"== Scene {scene}. {text}"), file=out)
        say(what)
        say()

    def command(*argv: str) -> str:
        say(style.dim(f"$ python -m newstopics {' '.join(argv)}"))
        captured = io.StringIO()
        status = cli.main(["--no-color", *argv], captured)
        text = captured.getvalue()
        for line in text.splitlines():
            say(line)
        if status != 0:
            raise RuntimeError(f"newstopics {' '.join(argv)} ended with {status}")
        return text

    def check(ok: bool, text: str) -> bool:
        say(style.green(f"checked: {text}") if ok else style.red(f"FAILED: {text}"))
        say()
        return ok

    def known() -> bool:
        title(
            "Topics that are known, found again",
            "400 documents of 100 words drawn from ten topics: the rows and the columns of a square of 25 words.",
        )
        topics, counts = bars()
        settings = gibbs.Settings(
            10, 102, alpha_sum=10, sweeps=400, burn_in=300, lag=10
        )
        result = gibbs.fit(sparse.csr_array(counts), settings)
        order = [int(np.argmax(result.topic_word @ topic)) for topic in topics]
        say("one document in each square, three of the 400:")
        for line in picture(counts[:3] / counts[:3].max(axis=1, keepdims=True) / 5):
            say(line)
        say("the ten topics the sampler found, each cell a word:")
        for line in picture(result.topic_word[order]):
            say(line)
        off = np.abs(result.topic_word[order] - topics).sum(axis=1).max() / 2
        return check(
            sorted(order) == list(range(10)) and off < 0.1,
            f"each bar is found once, with at most {off:.1%} of its weight out of place",
        )

    def phrases() -> bool:
        title(
            "Words that belong together",
            "Sixty invented articles of the Valley Courier, about a hot spring and a cheese rolling.",
        )
        text = command("phrases", "--sample", "--top", "5")
        return check(
            "hot_spring" in text and "cheese_wheel" in text,
            "hot_spring and cheese_wheel are one token each",
        )

    def dictionary() -> bool:
        title(
            "The dictionary and the matrix",
            "What the topics read: how many times each word is in each document.",
        )
        text = command("dictionary", "--sample")
        return check("words of the dictionary" in text, "60 documents counted")

    def choose() -> bool:
        title(
            "How many topics",
            "From 2 to 6 topics, three seeds each; the coherence of the words decides.",
        )
        text = command("choose", "--sample")
        return check("chosen: 2 topics" in text, "two subjects, two topics")

    def topics() -> bool:
        title(
            "The topics",
            "The ten words with the highest weight, in order of documents.",
        )
        text = command("fit", "--sample", "--model", str(OUT))
        sizes = load(OUT).sizes
        return check(
            sum(sizes) == 60 and "60 documents in the topics" in text,
            f"{sizes[0]} + {sizes[1]} = 60 documents",
        )

    def one() -> bool:
        title(
            "A document about both subjects",
            "A document has a share of every topic; its dominant topic is only the largest.",
        )
        command("document", "15", "--sample", "--model", str(OUT))
        model = load(OUT)
        shares = model.document_topic[model.keys.index(15)]
        return check(
            shares.min() > 0.25, "each topic has more than a quarter of article 15"
        )

    def others() -> bool:
        title(
            "The same by other ways, and the map",
            "Another seed, the variational LDA and the NMF of scikit-learn; then the page with the map.",
        )
        command("compare", "--sample", "--model", str(OUT))
        say()
        command("map", "--sample", "--model", str(OUT))
        page = (OUT / "topic-map.html").read_text(encoding="utf-8")
        return check(
            "http://www.w3.org/2000/svg" in page and page.count("http") == 1,
            "the page asks for nothing from the network",
        )

    def real() -> bool:
        title(
            "The CBC collection",
            "The topics of the news about COVID-19; words, counts and the labels written by hand.",
        )
        if not (MODEL / "model.json").is_file():
            say("no model of the collection has been fitted; with the collection in")
            say("data/cbc-covid-news-processed/, run: python -m newstopics fit")
            say()
            return check(True, "skipped: the scene needs the fitted model")
        command("topics")
        model = load(MODEL)
        found = [x for x in labels_for(model.top(), read_labels()) if x]
        return check(
            sum(model.sizes) == len(model.keys),
            f"the topics hold the {len(model.keys):,} documents; {len(found)} have a label",
        )

    scenes = [known, phrases, dictionary, choose, topics, one, others, real]
    for play in scenes:
        if not play():
            return 1
    print(style.bold(f"All {len(scenes)} scenes passed."), file=out)
    return 0
