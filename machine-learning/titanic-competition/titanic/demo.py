"""A scripted session in seven scenes, each followed by a check; it stops with status 1 at the first failure.

Scenes 1 to 6 read the hand-written passengers of samples/ and the invented voyage of the Gravy Boat, so
they run the same way with or without the competition files. Scene 7 describes the competition files and
compares two models on them when they have been fetched, and says how to fetch them otherwise; it prints
aggregates and scores, never a row.
"""

from __future__ import annotations

import io
import json
from collections.abc import Callable
from typing import TextIO

from titanic import cli, notebook
from titanic.data import BUILD, competition_available, load_sample
from titanic.features import FeatureBuilder, as_matrix

OUT = BUILD / "demo"


def run(out: TextIO, style: cli.Style, quick: bool = True) -> int:
    scene = 0
    cv = ["--repeats", "1"] if quick else []

    def title(text: str, what: str) -> None:
        nonlocal scene
        scene += 1
        print(style.bold(f"== Scene {scene}. {text}"), file=out)
        print(f"   {what}", file=out)
        print(file=out)

    def command(*argv: str, expect: int = 0) -> str:
        print(style.dim(f"   $ python -m titanic {' '.join(argv)}"), file=out)
        captured = io.StringIO()
        status = cli.main(["--no-color", *argv], captured)
        text = captured.getvalue()
        for line in text.splitlines():
            print(f"   {line}" if line else "", file=out)
        if status != expect:
            raise RuntimeError(
                f"titanic {' '.join(argv)} ended with status {status}, not {expect}"
            )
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

    def hand_written() -> bool:
        title(
            "Sixteen hand-written passengers",
            "The Gravy Boat in the columns of the competition: empty ages, fares and ports, odd honorifics.",
        )
        text = command("describe", "--sample", "--by", "title")
        return check(
            "16 passengers, 9 survived" in text and "Rare" in text,
            "16 passengers, 9 survivors; the Grand Duchess, Lady Pennyfeather, Sir Reginald, the captain and the reverend count as Rare",
        )

    def features() -> bool:
        title(
            "Features, with the empty fields filled by what fit learned",
            "Titles grouped, family size and kind, deck, log fare; an empty age gets the median of its title.",
        )
        command("features")
        sample = load_sample()
        builder = FeatureBuilder().fit(as_matrix(sample))
        rows = {
            p.name.split(",")[0] + str(p.passenger_id): r
            for p, r in zip(sample, builder.transform(as_matrix(sample)), strict=True)
        }
        miss_age = rows["Fizzwick3"][2]
        return check(
            miss_age == builder.age_by_title_["Miss"]
            and rows["Puddleford4"][8] == "large"
            and rows["Pennyfeather2"][10] == "C"
            and rows["Quibble8"][5] == builder.embarked_mode_,
            "Miss Fizzwick's empty age is the median of the Misses; the Puddlefords are a large family; "
            "cabin C23 C25 is deck C; Mlle Quibble's empty port is the most common one",
        )

    def voyage() -> bool:
        title(
            "An invented voyage",
            "600 passengers with outcomes and 300 without, drawn from an invented rule of survival.",
        )
        text = command("describe", "--synthetic", "--by", "sex")
        return check(
            "training list: 600 passengers" in text
            and "test list: 300 passengers" in text,
            "600 + 300 passengers",
        )

    def compare() -> bool:
        title(
            "Models compared by stratified cross-validation",
            "Two baselines and two models, on the same folds; the run is repeated to show that it is reproducible.",
        )
        argv = [
            "compare",
            "--synthetic",
            *cv,
            "--models",
            "majority",
            "sex-majority",
            "logistic",
            "forest",
        ]
        first = command(*argv)
        again = io.StringIO()
        cli.main(["--no-color", *argv], again)

        def means(text: str) -> dict[str, float]:
            found = {}
            for line in text.splitlines():
                parts = line.split()
                if parts and parts[0] in (
                    "majority",
                    "sex-majority",
                    "logistic",
                    "forest",
                ):
                    found[parts[0]] = float(parts[1])
            return found

        a, b = means(first), means(again.getvalue())
        return check(
            a == b and max(a["logistic"], a["forest"]) >= a["majority"] + 0.1,
            "the same means on a second run, and a model beats the majority class by 10 points or more",
        )

    def predict() -> bool:
        title(
            "A submission file, and the check of its format",
            "The model fitted on all 600 passengers predicts the 300; then a broken copy is rejected.",
        )
        good = OUT / "submission.csv"
        command(
            "predict", "--synthetic", *cv, "--model", "logistic", "--out", str(good)
        )
        command("validate", "--synthetic", str(good))
        lines = good.read_text(encoding="utf-8").splitlines()
        broken = OUT / "broken-submission.csv"
        broken.write_text(
            "\n".join(lines[:2] + [lines[2].split(",")[0] + ",2"] + lines[4:]) + "\n",
            encoding="utf-8",
        )
        text = command("validate", "--synthetic", str(broken), expect=1)
        return check(
            "not 0 or 1" in text and "has no row" in text,
            "the good file passes; the broken one is rejected for a value of 2 and a missing passenger",
        )

    def kaggle_notebook() -> bool:
        title(
            "The notebook for Kaggle",
            "The same package, written out by the first cell, then describe, compare and predict.",
        )
        path = OUT / "titanic-competition.ipynb"
        command("notebook", "--model", "logistic", "--out", str(path))
        data = json.loads(path.read_text(encoding="utf-8"))
        code = "".join(data["cells"][1]["source"])
        return check(
            data["nbformat"] == 4 and all(name in code for name in notebook.MODULES),
            f"nbformat 4, with the {len(notebook.MODULES)} modules of the package inside",
        )

    def competition() -> bool:
        title(
            "The competition files",
            "Aggregates of the training list and two models, when the files have been fetched.",
        )
        if not competition_available():
            print(
                "   The competition files have not been fetched, so this scene is skipped. To fetch them:",
                file=out,
            )
            print(
                "   uv run --no-project machine-learning/titanic-competition/fetch.py --zip PATH/titanic.zip",
                file=out,
            )
            return check(True, "skipped without the files")
        text = command("describe", "--by", "sex")
        compared = command("compare", *cv, "--models", "sex-majority", "logistic")
        return check(
            "training list: 891 passengers" in text
            and "test list: 418 passengers" in text
            and "logistic" in compared,
            "891 passengers in the training list and 418 in the test list, checked against their SHA-256",
        )

    scenes: list[Callable[[], bool]] = [
        hand_written,
        features,
        voyage,
        compare,
        predict,
        kaggle_notebook,
        competition,
    ]
    OUT.mkdir(parents=True, exist_ok=True)
    for play in scenes:
        try:
            ok = play()
        except (RuntimeError, KeyError, ValueError, OSError) as error:
            print(style.red(f"   FAILED: {error}"), file=out)
            ok = False
        if not ok:
            print(style.red(f"The demo stopped at scene {scene}."), file=out)
            return 1
    print(style.bold(f"All {scene} scenes passed."), file=out)
    return 0
