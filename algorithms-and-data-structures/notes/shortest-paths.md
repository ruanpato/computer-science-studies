**English** · [Português](shortest-paths.pt-BR.md)

# Shortest paths and topological sort

When the edges of a graph have weights, such as minutes, coins or kilometres, the question "how do I get there?"
becomes "what is the cheapest way there?". Three algorithms answer it, each with its own condition on the weights. The
last part of this text is about graphs without cycles, where the question is another one: in which order can things be
done?

**Before reading:** [Graphs](graphs.md), for the representations and the two searches, and the binary heap of
[Queues and heaps](queues-and-heaps.md).
**In this repository:** [shortest paths](../graphs/shortest-paths/README.md), whose sample graphs are the examples here,
and the [routing protocol](../../computer-networks/routing-protocol/README.md), where routers find shortest paths by
talking to their neighbours.

$V$ is the number of vertices and $E$ the number of edges. $w(u, v)$ is the weight of the edge from $u$ to $v$.

## The shortest path and relaxation

The **cost** of a path is the sum of the weights of its edges, and $\delta(s, v)$ is the lowest cost of a path from $s$
to $v$. It is 0 from a vertex to itself, along the path without edges, and there is none when no path exists. A path with
more edges can be the cheapest one.

Two facts carry all of what follows.

- **A piece of a shortest path is a shortest path.** If the cheapest way from $s$ to $v$ goes through $u$, its first part
  is a cheapest way from $s$ to $u$; with a cheaper one, the whole would get cheaper too.
- **Without a negative cycle, $V - 1$ edges are enough.** A path with $V$ edges or more goes through a vertex twice. The
  cycle in between costs zero or more, and the path without it costs the same or less.

The algorithms that start from one vertex $s$ keep a cost $d[v]$ for each vertex, that of the best path found so far, and
the edge by which that path arrives. At first $d[s] = 0$ and the others are infinite. **Relaxing** an edge asks whether it
helps:

```text
relax(u, v):
    if d[u] + w(u, v) < d[v]:
        d[v] = d[u] + w(u, v)
        previous[v] = the edge from u to v
```

$d[v]$ is always the cost of a real path, so it never goes below $\delta(s, v)$. Dijkstra's algorithm and the Bellman-Ford
algorithm relax the same edges, and the difference is the order. To read a path, follow `previous` from its end back to
$s$, and reverse what you read.

## Dijkstra's algorithm

If no weight is negative, the vertex with the lowest $d$ among those that are not done is done too. Any other path to it
would have to leave the finished vertices through one that already costs the same or more, and from there the cost does not
go down.

### How it works

```text
dijkstra(s):
    d[s] = 0; heap = {(0, s)}
    while the heap is not empty:
        (cost, u) = take the smallest out of the heap
        if u is done: go on with the next one
        mark u as done
        for each edge from u to v:
            relax(u, v); if d[v] went down, put (d[v], v) in the heap
```

A vertex whose cost goes down twice is in the heap twice. The entry with the lower cost comes out first, and the other one
is skipped. The textbooks often lower the entry in place instead, which needs a heap that knows where each vertex is.

### Worked example

The bread round of `bread-round.graph`, from the bakery. All roads go both ways; a second road from the square to the
castle, of 9 minutes, and one around the fountain are not drawn, and no road goes to the lighthouse.

```mermaid
graph LR
    Bakery ---|4| Square
    Bakery ---|2| Bridge
    Bridge ---|1| Square
    Bridge ---|8| Mill
    Square ---|6| Mill
    Square ---|5| Castle
    Mill ---|2| Swamp
    Castle ---|2| Swamp
    Castle ---|6| Dragon-Cave
    Swamp ---|3| Dragon-Cave
```

| Step | Taken | Its cost | Costs that go down |
|---|---|---|---|
| 1 | Bakery | 0 | Square to 4, Bridge to 2 |
| 2 | Bridge | 2 | Square to 3, Mill to 10 |
| 3 | Square | 3 | Mill to 9, Castle to 8 |
| 4 | Castle | 8 | Swamp to 10, Dragon-Cave to 14 |
| 5 | Mill | 9 | none: 9 + 2 is not below 10 |
| 6 | Swamp | 10 | Dragon-Cave to 13 |
| 7 | Dragon-Cave | 13 | none |

The costs come out in order, 0, 2, 3, 8, 9, 10, 13. The dragon is reached last, from the swamp, which was reached from the
castle, from the square, from the bridge: Bakery, Bridge, Square, Castle, Swamp, Dragon-Cave. The road from the bakery
straight to the square is not in it, because going by the bridge saves one minute.

### Where a negative weight breaks it

In `wizard-errands.graph` the farm reaches the market for 2 coins and the wizard for 5, and the wizard pays 4 to whoever
goes on to the market:

```mermaid
graph LR
    Farm -->|2| Market
    Farm -->|5| Wizard
    Wizard -->|-4| Market
    Market -->|3| Palace
    Market -->|6| Inn
    Palace -->|1| Inn
    Palace -->|1| Farm
```

The market comes out of the heap first, with 2, and is done; but by the wizard it costs $5 - 4 = 1$. The argument above
fails at "from there the cost does not go down". The program looks at every weight before it starts, and refuses the graph
when one is negative. Adding the same number to every weight, so that none is negative, does not help: it charges more to
the paths with more edges, and another path can become the cheapest.

### Cost

Each vertex is done once and each edge is relaxed once, from each side if it is undirected. An edge puts at most one entry
in the heap, and each entry goes in and comes out in $O(\log E)$, which is $O(\log V)$ when there are no parallel edges:

$$
T = O((V + E) \log V)
$$

The space is $O(V + E)$, counting the entries of the heap.

### In the code

`dijkstra()`, in `shortest_paths.cpp`, uses the heap in C of [data structures](../data-structures/heap/README.md). The
vertices that come out again are the line `if (taken[vertex]) continue;`.

## The Bellman-Ford algorithm

Relax every edge, in any order, and repeat. After one round, $d$ is right for every vertex with a cheapest path of one
edge; after two, for those of two edges; and, as $V - 1$ edges are enough, after $V - 1$ rounds it is right for all. No
condition on the weights is needed, only that no negative cycle is in reach.

### How it works

```text
bellman_ford(s):
    d[s] = 0
    repeat V - 1 times, or until a round changes nothing:
        for each edge from u to v: relax(u, v)
    for each edge from u to v:
        if relax(u, v) would still change d[v]: there is a negative cycle
```

### Worked example

From the farm, in the graph of the wizard, with the edges in the order of the file: Palace-Inn, Market-Palace, Market-Inn,
Wizard-Market, Farm-Market, Farm-Wizard, Palace-Farm.

| Round | Costs that go down | Farm | Market | Wizard | Palace | Inn |
|---|---|---|---|---|---|---|
| 1 | Market to 2, Wizard to 5 | 0 | 2 | 5 | | |
| 2 | Palace to 5, Inn to 8, Market to 1 | 0 | 1 | 5 | 5 | 8 |
| 3 | Inn to 6, Palace to 4 | 0 | 1 | 5 | 4 | 6 |
| 4 | Inn to 5 | 0 | 1 | 5 | 4 | 5 |
| 5 | none | 0 | 1 | 5 | 4 | 5 |

The cheapest path to the inn has four edges, Farm, Wizard, Market, Palace, Inn, and this order of the edges needs all the
$V - 1 = 4$ rounds. With the edges in the order of the path, one round would do.

### Negative cycles

When the edges of a cycle add up to less than zero, going around it once more makes any path through it cheaper. There is
no cheapest path to the vertices that the cycle reaches. In `goblin-market.graph`, cheese, candle, cat and back to cheese
costs $2 + 1 - 4 = -1$:

```mermaid
graph LR
    Purse -->|5| Cheese
    Purse -->|3| Umbrella
    Cheese -->|2| Candle
    Candle -->|1| Cat
    Cat -->|-4| Cheese
    Cat -->|7| Crown
    Umbrella -->|2| Soup
```

From the purse, the cost of the cheese goes down by 1 in every round: 4, 3, 2, 1, 0, -1. A cost that still goes down in
round $V$ belongs to a path with at least $V$ edges, so it goes around a negative cycle. Three things follow.

- **Which cycle.** Go $V$ steps back by `previous` from that vertex, to be sure of being inside the cycle and not on the
  way that leads out of it, and then follow `previous` until the same vertex comes again.
- **Which costs are lost.** Those of the vertices that the cycle reaches: the cheese, the candle, the cat and the crown.
  The umbrella and the soup are still right, with 3 and 5.
- **What does not matter.** A negative cycle that the start does not reach. From the umbrella, the goblins are not there.

In an undirected graph one edge with a negative weight is already a negative cycle: go and come back.

### Cost

At most $V$ rounds over $E$ edges, $O(V \cdot E)$ time, and $O(V)$ space. On random graphs a few rounds are enough. The
README of the work has the times of both cases.

### In the code

`bellman_ford()` goes through the list of edges, and not through the lists of each vertex. Round $V$ is the same loop with
`last_round` true, where a cost that goes down becomes `UNBOUNDED`. `spread_unbounded()` then gives that mark to all that
those vertices reach.

## The Floyd-Warshall algorithm

To know the cost between every pair of vertices, number them from 0 to $V - 1$ and ask first for the paths whose inner
vertices are all among the first $k$. With $k = 0$ there are no inner vertices, only the edges. Letting the paths go through
vertex $k$ too, the best one from $i$ to $j$ either does not use it or goes from $i$ to $k$ and from $k$ to $j$:

$$
d_{k+1}[i][j] = \min\left(d_k[i][j], d_k[i][k] + d_k[k][j]\right)
$$

### How it works

```text
floyd_warshall():
    d[i][j] = 0 if i = j, the weight of the edge if there is one, and infinite if not
    for k from 0 to V - 1:
        for each i, for each j:
            if d[i][k] + d[k][j] < d[i][j]:
                d[i][j] = d[i][k] + d[k][j]
                first[i][j] = first[i][k]
```

One matrix is enough: while the paths start to go through $k$, the row and the column of $k$ do not change, because
$d[k][k] = 0$. `first[i][j]` is the first edge of the path, and the rest of the path is read by going on from the vertex
where that edge ends.

### Worked example

The graph of the wizard. Before anything, and after the paths may go through the farm and the market:

```text
only the edges                           through Farm and Market
        Farm  Market  Wizard Palace Inn          Farm  Market  Wizard Palace Inn
Farm       0       2       5      -   -  Farm       0       2       5      5   8
Market     -       0       -      3   6  Market     -       0       -      3   6
Wizard     -      -4       0      -   -  Wizard     -      -4       0     -1   2
Palace     1       -       -      0   1  Palace     1       3       6      0   1
Inn        -       -       -      -   0  Inn        -       -       -      -   0
```

From the farm to the palace, 5 is $2 + 3$, through the market. When the paths may go through the wizard too, the market costs
the farm $5 - 4 = 1$ and the palace $5 + (-1) = 4$: the part from the wizard to the palace was already there, with its stop
at the market. `matrix --steps` prints all the matrices.

### Negative cycles here

The cost from a vertex on a negative cycle to itself goes below 0. The usual text of the algorithm runs to the end and then
looks at the diagonal, but by then the numbers may have grown exponentially with the number of vertices and may have
overflowed (Hougardy, 2010). The program looks at $d[k][k]$ before it uses $k$: when it is negative, every pair $i, j$
with a path from $i$ to $k$ and one from $k$ to $j$ is marked as having no lowest cost, and is not added to anything again.
The pairs without the mark are right.

### Cost

Three nested loops, $\Theta(V^3)$ time whatever the number of edges, and $\Theta(V^2)$ space.

## Which one to use

| | Dijkstra | Bellman-Ford | Floyd-Warshall |
|---|---|---|---|
| Answers | from one vertex | from one vertex | between every pair |
| Negative weights | no | yes | yes |
| Negative cycles | none are possible | finds one | finds the pairs that they spoil |
| Time | $O((V + E) \log V)$ | $O(V \cdot E)$ | $\Theta(V^3)$ |
| Space | $O(V + E)$ | $O(V)$ | $\Theta(V^2)$ |

For every pair in a graph without negative weights, Dijkstra's algorithm from each vertex takes $O(V (V + E) \log V)$: less
than $V^3$ when the graph is sparse, and more when it is dense. When every weight is the same, a breadth-first search is
enough, in $O(V + E)$.

## Topological sort

Now an edge from $a$ to $b$ says that $a$ comes before $b$: put the armour on before waking the dragon. A **topological
order** is a list of all the vertices in which every edge goes forward. If the graph has a cycle there is none, as each
vertex of the cycle would have to come before itself. If it has none, it is a **directed acyclic graph**, or DAG, and there
is always an order, often more than one.

### Kahn's algorithm

In a DAG some vertex has no edge coming in: walking backwards from any vertex has to stop somewhere, because it never
repeats one. That vertex can go first. Take it and its edges away, and what is left is a DAG again.

```text
kahn():
    entering[v] = the number of edges that come into v
    queue = the vertices with entering[v] = 0
    while the queue is not empty:
        take u out of the queue and put it at the end of the order
        for each edge from u to v:
            entering[v] = entering[v] - 1
            if entering[v] = 0: put v in the queue
    if the order does not have every vertex: there is a cycle
```

### By depth-first search

When a [depth-first search](graphs.md#depth-first-search) is done with a vertex, it has been through everything that the
vertex leads to. Put each vertex **in front of** the order when the search leaves it, and everything that comes after it is
already there. An edge to a vertex that the search has entered and not left yet closes a cycle: the path from that vertex
to here, and the edge back.

### Worked example

```mermaid
graph LR
    a --> b
    a --> c
    b --> d
    c --> d
```

| Kahn: taken | Edges still coming in (a, b, c, d) | Queue after |
|---|---|---|
| (start) | 0, 1, 1, 2 | a |
| a | 0, 0, 0, 2 | b, c |
| b | 0, 0, 0, 1 | c |
| c | 0, 0, 0, 0 | d |
| d | 0, 0, 0, 0 | empty |

| Depth-first search | Order so far |
|---|---|
| enters a, b and d; leaves d | d |
| leaves b | b, d |
| goes back to a, enters c; d was visited; leaves c | c, b, d |
| leaves a | a, c, b, d |

The orders a, b, c, d and a, c, b, d are different, and both are right: no edge says which of b and c goes first.

### When there is a cycle

In `permit-office.graph` the form needs a signature, the signature a stamp and the stamp the form. Kahn's algorithm takes
the ticket and stops, with three papers that wait for each other and one that waits for them. Every vertex that is left has
an edge from another one that is left, so going backwards among them never ends, and gets into the cycle in the end.

### Cost

Both look at each vertex and at each edge a fixed number of times: $\Theta(V + E)$ time and space.

### In the code

`topological_sort.cpp` has both. In `sort_by_kahn()` the queue and the order are the same vector, as a vertex that leaves
the queue goes to the end of the order. `sort_by_depth_first_search()` keeps the path of the search in a vector of its own
and not in the calls of a recursive function, so a path of 300,000 vertices does not overflow the stack of the program.

## Common mistakes

- **Giving Dijkstra's algorithm a negative weight.** It ends, and gives a wrong answer without a word. Check the weights
  first.
- **Adding to infinity.** With the largest integer as "no path", relaxing an edge from a vertex that was not reached
  overflows, and a huge negative cost appears. Test for it before adding.
- **Putting $k$ in the inner loop of Floyd-Warshall.** The vertex that the paths start to go through is the outer loop. With
  another order the program also ends, and some costs are too high.
- **Starting the cycle where it was detected.** The vertex that still goes down in round $V$ may be outside the cycle, after
  it. Go $V$ steps back first.
- **Reading a topological order as the only one.** Two programs can print different orders and both be right. Check each
  edge instead of comparing the lists.

## Check yourself

1. In the bread round, the swamp opens a shortcut of 5 minutes from the bakery. Which costs change? Add the line
   `edge Bakery Swamp 5` to a copy of the file inside the folder of the work, and run `path` on it.
2. Add 4 to every weight of the graph of the wizard, so that none is negative, and find the cheapest path from the farm to
   the palace again. Why is it another one?
3. How many rounds does the Bellman-Ford algorithm need on the example above if the edges are read in the order
   Farm-Wizard, Wizard-Market, Market-Palace, Palace-Inn, and then the rest?
4. Which weight of the edge from the cat to the cheese makes the cycle of the goblins cost exactly 0? Are the costs from the
   purse well defined then?
5. How many topological orders does the graph of a, b, c and d have? And with one more vertex, without edges?

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Topological sort and the three shortest-path algorithms, with the proofs.
- DASGUPTA, S.; PAPADIMITRIOU, C.; VAZIRANI, U. Algoritmos. 1. ed. McGraw-Hill Brasil, 2009. The same algorithms in a shorter text.
- BOAVENTURA NETTO, P. O. Grafos: teoria, modelos, algoritmos. 4. ed. E. Blücher, 2006. Graph theory and its algorithms, in Portuguese.
- DIJKSTRA, E. W. A note on two problems in connexion with graphs. Numerische Mathematik, 1(1), 1959. The first text of the algorithm, in three pages.
- BELLMAN, R. On a routing problem. Quarterly of Applied Mathematics, 16(1), 1958. The costs computed round after round.
- FLOYD, R. W. Algorithm 97: Shortest path. Communications of the ACM, 5(6), 1962. The three loops, in one page.
- WARSHALL, S. A theorem on Boolean matrices. Journal of the ACM, 9(1), 1962. The same loops, to find which vertices reach which.
- KAHN, A. B. Topological sorting of large networks. Communications of the ACM, 5(11), 1962. The algorithm that takes the vertices with nothing before them.
- HOUGARDY, S. The Floyd-Warshall algorithm on graphs with negative cycles. Information Processing Letters, 110(8-9), 2010. Why the diagonal has to be looked at during the loops.

The ISBN or DOI of each one is in the [references of the area](../../docs/references/algorithms-and-data-structures.md).
