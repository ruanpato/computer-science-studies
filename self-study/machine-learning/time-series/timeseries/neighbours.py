"""Puts the works this one builds on at the front of the path: the linear regression of this area and the linear
algebra that it needs."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
WORKS = [
    ROOT / "self-study" / "machine-learning" / "linear-regression",
    ROOT / "mathematics-for-computing" / "linear-algebra",
]

for work in WORKS:
    if str(work) not in sys.path:
        sys.path.insert(0, str(work))
