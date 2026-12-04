**English** · [Português](drawing-algorithms.pt-BR.md)

# Drawing an algorithm step by step

A graph algorithm changes a few things at each step: a vertex comes out of a queue, an edge goes into a tree, a cost goes down.
A list of those changes is hard to follow, and a drawing of the graph after each one is easy. This note is about making such
drawings: how a program describes a graph in text, how it gets a drawing of each step without mixing the two jobs, and why the
drawings have to keep everything in its place.

**Before reading:** [Graphs](graphs.md), for the searches and the spanning trees, and
[Shortest paths and topological sort](shortest-paths.md).
**In this repository:** [drawings of graph algorithms](../graphs/graph-drawings/README.md).

## A graph as text: the DOT language

Graphviz is a set of programs that draw graphs. One of them, `dot`, reads a text with the vertices and the edges, decides where
each one goes, and writes an image. The text says what there is and what it looks like, and nothing about positions.

```dot
graph {
  node [shape=box];
  bakery [label="Bakery", style=filled, fillcolor="lightblue"];
  mill   [label="Mill"];
  bakery -- mill [label="8", penwidth=3];
}
```

- `graph` is an undirected graph, with edges written `--`. A directed one is a `digraph`, with `->`.
- `bakery` is a name for the text only, and `label` is what appears in the drawing.
- The attributes go in brackets: the colour, the width of a line, the shape. `node [...]` is for all the vertices that come
  after it.
- An `id` and a `class` change nothing in the look. They go into an SVG image, where another program can find them.

### Names that are not simple

A vertex can be called `"The Cat & Fiddle"`. Inside a label in quotes three characters mean something else, and have to be
written in another way:

| To have | Write | Because |
|---|---|---|
| `"` | `\"` | a quote ends the text |
| `\` | `\\` | a backslash starts a command: `\n` is a new line |
| `&` | `&amp;` | `&` starts the name of a character, as in HTML |

The safe way is to number the vertices, `v0`, `v1` and so on, and to use the real name only in the label, with these changes.

### How dot chooses the positions

The method of `dot` was made for directed graphs, and has four passes (Gansner, Koutsofios, North and Vo, 1993):

1. Put each vertex in a row, a *rank*, so that the edges go down and are short.
2. Choose the order inside each row, by trying and improving, so that few edges cross.
3. Choose the exact position of each vertex.
4. Draw the edges as curves.

What matters here is what the method looks at: the vertices and the edges, in the order of the file, and the size of each vertex
and label. The colours do not count.

## One drawing per step

### The wrong place for the drawing

The first idea is to write a file in the middle of the algorithm:

```text
bfs(graph, start):
    ...
    while the queue is not empty:
        u = take from the queue
        write_drawing(...)              # the search now knows about files and colours
        ...
```

It works once. Then the search cannot be used without the drawings, its tests have to write files, and the next algorithm has the
same lines again.

### An observer

The other way is to let the algorithm say what it does, to whoever wants to know. It takes one more argument, a function, and
calls it at each step with a description of what happened. The function is called an *observer*.

```text
bfs(graph, start, tell):
    tell(reach, start)
    put start in the queue
    while the queue is not empty:
        u = take from the queue
        tell(visit, u)
        for each edge e from u to w:
            if w was not reached:
                tell(reach, w, e)
                put w in the queue
            else if e was not looked at from the other end:
                tell(skip, u, e)
        tell(leave, u)
```

A test passes an observer that writes the events in a list, and looks at the list. The program that draws passes another one,
which keeps the current look of the graph, changes it at each event, and saves a copy. A program that only wants the tree passes
none.

### From events to states

An event says what changed, and a drawing needs everything. So the observer keeps a style for each vertex and for each edge, and
an event changes one or two of them. In a breadth-first search, a vertex goes through these:

```mermaid
stateDiagram-v2
    [*] --> unseen
    unseen --> waiting: reach, it goes into the queue
    waiting --> current: visit, it comes out
    current --> visited: leave, all its edges were looked at
    visited --> [*]
```

and an edge goes from `plain` to `tree`, when it leads to a new vertex, or to `rejected`, when it does not.

### Worked example

The graph of the first test of the graph search has the edges 0-1, 0-2, 1-3, 2-3 and 3-4. The breadth-first search from 0, with
a drawing at each `reach` and each `visit`, gives these states. An empty cell is the same as the one above it.

| Step | Event | 0 | 1 | 2 | 3 | 4 | Edges |
|---|---|---|---|---|---|---|---|
| 1 | reach 0 | waiting | unseen | unseen | unseen | unseen | all plain |
| 2 | visit 0 | current | | | | | |
| 3 | reach 1 | | waiting | | | | 0-1 tree |
| 4 | reach 2 | | | waiting | | | 0-2 tree |
| 5 | visit 1 | visited | current | | | | |
| 6 | reach 3 | | | | waiting | | 1-3 tree |
| 7 | visit 2 | | visited | current | | | |
| 8 | visit 3 | | | visited | current | | 2-3 rejected |
| 9 | reach 4 | | | | | waiting | 3-4 tree |
| 10 | visit 4 | | | | visited | current | |
| 11 | the queue is empty | | | | | visited | |

In step 8 the edge 2-3 is already dashed: the search looked at it from 2, after the drawing of step 7, and found 3 in the queue.
It has no drawing of its own, because nothing else changed.

A run of a breadth-first search that reaches $n$ vertices has $2n + 1$ drawings: one when each goes into the queue, one when it
comes out, and the last one. Here, $2 \cdot 5 + 1 = 11$.

To see them:

```sh
./run algorithms-and-data-structures/graphs/graph-drawings run bfs ../graph-search/tests/graph_search/adjacency-paths.in 0 --dot build/five
./run algorithms-and-data-structures/graphs/graph-drawings run render build/five
```

### Nothing can move

Each step is a file of its own, so `dot` chooses the positions again each time. When they change, the eye follows the vertices
that moved and misses the one that changed colour. The positions stay when everything that `dot` looks at stays:

- the same vertices and edges, in the same order, in all the files;
- the same size for each vertex. A cost that goes from ∞ to 1400 changes the text, and a box that fits its text can grow. So the
  box has a fixed size, with room for the longest text of the whole run. The program has to know the last step before it writes
  the first one;
- the same width for the text under the graph, because the graph is centred on it.

Colours, widths of lines and dashes can change at will.

## What each algorithm shows

| Algorithm | A drawing for | What to watch |
|---|---|---|
| breadth-first search | each vertex that goes into the queue or comes out | the search grows in rings: the number on a new vertex is never smaller than the last one |
| depth-first search | each vertex that it goes to, or comes back from | the dashed yellow vertices and the orange one are always one path from the start, which is the stack |
| Prim | each edge that comes into the tree | one tree that grows, and around it the dashed edges that leave it, of which the lightest is next |
| Kruskal | each edge, by weight | many small trees that meet, and the edges whose two ends are already in the same one |
| Dijkstra | each vertex taken and each cost that goes down | a vertex that turned blue never changes its cost again |
| Bellman-Ford | each cost that goes down, and the end of each round | costs that go down again and again, and stop when nothing is wrong |

The two searches on the same graph show the difference better than the pseudocode:

```sh
./run algorithms-and-data-structures/graphs/graph-drawings run bfs graphs/night-museum.graph Door --dot build/wide
./run algorithms-and-data-structures/graphs/graph-drawings run dfs graphs/night-museum.graph Door --dot build/deep
```

From the door, both reach the same eight rooms with seven edges. The breadth-first tree has `Gloves` one door away from the start,
where it is, and the depth-first one gets there by `Umbrellas`, `Mummy`, `Cafeteria` and `Cloakroom`, with five doors.

### In the code

In [graph-drawings](../graphs/graph-drawings/README.md), `breadth_first()`, `depth_first()`, `prim()` and `kruskal()` take the
observer as their last argument, as `dijkstra()` and `bellman_ford()` of shortest-paths already did. `runs.cpp` has the observers.
Each one changes the styles in a `Recorder`, whose `step()` saves a copy of the drawing. `write_dot()` in `drawing.cpp` writes one
copy as DOT, after it measured the texts of all of them.

## Common mistakes

- **Drawing the change and not the state.** A file with only the edge of the step cannot be read alone. Keep the state, change
  it, and draw all of it.
- **Saving a reference to the state.** If the observer keeps a pointer to the current styles, all the drawings end up like the
  last one. Copy them at each step.
- **Saying everything with red and green.** Many people do not tell them apart, and a printer may have neither. Change the line
  too: dashed, thick, thin.
- **Writing names without changing the special characters.** It works until a vertex has a quote in its name, and then the file
  has a syntax error, or a label that says something else.
- **Comparing the drawings with themselves in the tests.** A recorded image only says that nothing changed. Read the highlighted
  edges back from the image, and compare them with the tree that the algorithm returns.

## Check yourself

1. In the worked example, which states does the edge 1-3 go through, and in which steps?
2. How many drawings does a depth-first search have when it reaches $n$ vertices, with one for each arrival, one for each return
   to the vertex before, and one at the end? Check it with the museum, where $n = 8$.
3. Why does Kruskal's algorithm have the same number of drawings for any graph with the same number of edges, and Prim's not?
4. A vertex called `A` costs ∞ in the first drawing of a run and 1000000 in the last one. How wide does its box have to be in
   the first drawing, and when can the program know it?

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. The algorithms, and the colours of the vertices in both searches.
- GANSNER, E. R.; KOUTSOFIOS, E.; NORTH, S. C.; VO, K.-P. A technique for drawing directed graphs. IEEE Transactions on Software Engineering, 19(3), 1993. How `dot` chooses the positions.
- GANSNER, E. R.; NORTH, S. C. An open graph visualization system and its applications to software engineering. Software: Practice and Experience, 30(11), 2000. Graphviz.
- GRAPHVIZ. DOT Language; Attributes. The syntax and the attributes used here.

The ISBN, the DOI or the address of each one is in the
[references of the area](../../docs/references/algorithms-and-data-structures.md).
