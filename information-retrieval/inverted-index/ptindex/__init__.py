"""Text analysis for Portuguese and a positional inverted index.

analysis  text -> terms with positions: text (tokens), stopwords, rslp (stemmer), accents folded
index     IndexBuilder and Index: posting lists of (document, frequency) and positions, kept encoded
codes     variable-byte and Elias gamma codes for the gaps
storage   the index as a folder of files, with a manifest
query     words and phrases answered from the positions, and the linear scan they are checked against
"""
