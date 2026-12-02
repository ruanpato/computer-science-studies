"""A byte-pair encoding tokenizer written with the standard library.

- pieces: the text cut into words with their space, numbers, punctuation and blanks, without losing a character;
- train: the merges learned by recounting every pair at each step, or by updating the counts;
- tokenizer: text to ids and ids to text, with special tokens;
- storage: the text format of the merges;
- corpus: the Bosque treebank, the sample text and plain text files;
- evaluate: tokens per word for each vocabulary size, the baselines and the timings;
- reference: the comparison with the saved results of the library tokenizers;
- render: coloured tokens, the steps of the training and the tables;
- cli, demo: the terminal interface.
"""

from bpe.storage import load, save
from bpe.tokenizer import END_OF_TEXT, Tokenizer
from bpe.train import Merge, train, train_naive

__all__ = ["END_OF_TEXT", "Merge", "Tokenizer", "load", "save", "train", "train_naive"]
