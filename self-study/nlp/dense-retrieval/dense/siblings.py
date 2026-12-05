"""Puts the works this one builds on at the front of the path, so that their packages can be imported: ptindex (the inverted
index), retrieval (BM25, the queries and the metrics), ngram (the
sentence splitter), wordvec (the word vectors), clusters (k-means) and transformer
(attention and the generation of text)."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
WORKS = [
    ROOT / "information-retrieval" / "inverted-index",
    ROOT / "information-retrieval" / "retrieval-models",
    ROOT / "self-study" / "nlp" / "ngram-models",
    ROOT / "self-study" / "nlp" / "word-embeddings",
    ROOT / "self-study" / "nlp" / "transformer",
    ROOT / "self-study" / "machine-learning" / "clustering-and-mixtures",
]

for work in WORKS:
    if str(work) not in sys.path:
        sys.path.insert(0, str(work))
