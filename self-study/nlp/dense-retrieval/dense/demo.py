"""A scripted session at the notice board of Vila Marreca: six scenes, each checked. It needs no file.

It stops with exit status 1 at the first check that fails.
"""

from typing import TextIO

import numpy as np
from ptindex.terminal import Style, table

from dense.answers import ClosestSentence, ask
from dense.cli import WAYS, passages, show_passages, show_reply, summary_table
from dense.questions import Summary, answer_all, questions_of
from dense.search import Approximate, Exact, loops, recall
from dense.store import open_engine
from dense.vectors import unit

ALICATE = "alicate enferrujado"
PROCESS = "processo 1987"


def cloud(count: int = 4000, size: int = 32, groups: int = 40) -> np.ndarray:
    """Vectors that stand in groups, as those of texts about a few subjects do."""
    rng = np.random.default_rng(162)
    centres = rng.normal(size=(groups, size))
    return unit(
        centres[rng.integers(groups, size=count)]
        + 1.6 * rng.normal(size=(count, size))
    ).astype(np.float32)  # fmt: skip


def play(out: TextIO, style: Style) -> int:
    scene = 0

    def title(text: str) -> None:
        nonlocal scene
        scene += 1
        print(style.bold(f"== Scene {scene}. {text}"), file=out, flush=True)

    def show(*lines: str) -> None:
        for line in lines:
            print(f"   {line}".rstrip(), file=out)

    def check(ok: bool, text: str) -> bool:
        paint = style.green if ok else style.red
        print(paint(f"\n   {'checked' if ok else 'FAILED'}: {text}"), file=out)
        print(file=out, flush=True)
        return ok

    def keys(way: str, text: str, count: int = 3) -> list[str]:
        return [passage.key for passage in passages(engine, way, count)(text)]

    title("The notice board and the word vectors of the village")
    engine = open_engine("village", ("words", "idf"), 1, lambda text: show(text))
    vectors = engine.embedders["idf"].vectors
    show(
        f"{len(engine.collection)} notices, {len(vectors)} words with a vector of {vectors.matrix.shape[1]} numbers. Closest to 'alicate':",
        "  " + ", ".join(f"{word} {value:.2f}" for word, value in vectors.neighbours("alicate", 4)),
        "The vector of a notice is the mean of those of its words, and the rare words weigh more.",
    )  # fmt: skip
    tools = {"martelo", "serrote", "furadeira", "lixa", "parafuso"}
    near = {word for word, _ in vectors.neighbours("alicate", 5)}
    if not check(near == tools, "the five closest words are the other tools"):
        return 1

    title("No word in common")
    print(style.bold(f"   {WAYS['terms']}: {ALICATE}"), file=out)
    found = passages(engine, "terms", 2)(ALICATE)
    show("No notice has any of these words.")
    print(style.bold(f"   {WAYS['idf']}: {ALICATE}"), file=out)
    show_passages(passages(engine, "idf", 2)(ALICATE), out, style)
    if not check(
        not found and set(keys("idf", ALICATE, 2)) == {"V-01", "V-10"},
        "BM25 comes back empty, and the vectors find the workshop and the hammer",
    ):
        return 1

    title("A number that no vector knows")
    print(style.bold(f"   {WAYS['terms']}: {PROCESS}"), file=out)
    show_passages(passages(engine, "terms", 2)(PROCESS), out, style)
    show("", f"{WAYS['idf']}: neither the word nor the number has a vector, so there is nothing to look for.")  # fmt: skip
    if not check(
        keys("terms", PROCESS, 1) == ["V-15"] and not keys("idf", PROCESS),
        "BM25 finds the notice by its number, and the mean of the word vectors finds nothing",
    ):
        return 1

    title("Both at once")
    joined = [
        engine.collection.passages[i].key
        for text in (ALICATE, PROCESS)
        for i in engine.by_ranks("idf", text, 1)
    ]
    show(
        "Each list gives 1 / (60 + place) to its notices, and the sums make a new list. Its first notices:",
        f"  {ALICATE:<22}{joined[0]}",
        f"  {PROCESS:<22}{joined[1]}",
    )
    if not check(
        joined[0] in ("V-01", "V-10") and joined[1] == "V-15",
        "the two lists together answer both queries",
    ):
        return 1

    title("Looking at a part of the passages")
    rows = cloud()
    exact, queries = Exact(rows), rows[:50]
    right = [exact.search(query, 10) for query in queries]
    slow = loops(rows, queries[0], 10)
    grouped = Approximate(rows, 32)
    lines, shares = [], []
    for probes in (1, 4, 32):
        grouped.probes = probes
        found_here = [grouped.search(query, 10) for query in queries]
        looked = sum(p.stop - p.start for q in queries for p in grouped.candidates(q))
        share = looked / len(rows) / len(queries)
        shares.append(
            np.mean([recall(f, r) for f, r in zip(found_here, right, strict=True)])
        )
        lines.append([f"{probes} of 32", f"{share:.0%}", f"{shares[-1]:.0%}"])
    show(
        f"{len(rows):,} invented vectors in 32 groups made by k-means. The ten closest to each of 50 of them:",
        "",
        *table(["groups looked into", "compared", "found"], lines, (1, 2)),
    )
    if not check(
        [i for i, _ in slow] == [i for i, _ in right[0]]
        and shares[0] < shares[1] < 1.0 == shares[2],
        "the exact search is equal to the loops, and looking into more groups finds more",
    ):
        return 1

    title("Questions and answers")
    reader = ClosestSentence(engine.embedders["idf"])
    questions = questions_of("village")
    first = questions[0]
    reply = ask(first.text, passages(engine, "idf", 3)(first.text), reader)
    show(f"> {first.text}")
    show_reply(reply, out, style)
    summaries = [
        Summary.of(name, answer_all(questions, find, reader))
        for name, find in (
            (WAYS["terms"], passages(engine, "terms", 3)),
            (WAYS["idf"], passages(engine, "idf", 3)),
            (WAYS["both"], passages(engine, "both", 3)),
        )
    ]
    show(
        "",
        f"The sentence of those passages that is closest to the question, for {len(questions)} questions with known answers:",
        "",
        *summary_table(summaries),
    )
    if not check(
        "V-01" in [p.key for p in reply.passages]
        and summaries[2].found == len(questions)
        and summaries[2].found > max(summaries[0].found, summaries[1].found),
        "the workshop is among the passages used, and only both searches together find the passage of every question",
    ):
        return 1
    print(style.bold(f"{scene} scenes, all checked."), file=out)
    return 0
