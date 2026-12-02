"""Hidden Markov models written with NumPy: likelihood, decoding and learning.

- model: the initial, transition and emission probabilities, their checks, files and samples;
- inference: forward and backward, with scaling and with logarithms, and the posteriors;
- decoding: Viterbi and posterior decoding;
- learning: Baum-Welch, its history, restarts, and the comparison with a known model;
- brute_force: the same quantities by enumerating every path, the reference for short sequences;
- render, cli and demo: the tables, the trellis and the terminal interface; plots: the charts.

The functions of inference and decoding take arrays, not a Model: the probability of each observation in each
state at each position, so another program can bring its own emission model. A part-of-speech tagger does
that with words it has never seen.
"""

from hmm.decoding import posterior_decoding, viterbi
from hmm.inference import (
    backward_log,
    backward_scaled,
    forward_log,
    forward_scaled,
    posteriors,
)
from hmm.learning import baum_welch, best_of_restarts
from hmm.model import Model, load_model

__all__ = [
    "Model",
    "backward_log",
    "backward_scaled",
    "baum_welch",
    "best_of_restarts",
    "forward_log",
    "forward_scaled",
    "load_model",
    "posterior_decoding",
    "posteriors",
    "viterbi",
]
