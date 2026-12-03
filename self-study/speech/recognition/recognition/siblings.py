"""The WAV reader and the synthetic sounds of ../signal-processing, made importable from its folder."""

import sys
from pathlib import Path

_FOLDER = str(Path(__file__).resolve().parents[2] / "signal-processing")
if _FOLDER not in sys.path:
    sys.path.insert(0, _FOLDER)

from speech_signal import synth, wav

__all__ = ["synth", "wav"]
