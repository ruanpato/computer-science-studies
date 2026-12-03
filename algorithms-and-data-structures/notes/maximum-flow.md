**English** · [Português](maximum-flow.pt-BR.md)

# Maximum flow

Give each edge of a graph a capacity, such as litres per minute or carts per hour, and ask how much can go from one vertex to
another through the whole network at once. The answer comes with its own proof: a set of edges that has no room for more. The
same question solves problems that have no pipes in them, such as giving each person a task.

**Before reading:** [Graphs](graphs.md), for the breadth-first search.
**In this repository:** [maximum flow and graph colouring](../graphs/flow-and-colouring/README.md), whose sample graphs are
the examples here.

$V$ is the number of vertices and $E$ the number of edges. $c(e)$ is the capacity of the edge $e$, zero or more.

## Flows and cuts

A **flow** from a source $s$ to a sink $t$ gives a number $f(e)$ to each edge, with two rules.

- **Capacity.** $0 \leq f(e) \leq c(e)$.
- **Conservation.** What comes into a vertex goes out of it, in every vertex but $s$ and $t$.

The **value** of the flow is what leaves the source, less what comes back to it. By conservation, the same arrives at the
sink.

A **cut** puts every vertex on one of two sides, $s$ in $S$ and $t$ in $T$. Its **capacity** is the sum of the capacities of
the edges that go from $S$ to $T$; those that come back do not count. All that gets to the sink crosses from $S$ to $T$
somewhere, so for any flow and any cut

$$
\text{value of the flow} \leq \text{capacity of the cut}
$$

This makes a cut a certificate. When a flow and a cut have the same number, no flow is larger and no cut is smaller.

## The residual graph

The first idea that comes to mind is to look for a path from $s$ to $t$ with room in all of its edges, fill it, and repeat
until there is none. It can stop too early, because an early path may be in the way of two better ones. The repair is to let
a later path take back what an earlier one sent. From the vertices $u$ and $v$ of an edge $e$ from $u$ to $v$ there are two
moves:

- from $u$ to $v$, with room $c(e) - f(e)$: send more;
- from $v$ to $u$, with room $f(e)$: send less, and what arrived at $u$ goes another way.

The moves that have room are the **residual graph** of the flow, and a path from $s$ to $t$ in it is an **augmenting path**.
Filling one keeps both rules, and makes the value larger by the smallest room on the path.

An undirected edge can carry either way, up to its capacity. If it carries $f$ from $u$ to $v$, the room is $c - f$ that way
and $c + f$ the other way: stop what it carries, and then fill it backwards.

## The Edmonds-Karp algorithm

Ford and Fulkerson (1956) look for any augmenting path. With whole numbers each path adds at least 1, so the search ends, but
it can take as many paths as the value of the flow. In this graph, a search that always picks the edge in the middle sends 1
back and forth through it, 2,000,000 times:

```mermaid
graph LR
    s -->|1000000| a
    s -->|1000000| b
    a -->|1| b
    a -->|1000000| t
    b -->|1000000| t
```

Edmonds and Karp (1972) take a path with the **fewest edges**, which is what a breadth-first search finds. Here that is two
paths, whatever the capacities.

### How it works

```text
edmonds_karp(s, t):
    f[e] = 0 for every edge
    repeat:
        search breadth first from s, only through moves with room
        if t was not reached: stop
        amount = the smallest room on the path to t
        for each move of the path:
            add amount to f[e] if it goes along the edge, take it away if it goes against
    S = the vertices that the last search reached
```

### Worked example

The soup pipes of the castle, in litres per minute. Two pipes go from the tower to the belfry:

```mermaid
graph LR
    Kitchen -->|10| Dungeon
    Kitchen -->|8| Armoury
    Dungeon -->|10| Library
    Library -->|9| Banquet
    Armoury -->|6| Library
    Armoury -->|3| Dungeon
    Dungeon -->|2| Armoury
    Dungeon -->|5| Tower
    Tower -->|4| Belfry
    Tower -->|3| Belfry
    Belfry -->|6| Banquet
```

| Path | Smallest room | Value |
|---|---|---|
| Kitchen, Dungeon, Library, Banquet | 9, of Library-Banquet | 9 |
| Kitchen, Dungeon, Tower, Belfry, Banquet | 1, left in Kitchen-Dungeon | 10 |
| Kitchen, Armoury, Dungeon, Tower, Belfry, Banquet | 3, of Armoury-Dungeon | 13 |
| Kitchen, Armoury, Library, **back to** Dungeon, Tower, Belfry, Banquet | 1, left in Dungeon-Tower | 14 |

The last path gets to the library, whose pipe to the banquet is full. The library already had 9 litres from the dungeon. It
takes 1 from the armoury instead, and the dungeon sends that litre up the tower. The pipe from the dungeon to the library
goes from 9 down to 8, and no litre was ever sent back in the real pipes: the flow at the end is what counts.

One more search gets to the armoury, the library and the dungeon, and no further: Library-Banquet and Dungeon-Tower are full.
Those two pipes are a cut, and $9 + 5 = 14$ is the value of the flow.

### Why the last search gives a minimum cut

Let $S$ be what the last search reached. An edge from $S$ to $T$ has no room left, or its other end would be in $S$ too. An
edge from $T$ to $S$ carries nothing, or the search could have gone against it. So everything that crosses from $S$ to $T$
fills the edges of the cut, nothing comes back, and the value is the capacity of the cut. By the inequality above, the flow
is maximum and the cut is minimum. This is the **max-flow min-cut theorem**: the largest value of a flow is the smallest
capacity of a cut.

The cut says what to do about the soup. A larger pipe anywhere else changes nothing. There can be more than one minimum cut,
and this one is the closest to the source.

### Cost

A breadth-first search of a connected graph takes $O(E)$. What is left is the number of paths.

- The distance from $s$ to each vertex, in edges of the residual graph, never goes down. Filling a shortest path removes
  moves and adds only moves that go back along it, which lead from a farther vertex to a nearer one.
- Each path fills at least one move completely. For that move, from $u$ to $v$, to have room again, a later path has to go
  from $v$ to $u$. By then $u$ is at least 2 further from the source than it was. As no distance is over $V$, a move can be
  filled $O(V)$ times.
- There are $2E$ moves, so there are $O(V \cdot E)$ paths.

$$
T = O(V \cdot E^2)
$$

The capacities are not in it. The space is $O(V + E)$.

### In the code

`edmonds_karp()`, in `maximum_flow.cpp`, has no second graph. The function `room()` reads each move from the capacity and
from what the edge carries, and one line of it is the case of the undirected edge. Each augmenting path goes to an observer,
which is how `--steps` prints the table above.

## Matching as a flow

A graph is **bipartite** when its vertices have two sides and every edge goes from one to the other: monsters and quests,
where an edge says who would do what. A **matching** is a set of edges that share no vertex: each monster gets one quest at
most, and each quest one monster at most. The largest matching is a maximum flow:

```mermaid
graph LR
    source -->|1| Troll
    source -->|1| Ghost
    Troll --> bridge[guard-the-bridge]
    Troll --> tourists[scare-tourists]
    Ghost --> tourists
    bridge -->|1| sink
    tourists -->|1| sink
```

The source gives 1 to each monster, so no monster has two quests; each quest gives 1 to the sink, so no quest has two
monsters. The algorithm only adds whole numbers, so each edge in the middle carries 0 or 1, and those with 1 are the
matching. Going against an edge is a monster that gives its quest away and takes another one. Each path adds one pair and
there are at most $V / 2$ of them, so the time is $O(V \cdot E)$ in a connected graph.

### The proof that comes with it

Give the edges in the middle a capacity that no flow can reach. A minimum cut then has only edges of the source and of the
sink, and each of them belongs to one vertex. Those vertices **cover** the graph: an edge without an end among them would be
a way from the source to the sink that the cut does not stop. There are as many as there are pairs. In `quest-board.graph`,
the six vertices are two quests, guard-the-bridge and scare-tourists, and four monsters. Three trolls want only those two
quests, so one of them gets nothing in any matching.

That the largest matching of a bipartite graph is as large as its smallest cover is **Kőnig's theorem**, and here it is the
max-flow min-cut theorem in other clothes. In a graph that is not bipartite it can fail: a triangle has one pair at most, and
needs two vertices to cover it.

### How to know that a graph is bipartite

Search breadth first, and put each vertex on the other side of the one that found it. If an edge joins two vertices of the
same side, the ways back from both of them to where they meet, and that edge, are a cycle with an odd number of edges. No
graph with an odd cycle has two sides, as they would have to alternate around it. The program prints that cycle.

## Common mistakes

- **Forgetting the moves against the edges.** The program still prints a flow, and it can be too small. Compare its value
  with the capacity of the cut.
- **One edge for two opposite ones.** An edge from $a$ to $b$ and another from $b$ to $a$ have a capacity each. In a matrix
  where the room of one is added to the other, what each one carries is lost.
- **An undirected edge as two directed edges that both keep their flow.** The value is right, but both can carry at the same
  time. Subtract one from the other to say what the edge does.
- **Reading the cut from the full edges.** An edge can be full and not be in the cut: Kitchen-Dungeon carries 10 of 10. The
  cut comes from what the last search reached.
- **Capacities that overflow.** The sum of the edges that leave the source has to fit, and so does twice the capacity of an
  undirected edge.

## Check yourself

1. Which pipe of the castle would you enlarge first, and how much soup would arrive if it had no limit? Try it on a copy of
   the file.
2. Fill the paths of the worked example in another order, the one through the tower first. Are the edges at the end the same?
   Is the cut?
3. What is the maximum flow when the source has several vertices, such as two kitchens? Add one vertex and draw the edges.
4. How would you find how many roads can be closed before a village is cut off from the castle?
5. Why does the largest matching of a graph where every monster would do exactly three quests, and every quest has exactly
   three monsters, give every monster a quest? Use the cover.

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Flow networks, the two algorithms with their proofs, and bipartite matching.
- FORD, L. R.; FULKERSON, D. R. Maximal flow through a network. Canadian Journal of Mathematics, 8, 1956. The theorem of the minimum cut.
- EDMONDS, J.; KARP, R. M. Theoretical improvements in algorithmic efficiency for network flow problems. Journal of the ACM, 19(2), 1972. The path with the fewest edges, and the limit that does not depend on the capacities.

The DOI or ISBN of each one is in the [references of the area](../../docs/references/algorithms-and-data-structures.md).
