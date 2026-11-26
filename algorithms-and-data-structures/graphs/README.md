**English** · [Português](README.pt-BR.md)

# Graphs

Two programs in C++ on undirected graphs read as adjacency or incidence matrices: one searches a graph depth
first and breadth first, and the other finds a minimum spanning tree with Prim's and Kruskal's algorithms.
Each folder is a work of its own, with its README, its tests and its commands.

| Work | What it does | Runs in |
|---|---|---|
| [graph-search](graph-search/README.md) | depth-first and breadth-first search between two vertices | `c-cpp` |
| [minimum-spanning-tree](minimum-spanning-tree/README.md) | Prim's and Kruskal's minimum spanning trees of a weighted graph | `c-cpp` |

From the root of the repository:

```sh
./run algorithms-and-data-structures/graphs/graph-search test
./run algorithms-and-data-structures/graphs/minimum-spanning-tree test
```

The full explanation is in [Graphs](../notes/graphs.md): the two matrices, both searches and both
spanning tree algorithms, with worked examples on the test graphs of these works.

## Related work

- A study of graph algorithms in a graph database, Neo4j, is planned in the databases area: it loads the
  graphs of these works and compares the results of its queries with the programs here.
