**English** · [Português](graph-databases.pt-BR.md)

# Graph databases

A graph database keeps nodes and relationships where a relational one keeps rows, and its queries describe a piece of the
graph to look for. This note shows how such a query is read and run, which questions about paths the database answers by
itself, and what to do with the ones that it does not.

**Before reading:** [Graphs](../../algorithms-and-data-structures/notes/graphs.md), for the representations and the search in
breadth, and what a table and a join are.
**In this repository:** the [graph algorithms in Neo4j](../graph-database/README.md), whose queries are the examples here.
The graphs are the sample graphs of
[shortest-paths](../../algorithms-and-data-structures/graphs/shortest-paths/README.md#the-sample-graphs).

$V$ is the number of vertices and $E$ the number of edges.

## The property graph

A **property graph** has **nodes** and **relationships**. A node has any number of **labels**, which say what it is. A
relationship has one **type**, goes from one node to another, and can be a loop or parallel to another one. Both have
**properties**, which are names with values.

The bread round of a village, or three of its roads:

```mermaid
graph LR
    Bakery((Bakery)) -- "EDGE, weight: 4" --> Square((Square))
    Bakery -- "EDGE, weight: 2" --> Bridge((Bridge))
    Bridge -- "EDGE, weight: 1" --> Square
```

In a relational database it is two tables:

| place | |
|---|---|
| name | primary key |

| road | |
|---|---|
| u, v | foreign keys to `place` |
| minutes | |

There, going along a road is a join of `road` with itself, and the database finds the next rows by their values, with an
index or by reading the table. In a graph database a relationship is stored with its two ends, and a node leads to its
relationships, so going along one does not look anything up. The first node of a path still has to be found, and that takes
an index or a walk over the nodes of a label, as in any database.

There is always a direction in the relationship, and the query decides if it matters. Roads go both ways, so each one is
stored once and the queries ignore the arrow.

## A query is a pattern

In **Cypher**, the language of Neo4j, a query draws what it wants in text. Nodes are in round brackets and relationships in
square ones.

```cypher
MATCH (a:BreadRound {name: 'Bakery'})-[e:EDGE]-(b:BreadRound)
RETURN b.name, e.weight
```

`MATCH` finds every way to put nodes and relationships of the graph in the place of `a`, `e` and `b`, and each way is a row.
With `-->` in the place of `--` only relationships that leave `a` count. The clauses come one after another: each takes the
rows of the one before and gives rows to the next, and `WITH` between them chooses, sorts or groups.

### How it works

The database turns the query into a **plan**, a tree of operators. This one finds the bakery with an index on the name, and
then an operator called `Expand` goes along each relationship of the row it gets. `EXPLAIN` in front of a query shows the
plan without running it.

### A pattern with any length

A star after a relationship repeats it: `-[:EDGE]-*` is a path of zero or more. How many paths there are depends on what may
be repeated:

| Kind of path | What cannot repeat | In Cypher |
|---|---|---|
| walk | nothing | `REPEATABLE ELEMENTS`, and only with a maximum length |
| trail | a relationship | what `MATCH` does without other words |
| acyclic path | a node | `ACYCLIC` |

Without a rule, a graph with a cycle has infinitely many walks, and a query would never end. The rule of Cypher is the second
one. It makes every answer finite, and it does not make it small: the bread round has 8 vertices and 12 edges, and from the
bakery to the dragon's cave there are 20 acyclic paths and 138 trails.

## Paths with the fewest edges

Asking for the shortest of these paths does not mean listing them. `ANY SHORTEST` in front of the pattern tells the database
to search in breadth: first what is one relationship away, then two, and so on, where each node is reached for the first time
by a path with the fewest edges.

```cypher
MATCH path = ANY SHORTEST (:BreadRound {name: 'Bakery'})-[:EDGE]-*(b:BreadRound)
RETURN b.name, length(path)
```

When both ends are known, Neo4j searches from the two of them and stops when they meet. Each of the two searches goes half as
far, which saves a lot in a graph where each step reaches many more nodes than the one before.

"Shortest" is about the number of relationships and nothing else. `ANY` says that one path is enough when there are several,
and which one comes is not defined; `ALL SHORTEST` brings them all.

### The same in SQL

A recursive query in PostgreSQL does it too, when it is told how to go on and when to stop:

```sql
WITH RECURSIVE
  both_ways AS (
    SELECT u, v FROM road
    UNION SELECT v, u FROM road
  ),
  reached (place, roads) AS (
    SELECT 'Bakery', 0
    UNION
    SELECT both_ways.v, reached.roads + 1
    FROM reached JOIN both_ways ON both_ways.u = reached.place
    WHERE reached.roads < 7
  )
SELECT place, min(roads) AS roads
FROM reached
GROUP BY place
ORDER BY roads, place;
```

On the twelve roads of the bread round it gives the same numbers. It keeps going around the cycles until the limit of 7,
though, because a place reached again with another number of roads is a new row. The search in breadth goes to each place
once.

## Paths with the lowest cost

From the bakery to the square the fewest edges are 1, a road of 4 minutes, and over the bridge there are 2 edges and 3
minutes. A search in breadth does not find that, because it settles a node the first time that it sees it. Cypher has no
search by the sum of a property, and there are two ways to write one.

**Try every path.** List the acyclic paths, add the weights of each and keep the lowest sum. It is a short query, and the
number of paths grows so fast that it is of no use beyond small graphs.

**Work in rounds**, as the
[Bellman-Ford algorithm](../../algorithms-and-data-structures/notes/shortest-paths.md#the-bellman-ford-algorithm) does. Each
vertex has a cost, which starts at 0 for the first one and is missing for the others.

### How it works

```text
cost[start] = 0, and start has changed
for round = 1 to V:
    for each edge u -> v where u changed in the round before:
        offer cost[u] + weight to v
    each v takes its lowest offer, if it is lower than the cost it has, and has changed
what changed in round V is after a negative cycle, with all that it reaches
```

In a round, all the offers are collected before any cost is written. So after round $r$ each cost is at most that of the
cheapest walk with up to $r$ edges. A cheapest path without a negative cycle has at most $V - 1$ edges, and nothing is left
to change in round $V$.

### Worked example

The errands of a wizard, from the farm. The numbers are coins, and the market gives 4 back to a wizard.

```mermaid
graph LR
    Farm -- 2 --> Market
    Farm -- 5 --> Wizard
    Wizard -- "-4" --> Market
    Market -- 3 --> Palace
    Market -- 6 --> Inn
    Palace -- 1 --> Inn
    Palace -- 1 --> Farm
```

| Round | Who changed before | Lowest offers | What goes down |
|---|---|---|---|
| 1 | Farm | Market 2, Wizard 5 | both |
| 2 | Market, Wizard | Market 1, Palace 5, Inn 8 | the three |
| 3 | Market, Palace, Inn | Palace 4, Inn 6, Farm 6 | Palace, Inn |
| 4 | Palace, Inn | Inn 5, Farm 5 | Inn |
| 5 | Inn | none | nothing |

There are 5 vertices and round 5 changes nothing, so there is no negative cycle. The inn costs 5, by Farm, Wizard, Market,
Palace and Inn. The path with the fewest edges goes by the market only and costs 8.

### In the code

[cheapest-by-rounds.cypher](../graph-database/queries/cheapest-by-rounds.cypher) is this in one statement.
`UNWIND range(1, vertices)` makes a row for each round, and a subquery with `CALL` runs once for each row and sees what the
earlier ones wrote. A Cypher query has no variable that a loop could change, so the costs are written on the nodes and
removed in the end.

## Components

Two vertices are in the same **connected component** when a path joins them, with the directions ignored. In a program, one
search from any vertex marks a whole component, and the next search starts from a vertex without a mark.

A query describes an answer for each vertex, and has no marks. What it can say is: *the component of a vertex is the first
vertex, in some order, that it reaches*. All the vertices of a component reach the same ones, so they choose the same one.

```cypher
MATCH (v:BreadRound)
CALL (v) {
  MATCH ANY (v)-[:EDGE]-*(w:BreadRound)
  RETURN min(w.number) AS first
}
WITH first, collect(v.name) AS vertices
ORDER BY first
RETURN vertices
```

It is right and easy to read, and it searches from every vertex. In a component with $n$ vertices and $m$ edges that is $n$
searches of $O(n + m)$ each, in the place of one.

## Centrality

A **centrality** is a number that says how important the place of a vertex is in the graph. Counting its edges is the
simplest one, and only looks at the neighbours. **Closeness** looks at how far everybody is. The harmonic one adds, for each
other vertex, 1 divided by the number of edges of the shortest path:

$$
H(v) = \sum_{w \neq v} \frac{1}{d(w, v)}
$$

A vertex that does not reach $v$ is infinitely far and adds nothing. That is what makes this sum work in a graph with several
components, where the classic closeness, the inverse of the sum of the distances, has an infinity in the sum.

### Worked example

In the whole bread round, the square has 4 places one road away (the bakery, the bridge, the mill and the castle) and 2
places two roads away (the swamp and the dragon's cave). The lighthouse has no road:

$$
H(\text{Square}) = 4 \cdot 1 + 2 \cdot \frac{1}{2} = 5
$$

The mill has 3 places at one road (the square, the bridge and the swamp) and 3 at two (the bakery, the castle and the cave),
which is $3 + 1.5 = 4.5$. The castle has 4 edges and the mill 3, but two roads of the castle go to the square, so it is as
close to everybody as the mill.

## Finding and checking

Some questions are hard to answer in a query and easy to check in one. A colouring is right when the pattern "an edge with
the same colour at both ends" matches nothing. A flow is the maximum when no path goes from the source to the sink along
edges with room left, or against edges whose flow can be taken back
([Maximum flow](../../algorithms-and-data-structures/notes/maximum-flow.md#the-residual-graph)). That is a pattern with a
condition on each step, and the search in breadth of the database looks for it.

So a program and a database can share the work: the program finds an answer, and the database, which has the data, says if it
is one.

## What each one costs

| Question | Query | Cost of the query | An algorithm for it |
|---|---|---|---|
| fewest edges from one vertex | `ANY SHORTEST` | $O(V + E)$, a search in breadth | the same |
| lowest cost from one vertex | rounds | $O(V^2 + V E)$ | Dijkstra, $O((V + E) \log V)$, or Bellman-Ford, $O(V E)$ |
| lowest cost from one vertex | every path | exponential or worse | |
| components | a search from each vertex | $O(V (V + E))$ | one search, $O(V + E)$ |
| closeness of every vertex | a search from each vertex | $O(V (V + E))$ | the same |

Neo4j has a library for what is in the last column, Graph Data Science, which copies the graph to memory and runs the
algorithms there. It is installed apart from the database.

A graph database is a good choice when the questions go along relationships of unknown length from a few known nodes: who
recommended whom, what depends on this part, how these two are connected. For sums over whole tables a relational database
does well, and for an algorithm over the whole graph a program or a library does.

## Common mistakes

- **Reading `SHORTEST` as cheapest.** It counts relationships. A property never changes its answer.
- **Trusting the path and not its length.** Of several shortest paths, any of them can come, and another one in the next run.
- **Filtering after the search.** `WHERE` after a shortest path pattern throws away the path that was found, and does not
  look for another one that passes. A condition on each step has to be inside the pattern.
- **A path of any length without `SHORTEST`.** `-[:EDGE]-*` lists every trail. On a graph with many cycles, the query does
  not come back.
- **Storing an undirected edge twice.** With one relationship in each direction and a pattern without arrows, each edge is
  found twice, and a query that counts is wrong.
- **Forgetting the label.** `MATCH (v)` goes over all the nodes of the database, of every graph that is in it.

## Check yourself

1. Work out the harmonic closeness of the bakery by hand, and compare with `run closeness`.
2. Which costs of the worked example change in a round in which they are not final yet? Why does that not harm?
3. Change the query of the components so that a vertex chooses the last one that it reaches. Are the components the same?
   What if the edges kept their directions?
4. Write a pattern for the roads of the bread round that take less than 5 minutes each, and find which places the bakery
   still reaches.
5. Load the goblin market and ask for the path from Purse to Crown. Which round of the query finds out that there is no
   lowest cost, and how many vertices does the graph have?

## References

- NEO4J. Cypher Manual. Patterns, shortest paths, the operators of the plans and the `CALL` subqueries.
- FRANCIS, N. et al. Cypher: an evolving query language for property graphs. Proceedings of the 2018 International Conference on Management of Data, 1433-1445, 2018. The property graph and the formal meaning of a query.
- ANGLES, R. et al. Foundations of modern query languages for graph databases. ACM Computing Surveys, 50(5), 2017. Patterns and paths in several languages for graphs.
- BOLDI, P.; VIGNA, S. Axioms for centrality. Internet Mathematics, 10(3-4), 222-262, 2014. Several centralities compared, and the reasons for the harmonic one.

The DOI of each one is in the [references of the area](../../docs/references/databases.md).
