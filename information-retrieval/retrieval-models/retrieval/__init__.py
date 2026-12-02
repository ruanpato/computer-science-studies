"""Retrieval models on the index of information-retrieval/inverted-index, and how well they do.

boolean     queries with AND, OR and NOT: which documents match
models      TF-IDF with cosine similarity and BM25: in which order
metrics     precision, recall, average precision, nDCG and what to do with documents nobody judged
experiment  the models on every query of a collection, compared
charts      the curves and the sweep as SVG files
search      a prompt with ranked results and the matches marked
"""
