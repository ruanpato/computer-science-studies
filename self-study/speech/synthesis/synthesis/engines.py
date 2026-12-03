"""The voices behind one interface: text in, samples and their rate out.

Every engine receives the same text, as it is written. What each one does with digits and symbols is part of what
is compared: eSpeak NG reads them by its own rules inside Piper and pyttsx3, and the model of Coqui knows only
letters, so it receives the numbers spelled out by the normaliser of speech recognition.

gTTS is not here: it needs the network, and scripts/gtts_voice.py runs it outside the container.
"""

import sys
import tempfile
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

import numpy as np

from synthesis import data, formants, phones
from synthesis.siblings import normalise, wav

SEED = 121
LANGUAGE = "pt-br"


class MissingEngine(ValueError):
    """The package of an engine, or the system voice behind it, is not installed; the message says which."""


@dataclass(frozen=True)
class Speech:
    samples: np.ndarray  # mono, in [-1, 1]
    rate: int

    @property
    def seconds(self) -> float:
        return self.samples.shape[0] / self.rate


class Engine(Protocol):
    name: str
    threads: int
    load_seconds: float

    def synthesise(self, text: str) -> Speech: ...


class BipBop:
    """The formant synthesiser of this work."""

    name = "bip-bop"
    threads = 1
    load_seconds = 0.0

    def synthesise(self, text: str) -> Speech:
        return Speech(formants.synthesise(phones.transcribe(text)), formants.RATE)


def _session(path: Path, threads: int):
    """A model in ONNX Runtime, on the processor, with a fixed seed for the noise it draws."""
    try:
        import onnxruntime
    except ImportError as error:
        raise MissingEngine("onnxruntime is not installed") from error
    onnxruntime.set_seed(SEED)
    options = onnxruntime.SessionOptions()
    options.intra_op_num_threads = threads
    options.log_severity_level = 3
    return onnxruntime.InferenceSession(
        str(path), sess_options=options, providers=["CPUExecutionProvider"]
    )


class Piper:
    """A Brazilian voice of Piper; eSpeak NG, inside the package, turns the text into phonemes."""

    name = "piper"

    def __init__(self, threads: int = 4) -> None:
        try:
            from piper import PiperVoice
            from piper.config import PiperConfig
        except ImportError as error:
            raise MissingEngine(
                "Piper is not installed: pip install piper-tts"
            ) from error
        import json

        model, settings = data.require(data.PIPER)
        self.threads = threads
        start = time.perf_counter()
        self._voice = PiperVoice(
            session=_session(model, threads),
            config=PiperConfig.from_dict(
                json.loads(settings.read_text(encoding="utf-8"))
            ),
        )
        self.load_seconds = time.perf_counter() - start

    def synthesise(self, text: str) -> Speech:
        chunks = list(self._voice.synthesize(text))
        samples = [chunk.audio_float_array for chunk in chunks] or [np.zeros(0)]
        return Speech(np.concatenate(samples), self._voice.config.sample_rate)


class Coqui:
    """The Portuguese model of Coqui TTS converted to ONNX, without the library of Coqui.

    The model reads letters, not phonemes. `letters` does what the library does before it: the numbers spelled
    out, lower case, and a blank symbol before, between and after the letters.
    """

    name = "coqui-onnx"
    rate = 22_050
    scales = (0.3, 1.0, 0.3)  # noise, length and noise of the durations, of its config

    def __init__(self, threads: int = 4) -> None:
        model, tokens = data.require(data.COQUI)
        self.threads = threads
        start = time.perf_counter()
        self.table = read_tokens(tokens.read_text(encoding="utf-8"))
        self._session = _session(model, threads)
        self.load_seconds = time.perf_counter() - start

    def synthesise(self, text: str) -> Speech:
        ids = np.array([letters(text, self.table)], dtype=np.int64)
        found = self._session.run(
            None,
            {
                "input": ids,
                "input_lengths": np.array([ids.shape[1]], dtype=np.int64),
                "scales": np.array(self.scales, dtype=np.float32),
                "sid": np.zeros(1, dtype=np.int64),
                "langid": np.zeros(1, dtype=np.int64),
            },
        )[0]
        return Speech(np.clip(found.reshape(-1), -1.0, 1.0), self.rate)


def read_tokens(text: str) -> dict[str, int]:
    """The number of each symbol, from lines such as "a 4"; the symbol may be a space."""
    pairs = (line.rsplit(" ", 1) for line in text.splitlines() if line)
    return {symbol: int(number) for symbol, number in pairs}


def letters(text: str, table: dict[str, int]) -> list[int]:
    """The symbols of a text between blanks; a character that the model does not know is skipped."""
    spelled = normalise.spell_numbers(text).lower().replace("-", " ")
    blank = table["<BLNK>"]
    ids = [blank]
    for character in " ".join(spelled.split()):
        if character in table:
            ids += [table[character], blank]
    return ids


class Pyttsx3:
    """The voice of the operating system, through pyttsx3: eSpeak NG on Linux, SAPI 5 on Windows."""

    name = "pyttsx3"
    threads = 1

    def __init__(self) -> None:
        start = time.perf_counter()
        try:
            import pyttsx3

            self._engine = pyttsx3.init()
        except (ImportError, OSError, RuntimeError, KeyError) as error:
            raise MissingEngine(
                f"pyttsx3 has no voice to use here ({error}); on Linux it needs eSpeak NG"
            ) from error
        voices = self._engine.getProperty("voices")
        matching = [voice for voice in voices if speaks_portuguese(voice)]
        if not matching:
            raise MissingEngine("the system has no Brazilian Portuguese voice")
        # runAndWait may return while eSpeak NG still writes; the drivers of the other systems have no such call.
        driver = sys.modules.get("pyttsx3.drivers._espeak")
        self._finish = driver.Synchronize if driver else lambda: None
        self.voice = matching[0].name
        self._engine.setProperty("voice", matching[0].id)
        self.load_seconds = time.perf_counter() - start

    def synthesise(self, text: str) -> Speech:
        import contextlib
        import io

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "speech.wav"
            with contextlib.redirect_stdout(
                io.StringIO()
            ):  # the driver prints the name
                self._engine.save_to_file(text, str(path))
                self._engine.runAndWait()
                self._finish()
            if not path.is_file():
                raise MissingEngine("pyttsx3 wrote no file")
            found = wav.read(path)
        return Speech(
            found.samples.reshape(found.samples.shape[0], -1).mean(1), found.rate
        )


def speaks_portuguese(voice) -> bool:
    """Drivers name languages in different ways: "pt-br", b"\\x05pt-br" or "pt_BR"; Windows writes it in the name."""
    words = [str(language) for language in voice.languages or []]
    text = " ".join([*words, str(voice.id), str(voice.name)]).lower().replace("_", "-")
    return LANGUAGE in text or "brazil" in text


ENGINES: dict[str, Callable[[int], Engine]] = {
    "bip-bop": lambda threads: BipBop(),
    "pyttsx3": lambda threads: Pyttsx3(),
    "coqui-onnx": Coqui,
    "piper": Piper,
}
GTTS = "gtts"
NAMES = (*ENGINES, GTTS)


def load(name: str, threads: int = 4) -> Engine:
    if name not in ENGINES:
        raise data.DataError(
            f"no engine {name!r} here; the engines are {', '.join(ENGINES)}"
        )
    return ENGINES[name](threads)


def espeak_phones(text: str) -> list[str]:
    """The phones of eSpeak NG, which Piper brings inside, in the inventory of synthesis.phones.

    A process must start eSpeak NG only once: after a second start it may give wrong phones or crash. PiperVoice keeps
    one for every voice, so the phones are asked of a voice that has no model and never speaks.
    """
    try:
        from piper import PiperVoice
        from piper.config import PhonemeType, PiperConfig
    except ImportError as error:
        raise MissingEngine(
            "eSpeak NG comes with Piper: pip install piper-tts"
        ) from error
    config = PiperConfig(
        num_symbols=0,
        num_speakers=1,
        sample_rate=0,
        espeak_voice=LANGUAGE,
        phoneme_id_map={},
        phoneme_type=PhonemeType.ESPEAK,
    )
    found = PiperVoice(session=None, config=config).phonemize(text)
    words = phones.espeak([symbol for one in found for symbol in [*one, " "]])
    return [phone for word in words for phone in word]
