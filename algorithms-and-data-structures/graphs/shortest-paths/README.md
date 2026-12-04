**English** · [Português](README.pt-BR.md)

# Shortest paths and topological sort

Dijkstra's, the Bellman-Ford and the Floyd-Warshall algorithms, and two topological sorts, on graphs with weights, in C++.
The program reads a graph from a file, prints the cheapest path and its cost, and can show each step of the algorithm. The
sample graphs have a bread round, a wizard with a cat, a market of goblins, a tea with a dragon and a permit office.

| | |
|---|---|
| Area | [Graphs](../README.md) |
| Language and tools | C++17, and the heap in C11; GCC, Make, clang-format, AddressSanitizer and UndefinedBehaviorSanitizer |
| Runs in | `c-cpp` |

## What it asks

Find the cheapest paths of a graph with weights and an order for the vertices of a directed graph without cycles, each in
more than one way, on the graphs of the [search](../graph-search/README.md) and of the
[spanning tree](../minimum-spanning-tree/README.md) programs, extended with weights and directions.

- **Dijkstra's algorithm** with a binary heap, and the path to each vertex.
- **Bellman-Ford**, with negative weights, which finds a negative cycle when the start reaches one.
- **Floyd-Warshall**, the cost between every pair of vertices, and the path between any two.
- **Topological sort** by Kahn's algorithm and by depth-first search, which give a cycle when there is no order.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run algorithms-and-data-structures/graphs/shortest-paths test     # build and run the tests
./run algorithms-and-data-structures/graphs/shortest-paths demo     # play a scripted session, without input
./run algorithms-and-data-structures/graphs/shortest-paths run      # the help of the program
./run algorithms-and-data-structures/graphs/shortest-paths run path graphs/bread-round.graph Bakery --steps
./run algorithms-and-data-structures/graphs/shortest-paths shell    # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The names of the files start from the folder of the work,
which is where the program runs.

### Natively

In `algorithms-and-data-structures/graphs/shortest-paths`:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc`, `g++` and `make` from the package manager | `make && build/shortest_paths help` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make && build/shortest_paths help` |
| Windows | WSL, with the Linux requirements | `make && build/shortest_paths help` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows. `make` builds
[heap.c](../../data-structures/heap/heap.c) too, so it needs the whole repository and not only this folder.

### Commands

| Command | What it does |
|---|---|
| `path <file> <from> [<to>]` | the cheapest path between two vertices, edge by edge, or the cost and the path from one to every other |
| `matrix <file>` | the cost between every pair of vertices, by Floyd-Warshall; `--tsv` prints one line for each pair |
| `sort <file>` | a topological order by each algorithm, or a cycle |
| `show <file>` | the vertices and the edges that leave each one |
| `convert <file>` | the graph as a list of edges, also when the file has a matrix |
| `times [<vertices> ...]` | a timing comparison of the three shortest-path algorithms |

`--steps` shows what the algorithm does in `path`, `matrix` and `sort`. `--algorithm` chooses among `dijkstra`,
`bellman-ford` and `floyd-warshall`, or between `kahn` and `dfs`; without it, `path` uses Dijkstra's algorithm when no weight
is negative and Bellman-Ford when one is. `--no-color` and the `NO_COLOR` variable turn the colours off. The program ends with
0 when there is an answer, with 1 when there is none, such as no path, a negative cycle or a cycle in a sort, and with 2
when the command or the file is wrong.

### Example

```text
$ ./run algorithms-and-data-structures/graphs/shortest-paths run path graphs/bread-round.graph Bakery Dragon-Cave
Bakery -> Bridge -> Square -> Castle -> Swamp -> Dragon-Cave

  edge                  weight  so far
  Bakery -> Bridge           2       2
  Bridge -> Square           1       3
  Square -> Castle           5       8
  Castle -> Swamp            2      10
  Swamp -> Dragon-Cave       3      13

Cost 13, by Dijkstra's algorithm.
$ ./run algorithms-and-data-structures/graphs/shortest-paths run path graphs/goblin-market.graph Purse Crown
No path from Purse to Crown is the shortest. It can go around a negative cycle, and costs less each time.
Negative cycle: Cheese -> Candle -> Cat -> Cheese, -1 each time around
```

## The graph files

### The list of edges

Plain text, one thing per line. What follows a `#` is a comment, and empty lines do not count.

```text
# The first line says the kind of graph: directed or undirected.
directed
vertex Lighthouse        # a vertex
edge Bakery Bridge 2     # an edge: from, to and weight
edge Bridge Bakery       # without a weight, it is 1
```

| Part | What it can be |
|---|---|
| name | a word without spaces that does not start with `#` |
| weight | a whole number, negative too |
| order | the vertices are numbered from 0 in the order in which they appear, and the edges in the order of their lines |
| `vertex` | only needed for a vertex without edges, or to choose the order; a second line with the same name is an error |
| loops and parallel edges | allowed, each one on its line |

`convert` writes every graph in this format with a `vertex` line for every vertex, and then an `edge` line for every edge,
always with its weight. A program that reads its output can split each line at the spaces and look at the first word.

### The matrices of the other two programs

A file that starts with `1` or `2` is read as an adjacency or an incidence matrix, as in the input of the
[search](../graph-search/README.md) and of the [spanning tree](../minimum-spanning-tree/README.md): the graph is undirected
and the vertices are named 0, 1, 2 and so on. What comes after the matrix is the session that was typed in those programs, and
is not read. So their test files work here:

```sh
./run algorithms-and-data-structures/graphs/shortest-paths run convert ../graph-search/tests/graph_search/two-components.in
./run algorithms-and-data-structures/graphs/shortest-paths run path ../minimum-spanning-tree/tests/minimum_spanning_tree/case_0_adjacency.in 0 6
```

This work shares the files with those programs and not their code. Their graph is a static matrix inside each program, where a
zero is no edge; here it is a class with the lists of neighbours that the spanning tree program builds from its matrix, plus
directions, names, weights of zero and parallel edges.

### The sample graphs

| File | Graph | What it shows |
|---|---|---|
| [bread-round.graph](graphs/bread-round.graph) | undirected, with a loop, two parallel roads and a vertex that nothing reaches | Dijkstra's algorithm |
| [wizard-errands.graph](graphs/wizard-errands.graph) | directed, with a negative weight and no negative cycle | why Dijkstra's algorithm refuses it, and how Bellman-Ford and Floyd-Warshall solve it |
| [goblin-market.graph](graphs/goblin-market.graph) | directed, with a negative cycle | which costs a negative cycle spoils, and which it does not |
| [dragon-tea.graph](graphs/dragon-tea.graph) | directed, without cycles | topological orders |
| [permit-office.graph](graphs/permit-office.graph) | directed, with a cycle | no topological order |

## Concepts

- **Dijkstra.** Take the nearest vertex that is not done, whose cost is then final, and see if its edges give its neighbours
  a lower cost. The nearest one comes from a binary heap.
- **Bellman-Ford.** Go through all the edges and lower every cost that can be lowered, at most $V - 1$ times. If one more time
  still lowers a cost, there is a negative cycle.
- **Floyd-Warshall.** Keep the cost between every pair, and let the paths go through one more vertex at a time.
- **Kahn.** Take a vertex that no edge enters, remove its edges, and repeat. If none is left to take and there are still
  vertices, they have a cycle.
- **Sort by depth-first search.** Put each vertex in front of the order when the search leaves it. An edge to a vertex that the
  search is still in closes a cycle.

### Complexity and preconditions

| Algorithm | Function | Needs | Time | Extra space |
|---|---|---|---|---|
| Dijkstra | `dijkstra` | no negative weight in the graph | $O((V + E) \log V)$ | $O(V + E)$ |
| Bellman-Ford | `bellman_ford` | nothing; a negative cycle that the start reaches is reported | $O(V \cdot E)$ | $O(V)$ |
| Floyd-Warshall | `floyd_warshall` | nothing; the pairs that a negative cycle spoils are marked | $\Theta(V^3)$ | $\Theta(V^2)$ |
| Kahn | `sort_by_kahn` | a directed graph; a cycle is reported | $\Theta(V + E)$ | $\Theta(V)$ |
| Depth-first search | `sort_by_depth_first_search` | a directed graph; a cycle is reported | $O(V + E)$ | $\Theta(V)$ |

$V$ is the number of vertices and $E$ the number of edges.

The cases at the edge:

- **A negative weight and Dijkstra.** The whole graph is checked before the search, and the error names the edge.
- **A negative cycle.** Only the vertices that it reaches lose their cost, shown as `-inf`. One that the start does not reach
  changes nothing.
- **A vertex that is not reached** has the cost `-`, and is different from a cost of any size.
- **A loop** never makes a path shorter, and is a negative cycle when its weight is negative. **Of parallel edges**, the path has
  the cheapest one.
- **An undirected edge with a negative weight** is a negative cycle by itself, as it can be walked back and forth.
- **Overflow.** The sum of the absolute values of all the weights of a graph has to be less than $2^{62}$, or the file is
  refused. Then no path without a cycle leaves that limit, and the sum of two costs fits in 64 bits. With negative cycles,
  Bellman-Ford stops a cost as soon as it goes below that limit, and Floyd-Warshall marks the vertex before adding to it.

The full explanation is in [Shortest paths and topological sort](../../notes/shortest-paths.md), which follows every algorithm
step by step on the sample graphs.

## Using the algorithms from another program

Everything but `main.cpp`, `console.*` and `timing.*` is a small library, where each header says what its functions do, throw
and cost.

| Files in `src/` | What they have |
|---|---|
| `graph.*` | `Graph`: the vertices and their names, the edges, and the list of edges that leave each vertex |
| `graph_file.*` | reading the two kinds of file and writing the list of edges |
| `path.*` | `Path`: the vertices and the edges of a path or of a cycle |
| `shortest_paths.*` | the three shortest-path algorithms |
| `topological_sort.*` | the two sorts |
| `random_graph.*` | random graphs for the tests and the times |

A path has the numbers of its edges and not only its vertices, so a drawing can mark the right one of two parallel edges. Each
algorithm takes an optional function and calls it at each step, with the vertex, the edge and the costs at that moment. That is
how `--steps` works, and how [graph-drawings](../graph-drawings/README.md) draws each step. `main.cpp` has an example for each
one:

```cpp
#include "graph_file.h"
#include "shortest_paths.h"

Graph graph = read_graph_file("graphs/bread-round.graph");
ShortestPaths paths = dijkstra(graph, graph.find_vertex("Bakery"), [&](const SearchStep &step) {
    if (step.kind == SearchStep::Kind::relax)
        std::cout << graph.name(step.vertex) << " now costs " << step.costs[step.vertex] << '\n';
});
Path bread = paths.path_to(graph, graph.find_vertex("Dragon-Cave"));
```

For a program in another language, `convert` gives the graph and `matrix --tsv` the costs, as lines with the two names and the
cost separated by tabs. A pair without a path has no line, and one that a negative cycle spoils has the cost `-inf`.

[flow-and-colouring](../flow-and-colouring/README.md) is built this way: it compiles the graph, its files and the paths from this
folder. [graph-database](../../../databases/graph-database/README.md) reads the output of `convert` and `matrix --tsv` in Python.

The heap of `dijkstra()` is the one of [data-structures/heap](../../data-structures/heap/README.md), in C. It has no operation
to lower the priority of an item, so a vertex goes in again when its cost goes down, and the old entry is skipped when it
comes out.

## Tests

`make test` builds everything with warnings as errors and runs:

- **The unit tests**, in [tests/](tests/), with AddressSanitizer and UndefinedBehaviorSanitizer, which stop at an overflow or
  a memory error. A failure prints the file, the line and the condition that was false.
  - Small graphs whose costs were worked out by hand, and every case of the list above, with weights up to the limit.
  - 1500 random graphs of up to 6 vertices, compared with the costs found by trying every path and every cycle: directed and
    undirected, with loops, parallel edges, weights of zero, negative weights and negative cycles.
  - 240 random graphs of 20 to 49 vertices, where the algorithms have to agree on every pair. Every path has to follow the
    edges of the graph, cost what the algorithm says and repeat no vertex, and every negative cycle has to be one.
  - The topological orders of 800 random graphs are checked against the list of edges, and the cycles too. A path of 300,000
    vertices checks that the search does not use the stack of the program.
  - The files: both formats, and a message with the line for each mistake.
- **The recorded sessions**, in [tests/sessions/](tests/sessions/), with the plain program and with the sanitizers. Each file
  says in its first line what it demonstrates, and then has the arguments, what the program prints and how it ends. `make record`
  writes them again.
- **The demonstration**, where each step checks how the program ends and a piece of what it prints, and `times` on small graphs,
  which fails when two algorithms do not agree.

```sh
./run algorithms-and-data-structures/graphs/shortest-paths test
```

## Limitations

- The weights are whole numbers, with the limit on their sum given above.
- When several paths have the lowest cost, only one is shown, and of several negative cycles too.
- In an undirected graph with a negative weight, the cheapest path that does not repeat a vertex exists, but these algorithms do
  not look for it; they report the negative cycle.
- Floyd-Warshall keeps 12 bytes for each pair of vertices, 1.2 GB for 10,000 vertices, and the program does not refuse a graph
  for its size.
- In a list of edges, a typing mistake in the name of an edge adds a vertex. `show` helps to find it.
- A matrix is always of an undirected graph, and has no parallel edges and no edges of weight zero.
- The columns are aligned by bytes, so names with accents move the ones that come after them.

## Beyond the assignment

- A command line tool that reads a graph and prints the path, its cost and the steps of the algorithm:
  `./run algorithms-and-data-structures/graphs/shortest-paths run help`.
- The files of the two other graph programs as input: `run convert <file>`.
- A negative cycle is shown, with the vertices that it spoils, and the rest of the answer is still right.
- A timing comparison of the three algorithms: `run times`.

### The times

One run of `times` in the container, on a 13th-generation Intel Core i7, gave:

```text
Sparse: four edges for each vertex

  vertices  edges  one: Dijkstra  one: Bellman-Ford  rounds  all: Dijkstra  all: Floyd-Warshall
        50    200          0.004              0.001       4          0.202                0.077
       100    400          0.007              0.003       6          0.955                0.588
       200    800          0.018              0.009       7          4.074                3.289
       400   1600          0.040              0.020       8         21.092               27.704

Dense: half of the pairs of vertices have an edge

  vertices  edges  one: Dijkstra  one: Bellman-Ford  rounds  all: Dijkstra  all: Floyd-Warshall
        50   1247          0.011              0.006       4          0.618                0.178
       100   4961          0.030              0.025       4          3.635                1.342
       200  19974          0.107              0.177       7         21.348                8.369
       400  79716          0.279              0.615       7        117.850               57.018

The worst case of Bellman-Ford: a single path, with its last edge first

  vertices  edges  one: Dijkstra  one: Bellman-Ford  rounds  all: Dijkstra  all: Floyd-Warshall
        50     49          0.001              0.003      50          0.018                0.025
       100     99          0.001              0.011     100          0.068                0.164
       200    199          0.002              0.038     200          0.272                1.155
       400    399          0.005              0.153     400          1.185                8.696

Milliseconds, median of 5 runs, for directed graphs; the weights of the random ones are from 1 to 1000.
one: the paths from one vertex. all: the paths between every pair, which Dijkstra's algorithm
finds from one vertex at a time. rounds: how many times Bellman-Ford went through the edges.
```

- **Every pair.** Twice the vertices take Floyd-Warshall close to eight times longer, as $V^3$ says, whatever the number of
  edges. On the sparse graphs Dijkstra's algorithm from each vertex passes it between 200 and 400 vertices; on the dense ones
  Floyd-Warshall takes about half the time or less.
- **From one vertex.** On random graphs Bellman-Ford needs fewer than ten rounds, and its simple loop beats the heap while the
  graph is sparse. In its worst case it needs as many rounds as vertices, and takes four times longer for twice the vertices.
- The times under a hundredth of a millisecond are too short to compare, and other work on the machine changes all of them.

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- DIJKSTRA, E. W. A note on two problems in connexion with graphs. Numerische Mathematik, 1(1), 1959. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- BELLMAN, R. On a routing problem. Quarterly of Applied Mathematics, 16(1), 1958. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- FLOYD, R. W. Algorithm 97: Shortest path. Communications of the ACM, 5(6), 1962. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- WARSHALL, S. A theorem on Boolean matrices. Journal of the ACM, 9(1), 1962. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- KAHN, A. B. Topological sorting of large networks. Communications of the ACM, 5(11), 1962. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- HOUGARDY, S. The Floyd-Warshall algorithm on graphs with negative cycles. Information Processing Letters, 110(8-9), 2010. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
