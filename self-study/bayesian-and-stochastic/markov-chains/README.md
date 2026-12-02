**English** · [Português](README.pt-BR.md)

# Markov chains and random walks

Finite Markov chains, PageRank, the gambler's ruin, random walks on a grid and Poisson processes, each one simulated
beside its exact result. The office cat naps according to a stationary distribution, an elevator never settles, a form
gets lost at the town hall, Captain Quindim bets his last coins, and capybaras cross Central Avenue at random instants.

| | |
|---|---|
| Area | [Self-study](../../README.md), Bayesian statistics and stochastic processes |
| Language and tools | Python 3.12 or newer with NumPy; the [retrieval models](../../../information-retrieval/retrieval-models/README.md) of this repository for the search; SciPy as the reference of the tests and matplotlib for the charts; ruff; unittest |
| Runs in | `python` |

It is written in Python with NumPy, like the [hidden Markov models](../hidden-markov-models/README.md) next to it: a
step of a chain is a vector times a matrix.

## What it asks

A study of Markov chains in code, where every simulation has an analytic result to agree with.

- represent finite chains and simulate trajectories from a seed;
- find the stationary distribution by a linear solve and by power iteration, and compare it with the frequencies of a
  long run;
- implement PageRank with a damping factor on a small link graph, and compare it with a reference;
- simulate the gambler's ruin, and compare the probability of ruin and the duration with the formulas;
- simulate a Poisson process, and check its gaps and its counts against theory;
- explain each topic with formulas and transition diagrams.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run self-study/bayesian-and-stochastic/markov-chains test                          # ruff and the 84 tests
./run self-study/bayesian-and-stochastic/markov-chains run chains                    # the four chains and their classes
./run self-study/bayesian-and-stochastic/markov-chains run stationary cat            # solve, iterate, simulate
./run self-study/bayesian-and-stochastic/markov-chains run pagerank brejo            # PageRank and a surfer
./run self-study/bayesian-and-stochastic/markov-chains run search capivaras no lago  # BM25 with the links added
./run self-study/bayesian-and-stochastic/markov-chains run ruin --start 8 --goal 20 --p 0.47
./run self-study/bayesian-and-stochastic/markov-chains run absorb paperwork          # where a form ends, and when
./run self-study/bayesian-and-stochastic/markov-chains run walk --dimension 3        # returns to the origin
./run self-study/bayesian-and-stochastic/markov-chains run poisson --rate 4          # gaps, counts and waits
./run self-study/bayesian-and-stochastic/markov-chains run plot                      # five SVG charts in build/plots
./run self-study/bayesian-and-stochastic/markov-chains demo                          # eight scenes, each checked
./run self-study/bayesian-and-stochastic/markov-chains shell                         # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `--seed` changes the draws, `--no-color` (before the
command) or the `NO_COLOR` variable turns the colours off, and `python -m markov --help` lists the commands. A chain
is a name or a `.json` file like those of [chains/](chains/cat.json), and a graph is a name or a text file like those
of [graphs/](graphs/trap.txt).

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer and `pip install numpy`; `pip install scipy` for the comparison tests and `matplotlib` for `plot`; ruff for the format and lint checks | `python3 -m markov stationary`, `python3 -m markov demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or `uv` | `uv run --no-project --with numpy python -m markov demo` and `uv run --no-project --with numpy --with scipy --with matplotlib python -m unittest discover -s tests -v` |

The tests and every command of this README ran in the container (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, matplotlib
3.11.2, ruff 0.17.6). Nothing was run natively: the Windows machine of this work has Python only through `uv`, without
NumPy.

### Example

Sir Pounce, the office cat, hour by hour (`run stationary cat`, without its table of the first hours):

```text
Power iteration stops after 23 steps, 6.5e-14 from the linear solve.
Second largest modulus of an eigenvalue: 0.28284.
Detailed balance: no.

The share of 100,000 steps in each state, with seed 2026
nnbnnnbhnbnhmnbbhhhbnnnbnnnnnnnnhmnnhhhmnbnnbnnnnbbbnnnnbbnn...

         exact  simulated  std. error  apart
nap    0.50567    0.51116    0.001829   3.00
box    0.20862    0.20615   0.0014259   1.73
hunt   0.20408    0.20097   0.0013261   2.35
mug   0.081633    0.08172  0.00070092   0.12
All within 4.5 standard errors.
```

Captain Quindim has 8 coins and wants 20, in a game that he wins 47 times in 100 (`run ruin --start 8 --goal 20 --p 0.47`):

```text
20,000 games, with seed 2026
           exact  simulated  std. error  apart
P(ruin)  0.83941    0.83865   0.0025961   0.29
bets      79.804      80.15     0.49116   0.70
All within 4.5 standard errors.
```

The same search with the citations among the acts of an invented gazette added to BM25 (`run search capivaras no lago`):

```text
act    BM25  PageRank   links  score  place by BM25
B-01  3.954    0.1724  +0.881  4.835              2
B-11  4.539    0.0886  +0.215  4.754              1
B-09  2.034    0.0886  +0.215  2.250              3
```

## Concepts

- **Stationary distribution.** $\pi = \pi P$: by a linear solve, by multiplying until nothing changes, and as the share
  of the time in each state. Classes and periods say when it exists, is one, and is reached.
- **PageRank.** The stationary distribution of a reader who follows a link with probability $d$ and opens any page
  otherwise: $x_j = \frac{1 - d}{N} + d \sum_{i \to j} x_i / L_i$, plus what the pages without links give back.
- **Absorbing chains.** The fundamental matrix $N = (I - Q)^{-1}$ gives the expected steps $N\mathbf 1$, their variance
  and the probability $NR$ of each end. The gambler's ruin is one, with a closed form.
- **Returns to the origin.** $u_k = \sum_j f_j u_{k-j}$ links being at the origin to coming back for the first time.
  A walk comes back with certainty on a line and on a plane, and with probability 0.3405 in space.
- **Poisson process.** Exponential gaps, Poisson counts and no memory: whoever arrives at random waits a whole average gap.
- **Agreement.** The tolerance is 4.5 standard errors, computed from the exact variance. For the frequencies of a chain,
  whose steps are not independent, the variance comes from $(I - P + \mathbf 1 \pi)^{-1}$.

The full explanation, with the derivations, the diagrams and every example worked by hand, is in
[Markov chains and random walks](../../notes/markov-chains.md).

## The tolerance

| Comparison | Draws | Standard error |
|---|---|---|
| share of the time in a state | 100,000 steps, not independent | $\sqrt{(2\pi_i z_{ii} - \pi_i - \pi_i^2)/n}$, with $Z = (I - P + \mathbf 1 \pi)^{-1}$ |
| probability of ruin, of an end, of a return | 20,000 games or trips, 10,000 walks | $\sqrt{p(1 - p)/n}$, with the exact $p$ |
| number of bets or of steps | the same | $\sigma/\sqrt n$, with $\sigma$ from the fundamental matrix |
| returns of a walk | 10,000 walks | $s/\sqrt n$, from the sample |
| counts and gaps of a Poisson process | 1,000 hours at 4 an hour | from the variances $\lambda t$ and $1/\lambda^2$ |

A normal error is beyond 4.5 standard errors about 7 times in a million, so a correct program passes with practically any
seed. The seeds are fixed, so a test that passes once always passes. Two tests repeat the simulations
hundreds of times and check that the errors are right: the squared distance, in standard errors, must average 1.

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`, and the 84
tests of `tests/` with unittest, each named after what it shows:

- `test_chain.py`: what a chain accepts and refuses, trajectories that never use an impossible move, and the classes and
  periods of 300 random chains against the powers of their matrices;
- `test_stationary.py`: the linear solve and the power iteration on 300 random chains, the periodic elevator, the
  frequencies of 200,000 steps, and the standard errors against the spread of 400 trajectories;
- `test_pagerank.py`: three pages solved by hand, 200 random graphs against exact fractions, traps, pages without links
  and a surfer of 100,000 clicks;
- `test_ruin_and_absorption.py`: the formulas against the equations of one bet, against the fundamental matrix and
  against 20,000 games; a tolerance that catches a wrong formula;
- `test_walks.py`: the exact probabilities against every path of up to 8 steps, Pólya's constant, and 10,000 walks;
- `test_poisson.py`: gaps, counts and waits; two ways of making the process, whose p values are uniform; regular arrivals,
  which fail;
- `test_reference.py`: the comparison with SciPy: the stationary distribution and PageRank against the left
  eigenvector of `scipy.linalg.eig` on 200 random chains and 202 graphs, and of `scipy.sparse.linalg.eigs` on 3,000
  pages, to $10^{-10}$ or better; the distributions and the two tests of fit against `scipy.stats`;
- `test_note.py`: every number of the worked examples of the concept note, in both languages;
- `test_cli.py`: the interface from end to end, each report with three seeds, the messages for wrong values, the colours,
  the demo and the charts.

SciPy has no PageRank of its own, so the reference is the definition: the eigenvector of the whole matrix of the surfer.
NetworkX, which has one, is not in the image.

```sh
./run self-study/bayesian-and-stochastic/markov-chains test
```

## Limitations

- The chains are finite, in discrete time, and written as whole matrices: a few hundred states, not millions. Only
  `pagerank` works on the list of links, in memory.
- The stationary distribution is refused when there is more than one closed class; nothing here describes all of them.
- A trajectory is walked in a Python loop, at a few million steps a second at most.
- The link graph of the gazette was invented together with the acts, so the search shows how the signals combine and says
  nothing about whether links make a search better. The weight 1 was not chosen on judgements.
- The Poisson process has a constant rate.
- The walks are on grids of one to three dimensions, with the same probability for every direction.
- NumPy does not promise the same draws from `default_rng` in every future version. If they change, the expected files of
  `tests/expected/` have to be made again; the comparisons should still pass.

## Beyond the assignment

- **Absorbing chains**, with the fundamental matrix, the variance of the steps and the end of each trip: `run absorb`.
- **Random walks on a grid** in one, two and three dimensions, with the exact probability of a return by each step next
  to the simulated one, and a chart: `run walk` and `run plot`.
- **PageRank in a search**: the index and the BM25 of the information retrieval area, with the links added to the score:
  `run search`.
- **PageRank from a point of view**, with the teleport on chosen pages: `run pagerank brejo --to B-13`.
- **Exact standard errors** for a chain whose steps are not independent, checked by repetition.
- **The wait at a random instant**, twice as long as intuition says: `run poisson`.
- **Transition diagrams in Mermaid** from any chain: `run chains cat --mermaid`.
- **Five charts** and **a scripted demo** in eight scenes: `run plot` and `demo`.

## For other works

With the folder on the path (inside a container of `./run`, the repository is at `/work`):

```python
import sys

sys.path.insert(0, "/work/self-study/bayesian-and-stochastic/markov-chains")
from markov.pagerank import make_graph, pagerank
from markov.stationary import balance_gap, by_linear_solve, frequency_errors

pagerank(make_graph([("home", ["shop"]), ("shop", ["home"])])).scores
```

- [Markov chain Monte Carlo](../mcmc/README.md) goes the other way, from a stationary distribution to a chain that has it.
  It checks its samplers on a few states with `by_linear_solve` and `balance_gap`, and takes its tolerances from `compare`.
- The [hidden Markov models](../hidden-markov-models/README.md) hide a chain like the ones of this work: `weather` is the
  chain behind the cat of its first example.
- The [retrieval models](../../../information-retrieval/retrieval-models/README.md) rank by the words of the query, and
  `markov/search.py` adds PageRank to their BM25.

## References

- NORRIS, J. R. Markov Chains. Cambridge University Press, 1998.
- LEVIN, D. A.; PERES, Y. Markov Chains and Mixing Times. 2. ed. American Mathematical Society, 2017.
- KEMENY, J. G.; SNELL, J. L. Finite Markov Chains. Springer, 1983.
- FELLER, W. An Introduction to Probability Theory and Its Applications. 3. ed. New York: Wiley, 1968. v. 1.
- KINGMAN, J. F. C. Poisson Processes. Oxford: Clarendon Press, 1993.
- BRIN, S.; PAGE, L. The anatomy of a large-scale hypertextual Web search engine. Computer Networks and ISDN Systems,
  30(1–7), 107–117, 1998.
- LANGVILLE, A.; MEYER, C. Deeper Inside PageRank. Internet Mathematics, 1(3), 335–380, 2004.
- CRASWELL, N. et al. Relevance weighting for query independent evidence. In: SIGIR '05, 416–423. ACM, 2005.
- PÓLYA, G. Über eine Aufgabe der Wahrscheinlichkeitsrechnung betreffend die Irrfahrt im Straßennetz. Mathematische
  Annalen, 84(1–2), 149–160, 1921.
- SciPy 1.18, `scipy.linalg`, `scipy.sparse.linalg` and `scipy.stats`.

Where and when each entry was checked is in the [self-study references](../../../docs/references/self-study.md).
