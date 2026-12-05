"""Search by meaning, beside the search by words, and a small model that answers from what was found.

- passages: the collections, with the passages and their inverted index;
- tokens, vectors: the subwords of a published model, and the two ways of turning a text into a vector;
- search, fusion: the closest passages, exactly or approximately, and the two kinds of scores together;
- weights, qwen: a language model of half a billion parameters, read and run here;
- answers: the question, the passages found and the answer that cites them;
- experiment, cli, demo: the measures and the terminal interface.
"""

from dense import siblings  # noqa: F401  (puts the other works on the path)
