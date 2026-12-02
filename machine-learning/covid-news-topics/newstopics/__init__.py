"""Topics of the CBC news collection about COVID-19, from the lemmas written by newsprep.

- documents: the processed collection on disk, and the fields the topics read;
- phrases: bigrams found by normalised pointwise mutual information and joined into one token;
- dictionary: the vocabulary, its document-frequency limits and the document-word matrix;
- gibbs: latent Dirichlet allocation by collapsed Gibbs sampling;
- coherence: the NPMI coherence of the words of a topic over sliding windows, and UMass over documents;
- model: what a fitted model says, the topics in order of documents, and its files on disk;
- choice: the number of topics with the highest coherence over several seeds;
- others: NMF and the variational LDA of scikit-learn, and the match between two models;
- labels: the labels written by hand, tied to the words they were written for;
- topicmap: the map of the topics, one HTML file without scripts of others;
- synthetic: invented documents about two subjects, and documents drawn from known topics;
- cli, demo and terminal: the terminal interface.
"""

import os
from pathlib import Path

# numba keeps the compiled sampler in build/, which Git ignores, instead of __pycache__.
os.environ.setdefault(
    "NUMBA_CACHE_DIR", str(Path(__file__).resolve().parent.parent / "build" / "numba")
)
