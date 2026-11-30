"""N-gram language models written with the standard library and NumPy.

- text: sentence splitting, tokenisation and the CoNLL-U reader;
- counts: the vocabulary and the n-gram counts, with the boundary markers <s> and </s>;
- models: maximum likelihood, add-k and Laplace, and Kneser-Ney, interpolated or as a backoff;
- evaluate: the split of the corpus, perplexity, the choice of k and d, and the comparison table;
- generate: sentences sampled with a seed and the most likely next words;
- cli and demo: the terminal interface.
"""
