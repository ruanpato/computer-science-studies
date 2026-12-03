"""A scripted session: spelling to phones, Bip-Bop speaking, the blind session, then the voices and the recogniser
whose models are in data/.

It writes to a temporary folder and stops with exit status 1 at the first check that fails.
"""

import csv
import json
import tempfile
from pathlib import Path
from typing import TextIO

import numpy as np

from synthesis import (
    batch,
    check,
    compare,
    data,
    engines,
    listening,
    phones,
    pictures,
    report,
)
from synthesis.siblings import recogniser_data, recognisers, spectral

SPOKEN = {
    "cachorro": "k a x o h u",
    "queijo": "k e j zh u",
    "tio": "tx i u",
    "casa": "k a z a",
    "sogra": "s ó g r a",
}
SAMPLE = (1, 5, 15)  # the sentences of the last scenes
LISTENER = "vosk-small"


def play(out: TextIO, style: report.Style) -> int:
    with tempfile.TemporaryDirectory() as folder:
        return _play(out, style, Path(folder))


def _play(out: TextIO, style: report.Style, folder: Path) -> int:
    scene = skipped = 0

    def title(text: str) -> None:
        nonlocal scene
        scene += 1
        print(style.bold(f"== Scene {scene}. {text}"), file=out)

    def say(*lines: str) -> None:
        for line in lines:
            print(f"   {line}".rstrip(), file=out)

    def skip(reason: str) -> None:
        nonlocal skipped
        skipped += 1
        say("Skipped.", reason, "")

    def passed(ok: bool, text: str) -> bool:
        line = f"checked: {text}" if ok else f"FAILED: {text}"
        say((style.green if ok else style.red)(line), "")
        return bool(ok)

    title("Five words go from letters to phones, and the sogra gets one wrong")
    right = []
    for word, expected in SPOKEN.items():
        found = " ".join(phone.symbol for phone in phones.word_phones(word))
        right.append(found == expected)
        say(
            f"{word:<9} {found:<12} " + ("" if right[-1] else f"people say: {expected}")
        )
    say('The spelling does not say that the "o" of "sogra" is open: the rules guess.')
    if not passed(
        right == [True, True, True, True, False],
        "four words are right, and the fifth shows the limit of rules without a dictionary",
    ):
        return 1

    title("Bip-Bop, the kitchen robot, says the twenty sentences")
    texts = data.sentences()
    robot = engines.load("bip-bop")
    batch.write(robot, texts, folder / "bip-bop")
    made, said = batch.read(folder / "bip-bop")
    checks = [check.inspect(s, t) for s, t in zip(said, texts, strict=True)]
    spoken = sum(speech.seconds for speech in said)
    say(f"{spoken:.1f} s of speech in {sum(made['seconds']):.2f} s, with no model.")
    silence = engines.Speech(np.zeros(2 * engines.formants.RATE), engines.formants.RATE)
    say(f"2 s of silence: {check.inspect(silence, texts[0]).problems[0]}")
    if not passed(
        all(found.ok for found in checks) and not check.inspect(silence, texts[0]).ok,
        "every file has speech and a length that fits its text, and the silence is refused",
    ):
        return 1

    title("What a sentence looks like")
    say(texts[4], *pictures.text({"bip-bop": said[4]}))
    power = spectral.power_spectrogram(said[4].samples, n_fft=512, hop=128)
    high = round(4000 * 512 / said[4].rate)
    hiss = float(np.mean(power[high:].sum(axis=0) > power[:high].sum(axis=0)))
    say(
        'The columns that reach the top are the hisses of "você", "azul" and "praça".',
        f"In {hiss:.0%} of the columns, most of the energy is above 4 kHz.",
    )
    if not passed(
        0.05 < hiss < 0.4,
        "the hisses are high and the vowels are low, as in speech",
    ):
        return 1

    title("A blind session, filled in by a scripted listener who gives 4 to everything")
    batch_of = {"bip-bop": said, "bip-bop's twin": said}
    count = listening.prepare(batch_of, [0, 4], folder / "blind", seed=1)
    sheet = folder / "blind" / listening.SHEET
    with sheet.open("w", newline="", encoding="utf-8") as file:
        csv.writer(file).writerows(
            [
                ["file", *listening.QUESTIONS],
                *([f"{k:03}", 4, 4] for k in range(1, count + 1)),
            ]
        )
    marks = listening.tally(sheet, folder / "blind" / listening.KEY)
    key = json.loads((folder / "blind" / listening.KEY).read_text(encoding="utf-8"))
    for label, item in key.items():
        say(f"{label}.wav  {item['engine']}, sentence {item['sentence']}")
    say("These marks are invented, to show the count. Nobody listened to anything.")
    if not passed(
        all(
            found == {q: [4, 4] for q in listening.QUESTIONS}
            for found in marks.values()
        ),
        "the key gives each mark back to the voice that earned it",
    ):
        return 1

    title("Two neural voices say three of the sentences")
    names, reason = ["bip-bop"], ""
    chosen = [texts[k - 1] for k in SAMPLE]
    batch.write(robot, chosen, folder / "few" / "bip-bop")
    for name in ("coqui-onnx", "piper"):
        try:
            engine = engines.load(name)
        except (data.DataError, engines.MissingEngine) as error:
            reason = str(error)
            continue
        names.append(name)
        batch.write(engine, chosen, folder / "few" / name)
    if len(names) == 1:
        absent = data.missing((*data.PIPER, *data.COQUI))
        skip(data.fetch_hint(absent) if absent else reason)
    else:
        results = compare.run(names, [], folder / "few")
        say(*report.speed(results, style))
        if not passed(
            not any(p for found in results["engines"] for p in found["problems"]),
            "every file of every voice has speech and a length that fits its text",
        ):
            return 1

    title("A recogniser listens to the same three sentences")
    absent = recogniser_data.missing([recogniser_data.MODELS[LISTENER]])
    try:
        listener = None if absent else recognisers.load(LISTENER)
    except recognisers.MissingLibrary:
        listener = None
    if listener is None:
        skip(data.fetch_hint(absent) if absent else "Vosk is not installed.")
    else:
        results = compare.run(names, [listener], folder / "few")
        for k, text in enumerate(chosen):
            say(f"{'written':<11} {text}")
            for found in results["engines"]:
                heard = found["transcripts"][LISTENER][k] or "(nothing)"
                say(f"{found['engine']:<11} {heard}")
            say("")
        say("Three sentences are a sample, not a result: the README has all of them.")
        if not passed(
            all(
                len(found["transcripts"][LISTENER]) == len(chosen)
                for found in results["engines"]
            ),
            "the recogniser answered for every file",
        ):
            return 1

    ending = f"All {scene - skipped} scenes that ran passed"
    ending += f"; {skipped} skipped." if skipped else "."
    print(style.bold(ending), file=out)
    return 0
