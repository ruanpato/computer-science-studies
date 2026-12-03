"""The comparison of the voices: speed, the check of each file, and how much of it two recognisers understand.

The error rate of a recogniser is a measure of the pair: it has mistakes of its own, so a voice with 10% is not
10% wrong, and only the voices heard by the same recogniser can be compared. It says whether the words can be
understood, and nothing about whether the voice sounds like a person; that is what synthesis.listening is for.
"""

from collections.abc import Callable, Sequence
from pathlib import Path

import numpy as np

from synthesis import batch, check, data, engines, phones
from synthesis.siblings import audio, evaluate, normalise, wer

MARGIN = 0.3  # seconds of silence before and after, the same for all: some voices start on the first sample


def padded(speech: engines.Speech) -> audio.Audio:
    """The speech as the recognisers receive it: the common format, at one peak level, between two silences."""
    peak = float(np.max(np.abs(speech.samples))) or 1.0
    margin = round(MARGIN * speech.rate)
    return audio.convert(np.pad(0.5 * speech.samples / peak, margin), speech.rate)


def run(
    names: Sequence[str],
    recognisers: Sequence,
    folder: Path | None = None,
    progress: Callable[[str], None] = lambda text: None,
) -> dict:
    """What each tool wrote and what each recogniser heard in it, as a dictionary for a JSON file."""
    results = {"machine": evaluate.machine(), "engines": []}
    for name in names:
        progress(name)
        made, heard = batch.read((folder or data.VOICES) / name)
        results.setdefault("references", made["sentences"])
        if made["sentences"] != results["references"]:
            raise data.DataError(f"{name} said other sentences: run its script again")
        checks = [
            check.inspect(speech, text)
            for speech, text in zip(heard, made["sentences"], strict=True)
        ]
        sounds = [padded(speech) for speech in heard]
        results["engines"].append(
            {
                **{k: made[k] for k in ("engine", "threads", "load_seconds", "repeat")},
                "seconds": made["seconds"],
                "audio_seconds": [round(speech.seconds, 3) for speech in heard],
                "problems": [list(found.problems) for found in checks],
                "transcripts": {
                    recogniser.name: [recogniser.transcribe(s).text for s in sounds]
                    for recogniser in recognisers
                },
            }
        )
    return results


def recogniser_names(results: dict) -> list[str]:
    return list(results["engines"][0]["transcripts"]) if results["engines"] else []


def scores(results: dict, recogniser: str, level: str) -> list[evaluate.Score]:
    """One score per engine, as if each were a recogniser that heard the same sentences."""
    return evaluate.score(
        {
            "references": results["references"],
            "runs": [
                {
                    "recogniser": found["engine"],
                    "transcripts": found["transcripts"][recogniser],
                }
                for found in results["engines"]
            ],
        },
        level,
    )


def phone_steps(text: str) -> list[wer.Step]:
    """The phones of the rules aligned with those of eSpeak NG, which reads the same text with the numbers spelled."""
    ours = [s for word in phones.transcribe(text) for s in phones.broad(word.symbols)]
    return wer.align(engines.espeak_phones(normalise.spell_numbers(text)), ours)
