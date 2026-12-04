"""The packages of the neighbouring works: `speech_signal` gives the MFCCs, `recognition` converts WAV files, and
`neuralnet` is the neural network written from scratch."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
for _folder in (
    "self-study/speech/signal-processing",
    "self-study/speech/recognition",
    "artificial-intelligence/neural-networks",
):
    if str(ROOT / _folder) not in sys.path:
        sys.path.insert(0, str(ROOT / _folder))

import neuralnet
from recognition import audio
from recognition.terminal import Style, percent, table
from speech_signal import features, synth, wav

__all__ = [
    "ROOT",
    "Style",
    "audio",
    "features",
    "neuralnet",
    "percent",
    "synth",
    "table",
    "wav",
]
