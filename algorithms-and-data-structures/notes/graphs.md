**English** · [Português](graphs.pt-BR.md)

# Graphs

A graph is a set of vertices and a set of edges, each edge joining two vertices. Roads between towns,
links between pages and wires between machines are graphs, and many questions about them come down to two
tasks: walking a graph from a vertex, and choosing a cheapest set of edges that keeps it connected.

**Before reading:** arrays and matrices, recursion, and the queue and stack of the
[data structures](../data-structures/README.md) area.
**In this repository:** [graph search](../graphs/graph-search/README.md) and
[minimum spanning tree](../graphs/minimum-spanning-tree/README.md).
**After reading:** [Shortest paths and topological sort](shortest-paths.md), on graphs with weights and directions,
[Maximum flow](maximum-flow.md), [Graph colouring](graph-colouring.md), and
[Drawing an algorithm step by step](drawing-algorithms.md), with a picture of each step of the searches and the trees.

All the graphs here are undirected: an edge between $u$ and $v$ can be walked both ways. $V$ is the number
of vertices and $E$ the number of edges.

## Representing a graph

A program needs to answer "which vertices are next to this one?". The two works read the graph as one of two
matrices.

- In an **adjacency matrix** $A$, of size $V \times V$, the cell $A[u][v]$ holds the edge between $u$ and
  $v$: 1, or its weight, when there is one, and 0 when there is none. For an undirected graph the matrix is
  symmetric.
- In an **incidence matrix** $B$, of size $V \times E$, each column is an edge and each row a vertex: the
  column of an edge holds a nonzero value in the rows of its two vertices and 0 in the others.

### Worked example

The graph of the first test of the graph search has five vertices and the edges a = 0-1, b = 0-2,
c = 1-3, d = 2-3 and e = 3-4.

```mermaid
graph LR
    0 ---|a| 1
    0 ---|b| 2
    1 ---|c| 3
    2 ---|d| 3
    3 ---|e| 4
```

```text
adjacency            incidence
    0 1 2 3 4            a b c d e
0 [ 0 1 1 0 0 ]      0 [ 1 1 0 0 0 ]
1 [ 1 0 0 1 0 ]      1 [ 1 0 1 0 0 ]
2 [ 1 0 0 1 0 ]      2 [ 0 1 0 1 0 ]
3 [ 0 1 1 0 1 ]      3 [ 0 0 1 1 1 ]
4 [ 0 0 0 1 0 ]      4 [ 0 0 0 0 1 ]
```

Vertices 0 and 3 are not neighbours: $A[0][3] = 0$, and no column has a 1 in both row 0 and row 3. Vertices
2 and 3 are: $A[2][3] = 1$, and column d has a 1 in both rows.

### Cost

The adjacency matrix takes $\Theta(V^2)$ space and tells whether two vertices are neighbours in $O(1)$; the
incidence matrix takes $\Theta(V \cdot E)$ space and needs $O(E)$ for the same question. The spanning tree
program turns either matrix into adjacency lists, one list of neighbours per vertex, which take
$\Theta(V + E)$ space.

### In the code

`graph_search.cpp` answers the question in `adjacent()`, which reads a cell of the adjacency matrix or
looks for an edge whose column has both vertices:

```cpp
for (int k = 0; k < e; k++)
    if (i != j && G[i][k] && G[j][k])
        return true;
```

## Depth-first search

Go as deep as possible before going back: from a vertex, move to a neighbour that was not visited yet, and
from there to one of its neighbours, and so on; when a vertex has no unvisited neighbour left, go back to
the vertex you came from and try its next neighbour.

### How it works

```text
dfs(u):
    mark u as visited and print it
    for each neighbour w of u, in increasing order:
        if w is not visited:
            dfs(w)
```

The recursion keeps the path back; an explicit stack would do the same.

### Worked example

From vertex 0 in the graph above:

| Step | Visit | Unvisited neighbours, in order | Next |
|---|---|---|---|
| 1 | 0 | 1, 2 | 1 |
| 2 | 1 | 3 | 3 |
| 3 | 3 | 2, 4 | 2 |
| 4 | 2 | none (0 and 3 are visited) | back to 3 |
| 5 | 4 | none | back to 3, 1, 0: done |

The order is 0, 1, 3, 2, 4, the line `0, 1, 3, 2, (4),` that the program prints in its first test.

### Cost

Each vertex is visited once, and a visit reads the whole row of its vertex in the adjacency matrix:
$O(V^2)$ time. With adjacency lists each edge is looked at twice, once from each end, for $O(V + E)$. The
recursion can go $V$ levels deep.

### In the code

`depth_first_search()` in `graph_search.cpp` follows the pseudocode. For the incidence matrix it puts the
other end of each edge of the vertex in a priority queue and takes the smallest. All the levels of the recursion
share that queue, so the next vertex can be a neighbour of an earlier one, and the order can be another one than
with the adjacency matrix.

## Breadth-first search

Visit the vertices in rings around the start: first all its neighbours, then all the new neighbours of
those, and so on. The first time the search reaches a vertex, it is by a path with the fewest edges.

### How it works

```text
bfs(s):
    mark s as visited; queue = [s]
    while the queue is not empty:
        u = take the first vertex of the queue
        for each neighbour w of u, in increasing order:
            if w is not visited:
                mark w as visited and print it
                put w at the end of the queue
```

### Worked example

From vertex 0 in the same graph:

| Taken from the queue | New neighbours, printed | Queue after |
|---|---|---|
| (start) | | 0 |
| 0 | 1, 2 | 1, 2 |
| 1 | 3 | 2, 3 |
| 2 | none (3 is visited) | 3 |
| 3 | 4 | 4 |
| 4 | none | empty |

The program prints `Frontier: {1, 2, 3, (4), }.`, and the rings are:

```mermaid
graph LR
    subgraph ring0 ["0 edges"]
        n0["0"]
    end
    subgraph ring1 ["1 edge"]
        n1["1"]
        n2["2"]
    end
    subgraph ring2 ["2 edges"]
        n3["3"]
    end
    subgraph ring3 ["3 edges"]
        n4["4"]
    end
    ring0 --> ring1 --> ring2 --> ring3
```

### Cost

As for the depth-first search: $O(V^2)$ with an adjacency matrix and $O(V + E)$ with lists, and a queue of
at most $V$ vertices.

### In the code

`breadth_first_search()` keeps the queue in an array, between `queue_begin` and `queue_end`, and goes on
`while (queue_begin < queue_end)`: when the two are equal, the queue is empty.

## Minimum spanning tree

A spanning tree of a connected graph is a set of $V - 1$ of its edges that joins every vertex without a
cycle. When the edges have weights, a minimum spanning tree is one whose total weight is the smallest. Both
algorithms below rest on the same fact: for any way of splitting the vertices in two groups, the lightest
edge between the groups belongs to some minimum spanning tree.

### Prim's algorithm

Grow one tree from a start vertex, always adding the lightest edge that leaves it.

```text
prim(s):
    tree = {s}; queue = the edges of s, by weight
    while the queue is not empty:
        take the lightest edge (u, w) from the queue
        if w is not in the tree:
            add w and the edge to the tree
            put the edges of w in the queue
```

### Worked example

The first test graph of the spanning tree program, from vertex 0:

```mermaid
graph LR
    0 ---|7| 1
    0 ---|5| 3
    1 ---|8| 2
    1 ---|9| 3
    1 ---|7| 4
    2 ---|5| 4
    3 ---|15| 4
    3 ---|6| 5
    4 ---|8| 5
    4 ---|9| 6
    5 ---|11| 6
```

| Step | Tree before | Lightest edge leaving it | Added |
|---|---|---|---|
| 1 | {0} | 0-3 (5) | 3 |
| 2 | {0, 3} | 3-5 (6) | 5 |
| 3 | {0, 3, 5} | 0-1 (7) | 1 |
| 4 | {0, 1, 3, 5} | 1-4 (7) | 4 |
| 5 | {0, 1, 3, 4, 5} | 4-2 (5) | 2 |
| 6 | {0, 1, 2, 3, 4, 5} | 4-6 (9) | 6 |

The cost is $5 + 6 + 7 + 7 + 5 + 9 = 39$, and the program prints the same six edges in this order.

### Kruskal's algorithm

Go through all the edges from the lightest, keeping each one that joins two vertices not yet connected by
the edges kept so far.

```text
kruskal():
    each vertex starts as a tree of its own
    for each edge (u, w), from the lightest:
        if u and w are in different trees:
            keep the edge and join the two trees
```

A **union-find** structure keeps the trees: each vertex points to a parent, the root of a tree points to
itself, `find` follows the parents to the root, and `union` makes one root point to the other.

### Worked example

The same graph, its edges sorted by weight:

| Edge | Weight | Same tree? | Kept |
|---|---|---|---|
| 0-3 | 5 | no | yes |
| 2-4 | 5 | no | yes |
| 3-5 | 6 | no | yes |
| 0-1 | 7 | no | yes |
| 1-4 | 7 | no: it joins {0, 1, 3, 5} and {2, 4} | yes |
| 1-2 | 8 | yes | no |
| 4-5 | 8 | yes | no |
| 1-3 | 9 | yes | no |
| 4-6 | 9 | no | yes |
| 5-6 | 11 | yes | no |
| 3-4 | 15 | yes | no |

Six edges are kept, for the same cost of 39. The tree has the edge 4-6, the ninth in the sorted list.

### Cost

Prim's algorithm, with a binary heap, puts each edge in the queue at most twice: $O(E \log E)$. Kruskal's
sorts the edges in $O(E \log E)$; with union by rank, each `find` takes $O(\log V)$, so the loop takes
$O(E \log V)$, and the sort dominates.

### In the code

`prim()` in `minimum_spanning_tree.cpp` uses a `priority_queue` of negated weights, so that the largest
element is the lightest edge. `kruskal()` sorts `edge_list` and goes over all of it with `UnionFind`.

## Common mistakes

- **Stopping Kruskal's algorithm too early.** Going through only the first $V$ edges of the sorted list
  misses an edge that the tree needs whenever it is further down: in the worked example, 4-6 is the ninth.
  Go through all the edges, or stop when $V - 1$ were kept.
- **Reading an incidence matrix as an adjacency matrix.** In an incidence matrix the columns are edges, so
  `B[u][w]` says whether $u$ touches edge $w$, not whether $u$ and $w$ are neighbours.
- **An off-by-one in a queue kept in an array.** With the next free position in `end`, the queue is empty
  when `begin == end`; going on while `begin <= end` takes a value that was never queued.
- **Marking a vertex when it is taken, not when it is queued.** In a breadth-first search, mark a vertex as
  soon as it goes into the queue, or it can go in more than once.

## Check yourself

1. In the graph of the searches, why does the breadth-first search from 0 reach 3 before 4, and the
   depth-first search reach 3 before 2?
2. Which edge does Prim's algorithm add first when it starts from vertex 6 of the spanning tree example?
   Check it with
   `./run algorithms-and-data-structures/graphs/minimum-spanning-tree run < algorithms-and-data-structures/graphs/minimum-spanning-tree/tests/minimum_spanning_tree/case_0_adjacency.in`.
3. Follow Kruskal's algorithm by hand on the second test graph of the spanning tree program, drawn in its
   README, and compare the edges you keep with the ones the program prints.
4. A graph has 1000 vertices and 1500 edges. How many cells does each matrix take, and how many entries do
   the adjacency lists hold?

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Breadth-first and depth-first search, and minimum spanning trees.
- DASGUPTA, S.; PAPADIMITRIOU, C.; VAZIRANI, U. Algoritmos. 1. ed. McGraw-Hill Brasil, 2009. Graph search and minimum spanning trees, in a shorter text.

The ISBN of each book is in the [references of the area](../../docs/references/algorithms-and-data-structures.md).
