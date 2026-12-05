"""The transformer of self-study/nlp/transformer, which is in another folder of this repository."""

import sys
from pathlib import Path

FOLDER = Path(__file__).resolve().parents[2] / "transformer"
if str(FOLDER) not in sys.path:
    sys.path.insert(0, str(FOLDER))
