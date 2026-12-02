**English** · [Português](README.pt-BR.md)

# Hidden Markov models

The three problems of a hidden Markov model, solved from scratch on models small enough to check by hand: how
likely a sequence is (forward and backward, with scaling and with logarithms), which hidden states explain it
(Viterbi and posterior decoding), and how to learn the model from the sequence alone (Baum-Welch). The weather
is guessed from the office cat, a loaded die from its rolls, and a coffee machine from its noises.

| | |
|---|---|
| Area | [Self-study](../../README.md), Bayesian statistics and stochastic processes |
| Language and tools | Python 3.12 or newer with NumPy; NLTK as the reference of the tests and matplotlib for the charts; ruff; unittest |
| Runs in | `python` |

Python with NumPy keeps each recurrence in one or two lines, as a vector times a matrix.

## What it asks

A study of hidden Markov models, with every algorithm written from scratch.

- represent a model by its initial, transition and emission probabilities;
- compute the forward and backward probabilities without underflow on long sequences;
- decode the most likely path of hidden states with Viterbi;
- learn the probabilities with Baum-Welch and follow the log-likelihood of each iteration;
- show likelihood, decoding and learning on a small model of the weather;
- explain each algorithm with its recurrences in LaTeX and a trellis;
- compare the results with the enumeration of every path on short sequences and with a reference library,
  and check that the log-likelihood of Baum-Welch never decreases.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run self-study/bayesian-and-stochastic/hidden-markov-models test                                 # ruff and the 41 tests
./run self-study/bayesian-and-stochastic/hidden-markov-models run models                           # the three models
./run self-study/bayesian-and-stochastic/hidden-markov-models run likelihood nap box splash        # forward and backward
./run self-study/bayesian-and-stochastic/hidden-markov-models run decode --model coffee            # Viterbi and posteriors
./run self-study/bayesian-and-stochastic/hidden-markov-models run decode --model dice --sample 120 # guesses beside the truth
./run self-study/bayesian-and-stochastic/hidden-markov-models run trellis nap box splash           # Viterbi step by step
./run self-study/bayesian-and-stochastic/hidden-markov-models run learn --model dice --length 2000 # Baum-Welch on a known model
./run self-study/bayesian-and-stochastic/hidden-markov-models run plot                             # two SVG charts in build/plots
./run self-study/bayesian-and-stochastic/hidden-markov-models demo                                 # six scenes, each checked
./run self-study/bayesian-and-stochastic/hidden-markov-models shell                                # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `--model` takes `weather`, `dice`, `coffee` or
a `.json` file like those of [models/](models/weather.json). `--seed` changes the draws, `--no-color` (before
the command) or the `NO_COLOR` variable turns the colours off, and `python -m hmm --help` lists the commands.
On a terminal, `trellis` redraws the picture in place, one step every `--delay` seconds.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer and `pip install numpy`; `pip install nltk` for the comparison tests and `matplotlib` for `plot`; ruff for the format and lint checks | `python3 -m hmm decode`, `python3 -m hmm demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or `uv` | `uv run --no-project --with numpy python -m hmm decode` and `uv run --no-project --with numpy --with nltk --with matplotlib python -m unittest discover -s tests -v` |

The tests and every command of this README ran in the container (Python 3.14.10, NumPy 2.5.5, NLTK 3.10.4,
matplotlib 3.11.2, ruff 0.17.6). Nothing was run natively: the Windows machine of this work has Python only
through `uv`, without NumPy.

### Example

The office has no windows, but it has a cat. Sir Pounce naps by the skylight, hides in a box, or comes in wet
and shakes himself over the printer:

```text
$ ./run self-study/bayesian-and-stochastic/hidden-markov-models run likelihood nap box splash
                 alpha, forward        beta, backward
  t sees           sunny     rainy       sunny     rainy
  1 nap             0.35      0.05       0.056     0.096
  2 box             0.06      0.04        0.18      0.34
  3 splash        0.0064     0.018           1         1

forward, last row added up    0.0244  (ln -3.713172)
forward with scaling          0.0244  (ln -3.713172)
backward, first row           0.0244  (ln -3.713172)
all 8 paths, one by one       0.0244  (ln -3.713172)
```

The last frame of `run trellis nap box splash`, where each node shows the best path that reaches it, and the
best path of all has its nodes in brackets:

```text
         t = 1          t = 2          t = 3
          nap            box           splash
sunny    [0.35]  ==---  0.056   ----- 0.00448
                   \
rainy     0.05      == [0.028]  ===== [0.0084]

Read backwards from the best last node: sunny rainy rainy
```

Captain Quindim rolls a fair die, and the parrot swaps it for a loaded one when nobody is looking. From 2,000
rolls alone, with four random starts, `run learn` ends in $\ln P = -3437.95$, above the $-3443.02$ of the true
model, and finds both dice:

```text
True model:
        initial  |      fair   loaded  |         1        2        3        4        5        6
fair     1.0000  |    0.9000   0.1000  |    0.1667   0.1667   0.1667   0.1667   0.1667   0.1667
loaded   0.0000  |    0.2000   0.8000  |    0.0500   0.0500   0.0500   0.1500   0.2000   0.5000

Learned model, states matched by their emissions:
        initial  |      fair   loaded  |         1        2        3        4        5        6
fair     1.0000  |    0.8765   0.1235  |    0.1621   0.1599   0.1727   0.1914   0.1723   0.1414
loaded   0.0000  |    0.2509   0.7491  |    0.0419   0.0327   0.0477   0.1158   0.1622   0.5998

Largest error: 0.0509 in a transition, 0.0998 in an emission.
```

## Concepts

- **The model.** Hidden states follow a Markov chain, and each one emits a visible symbol:
  $P(o, q) = \pi_{q_1} b_{q_1}(o_1) \prod_{t \ge 2} a_{q_{t-1} q_t} b_{q_t}(o_t)$.
- **Forward and backward.** $`\alpha_t(j) = \big[\sum_i \alpha_{t-1}(i)\, a_{ij}\big] b_j(o_t)`$ adds every way to
  arrive in a state, and $`\beta_t(i) = \sum_j a_{ij}\, b_j(o_{t+1})\, \beta_{t+1}(j)`$ everything that can follow
  it. Both cost $O(N^2 T)$, against the $N^T$ paths of the definition.
- **Scaling and logarithms.** Two ways to keep the products from becoming zero: divide each row by its sum and
  add the logarithms of the sums, or add logarithms with $\ln \sum_i e^{x_i}$.
- **Viterbi.** The same recurrence with a maximum in place of the sum, and the path read backwards:
  $`\delta_t(j) = \max_i \big[\delta_{t-1}(i)\, a_{ij}\big] b_j(o_t)`$.
- **Posterior decoding.** The best state at each position, from $\gamma_t(i) = \alpha_t(i)\beta_t(i)/P(o)$. It
  gets more states right on average, and may give a path that is impossible; the coffee machine shows one.
- **Baum-Welch.** Expected counts under the current model become the next model. The likelihood never goes
  down, and the end point is a local maximum that depends on the start.

The full explanation, with the recurrences, the trellis and every number above worked by hand, is in
[Hidden Markov models](../../notes/hidden-markov-models.md).

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`,
and the 41 tests of `tests/` with unittest, each named after what it shows:

- `test_brute_force.py`: 200 random models of 1 to 4 states and 1 to 6 positions, some with impossible
  transitions or with a probability of ending, against the sum and the maximum over every path: the
  likelihood in three forms, the Viterbi path, the posteriors and the expected transitions; and 5,000 symbols,
  whose probability is zero as a double and has the same logarithm in both forms;
- `test_learning.py`: 40 random starts whose log-likelihood never decreases in 60 iterations, beyond rounding;
  the expected counts against the enumeration; zeros that stay zero; a known model found again;
- `test_reference.py`: the comparison with `nltk.tag.hmm` on the same tables and sequences: $\ln \alpha$,
  $\ln \beta$ and $\ln P$ to $10^{-9}$, the Viterbi path, and the tables after ten iterations of Baum-Welch to
  $10^{-8}$;
- `test_note.py`: every number of the worked examples of the concept note;
- `test_model.py`: what a model accepts and refuses, and the frequencies of a long sample;
- `test_cli.py`: the interface from end to end, the reports against `tests/expected/`, the messages for wrong
  values, the colours, the demo and the charts.

NLTK does not update the initial probabilities in its Baum-Welch, so the comparison turns that off here too
(`update_initial=False`).

```sh
./run self-study/bayesian-and-stochastic/hidden-markov-models test
```

## Limitations

- The emissions of `Model` are tables over a finite set of symbols. For continuous observations, or words never
  seen, `forward_scaled`, `posteriors` and `viterbi` take the probabilities $b_i(o_t)$ from outside, but
  Baum-Welch only learns tables.
- Baum-Welch maximises the likelihood and nothing else: no prior and no smoothing, so a short sequence is
  learned by heart, and a symbol that a state never emitted gets probability zero.
- It finds a local maximum. With 3,000 rolls, seed 2026 and five starts, four were still about 37 below the
  best one in $\ln P$ after 300 iterations.
- The number of states is given. Nothing here chooses it.
- The sequence is walked in a Python loop: 2,000 rolls, four starts and up to 200 iterations take about six
  seconds in the container.
- Matching learned states with known ones tries every order, which is only practical for a few states.
- The trellis is drawn for at most 12 positions, and where two arrows cross between rows they share a
  character.

## Beyond the assignment

- **The trellis of Viterbi as an animation** in the terminal, with the survivors of each step and the path at
  the end: `run trellis`.
- **Learning from a known model**: the sequence is drawn from true tables, and the learned ones are matched
  with them and measured: `run learn`.
- **Posterior decoding beside Viterbi**, with an example where its path is impossible: `run decode --model coffee`.
- **Models from a file**: write the three tables in a `.json` file and give it to `--model`.
- **Two charts**, the likelihood of each start and the posterior of the loaded die beside the truth: `run plot`.
- **A scripted demo** in six scenes, each checked: `demo`.

## For other works

The algorithms take arrays, so another work can bring its own emissions. With the folder on the path (inside a
container of `./run`, the repository is at `/work`):

```python
import sys

sys.path.insert(0, "/work/self-study/bayesian-and-stochastic/hidden-markov-models")
from hmm import forward_log, viterbi

# log_emissions[t, i] = ln b_i(o_t), computed by the other work; log_final[i] = ln P(end | state i), optional
best = viterbi(log_initial, log_transition, log_emissions, log_final)
best.path, best.log_probability
```

The [part-of-speech tagger](../../nlp/pos-tagging/README.md) decodes sentences this way, with the tags as states, its
own scores for words never seen, and pairs of tags as the states of a trigram model.

The hidden part alone, a chain that can be seen, is the subject of [Markov chains](../markov-chains/README.md): its
`weather` chain is the one of the `weather` model here.

[k-means, PCA and Gaussian mixtures](../../machine-learning/clustering-and-mixtures/README.md) gives `posteriors` the
densities of its Gaussians: with equal rows in the transition matrix, the model is a mixture, and the posteriors are
those of its E step.

The features of [speech signal processing](../../speech/signal-processing/README.md) are the kind of
observation that a recogniser with hidden Markov models would score this way.

## References

- RABINER, L. R. A tutorial on hidden Markov models and selected applications in speech recognition.
  Proceedings of the IEEE, 77(2), 257–286, 1989.
- BAUM, L. E. et al. A Maximization Technique Occurring in the Statistical Analysis of Probabilistic Functions
  of Markov Chains. The Annals of Mathematical Statistics, 41(1), 164–171, 1970.
- VITERBI, A. Error bounds for convolutional codes and an asymptotically optimum decoding algorithm. IEEE
  Transactions on Information Theory, 13(2), 260–269, 1967.
- FORNEY, G. D. The Viterbi algorithm. Proceedings of the IEEE, 61(3), 268–278, 1973.
- DEMPSTER, A. P.; LAIRD, N. M.; RUBIN, D. B. Maximum Likelihood from Incomplete Data via the EM Algorithm.
  Journal of the Royal Statistical Society, Series B, 39(1), 1–22, 1977.
- JURAFSKY, D.; MARTIN, J. H. Speech and Language Processing. 2. ed. Prentice Hall, 2009.
- NLTK 3.10, `nltk.tag.hmm`.

Where and when each entry was checked is in the [self-study references](../../../docs/references/self-study.md).
