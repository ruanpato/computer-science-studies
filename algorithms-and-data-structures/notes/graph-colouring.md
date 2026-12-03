**English** · [Português](graph-colouring.pt-BR.md)

# Graph colouring

Paint each vertex of a graph so that no edge joins two of the same colour, with as few colours as you can. The colours are
often not colours at all: they are tables for guests who do not get along, hours for meetings that share a person, or
registers for the values of a program. Finding the fewest is hard, and simple rules come close.

**Before reading:** [Graphs](graphs.md), for the representations.
**In this repository:** [maximum flow and graph colouring](../graphs/flow-and-colouring/README.md), whose sample graphs are
the examples here. The [SAT solver](../../theory-of-computation/sat-and-reductions/README.md) asks the same question as a
formula, and [Code generation](../../compilers/notes/code-generation.md#register-allocation-by-linear-scan) has the
registers.

$V$ is the number of vertices and $E$ the number of edges.

## The fewest colours

A **colouring** gives each vertex a colour, with two different ones at the ends of every edge. The smallest number of colours
that is enough is the **chromatic number** $\chi$. Directions, weights and parallel edges change nothing, and a vertex with a
loop would be its own neighbour, so a graph with one has no colouring.

Some graphs have a number that is easy to see.

| Graph | $\chi$ | Because |
|---|---|---|
| no edges | 1 | nobody has a neighbour |
| bipartite, with an edge | 2 | one colour for each side |
| a ring with an odd number of vertices | 3 | two colours alternate, and the last vertex is between both |
| $k$ vertices, each next to all the others | $k$ | no two can share one |

The last row gives a bound. If some $k$ vertices are all next to each other, a **clique**, then $\chi \geq k$. It is not an
equality: a ring of five has no three vertices like that and needs 3 colours, and Mycielski (1955) builds graphs without a
triangle that need as many colours as one wants.

To ask whether $k$ colours are enough is an NP-complete problem for every $k$ from 3 on, so no fast exact algorithm is known
([P, NP and NP-completeness](../../theory-of-computation/notes/np-completeness.md)). With $k = 2$ it is easy: search from any
vertex and alternate.

## Greedy colouring

Number the colours 1, 2, 3 and so on, take the vertices in some order, and give each one the first colour that none of its
neighbours has.

### How it works

```text
greedy(order):
    for each vertex v in the order:
        mark the colours of the neighbours of v
        colour[v] = the first colour without a mark
```

A vertex with $d$ neighbours finds at most $d$ colours taken, so one of the first $d + 1$ is free. With $\Delta$ as the
largest number of neighbours of a vertex, every order gives

$$
\text{colours} \leq \Delta + 1
$$

### Worked example: the order is everything

At the masked ball, each count refuses the table of every countess but his own. With four couples:

```mermaid
graph LR
    CO[Count Owl] --- KN[Countess Newt] & KM[Countess Moth] & KC[Countess Crab]
    CN[Count Newt] --- KO[Countess Owl] & KM & KC
    CM[Count Moth] --- KO & KN & KC
    CC[Count Crab] --- KO & KN & KM
```

| Order | Tables |
|---|---|
| Count Owl, Countess Owl, Count Newt, Countess Newt and so on | 4, one for each couple |
| the four counts, and then the four countesses | 2 |

In the first order Count Owl and Countess Owl, who get along, both sit at table 1. Count Newt does not stand Countess Owl and
Countess Newt does not stand Count Owl, so they open table 2, and it goes on like that. With $n$ couples the first order
needs $n$ tables and the second one always 2, so there is no limit to how far a bad order can be from the best.

Some order is always perfect. Take a colouring with $\chi$ colours and give the vertices to the algorithm one colour after
the other: when it gets to a vertex of colour $i$, its neighbours before it have at most $i - 1$ colours. The problem is to
find that order, and it is as hard as the colouring.

A simple guess, used by Welsh and Powell (1967), is to start with the vertices with the most neighbours, the hardest to
place, while there is still choice.

### Cost

Each vertex and each edge is looked at a fixed number of times: $O(V + E)$.

## DSATUR

Brélaz (1979) chooses the next vertex while painting. The **saturation degree** of a vertex is the number of different
colours that its neighbours already have. The vertex with the highest one has the least choice left, so it goes next.

### How it works

```text
dsatur():
    while some vertex has no colour:
        v = the one with the highest saturation degree;
            among equals, the one with the most neighbours without a colour;
            among equals, the first one of the graph
        colour[v] = the first colour that no neighbour of v has
```

### Worked example

The kingdoms around the lake. The lake has a border with five of them, which have borders with each other in a ring:

```mermaid
graph TD
    Lake --- Marmalade & Turnip & Pyjama & Gravel & Teapot
    Marmalade --- Turnip
    Turnip --- Pyjama
    Pyjama --- Gravel
    Gravel --- Teapot
    Teapot --- Marmalade
    Marmalade --- FM[Far-Marmalade]
    Turnip --- FM
    Moon
```

| Step | Vertex | Colours around it | Neighbours without one | Gets |
|---|---|---|---|---|
| 1 | Lake | 0 | 5 | 1 |
| 2 | Marmalade | 1 | 3 | 2 |
| 3 | Turnip | 2 | 2 | 3 |
| 4 | Teapot | 2 | 1 | 3 |
| 5 | Gravel | 2 | 1 | 2 |
| 6 | Pyjama | 3 | 0 | 4 |
| 7 | Far-Marmalade | 2 | 0 | 1 |
| 8 | Moon | 0 | 0 | 1 |

Four colours, and no colouring has fewer: the five around the lake are an odd ring, which needs 3, and the lake has a border
with all of them. In the order of the file, the greedy algorithm starts with kingdoms that are far from each other, sees too
late that they meet at the Turnip and the Lake, and uses 5.

### Two colours are always found

When the graph is bipartite, DSATUR uses at most 2 colours. After the first vertex of a connected component, the next one
always touches the painted part, because its saturation is at least 1 and that of the vertices far away is 0. The painted
part is connected, so its colours are those of the two sides. A vertex next to it has neighbours on one side only, sees a
single colour, and gets the other one. The masked ball takes two tables in any order of the file.

### Where it misses

DSATUR is a rule, and not a proof. At the camp of the wizards, three tents are enough for seven wizards:

```mermaid
graph LR
    Clover --- Yarrow
    Clover --- Sorrel
    Yarrow --- Sorrel
    Bramble --- Clover
    Bramble --- Sorrel
    Bramble --- Nettle
    Nettle --- Fennel
    Nettle --- Thistle
    Fennel --- Thistle
    Fennel --- Yarrow
```

Clover, Yarrow and Sorrel are three tents by themselves. Bramble has a quarrel with two of them, so in a colouring with three
tents Bramble is with Yarrow. Fennel has a quarrel with Yarrow, so Fennel **cannot** be in the tent of Bramble. But DSATUR
takes Bramble, Nettle and Fennel in this order, when nobody near Yarrow has a tent yet. Fennel does not touch Bramble, gets
tent 1 as well, and when the algorithm comes to Sorrel there are three colours around.

How often this happens depends on the size. On 100 random graphs with half of all the possible edges, DSATUR uses 3.98
colours on average with 10 vertices, where the fewest are 3.97, and 10.95 with 50 vertices, where the fewest are 9.42. Greedy
in the order of the file uses 4.37 and 12.98.

### Cost

Finding the next vertex by looking at all of them takes $O(V)$ at each step, and each edge updates a saturation twice:
$O(V^2 + E)$.

## The exact search

For small graphs the fewest colours can be found by trying. Paint the vertices in the order of DSATUR, and at each one try
every colour that it can have, going back when the rest fails. Two cuts make it usable.

- **One new colour is enough.** The colours that nobody has yet are all alike, so at a vertex the search tries those in use
  and one more.
- **Only what is better counts.** It starts from the answer of DSATUR and leaves any branch that already uses as many
  colours.

The time is still exponential in the worst case. On random graphs of 50 vertices it takes a few milliseconds, and with ten
vertices more about twenty times longer.

## In the code

`colouring.cpp` has the three. `greedy_colouring()` marks each colour with the vertex that cannot have it, so there is
nothing to clean between vertices. `Painter` keeps, for each vertex, how many neighbours have each colour, which makes the
saturation quick to update and, in `fewest_colours()`, quick to take back.

## Common mistakes

- **Taking the answer of a greedy rule as $\chi$.** It is an upper bound. A clique with as many vertices, or the exact
  search, proves it.
- **Counting neighbours instead of colours.** Five neighbours with the same colour are a saturation of 1.
- **Counting parallel edges as neighbours.** The degree is wrong, and so is the order.
- **Reading the directions.** A vertex has to differ from the ones that point to it too. With only the edges that leave each
  vertex, a colouring can have two equal ends.

## Check yourself

1. Colour a ring of six vertices with the greedy algorithm in two orders, one that gives 2 colours and one that gives 3. Can
   it give 4?
2. Name the kingdoms in an order in which the greedy algorithm uses 4 colours, and try it: `colour graphs/kingdoms.graph`
   takes the names after the file.
3. Take one edge out of a copy of the camp of the wizards and run DSATUR again. Does it matter which one?
4. Two meetings that share a person cannot be at the same hour. What are the vertices, the edges and the colours? What does a
   clique of four meetings say?
5. Why does the exact search never need to try two new colours at the same vertex?

## References

- BRÉLAZ, D. New methods to color the vertices of a graph. Communications of the ACM, 22(4), 1979. DSATUR, and the exact search in its order.
- WELSH, D. J. A.; POWELL, M. B. An upper bound for the chromatic number of a graph and its application to timetabling problems. The Computer Journal, 10(1), 1967. The vertices with the most neighbours first.
- MYCIELSKI, J. Sur le coloriage des graphs. Colloquium Mathematicum, 3(2), 1955. Graphs without triangles that need many colours.
- DIESTEL, R. Graph theory. 4. ed. Springer, 2010. The chapter on colouring, with the bounds and the theorems on maps.
- BOAVENTURA NETTO, P. O. Grafos: teoria, modelos, algoritmos. 4. ed. E. Blücher, 2006. Graph theory and its algorithms, in Portuguese.

The DOI or ISBN of each one is in the [references of the area](../../docs/references/algorithms-and-data-structures.md).
