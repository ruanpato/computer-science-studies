"""A voice and a recogniser made up for the tests."""

import numpy as np

from synthesis.engines import Speech
from synthesis.siblings import recognisers

TEXTS = ["O pato pediu um café.", "Faltou luz."]


def tone(seconds: float, level: float = 0.3, rate: int = 16_000) -> Speech:
    t = np.arange(round(seconds * rate)) / rate
    return Speech(level * np.sin(2 * np.pi * 300 * t), rate)


class Whistle:
    """A voice that whistles 80 ms for each character."""

    name, threads, load_seconds = "whistle", 1, 0.0

    def synthesise(self, text: str) -> Speech:
        return tone(0.08 * len(text))


class Parrot:
    """A recogniser that writes the same words whatever it hears."""

    name, threads, load_seconds = "parrot", 1, 0.0

    def __init__(self, text: str) -> None:
        self.text, self.heard = text, []

    def transcribe(self, sound) -> recognisers.Transcript:
        self.heard.append(sound)
        whole = recognisers.Segment(0.0, sound.seconds, self.text)
        return recognisers.Transcript(self.name, (whole,), sound.seconds, 0.1)
