**English** · [Português](README.pt-BR.md)

# Bayesian statistics and stochastic processes

Studies of Bayesian inference and random processes. Each folder below is a work of its own, with its README,
its `work.toml` and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [beta-binomial](beta-binomial/README.md) | a Beta prior updated by binomial data, its credible intervals beside the Wald, Wilson and Clopper-Pearson confidence intervals, their coverage for small samples, and the posterior predictive | `python` |
| [ab-testing](ab-testing/README.md) | two Beta posteriors compared: the probability that one variant is better by draws, by quadrature and by an exact sum, the expected loss of each choice, the two-proportion z test on the same counts, the effect of the prior, and repeated looks with the false alarms of both approaches and the calibration of the posterior; compared with SciPy | `python` |
| [markov-chains](markov-chains/README.md) | finite Markov chains with their stationary distribution by linear solve, by power iteration and by a long run, PageRank alone and added to BM25, the gambler's ruin and absorbing chains, returns of random walks to the origin, and Poisson processes, each simulation within a tolerance of its exact result; compared with SciPy | `python` |
| [mcmc](mcmc/README.md) | random-walk Metropolis-Hastings with a tuned step, Gibbs sampling and Hamiltonian Monte Carlo, with traces, autocorrelation, effective sample size and R-hat, on posteriors with an exact answer; detailed balance checked on a few states; compared with PyMC and ArviZ, whose summaries are saved | `python` |
| [hidden-markov-models](hidden-markov-models/README.md) | forward and backward with scaling and with logarithms, Viterbi with its trellis drawn step by step, posterior decoding and Baum-Welch with restarts, on the weather guessed from a cat, a loaded die and a coffee machine; compared with the enumeration of every path and with NLTK | `python` |

The ideas are explained in [Bayesian updating of a proportion](../notes/bayesian-updating.md),
[Bayesian A/B testing](../notes/bayesian-ab-testing.md),
[Markov chains and random walks](../notes/markov-chains.md),
[Markov chain Monte Carlo](../notes/markov-chain-monte-carlo.md) and
[Hidden Markov models](../notes/hidden-markov-models.md), and the references are in the
[self-study references](../../docs/references/self-study.md).
