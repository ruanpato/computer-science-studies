**English** · [Português](README.pt-BR.md)

# Metaheuristics

Plans for searching among more answers than anybody can look at: greedy construction, local search, tabu search,
simulated annealing, ant colonies and evolution. They are written on one problem, the travelling salesman, and compared
with the same count of work, from fixed seeds, and then with the statistics that say which differences are not luck.

| Work | What it shows | Runs in |
|---|---|---|
| [travelling-salesman](travelling-salesman/README.md) | `tsp` and its C++ library: a reader of TSPLIB instances with their rounding, eight techniques behind one interface with a budget of cost computations that counts every look at a distance, a log of each run, the exact solution of small instances, a lower bound by spanning trees, comparisons over many runs as tables and CSV, parameter tuning, and tours drawn in the terminal while the search runs. `tsp solve examples/lakes.tsp --watch` draws simulated annealing at work | `c-cpp` |
| [heuristic-comparison](heuristic-comparison/README.md) | the `comparison` package in Python: 2,880 runs of the eight techniques on 24 maps, by a plan written first; Friedman's test, Wilcoxon's signed ranks with the exact distribution, Holm's correction, effect sizes and intervals, each compared with SciPy; convergence curves, box plots and the diagram of critical differences; and a simulation of what goes wrong when runs are taken for independent pairs | `python` |
| [heuristic-comparison/experiment](heuristic-comparison/experiment/README.md) | the plan, the command that runs it with `tsp`, and the raw results as CSV, which the test makes again byte by byte | `c-cpp` |

From the root of the repository:

```sh
./run metaheuristics/travelling-salesman test                                 # the format, the tests and the demonstration
./run metaheuristics/travelling-salesman demo                                 # a tour of the commands, without input
./run metaheuristics/travelling-salesman run compare examples/lakes.tsp       # every technique, 20 times, with the same budget
./run metaheuristics/heuristic-comparison test                                # ruff and the 50 tests
./run metaheuristics/heuristic-comparison demo                                # ten scenes, each one checked
./run metaheuristics/heuristic-comparison run pairs                           # which techniques differ, and by how much
./run metaheuristics/heuristic-comparison/experiment test                     # the 2,880 runs again, and the same files
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of the work gives the native commands.

## Concepts

| Note | What it explains |
|---|---|
| [Search heuristics](notes/search-heuristics.md) | the travelling salesman problem and its exact solution, the budget of a search, random search and the nearest neighbour, the 2-opt neighbourhood and local optima, tabu search, simulated annealing, ant colonies, recombination of tours and memetic algorithms, the lower bound of Held and Karp, and how to compare techniques, with a worked example of each |
| [Comparing heuristics](notes/comparing-heuristics.md) | the plan of an experiment and what one observation is, Wilcoxon's signed ranks counted by hand and the rules for zeros, Friedman's test, why many comparisons need Holm's correction, effect sizes, critical differences, and what no test can say |

The books and papers are in the [metaheuristics references](../docs/references/metaheuristics.md).

The exact side of hard problems is in the [theory of computation](../theory-of-computation/README.md):
[NP-completeness, SAT and reductions](../theory-of-computation/notes/np-completeness.md).
