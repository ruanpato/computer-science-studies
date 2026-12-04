**English** · [Português](README.pt-BR.md)

# Graph search

A program in C++ that reads an undirected graph as an adjacency or an incidence matrix and, for each pair
of vertices typed, shows the order in which a depth-first search and a breadth-first search visit the
graph from the first vertex, with the second marked. It is a way to watch the two searches side by side on
the same graph.

| | |
|---|---|
| Area | [Graphs](../README.md) |
| Language and tools | C++17; GCC, Make, clang-format and Valgrind |
| Runs in | `c-cpp` |

## What it asks

Read a graph without weights and run both searches between two of its vertices.

- The graph comes as an adjacency matrix ($V \times V$) or as an incidence matrix ($V \times E$), chosen
  from a menu.
- The vertices are numbered from 0. Each pair of vertices typed starts both searches; the pair `-1 -1`
  ends the program.
- The depth-first search goes into the neighbours in increasing order, by recursion.
- The breadth-first search goes level by level, with a queue.
- Each search prints the vertices in the order it reaches them, with the destination in parentheses.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run algorithms-and-data-structures/graphs/graph-search test     # build and run the tests
./run algorithms-and-data-structures/graphs/graph-search run      # run the program
./run algorithms-and-data-structures/graphs/graph-search shell    # a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `run` passes the keyboard, or a file
redirected into it, to the program.

### Natively

In `algorithms-and-data-structures/graphs/graph-search`:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `g++` and `make` from the package manager | `make && build/graph_search` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make && build/graph_search` |
| Windows | WSL, with the Linux requirements | `make && build/graph_search` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Input

In order: `1` for an adjacency matrix or `2` for an incidence matrix; the number of vertices; for an
incidence matrix, the number of edges; the rows of the matrix; then pairs of start and destination
vertices, ending with `-1 -1`. The files in [tests/graph_search](tests/graph_search/) follow this format.

### Example

The graph of the first test, below, searched from 0 to 4:

```text
$ ./run algorithms-and-data-structures/graphs/graph-search run < algorithms-and-data-structures/graphs/graph-search/tests/graph_search/adjacency-paths.in | grep -A1 -E 'first search:|Current node' | head -n 5
Type the start vertex: Type the destination vertex: Depth-first search:
0, 1, 3, 2, (4),
Breadth-first search:
Current node: 0
Frontier: {1, 2, 3, (4), }.
```

## The test graphs

`adjacency-paths` and `incidence-path` read the same graph, once in each kind of matrix:

```mermaid
graph LR
    0 --- 1
    0 --- 2
    1 --- 3
    2 --- 3
    3 --- 4
```

`incidence-edges-out-of-order` has three edges whose columns do not follow the vertices: a = 0-3, b = 1-2
and c = 2-3.

```mermaid
graph LR
    0 ---|a| 3
    1 ---|b| 2
    2 ---|c| 3
```

`two-components` has two parts that no edge joins; a search from one never reaches the other.

```mermaid
graph LR
    0 --- 1
    2 --- 3
    2 --- 4
    3 --- 4
```

## Concepts

- **Depth-first search.** From a vertex, go to its first neighbour that was not visited, and from there to
  its first one, and so on; when there is none left, go back. Here the recursion keeps the way back.
- **Breadth-first search.** Visit every neighbour of the start, then every new neighbour of those, and so
  on, keeping in a queue the vertices whose neighbours were not looked at yet.
- **Cost.** With an adjacency matrix, each search looks at every cell of the row of each vertex it visits:
  $O(V^2)$ time. With the incidence matrix, finding the neighbours of a vertex goes through its edges and
  the vertices of each, $O(V \cdot E)$ per vertex.

The full explanation is in [Graphs](../../notes/graphs.md), with a worked example of each search.
[graph-drawings](../graph-drawings/README.md) draws both searches step by step, on the input files of this work too.

## Tests

[run-tests.sh](run-tests.sh) runs the program on every input in `tests/graph_search/` and compares what it
prints with the recorded output next to it. When Valgrind is installed, each case also runs under it and
fails on any memory error or leak; `make` stops on any warning.

- `adjacency-paths`: searches from 0 to 4 and from 4 to 0 in the first graph, as an adjacency matrix.
- `incidence-path`: the same graph and search, as an incidence matrix.
- `incidence-edges-out-of-order`: both searches from 0 reach 3, 2 and 1 through the edges a, c and b.
- `two-components`: a search from 2 stays in {2, 3, 4} and one from 0 in {0, 1}.
- `invalid-then-exit`: an invalid option of the menu, then the exit.

```sh
./run algorithms-and-data-structures/graphs/graph-search test
```

## Limitations

- The graph is kept in a static matrix of 11234 by 11234 integers, about 500 MB of address space, of which
  only the part the graph uses is touched.
- The vertices are numbered from 0, while the program labels the rows of the matrix it reads from 1.
- An edge counts only where the matrix holds 1, so the graph has no weights.
- The breadth-first search prints every vertex it reaches as one frontier, not one frontier per level.
- The program reads with `cin` and does not check the values: a vertex outside the graph is read out of
  the bounds of the matrix.
