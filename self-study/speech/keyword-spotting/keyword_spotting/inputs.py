"""What the commands receive: a WAV file, a whistle, or a recording of the test archive."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from keyword_spotting import speech, whistles
from keyword_spotting.clips import LENGTH, RATE, fit
from keyword_spotting.siblings import audio, wav

SHORTEST = RATE // 10


class InputError(ValueError):
    """An input that cannot be used; the message says what was found and what to give."""


@dataclass(frozen=True)
class Sound:
    label: str
    samples: np.ndarray  # float32, mono, RATE samples per second
    remarks: tuple[str, ...] = ()  # what was found or changed in the file

    @property
    def seconds(self) -> float:
        return self.samples.shape[0] / RATE


def _file(text: str) -> Sound:
    path = Path(text)
    if not path.is_file():
        raise InputError(
            f"{text}: no such file. Give a WAV file, whistle:<word>[:<neighbour>] or speech:<word>[:<n>]"
        )
    try:
        found = wav.read(path)
        samples = audio.convert(found.samples, found.rate).floats
    except (wav.WavError, audio.AudioError) as error:
        raise InputError(
            f"{path.name}: {error}. The input is a WAV file of PCM or IEEE float samples; "
            "another format can be converted with: ffmpeg -i <file> -ac 1 -ar 16000 <file>.wav"
        ) from error
    if samples.shape[0] < SHORTEST:
        raise InputError(
            f"{path.name}: {1000 * samples.shape[0] / RATE:.0f} ms of sound; it needs at least 100 ms"
        )
    channels = "mono" if found.channels == 1 else f"{found.channels} channels"
    remarks = [
        f"{found.rate} Hz, {found.bits} bits, {channels}, {found.duration:.2f} s"
    ]
    if found.channels > 1:
        remarks.append("the channels were averaged")
    if found.rate != RATE:
        remarks.append(f"converted from {found.rate} Hz to {RATE} Hz")
    if found.rate < RATE:
        remarks.append(
            f"nothing above {found.rate // 2} Hz, and the models learned from sounds up to {RATE // 2} Hz"
        )
    if not np.any(samples):
        remarks.append("every sample is zero: is the microphone on?")
    return Sound(path.name, samples, tuple(remarks))


def _number(text: str, what: str) -> int:
    if not text.isdigit():
        raise InputError(f"{text!r} is not the number of a {what}")
    return int(text)


def _whistle(word: str, number: str) -> Sound:
    if word not in whistles.MELODIES:
        raise InputError(
            f"nobody whistles {word!r}; the whistles are {', '.join(whistles.MELODIES)}"
        )
    speaker = _number(number or "40", "neighbour")
    return Sound(
        f"{word}, whistled by neighbour {speaker}",
        whistles.whistle(word, speaker).samples,
    )


def _speech(word: str, number: str) -> Sound:
    chosen = _number(number or "1", "recording")
    archive = speech.read(speech.require(speech.TEST))
    found = [c for c in archive.clips if c.word == word]
    if not 1 <= chosen <= len(found):
        words = ", ".join(sorted({c.word for c in archive.clips}))
        raise InputError(
            f"the test archive has {len(found)} recordings of {word!r}, numbered from 1; its words are {words}"
        )
    clip = found[chosen - 1]
    return Sound(clip.name, clip.samples)


def load(text: str) -> Sound:
    kind, _, rest = text.partition(":")
    if kind in ("whistle", "speech") and rest:
        word, _, number = rest.partition(":")
        return (_whistle if kind == "whistle" else _speech)(word, number)
    return _file(text)


def one_second(sound: Sound) -> tuple[np.ndarray, str | None]:
    """The second that is classified, and a remark when the sound is longer."""
    if sound.samples.shape[0] <= LENGTH:
        return fit(sound.samples), None
    return fit(sound.samples), (
        f"{sound.seconds:.2f} s of sound: its loudest second was taken; 'listen' hears all of it"
    )
