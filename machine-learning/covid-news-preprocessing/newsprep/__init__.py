"""Preprocessing of the CBC news collection about COVID-19: tokens, stopwords and lemmas.

- text: normalisation and the tokenizer;
- stopwords: the English stopword list of scikit-learn and the clitics;
- lexicon: WordNet 3.0, its morphy algorithm and the lemmatiser that picks a part of speech;
- collection: the CSV file, its malformed rows and duplicates, and its description;
- pipeline: the five steps from a text to its lemmas, and the vocabulary after each step;
- output: the processed collection on disk, for the topic extraction;
- paths: where the fetched files are, and their SHA-256;
- cli, demo and terminal: the terminal interface.
"""
