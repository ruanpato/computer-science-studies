"""A small decoder-only transformer, from the formula of attention to generated text.

- attention: scaled dot-product and multi-head attention in NumPy;
- model: the transformer in PyTorch, with its own attention, layer normalisation and cache;
- training, generation: the loop, and the text drawn with temperature and top-k;
- tokens: characters, or the subwords of self-study/nlp/bpe-tokenizer;
- evaluation: perplexity and bits per character, beside the models of self-study/nlp/ngram-models;
- village, corpora: the texts;
- storage: a model in a file.
"""

from transformer.generation import generate
from transformer.model import Config, Transformer, next_token_loss
from transformer.training import Run, Settings, fit

__all__ = [
    "Config",
    "Run",
    "Settings",
    "Transformer",
    "fit",
    "generate",
    "next_token_loss",
]
