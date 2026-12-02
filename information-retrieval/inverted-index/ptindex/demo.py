"""A scripted session in seven scenes, each followed by a check; it stops with status 1 at the first failure.

Scenes 1 to 6 read only the invented gazette, the few rules and the stopwords of samples/, so they run the
same way with or without the fetched files. Scene 7 indexes the statements of JurisTCU when the files have
been fetched, and says how to fetch them otherwise; it prints counts, never a text of the collection.
"""

import io
from collections.abc import Callable
from typing import TextIO

from ptindex import cli, paths
from ptindex.terminal import Style

OUT = paths.WORK / "build" / "demo"


def run(out: TextIO, style: Style) -> int:
    scene = 0

    def title(text: str, what: str) -> None:
        nonlocal scene
        scene += 1
        print(style.bold(f"== Scene {scene}. {text}"), file=out)
        print(f"   {what}", file=out)
        print(file=out)

    def command(*argv: str) -> str:
        shown = " ".join(f'"{arg}"' if " " in arg else arg for arg in argv)
        shown = shown.replace(f"{paths.WORK}/", "")
        print(style.dim(f"   $ python -m ptindex {shown}"), file=out)
        captured = io.StringIO()
        status = cli.main(["--no-color", *argv], captured)
        text = captured.getvalue()
        for line in text.splitlines():
            print(f"   {line}" if line else "", file=out)
        print(file=out)
        if status != 0:
            raise RuntimeError(f"ptindex {shown} ended with status {status}")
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

    def analysis() -> bool:
        title(
            "From a sentence to terms",
            "Pronouns leave the verb, stopwords keep their positions and lose their terms, numbers lose dots.",
        )
        text = command(
            "analyse",
            "--sample",
            "Licitá-los-ão na caixa d'água, conforme a Lei 1.042/2019.",
        )
        return check(
            "licitarão" in text and "1042" in text and text.count("stopword") == 3,
            '"Licitá-los-ão" is the verb "licitarão" and the number is 1042',
        )

    def stemming() -> bool:
        title(
            "The stemmer, rule by rule",
            "RSLP tries the steps in order; the verb endings wait until the noun endings had nothing to do.",
        )
        text = command("stem", "--sample", "licitações", "licitou")
        ends = [line.split()[-1] for line in text.splitlines() if "Accents" in line]
        return check(ends == ["licit", "licit"], 'both words end in "licit"')

    def postings() -> bool:
        title(
            "A posting list",
            "Each document of a term, with the gap to the one before and the positions of the term.",
        )
        text = command("postings", "--sample", "capivara")
        return check("in 3 documents, 7 times" in text, "3 documents, 7 occurrences")

    def phrases() -> bool:
        title(
            "Words and phrases",
            "A word typed without accents finds the accented one; a phrase needs its words at their distance.",
        )
        word = command("lookup", "--sample", "licitacao")
        phrase = command("lookup", "--sample", "restos a pagar", "--show", "1")
        return check(
            'read as "licitação"' in word
            and "1 document, 1 occurrence" in phrase
            and "[restos] a [pagar]" in phrase,
            'the document with "Os restos do pudim, a pagar" has the words at another distance',
        )

    def disk() -> bool:
        title(
            "The index on disk",
            "The same index is written with a manifest of checksums, read back and measured in three codes.",
        )
        folder = OUT / "sample"
        command("build", "--sample", "--out", str(folder))
        text = command("stats", "--index", str(folder), "--top", "3")
        raw, vbyte, gamma = (
            int(
                next(x for x in text.splitlines() if x.startswith(name))
                .split()[3]
                .replace(",", "")
            )
            for name in ("raw", "vbyte", "gamma")
        )
        return check(
            gamma < vbyte < raw, f"{raw:,} bytes raw, {vbyte:,} vbyte, {gamma:,} gamma"
        )

    def scan() -> bool:
        title(
            "The index against a linear scan",
            "Random words and phrases are answered twice: by the index, and by reading every document.",
        )
        text = command("check", "--sample", "--queries", "400")
        return check(
            "the same documents and positions" in text, "400 queries, the same answers"
        )

    def collection() -> bool:
        title(
            "The JurisTCU collection",
            "Its 16,045 statements are indexed with the whole set of RSLP rules.",
        )
        if not paths.available(*paths.DATASETS):
            print(
                "   The files are not here. From the root of the repository:", file=out
            )
            print(f"   {paths.FETCH_ALL}", file=out)
            return check(True, "the scenes above did not need them")
        folder = OUT / "statements"
        built = command("build", "--field", "statement", "--out", str(folder))
        found = command(
            "lookup", "--index", str(folder), "--limit", "3", "restos a pagar"
        )
        return check(
            "16,045 documents" in built and "15 documents" in found,
            "16,045 documents, 15 of them with the phrase",
        )

    scenes: list[Callable[[], bool]] = [
        analysis, stemming, postings, phrases, disk, scan, collection,
    ]  # fmt: skip
    for play in scenes:
        try:
            if not play():
                return 1
        except RuntimeError as error:
            print(style.red(f"   FAILED: {error}"), file=out)
            return 1
    print(style.bold(f"{scene} scenes, every check passed."), file=out)
    return 0
