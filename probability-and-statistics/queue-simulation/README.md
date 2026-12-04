**English** · [Português](README.pt-BR.md)

# Discrete-event simulation of queues

A simulator of the line at a counter, or at several, that jumps from event to event, beside the formulas of queueing theory. The
same question gets two answers that were reached in different ways, and the work shows how close they are, how to write an
interval around a simulated average, and what goes wrong when the beginning of the simulation or the likeness of neighbours is
forgotten.

| | |
|---|---|
| Area | [Probability and statistics](../README.md) |
| Language and tools | Python 3.12 or newer with NumPy; the exponential and the intervals of [monte-carlo](../monte-carlo/README.md), by import; SciPy in the tests and matplotlib for the charts; ruff; unittest |
| Runs in | `python` |

It is written in Python, so that the draws, the t intervals and the normal come from the neighbouring work. The event loop itself
uses only the standard library.

## What it asks

- an event list, a clock, and exponential arrivals and services drawn from a seed;
- the simulation of M/M/1 and M/M/c, with the waiting time, the time in the system, the length of the line and the utilisation;
- the theoretical values of the same measures, with the Erlang C formula for several servers;
- the comparison of both over several loads, with confidence intervals from independent replications;
- charts of the measures against the utilisation;
- the model, the event loop and the formulas, explained.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run probability-and-statistics/queue-simulation test                                           # ruff and the 81 tests
./run probability-and-statistics/queue-simulation run theory --arrival-rate 2.4 --servers 3 4 5  # the formulas, for a rainy day
./run probability-and-statistics/queue-simulation run run                                        # one day, beside the steady state
./run probability-and-statistics/queue-simulation run events --servers 2 --arrival-rate 1.6      # the event loop, turn by turn
./run probability-and-statistics/queue-simulation run watch --delay 0.5                          # and drawn, as an animation
./run probability-and-statistics/queue-simulation run compare                                    # simulation and theory, at five loads
./run probability-and-statistics/queue-simulation run compare --servers 3 --loads 0.5 0.8        # the same for M/M/3
./run probability-and-statistics/queue-simulation run services                                   # M/M/1, M/D/1 and two other M/G/1
./run probability-and-statistics/queue-simulation run empty                                      # a queue that opens empty, minute by minute
./run probability-and-statistics/queue-simulation run mistakes                                   # five ways to write an interval
./run probability-and-statistics/queue-simulation run coverage                                   # how often the right one holds the mean
./run probability-and-statistics/queue-simulation run plan                                       # the customers that a precise answer needs
./run probability-and-statistics/queue-simulation run workload ../../operating-systems/cpu-scheduling/workloads/office-microwave.txt --servers 2
./run probability-and-statistics/queue-simulation run plot                                       # three SVG charts in build/plots
./run probability-and-statistics/queue-simulation demo                                           # nine scenes, each one checked
./run probability-and-statistics/queue-simulation shell                                          # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `--service` is `exponential`, `constant`, `erlang` or `mixture`.
`--runs`, `--customers` and `--seed` set the size of a simulation, and `--level` the level of an interval. `--no-color` (before
the command) or the `NO_COLOR` variable turns the colours off, and `python -m queueing --help` lists the commands.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer and `pip install numpy`; `pip install scipy` for the tests and `matplotlib` for `plot`; ruff for the format and lint checks | `python3 -m queueing compare`, `python3 -m queueing demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or `uv` | `uv run --no-project --with numpy python -m queueing demo` and `uv run --no-project --with numpy --with scipy --with matplotlib python -m unittest discover -s tests -v` |

The tests and every command of this README ran in the container (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, matplotlib 3.11.2,
ruff 0.17.6). Nothing was run natively: the Windows machine of this work has Python only through `uv`, without NumPy.

### Example

Two counters, the first turns of the event loop (`run events --servers 2 --arrival-rate 1.6`). A3 is the arrival of customer 3,
and D3 is the departure:

```text
clock  event  busy  in line  event list
0.30      A1     1        0  0.31 A2, 1.41 D1
0.31      A2     2        0  0.49 D2, 1.41 D1, 1.99 A3
0.49      D2     1        0  1.41 D1, 1.99 A3
1.41      D1     0        0  1.99 A3
1.99      A3     1        0  2.46 A4, 4.83 D3
```

The picture that `watch` draws a moment later:

```text
    4.58  customer 6 arrives and joins the line
          counter 1  [##################..]  customer 3, until 4.83
          counter 2  [##############......]  customer 4, until 5.43
          line       5 6
          so far     4 called, after 0.00 of waiting on average
```

## Concepts

- **The model.** Customers arrive at a rate $\lambda$, and each of the $c$ servers serves at a rate $\mu$. There is one line,
  first come, first served. The load is $\rho = \lambda/(c\mu)$, and below 1 the averages settle.
- **The event loop.** A heap has the future events. The loop takes the first one, moves the clock to it and lets it schedule
  others, at a cost of $O(\log c)$ for each event. When several events share an instant, the departures go first, and then the
  order in which they were scheduled.
- **The accounts.** The waits come from the instants of each customer, and the lengths and the utilisation from the time with each
  number of customers inside. **Little's law**, $L = \lambda W$, says that the two agree.
- **M/M/1.** The wait is $W_q = \rho/(\mu - \lambda)$, and there are $L = \rho/(1 - \rho)$ inside.
- **M/M/c.** The share that waits is the **Erlang C formula**, which comes from the recurrence of Erlang B:
  $B_k = a B_{k-1}/(k + a B_{k-1})$ with $a = \lambda/\mu$ and $B_0 = 1$, then $C = B_c/(1 - \rho(1 - B_c))$. The wait is
  $W_q = C/(c\mu - \lambda)$.
- **M/G/1.** The **Pollaczek-Khinchine formula**, $W_q = \lambda \mathrm{E}[S^2]/(2(1 - \rho))$, for services of any distribution.
- **Independent replications.** The queue runs 20 times, with other random numbers. Each run gives one average, and the 20
  averages go into a t interval.

The full explanation, with a queue solved by hand and the charts, is in [Queues and discrete-event
simulation](../notes/queueing.md).

### The warm-up

The queue opens empty, and the steady state does not. Each run throws away the first

```math
5 \left( \frac1\mu + \frac{1 + v}{2} \cdot \frac{1}{(\sqrt{c\mu} - \sqrt\lambda)^2} \right)
```

minutes, five times a service and a relaxation time, where $v$ is the squared coefficient of variation of the services. For M/M/1
at a load of 0.8 that is 454 minutes. Then it counts a number of customers and a time that were both chosen before the run, so
that no average is the ratio of two random numbers. At the end of the warm-up the exact mean number inside M/M/c is within 0.5% of
the steady state, and the line within 1%: a test checks it for 1 to 30 servers and loads from 0.3 to 0.95, with the Markov chain
and without simulating.

## Results

M/M/1, 20 runs with 20,000 customers each after the warm-up (`run compare`). The half width is the one of the 95% interval, and
the 30 intervals of the report, for six measures, hold the theory:

| Load | $W_q$, theory | Simulated | Half width |
|---:|---:|---:|---:|
| 0.3 | 0.42857 | 0.42703 | 0.0062871 |
| 0.5 | 1 | 0.99551 | 0.016031 |
| 0.7 | 2.3333 | 2.3288 | 0.051559 |
| 0.8 | 4 | 4.015 | 0.11256 |
| 0.9 | 9 | 8.8588 | 0.5505 |

In how many of 1,000 experiments a 95% interval held the mean wait, at a load of 0.8 and with 40,000 customers in each experiment
(`run mistakes`):

| Recipe | Held it |
|---|---:|
| one run, each wait as independent | 18.40% |
| 200 short runs, from empty | 12.50% |
| 20 runs, from empty | 91.10% |
| 20 runs, after a warm-up | 92.30% |
| one run, a warm-up, 20 batches | 93.20% |

And with the 20 runs of 20,000 customers that `compare` uses (`run coverage --customers 20000 --experiments 1000`, which takes
a minute or two):

| Load | Held it | Standard error |
|---:|---:|---:|
| 0.5 | 95.70% | 0.64% |
| 0.8 | 94.60% | 0.71% |
| 0.9 | 93.90% | 0.76% |

With fewer customers it falls short: 500 in each run, at a load of 0.9, give 88.00%.

## The line of the CPU scheduler

A CPU and its ready queue are a queue with one server. The command `workload` reads the files of
[cpu-scheduling](../../operating-systems/cpu-scheduling/README.md), and serves the processes first come, first served, with one
server or with more. With `--csv` it prints the same lines as `schedule run --policy fcfs --csv`.

The scheduler is written in C, and the Python image has no C compiler. So the comparison is done in two steps:

1. [c-checks](c-checks/README.md) is a small work in the `c-cpp` image. It builds the scheduler, as it is, sends 300 random
   workloads through both programs, and checks that the files in `tests/cpu-scheduling/` are what the scheduler prints now.
2. The tests of this work compare the queue with those files, to the last byte.

Five lunches and one microwave wait 5.80 minutes on average, and with a second microwave 1.00.

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`, and the 81 tests of
`tests/` with unittest, each named after what it shows:

- `test_engine.py`: the rule for ties, the queue that the concept note solves by hand, 300 queues in whole minutes against two
  other algorithms (the recursions of Lindley and of Kiefer and Wolfowitz) without any tolerance, the clock against a count minute
  by minute, and Little's law, exactly. With zero customers there are no events and no averages;
- `test_theory.py`: Erlang B and C against sums of exact fractions, for 1 to 12 servers and for 200, and against SciPy for 5,000;
  the shares of the time; the variance of a time average against linear algebra; the number inside, instant by instant, against
  the exponential of a matrix; a load of 1 or more;
- `test_experiment.py`: the simulation beside the formulas, the services, the warm-up, the coverage of the intervals and of the
  wrong recipes, and two wrong models that the comparison has to reject;
- `test_workload.py`: the files of the scheduler, and what is refused in them;
- `test_note.py`: the numbers, the tables and the charts of the concept note and of this README, in both languages. The coverage with
  20,000 customers comes from a saved report, which `python tests/test_cli.py --record` makes again;
- `test_cli.py`: the interface from end to end, the reports against `tests/expected/`, the messages for wrong values, the colours,
  the animation, the demo and the charts.

**The tolerance.** The theory has to be inside a t interval so wide that a right program misses it once in a million comparisons:
for 20 runs it is 3 to 4 times as wide as the one of 95%. Averages over time are also checked with the standard errors that the
theory gives, instead of the ones that the runs show. So a right program passes with practically any seed, and the seeds are
fixed. The tests passed with 24 other sets of seeds. A server that is 5% slower than the theory says does not pass.

**Up to which load.** The simulation is compared with the formulas at loads up to 0.9, with 1 and 3 servers, and at 0.8 with 10.
Above that a run takes too long to say anything: at 0.99 the warm-up alone has 197,014 customers. The formulas and the exact means
are checked up to 0.95, and some up to 0.99.

```sh
./run probability-and-statistics/queue-simulation test
```

## Limitations

- The interval of `compare` falls a little short of its level near a load of 1, as the coverage above shows. Its customers do not
  grow with the load: `plan` says how many would be needed.
- `compare`, `services` and `mistakes` refuse a load of 1 or more, where there is no average to find. `run` and `empty` show such
  a queue.
- There is no formula for M/G/c with more than one server, and `compare` refuses it. `run` simulates it.
- Arrivals are Poisson, the line has no limit, nobody gives up, and the order is always first come, first served. Other orders are
  in the [CPU scheduler](../../operating-systems/cpu-scheduling/README.md).
- The rule of the warm-up is checked with exact means for exponential services. For the others it is a rule of thumb, and one test
  looks at the first wait after it.
- With real numbers, ties have probability 0. They matter for workloads in whole units of time, where the rule above was chosen
  and is one of several possible ones.
- The event loop is plain Python, with about a million events in a second or two. A run has 5,000,000 customers at most, and up to
  1,000 servers.
- The numbers of the tables depend on the generator of NumPy, which does not promise the same draws in every future version. If
  they change, `python tests/test_cli.py --record` writes `tests/expected/` again, and some numbers of the texts have to be made
  again.

## Beyond the assignment

- **M/D/1 and other M/G/1 queues**, beside the Pollaczek-Khinchine formula: `run services`.
- **An animation of the line** in the terminal, with the counters and who is next: `run watch --delay 0.5`.
- **The event list itself**, after each event: `run events`.
- **The exact mean from empty**, at any instant, for loads below, at and above 1: `run empty`.
- **Five ways to write an interval** from the same customers, with the share of the times that each one is right: `run mistakes`,
  and `run coverage` for the right one.
- **The customers that a precision needs**, computed from the Markov chain before simulating: `run plan`.
- **The workloads of the CPU scheduler**, with the same times as the C program: `run workload`.
- **A scripted demo** in nine scenes, each one checked: `demo`.

## References

- CHWIF, L.; MEDINA, A. C. Modelagem e simulação de eventos discretos: teoria & aplicações. 2. ed. Autores, 2007.
- FREITAS FILHO, P. J. Introdução à modelagem e simulação de sistemas: com aplicações em Arena. 2. ed. Visual Books, 2008.
- POLLACZEK, F. Über eine Aufgabe der Wahrscheinlichkeitstheorie. I. Mathematische Zeitschrift, 32(1), 64-100, 1930.
- LINDLEY, D. V. The theory of queues with a single server. Mathematical Proceedings of the Cambridge Philosophical Society,
  48(2), 277-289, 1952.
- JENSEN, A. Markoff chains as an aid in the study of Markoff processes. Scandinavian Actuarial Journal, 1953(sup1), 87-91, 1953.
- KIEFER, J.; WOLFOWITZ, J. On the theory of queues with many servers. Transactions of the American Mathematical Society, 78(1),
  1-18, 1955.
- WHITT, W. Planning queueing simulations. Management Science, 35(11), 1341-1366, 1989.
- WHITT, W. Asymptotic formulas for Markov processes with applications to simulation. Operations Research, 40(2), 279-291, 1992.

Where and when each entry was checked is in the [probability and statistics
references](../../docs/references/probability-and-statistics.md).
