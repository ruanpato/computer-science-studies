**English** · [Português](README.pt-BR.md)

# Bayesian networks

A library of Bayesian networks, with exact answers by enumeration and by variable elimination and approximate ones by
rejection sampling, likelihood weighting and Gibbs sampling. A burglar alarm, the office cat and his mugs, a printer that
smells deadlines and a corridor lamp show what each method does well, what it costs and where it fails, next to the exact
answer.

| | |
|---|---|
| Area | [Artificial intelligence](../README.md) |
| Language and tools | Python 3.12 or newer with NumPy; the [MCMC](../../self-study/bayesian-and-stochastic/mcmc/README.md), [Markov chains](../../self-study/bayesian-and-stochastic/markov-chains/README.md) and [Beta-Binomial](../../self-study/bayesian-and-stochastic/beta-binomial/README.md) works of this repository; matplotlib for the charts; ruff; unittest |
| Runs in | `python` |

It is written in Python with NumPy, because a factor is an array with a name for each axis, and because the loop and the
diagnostics of the Gibbs sampler then come from the work on Markov chain Monte Carlo.

## What it asks

- represent a network as a directed graph without cycles, with a conditional probability table for each variable, read from a
  text file;
- answer a question by enumeration, adding over every combination of the hidden variables;
- answer it by variable elimination, with factors and an order of elimination;
- answer it by rejection sampling, by likelihood weighting and by Gibbs sampling;
- compare the exact and the approximate answers as the number of samples grows, with a plot;
- explain conditional independence and each algorithm, with a small network drawn.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run artificial-intelligence/bayesian-networks test                      # ruff and the 71 tests
./run artificial-intelligence/bayesian-networks run networks              # the networks, and the usual question of each one
./run artificial-intelligence/bayesian-networks run query alarm           # one question, five methods
./run artificial-intelligence/bayesian-networks run query cat Mood --given Rug=coffee Walk=floor
./run artificial-intelligence/bayesian-networks run steps alarm           # variable elimination, factor by factor
./run artificial-intelligence/bayesian-networks run grow alarm            # the error of each sampler as the samples grow
./run artificial-intelligence/bayesian-networks run orders printer        # what the order of elimination costs
./run artificial-intelligence/bayesian-networks run separated alarm Burglary Earthquake --given JohnCalls
./run artificial-intelligence/bayesian-networks run explore cat           # a prompt: observe things, watch every belief change
./run artificial-intelligence/bayesian-networks run plot                  # three SVG charts in build/plots
./run artificial-intelligence/bayesian-networks demo                      # nine scenes, each one checked
./run artificial-intelligence/bayesian-networks shell                     # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `--samples` and `--seed` set the size of a run of the
samplers, `--method` chooses one of them, and `--block One,Other` makes Gibbs sampling draw variables together. `--no-color`
(before the command) or the `NO_COLOR` variable turns the colours off, and `python -m bayesnet --help` lists the commands.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer and `pip install numpy`; `matplotlib` for `plot`; ruff for the format and lint checks | `python3 -m bayesnet query alarm`, `python3 -m bayesnet demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or `uv` | `uv run --no-project --with numpy python -m bayesnet demo` and `uv run --no-project --with numpy --with matplotlib python -m unittest discover -s tests -v` |

The tests and every command of this README ran in the container (Python 3.14.10, NumPy 2.5.5, matplotlib 3.11.2, ruff
0.17.6). Nothing was run natively: the Windows machine of this work has Python only through `uv`, without NumPy.

### Example

Both neighbours call. Is there a burglar? (`run query alarm`)

```text
P(Burglary | JohnCalls=yes, MaryCalls=yes)
P(evidence) = 0.0020841; 5 of the 5 variables matter
enumeration takes 30 multiplications and elimination 18; they agree within 1e-15

state    exact  rejection  weighting    gibbs
yes    0.28417    0.35897    0.35296  0.27765
no     0.71583    0.64103    0.64704  0.72235

method      drawn    used  effective  std. error  apart   R-hat
rejection  20,000      39         39    0.069859   1.07       -
weighting  20,000  20,000         91     0.05275   1.30       -
gibbs      20,000  20,000     12,210   0.0041155   1.58  1.0001
rejection: it has only 39 effective draws.
weighting: it has only 91 effective draws.
```

"Apart" is the distance to the exact answer, in standard errors. Two samplers of three warn that they had too few useful
worlds, and they are right.

## The networks

| Network | What it is | What it shows |
|---|---|---|
| `alarm` | the alarm, the burglar, the earthquake and the two neighbours of Russell and Norvig | a classic, with rare evidence at the bottom |
| `cat` | Sir Pounce, his mood, the mug on the shelf, the rug and the memo that says whose fault it was | variables with three states and trails that meet again |
| `printer` | a printer that smells deadlines, with 13 variables, a full moon and a cake | a network where the order of elimination matters |
| `lamp` | a corridor lamp with a switch at each end, and a moth | a table of zeros and ones, where Gibbs sampling gets stuck |
| `gossip` | the secret of the boss and who whispers by the coffee machine | an order of elimination that is exponentially bad |

The first one has the variables and the numbers of the book. The others are invented. `gossip` is built by a function, for any
number of colleagues, and the others are files of [networks/](networks/) in this format, which `--as text` also writes:

```text
network umbrella
about Nobody takes the umbrella on the right day.

variable Rain: yes no
variable Umbrella: taken forgotten

table Rain
    0.3 0.7
table Umbrella | Rain
    yes: 0.4 0.6
    no: 2/3 1/3
```

The rows come in any order, a number may be a fraction, and `#` starts a comment. Every command takes the path of such a file
in the place of a name. A mistake is reported with its line: a row that does not add up to 1 or that is missing, a state that
nobody declared, a number that is not a probability. Arrows that go round in a cycle are shown as the cycle.

## Concepts

- **The network.** $P(x_1, \dots, x_n) = \prod_i P(x_i \mid \text{parents}(X_i))$. The alarm needs 10 numbers instead of 31.
- **Conditional independence.** Two variables are independent given the evidence when every trail between them is closed: a
  chain or a fork by an observed variable, a collider by not being observed, and nothing below it either (d-separation).
- **Enumeration.** Add the product of the tables over every combination of the hidden variables: $O(d^h)$.
- **Variable elimination.** For each hidden variable, multiply the factors that mention it and add over its states:
  $`O(n\, d^{w+1})`$, where $w$ depends on the order.
- **Rejection sampling.** Draw worlds, and keep the ones that agree with the evidence, a share $P(\mathbf{e})$ of them.
- **Likelihood weighting.** Fix the evidence, draw the rest, and weigh each world by the probability of the evidence given its
  parents.
- **Gibbs sampling.** Draw one variable at a time given its Markov blanket, again and again.

This is the alarm. Burglary and Earthquake are independent until the alarm, or one of the calls below it, is observed:

```mermaid
flowchart TD
    Burglary(Burglary)
    Earthquake(Earthquake)
    Alarm(Alarm)
    JohnCalls(JohnCalls)
    MaryCalls(MaryCalls)
    Burglary --> Alarm
    Earthquake --> Alarm
    Alarm --> JohnCalls
    Alarm --> MaryCalls
```

The full explanation, with each algorithm worked by hand on this network, is in [Bayesian networks](../notes/bayesian-networks.md).

## Results

### Errors as the samples grow

The root mean square error of 40 runs on the question of the alarm, beside the standard error that theory gives
(`run grow alarm`):

| Samples | Rejection | expected | Weighting | expected | Gibbs | expected |
|---:|---:|---:|---:|---:|---:|---:|
| 100 | 0.3688 | 0.9880 | 0.2984 | 0.7460 | 0.0563 | 0.0582 |
| 300 | 0.4180 | 0.5704 | 0.3527 | 0.4307 | 0.0329 | 0.0336 |
| 1,000 | 0.2690 | 0.3124 | 0.2377 | 0.2359 | 0.0188 | 0.0184 |
| 3,000 | 0.1990 | 0.1804 | 0.1490 | 0.1362 | 0.0109 | 0.0106 |
| 10,000 | 0.1007 | 0.0988 | 0.0895 | 0.0746 | 0.0069 | 0.0058 |

```mermaid
xychart-beta
    title "alarm, 40 runs of each sampler"
    x-axis "samples" ["100", "300", "1000", "3000", "10000"]
    y-axis "log10 of the error"
    line [-0.43, -0.38, -0.57, -0.70, -1.00]
    line [-0.53, -0.45, -0.62, -0.83, -1.05]
    line [-1.25, -1.48, -1.73, -1.96, -2.16]
```

From top to bottom: rejection sampling, likelihood weighting and Gibbs sampling. The expected error is the one of a large number
of samples. With 100 worlds, when 2 in 1,000 agree with the evidence, most runs of rejection sampling have no answer (the
table only counts the ones that had), and an error above 1 has no meaning. On `alarm`, rejection needs 288 times the samples of
Gibbs sampling for the same error, and likelihood weighting 164 times. On `cat`, whose evidence is not rare, they need 3.4 times
and 1.0 times: there the two are equally good, and likelihood weighting has no chain to worry about. `run plot` draws both
questions on logarithmic axes.

### Orders of elimination

The usual question of the printer (`run orders printer`, without the times, which are all below a millisecond):

| Order | Largest product | Multiplications |
|---|---:|---:|
| `min-neighbours` | 36 | 170 |
| `min-size` | 36 | 166 |
| `min-fill` | 36 | 170 |
| `forward`, from the roots | 144 | 406 |
| `backward`, from the leaves | 96 | 500 |

Enumeration takes 19,566. With 13 variables the order is a detail. In the gossip of 20 colleagues the secret first takes 6,291,452
multiplications and the secret last 160, about 27 ms and 0.4 ms in one run. With 40 colleagues, the first order would need a
table of 2,199,023,255,552 numbers, and the program refuses it before it starts.

### Where Gibbs sampling gets stuck

The lamp is on, and it is on when the switches disagree. `run query lamp`:

```text
state    exact  rejection  weighting    gibbs
up     0.77778    0.77200    0.78247  0.70000
down   0.22222    0.22800    0.21753  0.30000

method      drawn    used  effective  std. error  apart  R-hat
rejection  20,000  10,772     10,772   0.0040005   1.44      -
weighting  20,000  10,711     10,711   0.0040005   1.17      -
gibbs      20,000  20,000         10     0.13144   0.59    inf
gibbs: its chains disagree or hardly move (R-hat below 1.01 and 400 effective draws are wanted).
Gibbs sampling cannot reach every world: they form 2 islands, and no update joins them.
    island 1, probability 0.7778, with Upstairs=up Downstairs=down
    island 2, probability 0.2222, with Upstairs=down Downstairs=up
    --block One,Other draws variables together, and may build a bridge
```

The ten chains stay where they start, and 0.7 is only the share of them that started on the first island. With
`--block Upstairs,Downstairs` there is one island, and the same 20,000 draws are worth 19,890.

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`, and the 71 tests of
`tests/` with unittest, each named after what it shows:

- `test_network.py`: the text format in both directions, the message and the line of 22 mistakes, cycles, and the Markov blanket;
- `test_exact.py`: enumeration and elimination in every order against each other and against `numpy.einsum`, on every question
  with one observation of the small networks and on 200 random ones with zeros, within $10^{-12}$; the alarm in exact fractions;
  2,000 observations, whose probability is below the smallest double; the Beta-Binomial model and a hidden Markov model written as
  networks, against the works that solve them;
- `test_sampling.py`: the three samplers on every network and on 30 random ones; the errors of 400 runs against the ones of
  theory; the conditionals and the transition matrix of Gibbs sampling against the joint table; the two islands of the lamp, the
  chains that all start on one of them, the bad contact, and the evidence that cannot happen;
- `test_separation.py`: d-separation against its definition on 150 random networks, and against the numbers on 60;
- `test_note.py`: every number of the concept note and the tables of this README, in both languages;
- `test_cli.py`: the interface from end to end, the reports against `tests/expected/`, the prompt, the messages for wrong values,
  the colours, the demo and the charts.

A sample is accepted within 4.5 standard errors of the exact answer. The standard error is not guessed: for a network with few
worlds `bayesnet/theory.py` adds it over them, from the number of samples, and for Gibbs sampling it comes from the transition
matrix. A right program passes with practically any seed, and the seeds are fixed.

```sh
./run artificial-intelligence/bayesian-networks test
```

## Limitations

- Variables have a few states. There are no continuous ones, and the Beta-Binomial network cuts its rate in 200 values.
- The tables are given. Nothing is learned from data, neither the numbers nor the arrows.
- Each question is answered from zero. The prompt of `explore` runs one elimination for each variable, where a junction tree would
  answer all of them together.
- A table has a row for each combination of states of the parents. A variable with twenty parents does not fit in the format.
- Enumeration refuses more than 1,048,576 combinations of hidden variables for each state of the question, and elimination
  refuses an order with a product of more than 67,108,864 numbers.
- The exact standard errors, and the search for islands, need a network with at most 65,536 worlds, and 1,024 worlds that agree
  with the evidence for Gibbs sampling. Beyond that the errors come from the effective size of the draws, as for `gossip`.
- The start of a Gibbs chain is drawn by likelihood weighting. With evidence so rare that 100,000 draws have weight zero, the
  sampler gives up and says so.
- The reference for the exact answers is `numpy.einsum`, and not a library of Bayesian networks, because the image has none.
- The tests recompute draws from seeds and compare them with saved reports. NumPy does not promise the same draws in every
  future version; if they change, `tests/expected/` and some numbers of this README have to be made again.

## Beyond the assignment

- **D-separation** with every trail drawn and the variable that closes it, beside the largest change in the numbers:
  `run separated`.
- **A prompt** where each observation updates every belief: `run explore`.
- **Orders of elimination** compared by size, multiplications and time, with an office that grows: `run orders` and `run gossip`.
- **The islands of Gibbs sampling**, found in the tables before any draw, and **blocks** of variables that are drawn together:
  `run query lamp --block Upstairs,Downstairs`.
- **The exact standard error of each sampler**, in `theory.py`, which the tolerances of the tests and the lines of the charts use.
- **Elimination step by step**, with the numbers of each factor: `run steps`.
- **Two other works as networks**: the [Beta-Binomial model](../../self-study/bayesian-and-stochastic/beta-binomial/README.md) and a
  [hidden Markov model](../../self-study/bayesian-and-stochastic/hidden-markov-models/README.md) unrolled in time.
- **A scripted demo** in nine scenes, each one checked: `demo`.

## For other works

With the folder on the path (inside a container of `./run`, the repository is at `/work`):

```python
import sys

import numpy as np

sys.path.insert(0, "/work/artificial-intelligence/bayesian-networks")
from bayesnet.exact import elimination
from bayesnet.network import Network, Variable
from bayesnet.sampling import weighting

rain = Variable("Rain", ("yes", "no"), (), np.array([0.3, 0.7]))
cat = Variable("Cat", ("wet", "dry"), ("Rain",), np.array([[0.8, 0.2], [0.1, 0.9]]))
network = Network("garden", [rain, cat])

evidence = network.evidence({"Cat": "wet"})
elimination(network, "Rain", evidence).probabilities  # 0.7742 and 0.2258
weighting(network, "Rain", evidence, 10_000, np.random.default_rng(1)).probabilities
```

## References

- RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010.
- KOLLER, D.; FRIEDMAN, N. Probabilistic graphical models: principles and techniques. MIT Press, 2009.
- DECHTER, R. Bucket elimination: a unifying framework for reasoning. Artificial Intelligence, 113(1-2), 41-85, 1999.
- COOPER, G. F. The computational complexity of probabilistic inference using Bayesian belief networks. Artificial
  Intelligence, 42(2-3), 393-405, 1990.
- GEIGER, D.; VERMA, T.; PEARL, J. Identifying independence in Bayesian networks. Networks, 20(5), 507-534, 1990.
- FUNG, R.; CHANG, K.-C. Weighing and integrating evidence for stochastic simulation in Bayesian networks. Uncertainty in
  Artificial Intelligence, 209-219, 1990.
- SHACHTER, R. D.; PEOT, M. A. Simulation approaches to general probabilistic inference on belief networks. Uncertainty in
  Artificial Intelligence, 221-231, 1990.
- PEARL, J. Evidential reasoning using stochastic simulation of causal models. Artificial Intelligence, 32(2), 245-257, 1987.

Where and when each entry was checked is in the
[artificial intelligence references](../../docs/references/artificial-intelligence.md).
