"""A scripted session in eight scenes, each followed by a check; it stops with status 1 at the first failure.

Nothing here uses the network or needs a file that has to be fetched. The first two scenes run the scraper on the
invented pages of its own tests, and the others read the invented headlines of samples/.
"""

import io
import shutil
from collections.abc import Callable
from typing import TextIO

from ptindex.paths import RULES, STOPWORDS, available, shown
from ptindex.terminal import Style

from headline_search import cli, collection, paths
from headline_search.live import Live

FOLDER = paths.BUILD / "demo"


def play(out: TextIO, style: Style) -> int:
    scene = 0

    def title(text: str, what: str) -> None:
        nonlocal scene
        scene += 1
        print(style.bold(f"== Scene {scene}. {text}"), file=out)
        print(f"   {what}", file=out)
        print(file=out)

    def show(text: str) -> None:
        for line in text.rstrip("\n").split("\n"):
            print(f"   {line}".rstrip(), file=out)
        print(file=out)

    def command(*argv: str) -> str:
        typed = " ".join(argv).replace(str(paths.WORK), ".").replace("\\", "/")
        print(style.dim(f"   $ python -m headline_search {typed}"), file=out)
        captured = io.StringIO()
        status = cli.main(["--no-color", *argv], captured)
        show(captured.getvalue())
        if status != 0:
            raise RuntimeError(f"the command {argv[0]} ended with status {status}")
        return captured.getvalue()

    def check(ok: bool, text: str) -> bool:
        mark = style.green("checked") if ok else style.red("FAILED")
        print(f"   {mark}: {text}", file=out)
        print(file=out)
        return ok

    def capture_scene() -> bool:
        title(
            "From the scraper to a file of headlines",
            "The scraper reads the invented pages of its tests; its output is kept, and the headlines taken from it.",
        )
        command("collect", "--recorded", "--name", "2026-03-16", "--out", str(FOLDER))
        text = command("convert", str(FOLDER), "--out", str(FOLDER / "headlines.csv"))
        return check(
            "empty headlines, dropped              1" in text,
            f"the headlines are in {shown(FOLDER / 'headlines.csv')}, without the empty one",
        )

    def next_day_scene() -> bool:
        title(
            "The next day",
            "The front pages still have the same headlines: they are counted, and not repeated.",
        )
        command("collect", "--recorded", "--name", "2026-03-17", "--out", str(FOLDER))
        command("convert", str(FOLDER), "--out", str(FOLDER / "headlines.csv"))
        headlines = collection.read(FOLDER / "headlines.csv")
        return check(
            {(h.date, h.seen) for h in headlines} == {("2026-03-16", 2)},
            f"{len(headlines)} headlines, each one seen in 2 captures, with the date of the first",
        )

    def typing_scene() -> bool:
        title(
            "Searching while typing",
            "The last word is not finished: every word that starts with it counts, until Enter or a space.",
        )
        live = Live(cli.sample_engine(), Style(False))
        counts = []
        for text, keys in (
            ("the first three letters", "cap"),
            ("the rest of the word, a space and three more letters", "ivara mul"),
            ("Tab, which says why the first one is there", ["tab"]),
        ):
            for key in keys:
                live.key(key)
            print(style.dim(f"   {text}:"), file=out)
            show("\n".join(live.screen(100, 14)[:-1]).rstrip())
            counts.append(live.answer.count if live.answer else 0)
        answer = live.answer
        assert answer
        return check(
            counts[0] == 6
            and live.engine.headlines[answer.results[0].doc].key == "M-051",
            "three letters find the six capybaras, and then the fines that one of them gave come first",
        )

    def accents_scene() -> bool:
        title(
            "A query without accents",
            "The headlines say which accents a word has. The same news from the other site goes under the first.",
        )
        text = command("search", "--sample", "granizo", "carros", "--show", "3")
        other = command("search", "--sample", "onibus", "atrasado", "--show", "3")
        return check(
            "similar:  M-009" in text and '"onibus" read as "ônibus"' in other,
            "both reports of the same hail are in one result, and onibus was read as ônibus",
        )

    def timeline_scene() -> bool:
        title(
            "A story over the days",
            "Headlines with every word of the query, by the day they were first seen.",
        )
        text = command("timeline", "--sample", "greve")
        return check(
            "2026-03-08        -   0" in text,
            "the strike comes and goes, and a day without captures is not a day without news",
        )

    def similar_scene() -> bool:
        title(
            "The same news in other words",
            "Pairs with half of their terms in common, against the pairs marked by hand.",
        )
        text = command("similar", "--sample", "--show", "6")
        return check(
            "other news" in text,
            "one pair is wrong: the beginning and the end of a strike have the same words",
        )

    def measure_scene() -> bool:
        title(
            "Is it any good?",
            "Eighteen queries with the relevant headlines marked before any ranking existed.",
        )
        text = command("measure")
        rows = {line.split("  ")[0]: line.split() for line in text.splitlines()}
        return check(
            float(rows["bm25"][-2]) > float(rows["boolean and"][-2]),
            "ranking beats asking for every word, and BM25 and TF-IDF cannot be told apart",
        )

    def short_scene() -> bool:
        title(
            "What is left of BM25 on a headline",
            "Almost no word is repeated, so k1 has nothing to do but to let the length count.",
        )
        command("parameters")
        text = command("analysis")
        fetched = available(RULES, STOPWORDS)
        return check(
            ("RSLP" in text) == fetched and (paths.FETCH in text) != fetched,
            "with all the rules of RSLP"
            if fetched
            else "the rules of RSLP are not here, and nothing else needed them",
        )

    shutil.rmtree(FOLDER, ignore_errors=True)
    scenes: list[Callable[[], bool]] = [
        capture_scene, next_day_scene, typing_scene, accents_scene, timeline_scene, similar_scene,
        measure_scene, short_scene,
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
