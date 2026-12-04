"""A scripted session: whistles become numbers, a network learns them and meets neighbours it never heard, a WAV file,
a trombone, a noisy kitchen and a minute of listening; then recordings of speech, when they are in data/.

It stops with exit status 1 at the first check that fails.
"""

import tempfile
from pathlib import Path
from typing import TextIO

import numpy as np

from keyword_spotting import evaluate, inputs, model, report, sets, speech, whistles
from keyword_spotting import stream as streams
from keyword_spotting.augment import noisy
from keyword_spotting.cli import fit_spotter, moment_line
from keyword_spotting.clips import RATE, UNKNOWN, speakers
from keyword_spotting.mfccs import Recipe
from keyword_spotting.siblings import Style, percent, wav

SETTINGS = model.Settings(hidden=(64,))


def accuracy(spotter: model.Spotter, clips: list) -> float:
    return float(np.mean(spotter.predict(clips) == spotter.task.labels(clips)))


def play(out: TextIO, style: Style) -> int:
    scene = skipped = 0

    def title(text: str) -> None:
        nonlocal scene
        scene += 1
        print(style.bold(f"== Scene {scene}. {text}"), file=out)

    def say(*lines: str) -> None:
        for line in lines:
            print(f"   {line}".rstrip(), file=out, flush=True)

    def check(ok: bool, text: str) -> bool:
        line = f"checked: {text}" if ok else f"FAILED: {text}"
        say((style.green if ok else style.red)(line), "")
        return bool(ok)

    recipe = Recipe()
    title("Bip-Bop, the kitchen robot, obeys whistles: coffee falls, lights rise")
    pictures = [
        report.picture(whistles.whistle(word, 5).samples, recipe)
        for word in ("coffee", "lights")
    ]
    say(
        *(f"{left} {right}" for left, right in zip(*pictures, strict=True)),
        "low sounds at the bottom, one second from left to right",
    )
    matrix = recipe.matrix(whistles.whistle("coffee", 5).samples)
    say(
        f"16000 samples -> {matrix.shape[0]} MFCCs in {matrix.shape[1]} frames -> {matrix.size} numbers"
    )
    if not check(
        matrix.shape == (13, 51), "a second of sound is 663 numbers for the network"
    ):
        return 1

    title("The network learns from 24 neighbours and is tested on 24 others")
    kitchen = sets.whistle_sets()
    plain, _, _ = fit_spotter(kitchen, SETTINGS, 0)
    say(*report.evaluation(plain, kitchen, style))
    first = accuracy(plain, kitchen.test)
    labels = [kitchen.task.labels(part) for part in (kitchen.train, kitchen.test)]
    if not check(
        not speakers(kitchen.train) & speakers(kitchen.test)
        and first > 0.85
        and first > evaluate.majority(*labels) + 0.3,
        "nobody is on both sides, and the network is far above the most frequent class",
    ):
        return 1

    title("The kitchen is noisy: the same training, then with changed copies")
    loud = noisy(kitchen.test, kitchen.other_noises, (0.0, 0.0), 104)
    robust, _, _ = fit_spotter(kitchen, SETTINGS, 2)
    for name, spotter in (("as recorded", plain), ("with changed copies", robust)):
        say(
            f"trained {name + ':':<21} {percent(accuracy(spotter, kitchen.test))} in a quiet kitchen,"
            f" {percent(accuracy(spotter, loud))} with noise as loud as the whistle"
        )
    if not check(
        accuracy(robust, loud) > accuracy(plain, loud) + 0.2,
        "copies moved in time and mixed with noise make it hold in the noise",
    ):
        return 1

    title("Dona Zuleica sends a WAV file, in stereo and at 44100 Hz")
    with tempfile.TemporaryDirectory() as folder:
        who = whistles.whistler(45)
        sound = whistles.melody(whistles.COMMANDS["coffee"], 1.0, 1.0, who.overtones)
        stretched = np.interp(
            np.arange(0, sound.shape[0], RATE / 44100), np.arange(len(sound)), sound
        )
        path = wav.write(
            Path(folder) / "zuleica.wav", 44100, np.stack([stretched, stretched], 1) / 3
        )
        heard = inputs.load(str(path))
    found = robust.probabilities(inputs.one_second(heard)[0])
    classes = robust.task.classes
    say(*heard.remarks, *report.bars(classes, found, style, 3))
    if not check(
        classes[int(found.argmax())] == "coffee",
        "the file was converted, and Bip-Bop makes coffee",
    ):
        return 1

    title("Uncle Juca plays a trombone, which nobody taught Bip-Bop")
    trombones = [whistles.whistle("trombone", person) for person in range(32, 56)]
    counts = np.bincount(robust.predict(trombones), minlength=len(classes))
    say(", ".join(f"{n} {c}" for c, n in zip(classes, counts, strict=True) if n))
    say("'unknown' was learned from a doorbell, a kettle, an owl and a parrot.")
    if not check(
        counts[classes.index(UNKNOWN)] > 0 and counts.sum() == 24,
        "some are known to be unknown, and any other answer above is a mistake",
    ):
        return 1

    title("Bip-Bop listens without stopping")
    said = ["lights", "kettle", "coffee", "parrot", "music", "stop"]
    pause = np.zeros(RATE)
    pieces, truth = [pause], []
    for word in said:
        if word in classes:
            truth.append((sum(p.shape[0] for p in pieces) / RATE + 0.5, word))
        pieces += [whistles.whistle(word, 50).samples, pause]
    announced = []
    for moment in streams.listen(
        robust, streams.chunks(np.concatenate(pieces)), delay=0.0
    ):
        if moment.command:
            announced.append((moment.time, moment.command))
            say(moment_line(moment, classes, style))
    result = streams.score(truth, announced)
    say(
        f"said: {', '.join(said)}",
        f"{result.right} commands right, {result.wrong} wrong, {result.missed} missed, {result.false} invented",
    )
    if not check(result.right >= 3, "most of the four commands were heard in time"):
        return 1

    title("People: recordings of Speech Commands")
    absent = speech.missing()
    if absent:
        skipped += 1
        say("Skipped.", speech.fetch_hint(absent), "")
    else:
        people = sets.speech_sets(limit=120)
        spotter, _, _ = fit_spotter(people, SETTINGS, 0)
        say(*report.evaluation(spotter, people, style))
        say("This is a small part of the recordings: the README has all of them.")
        learned, real = (people.task.labels(p) for p in (people.train, people.test))
        right = spotter.predict(people.test) == real
        low, _ = evaluate.speaker_interval(people.test, right)
        if not check(
            low > evaluate.majority(learned, real),
            "even the low end of the interval is above always giving the most frequent answer",
        ):
            return 1

    ending = f"All {scene - skipped} scenes that ran passed"
    ending += f"; {skipped} skipped." if skipped else "."
    print(style.bold(ending), file=out)
    return 0
