**English** · [Português](README.pt-BR.md)

# Maximum flow and graph colouring

How much can go through a network, and how few colours are enough for a map? The program finds a maximum flow with a minimum
cut that proves it, by the Edmonds-Karp algorithm, and colours graphs with a greedy algorithm and with DSATUR, in C++. It can
show each step, and the sample graphs have the soup pipes of a castle, a quest board for monsters, kingdoms around a lake, a
masked ball and a camp of wizards.

| | |
|---|---|
| Area | [Graphs](../README.md) |
| Language and tools | C++17; GCC, Make, clang-format, AddressSanitizer and UndefinedBehaviorSanitizer |
| Runs in | `c-cpp` |

## What it asks

Two problems on the graphs, and on the files, of the [shortest paths](../shortest-paths/README.md).

- **Maximum flow** by the Edmonds-Karp algorithm, on a residual graph, with shortest augmenting paths found by breadth-first
  search.
- **What it carries:** the value of the flow, the flow on each edge and a minimum cut.
- **Greedy colouring** of the vertices in a given order.
- **DSATUR**, which takes at each step the vertex with the highest saturation degree, the number of different colours around
  it.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run algorithms-and-data-structures/graphs/flow-and-colouring test     # build and run the tests
./run algorithms-and-data-structures/graphs/flow-and-colouring demo     # play a scripted session, without input
./run algorithms-and-data-structures/graphs/flow-and-colouring run      # the help of the program
./run algorithms-and-data-structures/graphs/flow-and-colouring run flow graphs/soup-pipes.graph Kitchen Banquet --steps
./run algorithms-and-data-structures/graphs/flow-and-colouring shell    # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The names of the files start from the folder of the work,
which is where the program runs.

### Natively

In `algorithms-and-data-structures/graphs/flow-and-colouring`:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `g++` and `make` from the package manager | `make && build/flow_and_colouring help` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make && build/flow_and_colouring help` |
| Windows | WSL, with the Linux requirements | `make && build/flow_and_colouring help` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows. `make` also builds files of
[shortest-paths](../shortest-paths/README.md), so it needs the whole repository and not only this folder.

### Commands

| Command | What it does |
|---|---|
| `flow <file> <source> <sink>` | the maximum flow between two vertices, what each edge carries, and a minimum cut |
| `match <file>` | the largest set of edges that share no vertex, in a bipartite graph, and the vertices that prove it |
| `colour <file> [<vertex> ...]` | a colouring by the greedy algorithm and one by DSATUR |
| `compare [<vertices> ...]` | how many colours each algorithm uses on random graphs |

- `--steps` shows what the algorithm does, in `flow` and `colour`. `--tsv` prints the answer of these two commands as lines
  for another program, separated by tabs: the two ends, the capacity and the flow of each edge, or each vertex and its
  colour.
- `--algorithm` chooses among `greedy`, `dsatur` and `exact`, which finds the fewest colours in a graph of up to 60 vertices.
- The greedy algorithm goes in the order of the file. The vertices named in the command go first, in their order, and
  `--order degree` takes the rest from the one with the most neighbours to the one with the fewest.
- `--no-color` and the `NO_COLOR` variable turn the colours of the terminal off.

The program ends with 0 when there is an answer, with 1 when there is none, because the graph of a matching is not bipartite,
and with 2 when the command, the file or the graph is wrong.

### Example

```text
$ ./run algorithms-and-data-structures/graphs/flow-and-colouring run flow graphs/soup-pipes.graph Kitchen Banquet --steps
  step  path                                                                    sends  in all
     1  Kitchen -> Dungeon -> Library -> Banquet                                    9       9
     2  Kitchen -> Dungeon -> Tower -> Belfry -> Banquet                            1      10
     3  Kitchen -> Armoury -> Dungeon -> Tower -> Belfry -> Banquet                 3      13
     4  Kitchen -> Armoury -> Library <- Dungeon -> Tower -> Belfry -> Banquet      1      14

<- goes against an edge, and takes back what it carried.

The flow from Kitchen to Banquet is 14, with 4 paths.

  edge                carries  of
  Kitchen -> Dungeon       10  10
  Kitchen -> Armoury        4   8
  Dungeon -> Library        8  10
  Library -> Banquet        9   9  cut
  Armoury -> Library        1   6
  Armoury -> Dungeon        3   3
  Dungeon -> Armoury        0   2
  Dungeon -> Tower          5   5  cut
  Tower -> Belfry           4   4
  Tower -> Belfry           1   3
  Belfry -> Banquet         5   6
  Library -> Tower          0   0  cut
  Belfry -> Belfry          0  12

A minimum cut has 3 edges and capacity 14, the same as the flow.
  the side of Kitchen: Kitchen, Dungeon, Armoury, Library
  the side of Banquet: Banquet, Tower, Belfry
$ ./run algorithms-and-data-structures/graphs/flow-and-colouring run colour graphs/kingdoms.graph
Greedy, in the order of the file: 5 colours

  colour  vertices
       1  Moon, Gravel, Far-Marmalade
       2  Teapot, Pyjama
       3  Marmalade
       4  Turnip
       5  Lake

DSATUR: 4 colours

  colour  vertices
       1  Moon, Far-Marmalade, Lake
       2  Gravel, Marmalade
       3  Teapot, Turnip
       4  Pyjama
```

## The sample graphs

The files are lists of edges in [the format of the shortest paths](../shortest-paths/README.md#the-graph-files), where the
weight of an edge is its capacity. The matrices of the other two graph programs work too.

| File | Graph | What it shows |
|---|---|---|
| [soup-pipes.graph](graphs/soup-pipes.graph) | directed, with parallel pipes, two that go opposite ways, a loop and one without capacity | a flow whose last path takes back what the first one sent |
| [quest-board.graph](graphs/quest-board.graph) | undirected and bipartite | a matching, and why one troll has no quest |
| [kingdoms.graph](graphs/kingdoms.graph) | undirected, a ring of five around a lake | 4 colours, and an order that costs a fifth one |
| [masked-ball.graph](graphs/masked-ball.graph) | undirected and bipartite | an order where the greedy algorithm uses a colour for each couple, when two are enough |
| [wizard-camp.graph](graphs/wizard-camp.graph) | undirected, with 7 vertices | DSATUR uses 4 colours, and 3 are enough |

## Concepts

- **Residual graph.** From the two ends of an edge there are two moves: send what still fits, or take back what it carries. A
  path of such moves from the source to the sink makes the flow larger.
- **Edmonds-Karp.** Take an augmenting path with the fewest edges, by a breadth-first search, fill it, and repeat until there
  is none.
- **Minimum cut.** The vertices that the last search reached are one side of a cut whose capacity is the value of the flow.
  No flow can be larger than a cut, so both are proved.
- **Greedy colouring.** Give each vertex the first colour that no neighbour has. The number of colours depends on the order.
- **DSATUR.** Choose the next vertex while painting: the one that sees the most different colours; among equals, the one with
  the most neighbours without a colour; and then the first one of the graph.

### Complexity and preconditions

| Algorithm | Function | Needs | Time | Extra space |
|---|---|---|---|---|
| Edmonds-Karp | `edmonds_karp` | two different vertices, and no negative capacity | $O(V \cdot E^2)$ in a connected graph | $O(V + E)$ |
| Matching, as a flow | `largest_matching` | a bipartite graph | $O(V \cdot E)$ in a connected graph | $O(V + E)$ |
| Greedy colouring | `greedy_colouring` | no loops, and every vertex once in the order | $O(V + E)$ | $O(V + E)$ |
| DSATUR | `dsatur` | no loops | $O(V^2 + E)$ | $O(V \cdot k + E)$ |
| The fewest colours | `fewest_colours` | no loops, and at most 60 vertices | exponential in the worst case | $O(V \cdot k + E)$ |

$V$ is the number of vertices, $E$ the number of edges and $k$ the number of colours used.

The cases at the edge:

| In the graph | Flow | Colouring |
|---|---|---|
| parallel edges | each has its capacity and its flow | count once |
| edges in opposite directions | two edges, each with its capacity | count once |
| an undirected edge | carries either way, up to its capacity in all; `--tsv` shows a negative flow when it goes from the second vertex to the first | |
| a directed edge | carries one way | the direction does not count |
| a loop | carries nothing | an error that names the vertex: it would be its own neighbour |
| capacity 0 | as good as no edge, but it can be in the cut, where it adds nothing | an edge like the others |
| a negative weight | an error that names the edge | does not count |
| no way from the source to the sink | the flow is 0, and the cut has no capacity | |
| the source is the sink | an error | |
| capacities that could overflow | the file is refused: the sum of all the weights has to be less than $2^{62}$, so that the value and twice any capacity fit in 64 bits | the same |

The full explanation is in two notes, which follow the sample graphs step by step:
[Maximum flow](../../notes/maximum-flow.md) and [Graph colouring](../../notes/graph-colouring.md).

## Using the algorithms from another program

The graph, its files and the paths are those of
[shortest-paths](../shortest-paths/README.md#using-the-algorithms-from-another-program), compiled from that folder. Each
header here says what its functions do, throw and cost.

| Files in `src/` | What they have |
|---|---|
| `maximum_flow.*` | Edmonds-Karp, with the flow of each edge and a minimum cut |
| `matching.*` | the two sides of a bipartite graph or an odd cycle, and the largest matching |
| `colouring.*` | the greedy algorithm and two orders for it, DSATUR and the exact search |
| `comparison.*` | the table of `compare` |

Edmonds-Karp, the greedy algorithm and DSATUR take an optional function and call it at each step, with the path and the flow
of each edge, or the vertex and the colours at that moment. That is how `--steps` works:

```cpp
#include "graph_file.h"
#include "maximum_flow.h"

Graph graph = read_graph_file("graphs/soup-pipes.graph");
MaximumFlow soup = edmonds_karp(graph, graph.find_vertex("Kitchen"), graph.find_vertex("Banquet"),
                                [&](const Augmentation &step) { std::cout << step.value << " so far\n"; });
```

## Tests

`make test` builds everything with warnings as errors and runs:

- **The unit tests**, in [tests/](tests/), with AddressSanitizer and UndefinedBehaviorSanitizer, which stop at an overflow or
  a memory error. A failure prints the file, the line and the condition that was false.
  - Small graphs worked out by hand, with every row of the table above, and capacities at the limit.
  - 3200 random graphs, directed and undirected, with loops and parallel edges. In each one no edge carries more than it can,
    what comes into a vertex goes out of it, and the value is the capacity of the cut. In 2000 of them the value is also the
    smallest of all the cuts, tried one by one, and in 1000 it is the largest of all the flows, trying every whole number in
    every edge.
  - 2000 random graphs for the matching, against a search that takes or leaves each edge. Every edge has an end in the
    vertices of the proof, and a graph without two sides gets a cycle of its own with an odd number of edges.
  - Colourings where no edge joins two vertices of the same colour. The exact search gives the known numbers of rings,
    complete graphs, the graph of Petersen and graphs without triangles that need 4 and 5 colours, and agrees on 1100 random
    graphs with a second method, which works out the fewest colours of every set of vertices. DSATUR uses at most two colours
    on each of the bipartite graphs.
- **The recorded sessions**, in [tests/sessions/](tests/sessions/), with the plain program and with the sanitizers. Each file
  says in its first line what it demonstrates, and then has the arguments, what the program prints and how it ends.
  `make record` writes them again.
- **The demonstration**, where each step checks how the program ends and a piece of what it prints.

```sh
./run algorithms-and-data-structures/graphs/flow-and-colouring test
```

## Limitations

- Edmonds-Karp is the simplest algorithm whose time does not depend on the capacities, and not the fastest one: for large
  networks there are others, such as Dinic's and push-relabel, which are not here.
- The capacities are whole numbers, with the limit on their sum given above.
- Of several maximum flows, minimum cuts, matchings or colourings, only one is shown.
- A flow has one source and one sink. Several need an extra vertex in the file, with edges to each of them.
- The matching is for bipartite graphs only, and does not use weights.
- The greedy algorithm and DSATUR do not say whether their number of colours is the fewest, and the exact search stops at 60
  vertices.
- `compare` draws each edge of its random graphs on its own. Maps and timetables are not like that, and the differences there
  can be others.
- The columns are aligned by bytes, so names with accents move the ones that come after them.

## Beyond the assignment

- Bipartite matching through the maximum-flow code, with the proof that no pair is missing:
  `run match graphs/quest-board.graph`.
- The fewest colours of a small graph, to see where the two rules miss:
  `run colour graphs/wizard-camp.graph --algorithm exact`.
- A command line tool that shows each augmenting path and each choice of DSATUR: `--steps`.
- A comparison of the colourings on random graphs: `run compare`.

### The comparison

`run compare 10 20 50 100` draws 100 graphs for each row and prints the number of colours on average. The table of the graphs
with half of all the possible edges:

```text
  vertices  greedy  greedy by degree  DSATUR  fewest  DSATUR beats greedy  ties  loses
        10    4.37              4.06    3.98    3.97                   36    64      0
        20    6.91              6.32    5.99    5.71                   74    22      4
        50   12.98             11.87   10.95    9.42                   94     5      1
       100   21.30             19.81   18.15                          100     0      0
```

- **DSATUR against greedy.** The larger the graph, the more often it wins, and by more. Now and then greedy is lucky with the
  order of the file: 4 times in 100 with 20 vertices.
- **Against the fewest.** With 10 vertices DSATUR is almost always exact. With 50 it uses about one colour and a half too
  many, which is 16%.
- **Greedy by degree** is between the two, and costs no more than a sort.
- With 10% and with 90% of the edges the order is the same: DSATUR, greedy by degree, greedy.

The numbers come from the seed and do not change from one run to the next. `--seed` draws other graphs.

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- FORD, L. R.; FULKERSON, D. R. Maximal flow through a network. Canadian Journal of Mathematics, 8, 1956. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- EDMONDS, J.; KARP, R. M. Theoretical improvements in algorithmic efficiency for network flow problems. Journal of the ACM, 19(2), 1972. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- BRÉLAZ, D. New methods to color the vertices of a graph. Communications of the ACM, 22(4), 1979. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- WELSH, D. J. A.; POWELL, M. B. An upper bound for the chromatic number of a graph and its application to timetabling problems. The Computer Journal, 10(1), 1967. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- MYCIELSKI, J. Sur le coloriage des graphs. Colloquium Mathematicum, 3(2), 1955. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
