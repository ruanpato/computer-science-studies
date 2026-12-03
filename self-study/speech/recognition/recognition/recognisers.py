"""Vosk and Whisper behind one interface: the same audio in, the same transcript out.

Vosk is the Kaldi decoder: a small neural acoustic model gives the sounds, and a search through a graph built
from a pronunciation dictionary and a language model gives the words. Whisper is an encoder-decoder
transformer that writes text token by token; here it runs on whisper.cpp, through pywhispercpp.

Both models are read from data/. Loading the model and recognising are timed apart.
"""

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from recognition import data
from recognition.audio import RATE, Audio

LANGUAGE = "pt"
VOSK_BLOCK = 4000  # samples per call, a quarter of a second


class MissingLibrary(ValueError):
    """The package of a recogniser is not installed; the message says which."""


@dataclass(frozen=True)
class Segment:
    start: float  # seconds
    end: float
    text: str


@dataclass(frozen=True)
class Transcript:
    recogniser: str
    segments: tuple[Segment, ...]
    audio_seconds: float
    seconds: float  # the time recognition took, without loading the model

    @property
    def text(self) -> str:
        return " ".join(segment.text for segment in self.segments if segment.text)

    @property
    def real_time_factor(self) -> float:
        return self.seconds / self.audio_seconds

    def as_dict(self) -> dict:
        return {
            "recogniser": self.recogniser,
            "text": self.text,
            "audio_seconds": round(self.audio_seconds, 3),
            "seconds": round(self.seconds, 3),
            "segments": [
                {"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text}
                for s in self.segments
            ],
        }


class Recogniser(Protocol):
    name: str
    threads: int
    load_seconds: float

    def transcribe(self, heard: Audio) -> Transcript: ...


class Vosk:
    """Decodes on one thread.

    Kaldi adds a little random noise to the samples before the features (dithering), so the same recording heard
    twice may give another word. A process that hears the same recordings in the same order repeats its
    transcripts.
    """

    threads = 1

    def __init__(self, folder: Path, name: str = data.VOSK) -> None:
        try:
            import vosk
        except ImportError as error:
            raise MissingLibrary("vosk is not installed: pip install vosk") from error
        self.name = name
        self._library = vosk
        vosk.SetLogLevel(-1)
        start = time.perf_counter()
        self._model = vosk.Model(str(folder))
        self.load_seconds = time.perf_counter() - start

    def transcribe(self, heard: Audio) -> Transcript:
        start = time.perf_counter()
        decoder = self._library.KaldiRecognizer(self._model, RATE)
        decoder.SetWords(True)
        results = []
        for first in range(0, heard.samples.size, VOSK_BLOCK):
            block = heard.samples[first : first + VOSK_BLOCK]
            if decoder.AcceptWaveform(block.astype("<i2").tobytes()):
                results.append(json.loads(decoder.Result()))
        results.append(json.loads(decoder.FinalResult()))
        seconds = time.perf_counter() - start
        segments = tuple(
            Segment(r["result"][0]["start"], r["result"][-1]["end"], r["text"])
            for r in results
            if r.get("result")
        )
        return Transcript(self.name, segments, heard.seconds, seconds)


class Whisper:
    """Decodes in Portuguese, without carrying text from one recording to the next.

    The decoding is greedy; whisper.cpp repeats a window with sampling when its text repeats itself or is improbable.
    """

    def __init__(self, path: Path, name: str, threads: int = 4) -> None:
        try:
            from pywhispercpp.model import Model
        except ImportError as error:
            raise MissingLibrary(
                "pywhispercpp is not installed: pip install pywhispercpp"
            ) from error
        self.name = name
        self.threads = threads
        start = time.perf_counter()
        self._model = Model(
            str(path),
            redirect_whispercpp_logs_to=None,
            n_threads=threads,
            language=LANGUAGE,
            no_context=True,
            print_progress=False,
            print_realtime=False,
        )
        self.load_seconds = time.perf_counter() - start

    def transcribe(self, heard: Audio) -> Transcript:
        start = time.perf_counter()
        found = self._model.transcribe(heard.floats)
        seconds = time.perf_counter() - start
        segments = tuple(
            Segment(s.t0 / 100, s.t1 / 100, " ".join(s.text.split())) for s in found
        )
        return Transcript(self.name, segments, heard.seconds, seconds)


def load(name: str, threads: int = 4) -> Recogniser:
    """The recogniser of data.MODELS with that name; threads is for Whisper."""
    if name not in data.MODELS:
        raise data.DataError(
            f"no recogniser {name!r}; the names are {', '.join(data.MODELS)}"
        )
    path = data.require(data.MODELS[name])
    if name == data.VOSK:
        return Vosk(data.vosk_folder(path, data.BUILD / "models"), name)
    return Whisper(path, name, threads)
