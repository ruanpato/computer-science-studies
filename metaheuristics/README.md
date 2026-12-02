**English** · [Português](README.pt-BR.md)

# Metaheuristics

Plans for searching among more answers than anybody can look at: greedy construction, local search, tabu search,
simulated annealing, ant colonies and evolution. They are written on one problem, the travelling salesman, and compared
with the same count of work, from fixed seeds.

| Work | What it shows | Runs in |
|---|---|---|
| [travelling-salesman](travelling-salesman/README.md) | `tsp` and its C++ library: a reader of TSPLIB instances with their rounding, eight techniques behind one interface with a budget of cost computations that counts every look at a distance, a log of each run, the exact solution of small instances, a lower bound by spanning trees, comparisons over many runs as tables and CSV, parameter tuning, and tours drawn in the terminal while the search runs. `tsp solve examples/lakes.tsp --watch` draws simulated annealing at work | `c-cpp` |

From the root of the repository:

```sh
./run metaheuristics/travelling-salesman test                                 # the format, the tests and the demonstration
./run metaheuristics/travelling-salesman demo                                 # a tour of the commands, without input
./run metaheuristics/travelling-salesman run compare examples/lakes.tsp       # every technique, 20 times, with the same budget
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of the work gives the native commands.

## Concepts

| Note | What it explains |
|---|---|
| [Search heuristics](notes/search-heuristics.md) | the travelling salesman problem and its exact solution, the budget of a search, random search and the nearest neighbour, the 2-opt neighbourhood and local optima, tabu search, simulated annealing, ant colonies, recombination of tours and memetic algorithms, the lower bound of Held and Karp, and how to compare techniques, with a worked example of each |

The books and papers are in the [metaheuristics references](../docs/references/metaheuristics.md).

The exact side of hard problems is in the [theory of computation](../theory-of-computation/README.md):
[NP-completeness, SAT and reductions](../theory-of-computation/notes/np-completeness.md).
