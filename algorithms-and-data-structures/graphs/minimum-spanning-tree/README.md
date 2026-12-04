**English** · [Português](README.pt-BR.md)

# Minimum spanning tree

A program in C++ that reads a weighted, undirected graph as an adjacency or an incidence matrix, turns it
into adjacency lists, and finds a minimum spanning tree with Prim's algorithm and with Kruskal's, from a
menu that also prints the graph, its edges and the neighbours of a vertex.

| | |
|---|---|
| Area | [Graphs](../README.md) |
| Language and tools | C++17; GCC, Make, clang-format and Valgrind |
| Runs in | `c-cpp` |

## What it asks

Read a connected graph with weights on its edges and find a set of edges that joins every vertex with the
smallest total weight, in two ways.

- The graph comes as an adjacency matrix ($V \times V$), whose cell holds the weight of the edge between
  two vertices, or as an incidence matrix ($V \times E$), whose column holds the weight of an edge at its
  two vertices. A zero means no edge.
- Prim's algorithm starts from a vertex typed in the menu and prints each edge as it joins the tree, then
  the cost.
- Kruskal's algorithm goes through the edges from the lightest and prints each one it keeps, then the cost.
- The menu also prints the adjacency list of each vertex, the list of edges, and the neighbours of one
  vertex.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run algorithms-and-data-structures/graphs/minimum-spanning-tree test     # build and run the tests
./run algorithms-and-data-structures/graphs/minimum-spanning-tree run      # run the program
./run algorithms-and-data-structures/graphs/minimum-spanning-tree shell    # a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `run` passes the keyboard, or a file
redirected into it, to the program.

### Natively

In `algorithms-and-data-structures/graphs/minimum-spanning-tree`:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `g++` and `make` from the package manager | `make && build/minimum_spanning_tree` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make && build/minimum_spanning_tree` |
| Windows | WSL, with the Linux requirements | `make && build/minimum_spanning_tree` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Input

In order: `1` for an adjacency matrix or `2` for an incidence matrix; the number of vertices; for an
incidence matrix, the number of edges; the cells of the matrix, row by row; then the options of the menu:
`1` prints the graph, `2` and a vertex runs Prim's algorithm from it, `3` runs Kruskal's, `4` prints the
edges, `5` and a vertex prints its neighbours, and `0` ends. The files in
[tests/minimum_spanning_tree](tests/minimum_spanning_tree/) follow this format.

### Example

Kruskal's tree for the second test graph, below:

```text
$ ./run algorithms-and-data-structures/graphs/minimum-spanning-tree run < algorithms-and-data-structures/graphs/minimum-spanning-tree/tests/minimum_spanning_tree/case_1_adjacency.in | sed -n '/Edge     Weight/,/Cost = /p' | head -n 11
->  Edge     Weight
3 - 6    3
4 - 5    4
0 - 1    6
3 - 5    6
4 - 8    6
6 - 9    6
2 - 6    8
7 - 9    8
0 - 2    10
Cost = 57
```

## The test graphs

In each graph the thick edges are the minimum spanning tree that both algorithms find.

`case_0_adjacency` and `case_0_incidence`: seven vertices and eleven edges, with a tree of cost 39.

```mermaid
graph LR
    0 ===|5| 3
    2 ===|5| 4
    3 ===|6| 5
    0 ===|7| 1
    1 ===|7| 4
    4 ===|9| 6
    1 ---|8| 2
    4 ---|8| 5
    1 ---|9| 3
    5 ---|11| 6
    3 ---|15| 4
```

`case_1_adjacency` and `case_1_incidence`: ten vertices and seventeen edges, with a tree of cost 57.

```mermaid
graph LR
    3 ===|3| 6
    4 ===|4| 5
    0 ===|6| 1
    3 ===|6| 5
    4 ===|6| 8
    6 ===|6| 9
    2 ===|8| 6
    7 ===|8| 9
    0 ===|10| 2
    1 ---|11| 3
    1 ---|12| 2
    2 ---|12| 3
    5 ---|12| 8
    8 ---|13| 9
    1 ---|14| 4
    2 ---|16| 7
    6 ---|16| 8
```

`vertex-and-invalid-option`: a path of four vertices.

```mermaid
graph LR
    0 ---|3| 1
    1 ---|2| 2
    2 ---|4| 3
```

## Concepts

- **Prim's algorithm.** Grow one tree from the start vertex: keep the edges that leave the tree in a
  priority queue, take the lightest, and if its other end is not in the tree yet, add the edge and queue the
  edges of that vertex. $O(E \log E)$ time with a binary heap.
- **Kruskal's algorithm.** Sort the edges by weight and go through them, keeping each edge whose two ends
  are in different trees; a union-find structure answers that and joins the two trees. $O(E \log E)$ time,
  for the sort.
- **Representations.** Both algorithms run on adjacency lists built from the matrix, so the matrix is read
  once, in $O(V^2)$ or $O(V \cdot E)$ time.

The full explanation is in [Graphs](../../notes/graphs.md), which follows both algorithms step by step
on the first test graph. [graph-drawings](../graph-drawings/README.md) draws each step of both, on the input files of
this work too.

## Tests

[run-tests.sh](run-tests.sh) runs the program on every input in `tests/minimum_spanning_tree/` and compares
what it prints with the recorded output next to it. When Valgrind is installed, each case also runs under it
and fails on any memory error or leak; `make` stops on any warning.

- `case_0_adjacency` and `case_0_incidence`: the first graph in each kind of matrix; it prints the graph,
  the edges, Kruskal's tree and Prim's tree from each vertex, all of cost 39.
- `case_1_adjacency` and `case_1_incidence`: the same for the second graph, of cost 57.
- `vertex-and-invalid-option`: the neighbours of vertex 2 of the path, and an invalid option.

```sh
./run algorithms-and-data-structures/graphs/minimum-spanning-tree test
```

## Limitations

- The graph is kept in a static matrix of 11234 by 11234 integers, about 500 MB of address space, of which
  only the part the graph uses is touched.
- An edge exists only where the matrix holds a value other than zero, and an incidence matrix must hold the
  weight of an edge in exactly two rows of its column.
- Kruskal's algorithm sorts the list of edges that option 4 prints.
- On a disconnected graph, Prim's algorithm gives the tree of the component of its first vertex, and
  Kruskal's a forest.
- The program reads with `cin` and does not check the values: a cell or a vertex outside the graph is read
  out of the bounds of the matrix.
