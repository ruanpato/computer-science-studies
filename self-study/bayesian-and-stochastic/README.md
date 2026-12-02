**English** · [Português](README.pt-BR.md)

# Bayesian statistics and stochastic processes

Studies of Bayesian inference and random processes. Each folder below is a work of its own, with its README,
its `work.toml` and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [beta-binomial](beta-binomial/README.md) | a Beta prior updated by binomial data, its credible intervals beside the Wald, Wilson and Clopper-Pearson confidence intervals, their coverage for small samples, and the posterior predictive | `python` |
| [hidden-markov-models](hidden-markov-models/README.md) | forward and backward with scaling and with logarithms, Viterbi with its trellis drawn step by step, posterior decoding and Baum-Welch with restarts, on the weather guessed from a cat, a loaded die and a coffee machine; compared with the enumeration of every path and with NLTK | `python` |

The ideas are explained in [Bayesian updating of a proportion](../notes/bayesian-updating.md) and
[Hidden Markov models](../notes/hidden-markov-models.md), and the references are in the
[self-study references](../../docs/references/self-study.md).
