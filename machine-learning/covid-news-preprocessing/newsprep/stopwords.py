"""The English stopword list: the 318 words of scikit-learn, and the clitics that the tokenizer splits off.

scikit-learn ships its list in sklearn.feature_extraction.text.ENGLISH_STOP_WORDS, so nothing is downloaded.
It is a list for information retrieval: besides function words ("the", "of", "would") it has some content
words ("fire", "bill", "system", "interest") and common verbs ("call", "give", "go", "keep", "move", "take");
those words disappear from the processed text too, also when they are the lemma of another word ("went" ->
"go"), and the vocabulary statistics show how many tokens the list removes.
"""

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

CLITIC_STOPWORDS = frozenset({"n't", "'s", "'re", "'ve", "'ll", "'d", "'m"})

STOPWORDS = frozenset(ENGLISH_STOP_WORDS) | CLITIC_STOPWORDS


def is_stopword(token: str, stopwords: frozenset[str] = STOPWORDS) -> bool:
    """A token that the pipeline removes: one of the stopwords, compared in lower case, or a single letter."""
    return len(token) < 2 or token.lower() in stopwords
