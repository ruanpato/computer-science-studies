**English** · [Português](README.pt-BR.md)

# Search heuristics for the travelling salesman problem

Eight ways to look for a short tour through many cities, behind one interface: random search, the nearest
neighbour, local search, tabu search, simulated annealing, ant colonies, an evolutionary algorithm and a
memetic one. Each gets the same instance, seed and budget, and returns its best tour and the log of how it got
there. The command `tsp` runs them, compares them and draws the tours in the terminal.

| | |
|---|---|
| Area | [Metaheuristics](../README.md) |
| Language and tools | C++17, Make, `clang-format`; AddressSanitizer and UndefinedBehaviorSanitizer in the tests |
| Runs in | `c-cpp` |

The work is in C++ because an experiment is hundreds of runs with millions of small steps each: the comparison
of five instances below, 800 runs, takes about four seconds on 16 processors.

## What it asks

Write a framework of search heuristics for the travelling salesman problem, whose runs can be repeated.

- a reader of instances in the TSPLIB format, and the length of a tour;
- random search, and greedy construction by the nearest neighbour;
- monotone local search with 2-opt, and tabu search and simulated annealing on the same neighbourhood;
- ant colony optimisation, and an evolutionary algorithm with a recombination operator;
- one interface for all of them: an instance, a seed and a budget of cost computations go in, and the best tour
  and a convergence log come out;
- an explanation of each technique and of its parameters.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run metaheuristics/travelling-salesman test                                         # the format, the tests and the demonstration
./run metaheuristics/travelling-salesman demo                                         # the scripted tour, without input
./run metaheuristics/travelling-salesman run help                                     # the commands of tsp
./run metaheuristics/travelling-salesman run solve examples/lakes.tsp --watch         # simulated annealing, drawn while it runs
./run metaheuristics/travelling-salesman run compare examples/lakes.tsp --runs 20     # every technique, 20 times
./run metaheuristics/travelling-salesman shell                                        # a shell in the c-cpp image
```

After `run`, the first word is the command of `tsp`; paths are relative to this folder, and the files it writes
go well in `build/`. On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

From this folder:

| System | Requirements | Build and run |
|---|---|---|
| Linux | G++ with C++17 and Make | `make`, then `build/tsp demo` |
| macOS | the command-line tools of Xcode | `make`, then `build/tsp demo` |
| Windows | [MSYS2](https://www.msys2.org/) with `gcc` and `make`, or WSL | `make`, then `build/tsp demo` |

`make test` also needs `clang-format` 19. The commands were checked inside the container, and not natively on
any system.

### Commands

```text
solve FILE               the best tour that a technique finds (--with TECHNIQUE, --seed N, --budget N, --set NAME=VALUE,
                         --map, --watch; --tour, --log and --svg write files)
techniques               the techniques and their parameters
compare FILE...          every technique many times (--with A,B, --runs N; --csv and --curves write every run)
tune FILE                one technique with each combination of values of one or two parameters
info FILE                the cities, the distances and the shortest tour, if it is known
exact FILE               the shortest tour, for 18 cities at most
bound FILE               a length that no tour can beat
check FILE TOUR          the length of a tour in a file, or what is wrong with it
generate KIND CITIES     an instance: uniform, clusters, circle or grid
```

Mistakes in the command line or in a file exit with status 2. Colours turn off with `--no-color` or the
`NO_COLOR` variable.

### Example

`examples/lakes.tsp` has a hundred fishing spots around five lakes.

```text
$ tsp solve examples/lakes.tsp --with memetic --seed 7
  lakes, 100 cities, by memetic algorithm, the evolutionary one with a local search on some children
  length    3,493
  bound     no tour is shorter than 3,486; this one is at most 0.20% above the shortest
  used      20,000 of 20,000 cost computations, for 414,422 candidates
  progress  ███▇▇▇▇▇▇▇▇▇▆▆▆▆▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁  206 improvements
```

`./run metaheuristics/travelling-salesman demo` plays a tour of eleven steps through the commands.

## The instances

The reader takes the symmetric instances of TSPLIB (`TYPE : TSP`): coordinates with the distance functions
`EUC_2D`, `EUC_3D`, `MAX_2D`, `MAX_3D`, `MAN_2D`, `MAN_3D`, `CEIL_2D`, `GEO` and `ATT`, or a matrix in any of the
nine formats. Distances are whole numbers, and how they are rounded is part of the instance:

| Function | Distance |
|---|---|
| `EUC_2D` | $\lfloor \sqrt{dx^2 + dy^2} + 0.5 \rfloor$ |
| `CEIL_2D` | $\lceil \sqrt{dx^2 + dy^2} \rceil$ |
| `ATT` | $r = \sqrt{(dx^2 + dy^2) / 10}$, rounded to the nearest whole number and, if that is below $r$, one more |
| `GEO` | on a sphere of radius 6378.388 km, with coordinates in degrees and minutes (`DDD.MM`) and $\pi = 3.141592$, cut to a whole number after adding 1 |

For `GEO`, the manual of TSPLIB rounds the degrees of a coordinate to the nearest whole number, and its FAQ, which
is later, cuts them off. The program follows the FAQ, and the files agree with it: the tour 1, 2, 3… of `gr666` has the
length that the manual gives, 423,710, and would have 427,458 with the degrees rounded.

The examples are generated, and the comment in each file is the command that makes it again:

| File | Cities | Shortest tour |
|---|---:|---|
| [cafes.tsp](examples/cafes.tsp) | 13, anywhere | 3,482, by the exact solution |
| [carousel.tsp](examples/carousel.tsp) | 60, on a circle | 7,560, around it |
| [chessboard.tsp](examples/chessboard.tsp) | 64, on a grid | 6,400: no road is shorter than 100 |
| [lakes.tsp](examples/lakes.tsp) | 100, in five groups | 3,486: a tour was found that is as long as the lower bound |

### The instances of TSPLIB

The files of TSPLIB are not in the repository, which has their address and checksum, in
[docs/datasets.md](../../docs/datasets.md). The pages, the FAQ and the manual of TSPLIB state no licence. One command, on
the host, fetches the package of symmetric instances:

```sh
uv run tools/fetch_dataset.py tsplib-symmetric
```

The next build checks and unpacks it into `build/tsplib/`:

```sh
./run metaheuristics/travelling-salesman run solve build/tsplib/berlin52.tsp --map
```

The program reads 100 of the 111 instances. Ten have more than 5,000 cities, and `linhp318` has a fixed road. It knows
the published optimum of each of the 100, by the name, says how far a tour is from it, and stops with an error if a tour
is ever shorter. Without the package, everything else works, and the tests that need it are skipped.

## The budget

All the techniques are compared with the same *budget of cost computations*. One cost computation is what it takes
to add up one tour from nothing: $n$ looks at a distance, for $n$ cities. So the budget is kept in looks, or
**reads**, and $B$ cost computations are $B \cdot n$ reads.

**Every look at a distance costs one read,** whoever does it and for whatever reason:

| What | Reads | In cost computations |
|---|---:|---:|
| the length of a tour | $n$ | 1 |
| the change of the length by a 2-opt move | 4 | $4/n$ |
| a tour by the nearest neighbour | $n(n-1)/2 + 1$ | about $n/2$ |
| the lists of the nearest cities | $n(n-1)/2$ | about $n/2$ |
| one step of tabu search, with lists of $k$ cities | up to $2n(1 + 3k)$ | up to $2 + 6k$ |
| the tour of an ant, with lists of $k$ cities | up to $k$ per city, and $n$ for its length | up to $k + 1$, and more when a list is used up |
| a child of two tours | $n$ | 1 |

- A number that a technique keeps and that stands for a distance, such as the attraction of a road for the ants,
  costs a read each time it is used. Otherwise a technique could copy the table once and search for free.
- What a technique remembers about its own search is free: pheromone, the tabu list, the lengths of tours that
  were paid for.
- The local search stops adding up a move as soon as it sees that it cannot help, and pays only for what it read.
- The search ends at the read that the budget does not have, in the middle of whatever it was doing. The best
  tour until then is the result.

The count is in one place, the class `Search` in [search.hpp](src/search.hpp). The techniques never see the
table of distances: they ask a `Search`, and it counts.

Other rules are possible, and they favour other techniques. Counting each candidate tour as one, however cheaply
its length was found, makes a 2-opt move as dear as a whole tour. Counting only whole sums makes the moves free.
Counting time depends on the machine and on the care of each program. Reads are the same everywhere and stay close
to the time here. The result of a run also has the number of `candidates`, for who prefers the first rule.

## Concepts

### The techniques

All the numbers below are parameters, and `tsp techniques` lists them. The three local searches share one
neighbourhood: a *2-opt move* takes two roads out of the tour and puts in the two others that close it again.
Only moves that join a city to one of its `neighbours` nearest ones are tried.

**`random`** draws tours and keeps the best one. It has no parameters, and is there to be beaten.

**`nearest`** starts in a city, always goes on to the nearest one that is left, and goes home. It does so from each
city, in a random order, and then it has nothing more to try.

**`local`** takes any move that makes the tour shorter, until none does: the tour is then a *local optimum*. Then it
starts again from another tour.

- `neighbours` (20), `start` (1): a nearest-neighbour tour, or a random one with 0.

**`tabu`** looks at every move and makes the best one, also when the tour gets longer. To not go straight back, a
road that was taken out cannot come back for some steps, unless that gives the best tour so far.

- `tenure` (20) and `spread` (50): for how many steps, at least, and how many more at random;
- `neighbours` (20), `start` (1).

**`annealing`** tries one random move at a time. A shorter tour is always accepted, and one that is $\Delta$ longer
with probability $e^{-\Delta / T}$. The temperature $T$ falls by the same factor in equal parts of the budget.

- `hot` (1) and `cold` (0.05): the first and the last temperature, in mean roads of the first tour;
- `neighbours` (20), `start` (1).

**`ants`** is the MAX-MIN ant system. Each ant builds a tour road by road, and prefers roads that are short and roads
with pheromone: road $ab$ has weight $`\tau_{ab}^{\alpha} \, (1/d_{ab})^{\beta}`$. After each iteration the pheromone
evaporates, and the best tour of the iteration, or every fifth time the best of all, leaves some. It is kept between
two limits.

- `ants` (10) per iteration, `alpha` (1), `beta` (3), `rho` (0.3), the part that evaporates, and `neighbours` (10).

**`evolution`** keeps a population of tours. Two parents are chosen by tournaments and have a child by *edge
recombination*, which takes its roads from the parents. Often a piece of the child is turned around. The child takes
the place of the worst tour if it is better, and unless one of the same length is there.

- `population` (20), `tournament` (3), `mutation` (0.8), the chance of the turn, and `operator`: 0 recombines edges
  and 1 is *order crossover*.

**`memetic`** is the same algorithm with `polish` at 0.1: one child in ten goes through the local search.

The values were chosen on four other instances, two uniform ones, one in groups and one grid, with a budget of
20,000. Other budgets and instances have other best values; `tsp tune` looks for them.

The full explanation, with worked examples, the exact solution and the lower bound, is in
[Search heuristics](../notes/search-heuristics.md).

### The interface

```cpp
const Instance instance = parse_instance(text);
const Result result = run(find_technique("annealing"), instance, /*seed=*/1, /*budget=*/20000, {{"hot", 2}});
result.tour;       // the cities in order, from 0
result.cost;       // its length
result.reads;      // at most budget · n
result.candidates; // tours whose length became known
result.log;        // for each better tour, how many reads had been made and its length
```

A new technique is a function that gets a `Search` and a line in [search.cpp](src/search.cpp):

```cpp
void my_technique(Search &search) {
    while (true) { // until the budget ends
        const Tour tour = search.random.permutation(search.cities());
        search.offer(tour, search.length(tour));
    }
}
```

`run` adds up the returned tour again, with the table and not with the search, and stops if the length is not the
reported one. The random numbers come from the 64-bit Mersenne Twister with distributions written here, because the
standard leaves its own open. The same seed gives the same result, whatever the number of threads.

## What the searches find

`tsp compare`, with 20 runs of 20,000 cost computations and the seeds from 1 to 20. A gap is how far the median of the
runs is above the shortest tour, or above the best tour of the table for `uniform-250-6`, which comes from
`tsp generate uniform 250 --seed 6`. That best one, 12,074, is at most 1.40% above the shortest.

| Technique | cafes (13) | carousel (60) | chessboard (64) | lakes (100) | uniform-250-6 |
|---|---:|---:|---:|---:|---:|
| `random` | 25.98% | 834.33% | 234.03% | 666.22% | 853.75% |
| `nearest` | 0.00% | 0.00% | 18.12% | 17.30% | 16.37% |
| `local` | 0.00% | 0.00% | 0.00% | 0.90% | 3.68% |
| `tabu` | 0.00% | 0.00% | 1.28% | 1.36% | 4.48% |
| `annealing` | 0.00% | 0.00% | 0.00% | 0.27% | 0.82% |
| `ants` | 0.00% | 0.00% | 0.64% | 8.36% | 6.16% |
| `evolution` | 0.00% | 0.00% | 5.77% | 11.19% | 125.06% |
| `memetic` | 0.00% | 0.00% | 0.00% | 0.03% | 0.58% |

The same on instances of TSPLIB, above the published optima:

| Technique | att48 | berlin52 | gr96 | kroA100 | ch150 | a280 | pcb442 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `random` | 237.52% | 206.34% | 448.94% | 546.14% | 610.49% | 1,075.90% | 1,298.17% |
| `nearest` | 13.02% | 8.47% | 15.82% | 16.05% | 8.96% | 15.39% | 16.55% |
| `local` | 0.24% | 0.00% | 0.64% | 0.47% | 0.64% | 2.64% | 2.95% |
| `tabu` | 2.33% | 2.65% | 3.95% | 1.95% | 2.32% | 4.03% | 3.10% |
| `annealing` | 0.55% | 0.00% | 0.55% | 0.45% | 1.16% | 1.16% | 1.51% |
| `ants` | 0.91% | 0.07% | 3.22% | 2.65% | 1.98% | 6.84% | 11.65% |
| `evolution` | 4.00% | 7.78% | 16.52% | 19.14% | 50.98% | 174.53% | 308.38% |
| `memetic` | 0.00% | 0.00% | 0.37% | 0.00% | 0.32% | 0.21% | 1.21% |

With a tenth of the budget and with ten times as much, on `uniform-250-6`. Here the gap is above the lower bound,
11,907, which is the same for the three budgets:

| Technique | 2,000 | 20,000 | 200,000 |
|---|---:|---:|---:|
| `nearest` | 19.29% | 18.01% | 18.01% |
| `local` | 6.23% | 5.13% | 4.48% |
| `tabu` | 12.31% | 5.95% | 4.99% |
| `annealing` | 4.49% | 2.24% | 1.60% |
| `ants` | 19.74% | 7.65% | 3.74% |
| `evolution` | 480.90% | 128.21% | 13.56% |
| `memetic` | 5.08% | 1.99% | 1.52% |

What the tables show, for these instances and these parameters:

- A recombination alone is slow: a child costs a whole tour, and 20,000 children are few for 250 cities. With a local
  search on one child in ten, the same algorithm is the best or close to it.
- Annealing needs its budget to cool. After a tenth of it, its best tour is still the one it started from.
- Tabu search looks at every move for each step and so makes few steps. It is the slowest of the three local
  searches here, and gains the most from more budget.
- The nearest neighbour has used up its tours, one per city, long before the end.
- The picture is much the same on the instances of TSPLIB, for which nothing was tuned. The memetic algorithm is first,
  or tied for first, on the seven. Annealing and the local search come next, and `local` is ahead of `annealing` on two of
  them.

These are medians of 20 runs on one instance each. Whether the differences can be told from luck is a question for
statistical tests. The [statistical comparison](../heuristic-comparison/README.md) does them on 24 other instances, with the
runs that `--csv` and `--curves` write:

| File | Columns |
|---|---|
| `--csv` | `instance,cities,technique,seed,budget,reads,candidates,cost,reference,reference_from` |
| `--curves` | `instance,technique,seed,budget_used,cost`, with `--parts` lines per run; `cost` is empty while there is no tour |

With the same seed, the four techniques that start from the nearest neighbour start from the same city. Apart from
that, the same seed in two techniques means nothing.

## Tests

```sh
./run metaheuristics/travelling-salesman test
```

They run with AddressSanitizer and UndefinedBehaviorSanitizer, and each prints the sentence that it shows.

- **The format** ([instance_test.cpp](tests/instance_test.cpp)): each distance function on cases computed by hand,
  `GEO` against the formula of haversines on 2,000 pairs, the nine matrix formats, and mistakes with their lines.
- **Every technique** ([search_test.cpp](tests/search_test.cpp)), on 16 instances, of 3 cities up, with cities in one
  place and with distances that no map has: the tour is a permutation with the reported length, the budget is
  respected, the log goes down, and no tour is below the shortest one or the lower bound.
- **The same seed, the same result,** down to the log, for one thread or seven; and a run with a smaller budget is the
  beginning of a longer one, except for annealing, whose temperature follows the budget.
- **The count of the budget,** against what each technique must have read.
- **Known answers:** all the techniques that go from tour to tour find the shortest tour of small instances, which the
  exact solution gives, and the exact solution is compared with every order of the cities.
- **The pieces:** a 2-opt move against the roads that it must change, a local optimum against every exchange of two
  roads, recombination against the roads of the parents.
- **The ideas:** tabu search without memory, annealing without heat and ants without pheromone give longer tours.
- **The files of TSPLIB** ([tsplib_test.cpp](tests/tsplib_test.cpp)), when they were fetched: the lengths that the manual
  gives for three tours, the 32 optimal tours of the package against the published lengths, the exact solution of three
  small instances, and every technique and the lower bound against five optima.
- **The command line** ([cli_test.cpp](tests/cli_test.cpp)): files that are written and read again, frames, colours
  and mistakes.

`build/checked/tests budget` runs only the tests whose sentence has that word.

## Limitations

- Symmetric instances only, up to 5,000 cities: the distances are kept in a table. Fixed edges and the special
  distance functions of the crystallography instances are not read.
- A move is 2-opt. The best programs for the problem use moves of three roads and more, such as those of Lin and
  Kernighan, and find shorter tours than these.
- Turning a piece of the tour around takes up to $n/2$ steps, which the budget does not count.
- Two machines with other mathematical libraries can round `exp`, `pow`, `cos` or `acos` differently in the last bit.
  The same seed can then give another tour in `annealing` and `ants`, and `GEO` another distance by one.
- The parameters were tuned by hand on a few instances, for one budget. A technique that is last in the tables is last
  with these parameters and this count.
- The lower bound takes $O(n^2)$ steps in each of up to 5,000 rounds: about a second for 250 cities.
- `--map` and `--watch` need a terminal with Braille characters.

## Beyond the assignment

- **The search, drawn while it runs:** `tsp solve examples/lakes.tsp --watch`, and `--svg` for a drawing.
- **Parameter tuning** with a fixed budget, over a grid of values: `tsp tune examples/lakes.tsp --with annealing --set
  hot=0.2,1,5 --set cold=0.005,0.05`.
- **A memetic algorithm,** the recombination and the local search together.
- **How good a tour is, without knowing the shortest:** the lower bound of Held and Karp. For `lakes.tsp` it is equal to
  the best tour, which proves that it is the shortest: `tsp bound examples/lakes.tsp`.
- **The exact solution** by dynamic programming, for 18 cities at most: `tsp exact examples/cafes.tsp --map`.
- **Instances with a known optimum,** on a circle and on a grid: `tsp generate grid 64`.
- **Comparisons on all the processors,** with every run in a CSV file.
- **A scripted tour:** `./run metaheuristics/travelling-salesman demo`, which stops with an error if a step does not
  show what it says.

The [SAT solver and reductions](../../theory-of-computation/sat-and-reductions/README.md) take the other way out of a
hard problem: an exact search that answers for sure and may take too long.

## References

- REINELT, G. TSPLIB—A Traveling Salesman Problem Library. ORSA Journal on Computing, 3(4), 1991. DOI
  10.1287/ijoc.3.4.376.
- REINELT, G. TSPLIB95. Universität Heidelberg, [manual](https://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/tsp/tsp95.pdf)
  and [FAQ](https://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/tsp/TSPFAQ.html).
- CROES, G. A. A Method for Solving Traveling-Salesman Problems. Operations Research, 6(6), 1958. DOI
  10.1287/opre.6.6.791.
- BENTLEY, J. J. Fast Algorithms for Geometric Traveling Salesman Problems. ORSA Journal on Computing, 4(4), 1992. DOI
  10.1287/ijoc.4.4.387.
- GLOVER, F. Tabu Search—Part I. ORSA Journal on Computing, 1(3), 1989. DOI 10.1287/ijoc.1.3.190.
- KIRKPATRICK, S.; GELATT, C. D.; VECCHI, M. P. Optimization by Simulated Annealing. Science, 220(4598), 1983. DOI
  10.1126/science.220.4598.671.
- DORIGO, M.; MANIEZZO, V.; COLORNI, A. Ant system: optimization by a colony of cooperating agents. IEEE Transactions on
  Systems, Man, and Cybernetics, Part B, 26(1), 1996. DOI 10.1109/3477.484436.
- STÜTZLE, T.; HOOS, H. H. MAX–MIN Ant System. Future Generation Computer Systems, 16(8), 2000. DOI
  10.1016/S0167-739X(00)00043-1.
- EIBEN, A. E.; SMITH, J. E. Introduction to Evolutionary Computing. 2. ed. Springer, 2015.
- HELD, M.; KARP, R. M. A Dynamic Programming Approach to Sequencing Problems. Journal of the Society for Industrial and
  Applied Mathematics, 10(1), 1962. DOI 10.1137/0110015.
- HELD, M.; KARP, R. M. The Traveling-Salesman Problem and Minimum Spanning Trees. Operations Research, 18(6), 1970. DOI
  10.1287/opre.18.6.1138.
- MATSUMOTO, M.; NISHIMURA, T. Mersenne twister. ACM Transactions on Modeling and Computer Simulation, 8(1), 1998. DOI
  10.1145/272991.272995.

See the [metaheuristics references](../../docs/references/metaheuristics.md).
