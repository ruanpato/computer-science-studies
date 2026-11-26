**English** · [Português](README.pt-BR.md)

# Graphs

Two programs in C++ that read a graph as an adjacency or an incidence matrix: one searches it depth first
and breadth first between two vertices, and the other finds a minimum spanning tree with Prim's and
Kruskal's algorithms.

| | |
|---|---|
| Area | Algorithms and data structures |
| Language and tools | C++17; GCC, Make, clang-format and Valgrind |
| Runs in | `c-cpp` |

## What it asks

| Folder | File | What it does |
|---|---|---|
| [graph-search](graph-search/) | `graph_search.cpp` | reads an unweighted graph as an adjacency or an incidence matrix, then, for each pair of vertices typed, prints the vertices a depth-first search and a breadth-first search visit from the first, with the second in parentheses |
| [minimum-spanning-tree](minimum-spanning-tree/) | `minimum_spanning_tree.cpp` | reads a weighted graph as an adjacency or an incidence matrix, turns it into adjacency lists, and from a menu prints the graph, its edges, the neighbours of a vertex, and the minimum spanning tree found by Prim's algorithm from a vertex or by Kruskal's |

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run algorithms-and-data-structures/graphs test     # build both programs and run the tests
./run algorithms-and-data-structures/graphs shell    # a shell in the image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. In the shell, `build/graph-search/graph_search`
and `build/minimum-spanning-tree/minimum_spanning_tree` run the programs, after `make`.

### Natively

In `algorithms-and-data-structures/graphs`:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `g++`, `make` and `valgrind` from the package manager | `make test` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) and GNU coreutils, for `timeout`; Valgrind does not run on recent macOS, and the test skips it when it is missing | `make test` |
| Windows | WSL, with the Linux requirements | `make test` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Example

The first test case of the search reads a graph of five vertices, with the edges 0-1, 0-2, 1-3, 2-3 and 3-4,
and searches from 0 to 4:

```text
$ make -s && build/graph-search/graph_search < tests/graph-search/graph_search/adjacency-paths.in | grep -A1 -E 'first search:|Current node' | head -n 5
Type the start vertex: Type the destination vertex: Depth-first search:
0, 1, 3, 2, (4),
Breadth-first search:
Current node: 0
Frontier: {1, 2, 3, (4), }.
```

Kruskal's tree for the first graph of the spanning tree program, with seven vertices and eleven edges:

```text
$ make -s && build/minimum-spanning-tree/minimum_spanning_tree < tests/minimum-spanning-tree/minimum_spanning_tree/case_0_adjacency.in | sed -n '/Edge     Weight/,/Cost = /p' | head -n 8
->  Edge     Weight
0 - 3    5
2 - 4    5
3 - 5    6
0 - 1    7
1 - 4    7
4 - 6    9
Cost = 39
```

## Concepts

- **Adjacency and incidence matrices.** In an adjacency matrix, row $i$ and column $j$ hold the edge between
  vertices $i$ and $j$; in an incidence matrix, the rows are the vertices, the columns are the edges, and
  each column marks the two vertices of its edge.
- **Depth-first and breadth-first search.** The depth-first search follows one neighbour as far as it can
  before it goes back, by recursion; the breadth-first search visits all the neighbours of a vertex before
  theirs, with a queue. Both take $O(V^2)$ on an adjacency matrix with $V$ vertices.
- **Minimum spanning tree.** Prim's algorithm grows the tree from one vertex, always adding the lightest
  edge that leaves it, from a priority queue; Kruskal's sorts the edges and adds each one that joins two
  different trees, with a union-find. Both give the same cost, $O(E \log E)$ for $E$ edges.

## Tests

[run-tests.sh](run-tests.sh) runs each program on every input in `tests/<program>/` and compares what it
prints with the recorded output next to it. When Valgrind is installed, each case also runs under it and
fails on any memory error or leak. `make` stops on any warning.

- `graph_search/adjacency-paths`: searches from 0 to 4 and from 4 to 0 in an adjacency matrix.
- `graph_search/incidence-path`: the same graph as an incidence matrix.
- `graph_search/incidence-edges-out-of-order`: an incidence matrix whose edge columns do not follow the
  vertices; both searches reach every vertex.
- `graph_search/two-components`: two searches in a graph of two components; each stays in its own.
- `graph_search/invalid-then-exit`: an invalid option, then the exit.
- `minimum_spanning_tree/case_0_adjacency` and `case_0_incidence`: a graph of seven vertices and eleven
  edges, in both matrices; Prim's tree from each vertex and Kruskal's cost 39.
- `minimum_spanning_tree/case_1_adjacency` and `case_1_incidence`: a graph of ten vertices and seventeen
  edges, in both matrices; the trees cost 57.
- `minimum_spanning_tree/vertex-and-invalid-option`: the neighbours of a vertex and an invalid option.

## Limitations

- Each program keeps the graph in a static matrix of 11234 by 11234 integers, about 500 MB of address
  space, of which only the part the graph uses is touched.
- The vertices are numbered from 0, while the graph search labels the rows of the matrix it reads from 1.
- The graph search counts an edge only where the matrix holds 1, so it reads unweighted graphs; the
  breadth-first search prints every vertex it reaches as one frontier.
- In the spanning tree program, an edge exists only where the matrix holds a value other than zero, and
  Kruskal's algorithm sorts the list of edges that option 4 prints. On a disconnected graph, Prim's algorithm gives the tree of the component of its
  first vertex, and Kruskal's a forest.
- The programs read with `cin` and do not check the values: a vertex outside the graph is read out of the
  bounds of the matrix.
