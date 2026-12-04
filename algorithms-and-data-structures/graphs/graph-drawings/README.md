**English** · [Português](README.pt-BR.md)

# Drawings of graph algorithms

What does a graph algorithm look like while it runs? The program runs the searches, the spanning trees and the shortest paths
of this area and writes a drawing for each step, in DOT, the language of Graphviz. A script turns the drawings into SVG images
and into a page that goes through them one by one. The sample graph has the rooms of a museum that a cat visits at night.

| | |
|---|---|
| Area | [Graphs](../README.md) |
| Language and tools | C++17 and a shell script; Graphviz, GCC, Make, clang-format, AddressSanitizer and UndefinedBehaviorSanitizer; Python for the tests |
| Runs in | `c-cpp` |

## What it asks

An output that can be drawn for the algorithms of the other graph works.

- **A writer of DOT files** for the graph of the [shortest paths](../shortest-paths/README.md), with a style for each thing that
  an algorithm can do with a vertex or an edge.
- **A file per step** of the breadth-first and the depth-first search, with the search tree, and of the two minimum spanning
  tree algorithms.
- **The shortest path** that was found, and, when asked, each step that led to it.
- **An option** that turns the output on and chooses the folder, and a script that draws the files with Graphviz.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run algorithms-and-data-structures/graphs/graph-drawings test     # build and run the tests
./run algorithms-and-data-structures/graphs/graph-drawings demo     # play a scripted session, without input
./run algorithms-and-data-structures/graphs/graph-drawings run      # the help of the program
./run algorithms-and-data-structures/graphs/graph-drawings shell    # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The names of the files and folders start from the folder of the
work, which is where the program runs.

### Drawing a sequence

Two commands: one writes the drawings, and the other one makes the images.

```sh
./run algorithms-and-data-structures/graphs/graph-drawings run bfs graphs/night-museum.graph Door --dot build/museum
./run algorithms-and-data-structures/graphs/graph-drawings run render build/museum
```

The folder then has, for each step, the drawing `frame-000.dot` and the image `frame-000.svg`, with the same number, and the
page `frames.html`. Open the page in a browser: the buttons, the slider and the left and right arrow keys go through the steps,
and "Play" does it by itself. The images are inside the page, so it can be moved or sent alone, and it needs no network.

Writing again into the same folder takes away the drawings, the images and the page of the run before, and leaves any other
file alone. `build/` is ignored by Git. The demo leaves six sequences in `build/demo`.

### Natively

In `algorithms-and-data-structures/graphs/graph-drawings`:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `g++`, `make` and `graphviz` from the package manager | `make && build/graph_drawings help` |
| macOS | Xcode Command Line Tools (`xcode-select --install`), and `graphviz` from Homebrew | `make && build/graph_drawings help` |
| Windows | WSL, with the Linux requirements | `make && build/graph_drawings help` |

There the second command is `sh render.sh build/museum`. Only that script and the tests use Graphviz; the program writes the
DOT files without it. The native commands were checked on Linux, inside the container, and not on macOS or Windows. `make` also
builds files of [shortest-paths](../shortest-paths/README.md) and of the [heap](../../data-structures/heap/README.md), so it
needs the whole repository and not only this folder.

### Commands

| Command | What it draws |
|---|---|
| `bfs <file> <start>` | a breadth-first search, with a step when a vertex goes into the queue and when it comes out |
| `dfs <file> <start>` | a depth-first search, with a step each time that it goes to a new vertex and each time that it comes back |
| `prim <file> <start>` | a minimum spanning tree by Prim's algorithm, with a step for each edge that comes into the tree |
| `kruskal <file>` | a minimum spanning tree by Kruskal's algorithm, with a step for each edge, taken or not |
| `path <file> <from> <to>` | the shortest path |

- `--dot <folder>` writes the drawings. Without it the program prints the steps and the answer, and writes no file.
- `--steps`, in `path`, draws each step of the algorithm too, and not only the path.
- `--algorithm`, in `path`, chooses `dijkstra` or `bellman-ford`. Without it the program uses Dijkstra's algorithm when no
  weight is negative.
- `--no-color` and the `NO_COLOR` variable turn the colours of the terminal off. They change nothing in the drawings.

The program ends with 0, with 1 when there is no shortest path, and with 2 when the command, the file, the graph or the folder
is wrong.

### Example

```text
$ ./run algorithms-and-data-structures/graphs/graph-drawings run prim ../shortest-paths/graphs/bread-round.graph Bakery --dot build/roads
Minimum spanning tree by Prim's algorithm, from Bakery

  step  what happens
     1  The tree starts with Bakery
     2  The lightest edge that leaves the tree is Bakery -- Bridge (2), and brings Bridge in
     3  The lightest edge that leaves the tree is Bridge -- Square (1), and brings Square in
     4  The lightest edge that leaves the tree is Square -- Castle (5), and brings Castle in
     5  The lightest edge that leaves the tree is Castle -- Swamp (2), and brings Swamp in
     6  The lightest edge that leaves the tree is Mill -- Swamp (2), and brings Mill in
     7  The lightest edge that leaves the tree is Swamp -- Dragon-Cave (3), and brings Dragon-Cave in
     8  No edge leaves the tree any more: it has 6 edges that cost 15

  edge                  weight
  Bakery -- Bridge           2
  Bridge -- Square           1
  Square -- Castle           5
  Castle -- Swamp            2
  Mill -- Swamp              2
  Swamp -- Dragon-Cave       3
  in all                    15

Wrote 8 drawings to build/roads. To see them: sh render.sh build/roads
```

## What the styles mean

Under the graph each image has the title, the number and the caption of the step, and a legend with the styles of that
algorithm. A style is a colour and a line at the same time, so it can also be told without the colours. Its name is the class of
the vertex or the edge, in the DOT file and in the SVG image.

| Vertex | Looks | Searches | Spanning trees | Shortest paths |
|---|---|---|---|---|
| `unseen` | white | not reached | outside the tree; in Kruskal's, alone | no path yet |
| `waiting` | yellow, dashed line | in the queue, or on the stack | | has a cost that can go down |
| `current` | orange, thick black line | out of the queue now, or on top of the stack | came in with this step, or an end of the edge of this step | taken in this step, or its cost went down |
| `visited` | light blue | done | in the tree | its cost is final, in Dijkstra's algorithm |
| `selected` | dark green, white text | | | on the shortest path, or on the negative cycle |

| Edge | Looks | Searches | Spanning trees | Shortest paths |
|---|---|---|---|---|
| `plain` | thin, grey | not looked at | nothing happened to it yet | not used |
| `waiting` | dark yellow, dashed | | in Prim's, leaves the tree and can be the next one | |
| `current` | orange, very thick | | in Kruskal's, taken in this step | gives a lower cost in this step |
| `tree` | blue, thick | in the search tree | in the spanning tree | last edge of the best path so far |
| `rejected` | thin, light grey, dashed | leads to a vertex that was already reached | would close a cycle | |
| `selected` | dark green, very thick | | | on the shortest path, or on the negative cycle |

The second line of a vertex is a number of the algorithm: how many edges it is from the start, in a breadth-first search; when
the search arrived and when it left for good, in a depth-first search, as `2/7`; and the cost, in the shortest paths, where ∞
means that there is no path. An edge that was followed has an arrow in that direction, also when the graph is undirected.

## The sample graphs

The program reads the files of the [shortest paths](../shortest-paths/README.md#the-graph-files): lists of edges with names, and
the matrices of [graph-search](../graph-search/README.md) and [minimum-spanning-tree](../minimum-spanning-tree/README.md), whose
recorded inputs can be drawn as they are.

| File | What to draw with it |
|---|---|
| [night-museum.graph](graphs/night-museum.graph), undirected, with a loop and two rooms that no door leads to | `bfs` and `dfs` from `Door`, to compare the order of the rooms |
| [bread-round.graph](../shortest-paths/graphs/bread-round.graph), of the shortest paths, undirected, with parallel edges | `prim`, `kruskal` and `path` |
| [wizard-errands.graph](../shortest-paths/graphs/wizard-errands.graph), of the shortest paths, with a negative weight | `path` from `Farm` to `Inn`, with `--steps` |
| [goblin-market.graph](../shortest-paths/graphs/goblin-market.graph), of the shortest paths, with a negative cycle | `path` from `Purse` to `Crown`, which draws the cycle |

## Concepts

- **The algorithm does not know that it is drawn.** Each one takes an optional function, an observer, and calls it at each step.
  The drawings are made by the observer.
- **A step is a state.** A drawing has the style of every vertex and every edge at that moment, and not what changed, so each
  file can be drawn alone and in any order.
- **Nothing moves.** Graphviz chooses the positions from the vertices, the edges and the sizes. The program gives all the
  vertices one size, with room for the longest text of the whole run, so the positions are the same in every step.

The full explanation is in [Drawing an algorithm step by step](../../notes/drawing-algorithms.md), and the algorithms are in
[Graphs](../../notes/graphs.md) and [Shortest paths and topological sort](../../notes/shortest-paths.md).

## Using the drawings from another program

The graph, its files and the shortest paths are those of
[shortest-paths](../shortest-paths/README.md#using-the-algorithms-from-another-program), compiled from that folder. The two
programs with the matrices have no graph that another program can use, so the searches and the spanning trees are here again, on
that graph, and choose the same edges in the same order.

| Files in `src/` | What they have |
|---|---|
| `search.*` | the two searches, with an observer |
| `spanning_tree.*` | Prim's and Kruskal's algorithms, with an observer |
| `drawing.*` | the styles, and a graph with them as a DOT file; it knows nothing about the algorithms |
| `runs.*` | one function for each algorithm, which runs it and keeps a drawing of each step |

Another algorithm on the same graph can be drawn with `drawing.h` alone: fill a `Sequence` with a `Drawing` for each step and
call `write_frames`.

## Tests

`make test` builds everything with warnings as errors and runs:

- **The unit tests**, in [tests/](tests/), with AddressSanitizer and UndefinedBehaviorSanitizer.
  - The searches on 300 random graphs: both reach the same vertices, the depths of the breadth-first search are the distances
    that Dijkstra's algorithm gives, and in an undirected graph each edge outside the depth-first tree goes to an ancestor.
  - The spanning trees on 300 random graphs with negative weights, loops and parallel edges, against every set of edges.
  - The drawings of 200 random graphs by every algorithm: the edges highlighted in the last one are those that the algorithm
    returns, a tree only grows from one drawing to the next, and every style that appears is in the legend.
  - The text of the DOT files, with names that have quotes, backslashes and other characters of the language.
- **The recorded sessions**, in [tests/sessions/](tests/sessions/), with the plain program and with the sanitizers. Each file
  says in its first line what it demonstrates. `make record` writes them again.
- **The drawn runs**, in [drawings_test.py](tests/drawings_test.py), which draws whole runs with Graphviz and reads the SVG
  images. Graphviz has nothing to say about any file, not even a warning; the highlighted edges are the tree or the path that
  the program prints; and no vertex moves. It also compares the orders and the trees with the recorded outputs of graph-search
  and minimum-spanning-tree, and looks for all the images inside the page.
- **The demonstration**, where each step checks how the command ends and a piece of what it prints.

```sh
./run algorithms-and-data-structures/graphs/graph-drawings test
```

## Limitations

- The drawings are for small graphs: up to 100 vertices, 300 edges and 999 steps. Above that the program says so and draws
  nothing.
- Graphviz puts the vertices in rows from top to bottom, also when the graph is undirected, so a map comes out as rows of towns.
- The Floyd-Warshall algorithm, the topological sorts, the flows and the colourings have no drawings. The first one fills a
  matrix, and has no tree or path to show at each step.
- In a graph read as an incidence matrix, the depth-first search of graph-search keeps the neighbours of all the levels in one
  priority queue, and its order can be different from the one here.
- Kruskal's algorithm goes through all the edges, also when the tree is already complete, as in minimum-spanning-tree.
- The size of the vertices is an estimate, because it depends on the font that the browser or Graphviz finds. A name in very
  wide letters can touch the border.
- A control character in a name is drawn as a question mark.

## Beyond the assignment

- The page that goes through the steps, in a single file: `run render <folder>`, and then `frames.html`.
- The legend and the caption inside each image.
- Drawings of the Bellman-Ford algorithm, with its rounds, and of the negative cycle that leaves a vertex without a shortest
  path: `run path ../shortest-paths/graphs/goblin-market.graph Purse Crown --steps --dot build/market`.
- The same trees as the other two programs of the area, compared edge by edge in the tests.

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- GANSNER, E. R.; NORTH, S. C. An open graph visualization system and its applications to software engineering. Software: Practice and Experience, 30(11), 2000. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- GANSNER, E. R.; KOUTSOFIOS, E.; NORTH, S. C.; VO, K.-P. A technique for drawing directed graphs. IEEE Transactions on Software Engineering, 19(3), 1993. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- GRAPHVIZ. DOT Language; Attributes. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
