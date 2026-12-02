**English** · [Português](README.pt-BR.md)

# Markov chain Monte Carlo from scratch

Draws from a posterior whose constant nobody can compute: random-walk Metropolis-Hastings, Gibbs sampling and
Hamiltonian Monte Carlo, with the traces, the autocorrelation, the effective sample size and the R-hat that tell whether
to believe them. Sir Pounce breaks mugs with a probability that is already known, so the first sampler can be marked; then
come twelve pastéis on a scale, a shelf with no closed form, a narrow ridge, and two hills where the chains never meet.

| | |
|---|---|
| Area | [Self-study](../../README.md), Bayesian statistics and stochastic processes |
| Language and tools | Python 3.12 or newer with NumPy; the [Beta-Binomial model](../beta-binomial/README.md) and the [Markov chains](../markov-chains/README.md) of this repository; SciPy in the tests and matplotlib for the charts; summaries of PyMC and ArviZ, saved; ruff; unittest |
| Runs in | `python` |

It is written in Python with NumPy, like the works that it imports. Several chains advance together, one row of an array for
each, so a step costs a few array operations.

## What it asks

A study of the two classical samplers and of their diagnostics, checked against answers that are known.

- implement random-walk Metropolis-Hastings with a proposal whose size can be set, and report the share accepted;
- implement a Gibbs sampler for a model whose conditionals are known, a normal with unknown mean and variance;
- implement traces, autocorrelation, effective sample size and R-hat over several chains;
- sample the Beta-Binomial posterior and compare it with its closed form;
- fit the same models in PyMC and compare the summaries of the posteriors;
- explain detailed balance, and why each sampler works.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run self-study/bayesian-and-stochastic/mcmc test                              # ruff and the 68 tests
./run self-study/bayesian-and-stochastic/mcmc run models                        # the five posteriors, with their exact answers
./run self-study/bayesian-and-stochastic/mcmc run sample mugs                   # Metropolis against Beta(17, 13)
./run self-study/bayesian-and-stochastic/mcmc run sample pastel --sampler gibbs # Gibbs on a mean and a variance
./run self-study/bayesian-and-stochastic/mcmc run sample hills --scale 0.3      # chains that never meet
./run self-study/bayesian-and-stochastic/mcmc run tune mugs                     # what the size of a step does
./run self-study/bayesian-and-stochastic/mcmc run compare ridge                 # three samplers, effective draws per evaluation
./run self-study/bayesian-and-stochastic/mcmc run pymc                          # beside the saved summaries of PyMC
./run self-study/bayesian-and-stochastic/mcmc run explore ridge --sampler hmc   # watch a chain move, on a terminal
./run self-study/bayesian-and-stochastic/mcmc run balance                       # detailed balance on three states
./run self-study/bayesian-and-stochastic/mcmc run plot                          # five SVG charts in build/plots
./run self-study/bayesian-and-stochastic/mcmc demo                              # seven scenes, each checked
./run self-study/bayesian-and-stochastic/mcmc shell                             # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `--sampler` takes `metropolis`, `gibbs` or `hmc`;
`--chains`, `--draws`, `--warmup` and `--seed` set the size of a run; `--scale` fixes the size of the steps instead of tuning
it. `--no-color` (before the command) or the `NO_COLOR` variable turns the colours off, and `python -m mcmc --help` lists
the commands. On a terminal, `explore` redraws the map in place, one draw every `--delay` seconds.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer and `pip install numpy`; `pip install scipy` for the tests of the exact answers and `matplotlib` for `plot`; ruff for the format and lint checks | `python3 -m mcmc sample`, `python3 -m mcmc demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or `uv` | `uv run --no-project --with numpy python -m mcmc demo` and `uv run --no-project --with numpy --with scipy --with matplotlib python -m unittest discover -s tests -v` |

The tests and every command of this README ran in the container (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, matplotlib
3.11.2, ruff 0.17.6). Nothing was run natively: the Windows machine of this work has Python only through `uv`, without
NumPy.

### Example

13 mugs in 20 walks, after a prior of 4 in 10 (`run sample mugs`, the end of the report):

```text
metropolis, 4 chains of 5,000 draws after 1,000 of warm-up, seed 2026; scale 2.22, 47.1% accepted

   effective draws   R-hat  rank R-hat  lag 1
p            4,784  1.0009      1.0009  0.619
R-hat is below 1.01 and there are 400 effective draws or more.

                       exact  simulated  std. error  apart
mean of p            0.56667    0.56561   0.0012695   0.83
variance of p      0.0079211  0.0077115  0.00015195   1.38
p below its 2.5%       0.025    0.02225   0.0019742   1.39
p below its 97.5%      0.975     0.9732   0.0022273   0.81
All within 4.5 standard errors.
```

Two hills and small steps, from `run sample hills --scale 0.3`. Each digit is a chain, and none of them ever crosses:

```text
Trace of x
    8.018 |   2         42      4   2 44    *     44 42 2 444   *2      4
          |22 4*4**4*42*24*244*4 2**42 24 *2 2*22*2242 242222 4*  *4*224 42 44*242*
          |44*  2  2 24    42  224   42 2* 4   44   2 44 4   *2  4 2 442224*22 424
          |                  2               4
          |
  -0.2491 |
          |
          |             1   1                1   1
          |31***1*  *3* 333  3*133  33 **3* 33 1 3*311***3*3 1 1331*1  13  1* *3**1
          |13   3 ** 1 1 11131 311**11*  1 *  *3*  133   1 113*3113 3**31**  * 1  3
   -8.516 |            3   3                1               3              3
     draw  1                                                                  5,000

   effective draws   R-hat  rank R-hat  lag 1
x                4  6.5368      1.7345  0.795
R-hat is 1.01 or more, or the effective draws are below 400: do not use these draws.
```

## The models

| Model | What it is | Exact answer | Samplers |
|---|---|---|---|
| `mugs` | the share of walks with a broken mug: $\mathrm{Beta}(4, 6)$ prior, 13 of 20 | $\mathrm{Beta}(17, 13)$, from the [Beta-Binomial model](../beta-binomial/README.md) | Metropolis, HMC |
| `pastel` | mean and variance of twelve weights, with the conjugate prior | Student t and inverse gamma | all three |
| `shelf` | logistic regression of broken mugs on the distance from the edge, two coefficients | a sum over $401 \times 401$ points | Metropolis, HMC |
| `ridge` | two standard normals with correlation 0.95 | the normal itself | all three |
| `hills` | half $N(-6, 1)$ and half $N(6, 1)$ | mean 0 and variance 37 | Metropolis, HMC |

The samplers only receive the logarithm of prior times likelihood, up to a constant, and its gradient in the case of HMC.

## Concepts

- **Metropolis-Hastings.** Propose $y$ near $x$ and accept it with probability
  $`\min\big(1, \frac{p(y)\, q(y, x)}{p(x)\, q(x, y)}\big)`$. The constant of $p$ cancels, and $p(x) P(x, y)$ is the same in
  both directions: detailed balance, which makes $p$ stationary.
- **Gibbs sampling.** Draw each block of parameters given the others. Each update is a Metropolis-Hastings step that is
  always accepted.
- **Hamiltonian Monte Carlo.** A random push and a trajectory that keeps the energy, followed by the leapfrog, make a far
  proposal that is nearly always accepted.
- **Tuning.** The scale changes during the warm-up, towards 44% of accepted proposals with one parameter and 35% with two
  (80% for HMC), and is then fixed.
- **Effective sample size.** $n/\tau$, with $\tau = 1 + 2\sum_k \rho_k$ cut where the sum of two neighbours is no longer
  positive.
- **R-hat.** How much wider all the chains together are than each one alone, over half chains, with the draws and with
  their ranks.
- **Monte Carlo error.** $\sigma / \sqrt{n/\tau}$, the unit of every tolerance here.

The full explanation, with the proofs and every example worked by hand, is in
[Markov chain Monte Carlo](../../notes/markov-chain-monte-carlo.md).

## Results

### Three samplers on the same posterior

20,000 draws from each one (`run compare`), with the effective draws of the worst quantity. An evaluation is one of the
density, of its gradient or of a conditional:

| Model | Sampler | Accepted | Effective draws | Effective draws per 1,000 evaluations |
|---|---|---:|---:|---:|
| `pastel` | Metropolis | 32.6% | 2,268 | 94.2 |
| | Gibbs | 100% | 18,046 | 376.0 |
| | HMC | 82.1% | 8,087 | 30.6 |
| `shelf` | Metropolis | 36.2% | 1,586 | 65.8 |
| | HMC | 80.2% | 7,318 | 27.7 |
| `ridge` | Metropolis | 34.0% | 266 | 11.0 |
| | Gibbs | 100% | 963 | 20.1 |
| | HMC | 85.0% | 51,094 | 193.5 |

On easy posteriors of two parameters a random walk is cheap and enough. On the ridge, where the parameters are strongly
correlated, HMC is worth its price. Every HMC trajectory here has ten leaps, which nobody tuned.

### PyMC

The same four models, written again in PyMC 5.28.5 and sampled with NUTS, in four chains of 5,000 draws. PyMC is not in the
image: [reference/run_pymc.py](reference/run_pymc.py) ran once, with the packages of
[reference/requirements.txt](reference/requirements.txt) in a temporary folder, and saved only the summaries in
[reference/pymc.json](reference/pymc.json). Its first lines have the command that repeats it, which needs the network and
downloads about 26 MB. `run pymc` sets them beside 80,000 draws of Metropolis:

| Quantity | Exact mean | This work | PyMC | Exact 95% interval | This work | PyMC |
|---|---:|---:|---:|---|---|---|
| `mugs`, $p$ | 0.56667 | 0.56746 | 0.56592 | 0.389 to 0.736 | 0.392 to 0.738 | 0.389 to 0.735 |
| `pastel`, mean | 117.23 | 117.21 | 117.23 | 111.4 to 123.0 | 111.4 to 123.0 | 111.4 to 123.0 |
| `pastel`, variance | 111.31 | 110.79 | 110.47 | 54.0 to 225.6 | 54.3 to 220.6 | 53.6 to 221.7 |
| `shelf`, $a$ | -0.6325 | -0.6377 | -0.6376 | -1.603 to 0.240 | -1.610 to 0.219 | -1.615 to 0.224 |
| `shelf`, $b$ | -2.871 | -2.875 | -2.877 | -4.464 to -1.595 | -4.475 to -1.594 | -4.472 to -1.602 |
| `ridge`, $x$ | 0 | 0.0023 | -0.0037 | -1.96 to 1.96 | -1.94 to 1.96 | -2.00 to 2.00 |

The 28 numbers compared (mean, standard deviation and both ends of each interval) are at most 1.4 standard errors of their
difference apart.

The diagnostics were compared too. ArviZ 0.23.4, which PyMC uses, received the draws of seven runs of this work, the one with
the two hills included. Both versions of R-hat agree to twelve decimal places or more, and the effective sizes to 0.2%.

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`, and the 68
tests of `tests/` with unittest, each named after what it shows:

- `test_samplers.py`: every sampler on every posterior with one hill, within 4.5 Monte Carlo errors of the exact mean,
  variance and interval, with R-hat below 1.01; the errors against the spread of 300 runs; the Hastings correction, with it
  and without it; the exact share of accepted proposals for a normal; the tuning from scales 100 times too small and too
  large; the autocorrelation of Gibbs on the ridge, $\rho^{2k}$; a small network of discrete variables; the gradients against
  differences;
- `test_finite.py`: the transition matrix of Metropolis for 200 random targets and proposals, and of every Gibbs update, with
  the target as the stationary distribution that the [Markov chains](../markov-chains/README.md) find;
- `test_diagnostics.py`: autocorrelation against its definition, effective sizes against processes where they are known,
  R-hat by hand, and chains with a drift, a different spread or heavy tails;
- `test_exact.py`: the closed forms and the quadrature against `scipy.stats` and `scipy.integrate`;
- `test_pymc.py`: the comparison with the saved summaries of PyMC, and with ArviZ on the same draws;
- `test_note.py`: every number of the worked examples of the concept note, and the tables of results of this README, in
  both languages;
- `test_cli.py`: the interface from end to end, the reports against `tests/expected/`, the messages for wrong values, the
  colours, the demo and the charts.

```sh
./run self-study/bayesian-and-stochastic/mcmc test
```

## Limitations

- PyMC does not run in the tests. Its numbers were computed once and saved, so a change of PyMC would not be noticed, and a
  change of the models has to be made in two places and the script run again.
- The models have one or two parameters, so that an exact answer exists. Nothing here was tried in many dimensions.
- The random walk and HMC use a fixed width for each coordinate, written with the model. They do not learn the covariance, as
  PyMC does in its warm-up.
- HMC has a fixed number of leaps. The sampler of PyMC, NUTS, chooses it at each step.
- The Gibbs sampler needs its conditionals written by hand, and only `pastel`, `ridge` and the tables of the tests have them.
- The diagnostics only see the chains. If every chain had started on the same hill, R-hat would be close to 1 and wrong;
  the starts are three times as wide as the posterior to make that unlikely.
- The effective sample size is the one of the mean of a quantity. The ends of an interval have fewer, and the reports use the
  errors of their own.
- The tests recompute draws from seeds and compare them with saved numbers. NumPy does not promise the same draws in every
  future version; if they change, `tests/expected/`, some numbers of the note and the saved diagnostics have to be made
  again.

## Beyond the assignment

- **Hamiltonian Monte Carlo** on the same targets, compared by effective draws: `run compare`.
- **A chain that moves on the map** of a density of two parameters, redrawn in the terminal: `run explore`.
- **R-hat with ranks**, which also sees chains with different spreads and distributions without a variance.
- **The samplers as matrices** on a few states, where detailed balance can be read in a table: `run balance`.
- **Gibbs sampling for discrete variables**, ready for other works.
- **What the size of a step does**, in a table and in a chart: `run tune` and `run plot`.
- **The diagnostics compared with ArviZ** on the same draws, besides the posteriors with PyMC.
- **A scripted demo** in seven scenes, each checked against an exact answer: `demo`.

## For other works

`gibbs` takes any list of updates, and `categorical` draws a discrete variable from the logarithms of its weights. That is
what a sampler for a Bayesian network needs. With the folder on the path (inside a container of `./run`, the repository is
at `/work`):

```python
import sys

import numpy as np

sys.path.insert(0, "/work/self-study/bayesian-and-stochastic/mcmc")
from mcmc.diagnostics import effective_size, rhat
from mcmc.samplers import categorical, gibbs


def update_rain(state, rng):
    """One column for each variable, one row for each chain: new values for column 0, given the others."""
    log_weights = log_weights_of_rain(state)  # one column for each value of rain
    state[:, 0] = categorical(log_weights, rng)


run = gibbs(
    [update_rain, update_window],
    start,
    draws=20_000,
    rng=np.random.default_rng(1),
    warmup=500,
)
run.draws[..., 0].mean(), rhat(run.draws[..., 0]), effective_size(run.draws[..., 0])
```

An observed variable stays fixed when its update is not in the list. `test_discrete_variables_of_a_small_network` does this
with rain, a window and a wet cat. The [Bayesian networks](../../../artificial-intelligence/bayesian-networks/README.md)
use `gibbs`, `categorical` and the diagnostics, on networks of any shape, and show one where Gibbs sampling never moves.

## References

- METROPOLIS, N. et al. Equation of State Calculations by Fast Computing Machines. The Journal of Chemical Physics,
  21(6), 1087–1092, 1953.
- HASTINGS, W. K. Monte Carlo sampling methods using Markov chains and their applications. Biometrika, 57(1), 97–109, 1970.
- GEMAN, S.; GEMAN, D. Stochastic Relaxation, Gibbs Distributions, and the Bayesian Restoration of Images. IEEE
  Transactions on Pattern Analysis and Machine Intelligence, PAMI-6(6), 721–741, 1984.
- GELFAND, A. E.; SMITH, A. F. M. Sampling-Based Approaches to Calculating Marginal Densities. Journal of the American
  Statistical Association, 85(410), 398–409, 1990.
- DUANE, S. et al. Hybrid Monte Carlo. Physics Letters B, 195(2), 216–222, 1987.
- GELMAN, A.; RUBIN, D. B. Inference from Iterative Simulation Using Multiple Sequences. Statistical Science, 7(4),
  457–472, 1992.
- GEYER, C. J. Practical Markov Chain Monte Carlo. Statistical Science, 7(4), 473–483, 1992.
- ROBERTS, G. O.; GELMAN, A.; GILKS, W. R. Weak convergence and optimal scaling of random walk Metropolis algorithms. The
  Annals of Applied Probability, 7(1), 110–120, 1997.
- VEHTARI, A. et al. Rank-Normalization, Folding, and Localization: An Improved $\hat R$ for Assessing Convergence of MCMC.
  Bayesian Analysis, 16(2), 667–718, 2021.
- ABRIL-PLA, O. et al. PyMC: a modern, and comprehensive probabilistic programming framework in Python. PeerJ Computer
  Science, 9, e1516, 2023.
- GELMAN, A. et al. Bayesian Data Analysis. 3. ed. CRC Press, 2013.

Where and when each entry was checked is in the [self-study references](../../../docs/references/self-study.md).
