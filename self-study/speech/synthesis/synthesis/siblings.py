"""The packages of the neighbouring works: `speech_signal`, with the signals, and `recognition`, which listens."""

import sys
from pathlib import Path

_SPEECH = Path(__file__).resolve().parents[2]
for _folder in ("signal-processing", "recognition"):
    if str(_SPEECH / _folder) not in sys.path:
        sys.path.insert(0, str(_SPEECH / _folder))

from recognition import audio, evaluate, normalise, recognisers, wer
from recognition import data as recogniser_data
from recognition import terminal as recogniser_terminal
from speech_signal import spectral, synth, wav
from speech_signal import terminal as signal_terminal

__all__ = [
    "audio",
    "evaluate",
    "normalise",
    "recogniser_data",
    "recogniser_terminal",
    "recognisers",
    "signal_terminal",
    "spectral",
    "synth",
    "wav",
    "wer",
]
