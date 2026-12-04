**English** · [Português](README.pt-BR.md)

# Graphs

Five programs in C++. Two work on undirected graphs read as adjacency or incidence matrices: one searches a graph
depth first and breadth first, and the other finds a minimum spanning tree with Prim's and Kruskal's algorithms. The
third one reads the same matrices and lists of edges with names, weights and directions, and finds shortest paths and
topological orders. The fourth one reads the same files, and finds maximum flows, matchings and colourings. The fifth one
draws the steps of the searches, the spanning trees and the shortest paths.
Each folder is a work of its own, with its README, its tests and its commands.

| Work | What it does | Runs in |
|---|---|---|
| [graph-search](graph-search/README.md) | depth-first and breadth-first search between two vertices | `c-cpp` |
| [minimum-spanning-tree](minimum-spanning-tree/README.md) | Prim's and Kruskal's minimum spanning trees of a weighted graph | `c-cpp` |
| [shortest-paths](shortest-paths/README.md) | Dijkstra's, Bellman-Ford's and Floyd-Warshall's shortest paths, and two topological sorts, step by step | `c-cpp` |
| [flow-and-colouring](flow-and-colouring/README.md) | the Edmonds-Karp maximum flow with a minimum cut, bipartite matching, and greedy, DSATUR and exact graph colouring | `c-cpp` |
| [graph-drawings](graph-drawings/README.md) | a drawing of each step of the searches, the spanning trees and the shortest paths, in DOT and SVG, and a page that goes through them | `c-cpp` |

From the root of the repository:

```sh
./run algorithms-and-data-structures/graphs/graph-search test
./run algorithms-and-data-structures/graphs/minimum-spanning-tree test
./run algorithms-and-data-structures/graphs/shortest-paths test
./run algorithms-and-data-structures/graphs/shortest-paths demo
./run algorithms-and-data-structures/graphs/flow-and-colouring test
./run algorithms-and-data-structures/graphs/flow-and-colouring demo
./run algorithms-and-data-structures/graphs/graph-drawings test
./run algorithms-and-data-structures/graphs/graph-drawings demo
```

The full explanation is in [Graphs](../notes/graphs.md): the two matrices, both searches and both
spanning tree algorithms, with worked examples on the test graphs of these works. Weights, directions and topological
orders are in [Shortest paths and topological sort](../notes/shortest-paths.md), the problems of the fourth program in
[Maximum flow](../notes/maximum-flow.md) and [Graph colouring](../notes/graph-colouring.md), and the drawings in
[Drawing an algorithm step by step](../notes/drawing-algorithms.md).

[The graph files](shortest-paths/README.md#the-graph-files) describes the format of the lists of edges and converts the
matrices to it, for a program that has to read the graphs of these works.

## Related work

- In the [routing protocol](../../computer-networks/routing-protocol/README.md) of the computer networks area, each router
  finds its shortest paths from the costs that its neighbours tell it.
- [Graph algorithms in a graph database](../../databases/graph-database/README.md), in the databases area, loads the graphs of
  these works in Neo4j and compares the answers of its queries with those of the programs here.
