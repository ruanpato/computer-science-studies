"""Part-of-speech tagging of Portuguese with a hidden Markov model.

- corpus: tagged sentences from CoNLL-U files and from the sample text;
- text: a typed sentence split into words, with the contractions undone as in the corpus;
- smoothing: counts with a prior, the one estimate used for transitions, words and suffixes;
- lexicon: the probability of each tag given a word, and for unknown words given its shape and its suffix;
- tagger: the most-frequent-tag baseline and the bigram and trigram hidden Markov models, decoded by the
  Viterbi of self-study/bayesian-and-stochastic/hidden-markov-models;
- evaluate: accuracy on known and unknown words, the confusion matrix and the comparisons;
- cli and demo: the terminal interface.

OpenBLAS, which NumPy calls, uses one thread unless the variable is already set: the matrices here are small.
"""

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
