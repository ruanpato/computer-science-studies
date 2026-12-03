"""The voice of the operating system says the sentences, through pyttsx3: python scripts/pyttsx3_voice.py"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from synthesis import batch

if __name__ == "__main__":
    raise SystemExit(batch.script("pyttsx3"))
