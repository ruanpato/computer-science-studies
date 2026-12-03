"""The Portuguese model of Coqui TTS, in ONNX, says the sentences: python scripts/coqui_onnx.py"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from synthesis import batch

if __name__ == "__main__":
    raise SystemExit(batch.script("coqui-onnx"))
