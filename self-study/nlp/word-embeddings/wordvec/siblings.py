"""Puts the works this one builds on at the front of the path, so that their packages can be imported: ngram (the
sentence splitter and the tokeniser) and clusters (the principal component analysis)."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
WORKS = [
    ROOT / "self-study" / "nlp" / "ngram-models",
    ROOT / "self-study" / "machine-learning" / "clustering-and-mixtures",
]

for work in WORKS:
    if str(work) not in sys.path:
        sys.path.insert(0, str(work))
