"""A scripted session: the word error rate and the normalisation on invented transcripts, then the recognisers
on silence, on a kettle and on recordings of FLEURS, when the models and the recordings are in data/.

It stops with exit status 1 at the first check that fails.
"""

import json
import math
from typing import TextIO

import numpy as np

from recognition import audio, data, evaluate, normalise, recognisers, report, wer
from recognition.siblings import synth
from recognition.terminal import Style

INVENTED = data.WORK / "samples" / "invented.json"
SENTENCES = 5


def play(out: TextIO, style: Style) -> int:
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

    def check(ok: bool, text: str) -> bool:
        line = f"checked: {text}" if ok else f"FAILED: {text}"
        say((style.green if ok else style.red)(line), "")
        return bool(ok)

    title("A capybara delays the bus, and a recogniser gets it almost right")
    steps = wer.align(
        ["a", "capivara", "atrasou", "o", "ônibus"],
        ["capivara", "atrasou", "um", "ônibus", "hoje"],
    )
    found = wer.count(steps)
    say(*wer.show(steps))
    say(f"WER = (S + D + I) / N = (1 + 1 + 1) / 5 = {found.rate:.0%}")
    if not check(
        found == wer.Counts(3, 1, 1, 1) and math.isclose(found.rate, 0.6),
        "three hits, one substitution, one deletion and one insertion over five words",
    ):
        return 1

    title("The parrot spells, the scribe punctuates: eight invented sentences")
    results = json.loads(INVENTED.read_text(encoding="utf-8"))
    say(f"read:   {results['references'][0]}")
    for run in results["runs"]:
        say(f"{run['recogniser'] + ':':<8}{run['transcripts'][0]}")
    say("", *report.levels(results, style))
    rates = [evaluate.score(results, n)[0].total.rate for n in normalise.LEVELS]
    if not check(
        rates == sorted(rates, reverse=True) and rates[0] > 4 * rates[2],
        "each level lowers the rate of the parrot, and most of its first rate was spelling",
    ):
        return 1

    title("The library is silent, and the scribe writes anyway")
    last = evaluate.score(results)[1]
    say(*wer.show(last.steps[-1]))
    if not check(
        last.counts[-1].rate > 1 and last.counts[-1].deletions == 0,
        "every word is there, and the invented ones take the rate of this sentence above 100%",
    ):
        return 1

    title("Nobody speaks to the recognisers: silence, noise and a kettle")
    loaded = []
    try:
        loaded = [recognisers.load(name) for name in data.MODELS]
    except (data.DataError, recognisers.MissingLibrary) as error:
        absent = data.missing(list(data.MODELS.values()))
        skip(data.fetch_hint(absent) if absent else str(error))
    if loaded:
        noise = np.random.default_rng(7).normal(0, 0.02, 3 * audio.RATE)
        sounds = {
            "3 s of silence": audio.convert(np.zeros(3 * audio.RATE), audio.RATE),
            "3 s of noise": audio.convert(noise, audio.RATE),
            "Dona Zuleica's kettle": audio.convert(
                synth.SIGNALS["kettle"].make(), synth.RATE
            ),
        }
        fine = True
        for label, sound in sounds.items():
            say(f"{label}:")
            for recogniser in loaded:
                heard = recogniser.transcribe(sound)
                say(f"  {recogniser.name:<13} {heard.text or '(nothing)'}")
                fine = fine and heard.audio_seconds == sound.seconds
        say("Any word above was written without anybody saying it.")
        if not check(fine, "the three recognisers answered for the three sounds"):
            return 1

    title(f"The first {SENTENCES} sentences of FLEURS, read by people")
    absent = data.missing([*data.MODELS.values(), *data.RECORDINGS])
    if absent or not loaded:
        skip(data.fetch_hint(absent) if absent else "The libraries are not installed.")
    else:
        chosen = data.recordings(SENTENCES)
        results = evaluate.run([r.text for r in chosen], data.load(chosen), loaded)
        say(f"read: {results['references'][0]}")
        for run in results["runs"]:
            say(f"{run['recogniser']}: {run['transcripts'][0]}")
        say("", *report.full(results, normalise.NUMBERS, style))
        say("Five sentences are a sample, not a result: the README has all of them.")
        scores = evaluate.score(results)
        if not check(
            all(all(run["transcripts"]) for run in results["runs"])
            and all(scored.total.rate < 1 for scored in scores),
            "every recogniser wrote something for every sentence, and got words right",
        ):
            return 1

    ending = f"All {scene - skipped} scenes that ran passed"
    ending += f"; {skipped} skipped." if skipped else "."
    print(style.bold(ending), file=out)
    return 0
