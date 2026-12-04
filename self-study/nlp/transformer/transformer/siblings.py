"""Puts the works this one builds on at the front of the path, so that their packages can be imported: bpe (the subword
tokenizer) and ngram (the language models of the comparison)."""

import sys
from pathlib import Path

NLP = Path(__file__).resolve().parents[2]

for work in (NLP / "bpe-tokenizer", NLP / "ngram-models"):
    if str(work) not in sys.path:
        sys.path.insert(0, str(work))
