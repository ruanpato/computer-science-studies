**English** · [Português](README.pt-BR.md)

# Algorithms and data structures

Programs in C, C++ and Python from first loops and arrays to graphs: exercise lists on the basics of the
language, stacks, queues, linked lists, sorting, searching, hashing, heaps and trees, graph searches, minimum
spanning trees, shortest paths, flows and colourings, the analysis of algorithms next to measurements, and
judge problems from greedy algorithms and dynamic programming to flows, counting and strings. Each folder
below is a work of its own, with its README and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [programming-fundamentals](programming-fundamentals/README.md) | first programs in C: sequential code, conditionals, loops and arrays in five exercise lists, two lists on functions and structs, a list that redoes some of them with formatted tables, and an inventory with a menu | `c-cpp` |
| [programming-fundamentals/lunchtime](programming-fundamentals/lunchtime/README.md) | a game for the terminal with ncurses, whose rules are functions without screen or clock, with a machine that plays and a demonstration | `c-cpp` |
| [data-structures](data-structures/README.md) | pointers and dynamic allocation, stacks, queues, linked lists, sorting, searching, hashing, heaps, search trees, balanced trees and B-trees, most of them with a menu or commands in the terminal, and a [bench](data-structures/sorting-bench/README.md) that measures nine sorts | `c-cpp` |
| [algorithm-analysis](algorithm-analysis/README.md) | the recurrences of merge sort, quick sort and binary search, the master theorem and the amortised cost of a dynamic array, computed and set next to the measurements of the sorting bench | `python` |
| [graphs/graph-search](graphs/graph-search/README.md) | depth-first and breadth-first search between two vertices of a graph read as a matrix | `c-cpp` |
| [graphs/minimum-spanning-tree](graphs/minimum-spanning-tree/README.md) | Prim's and Kruskal's minimum spanning trees of a weighted graph | `c-cpp` |
| [graphs/shortest-paths](graphs/shortest-paths/README.md) | Dijkstra's, Bellman-Ford's and Floyd-Warshall's shortest paths and two topological sorts, with the steps of each algorithm | `c-cpp` |
| [graphs/flow-and-colouring](graphs/flow-and-colouring/README.md) | the Edmonds-Karp maximum flow with a minimum cut, bipartite matching as a flow, and graph colouring by a greedy algorithm, by DSATUR and by an exact search | `c-cpp` |
| [graphs/graph-drawings](graphs/graph-drawings/README.md) | a drawing of each step of the graph searches, the spanning trees and the shortest paths, made with Graphviz, and a page that goes through them | `c-cpp` |
| [advanced-programming-techniques](advanced-programming-techniques/README.md) | solutions to problems of the URI and UVa online judges in twelve lists, with a comparison with brute force, and notes of nine lessons | `c-cpp` |

From the root of the repository:

```sh
./run algorithms-and-data-structures/data-structures test           # build, check and run the programs of one work
./run algorithms-and-data-structures/data-structures demo           # play the queue, heap, sorting and tree sessions
./run algorithms-and-data-structures/data-structures run            # measure nine sorts and draw the charts
./run algorithms-and-data-structures/algorithm-analysis run         # set the predictions next to the measurements
./run algorithms-and-data-structures/graphs/graph-search run        # run a program, reading the keyboard
./run --all test                                                    # test every work of the repository
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of each work gives the native
commands.

## Concepts

| Note | What it explains |
|---|---|
| [Functions and records](notes/functions-and-records.md) | splitting a program into functions, parameters by value and by pointer, recursion, and structs in arrays and inside each other |
| [Game loops](notes/game-loops.md) | a match as a record, the fixed step, a keyboard without the release, the screens as states, straight lines with whole numbers, and when two rectangles touch |
| [Linear structures](notes/linear-structures.md) | arrays, stacks and linked lists: how each one lays out its elements in memory, and which operations that makes cheap |
| [Queues and heaps](notes/queues-and-heaps.md) | queues and deques on a circular array, binary heaps as priority queues, building one in linear time, and heapsort |
| [Sorting and searching](notes/sorting-and-searching.md) | insertion, selection, merge and quick sort, binary search and a hash table with chaining, as the programs of this area do them |
| [Analysis of algorithms](notes/algorithm-analysis.md) | O, Omega and Theta, recurrences by substitution, by the recursion tree and by the master theorem, and amortised analysis, each prediction next to a measurement |
| [Dynamic programming, greedy choices and divide and conquer](notes/dynamic-programming-and-greedy.md) | states and the order of a table, with the edit distance and two ways to shrink it, the exchange argument of a greedy rule and the rules it refutes, and a division in quarters |
| [Search trees](notes/search-trees.md) | binary search trees and AVL trees, their height and the rotations that keep it near $\log_2 n$ |
| [Balanced trees](notes/balanced-trees.md) | red-black trees and B-trees: their rules, each case of their insertions and removals, and how they compare with AVL trees |
| [Graphs](notes/graphs.md) | depth-first and breadth-first search, and Prim's and Kruskal's minimum spanning trees |
| [Shortest paths and topological sort](notes/shortest-paths.md) | Dijkstra's, Bellman-Ford's and Floyd-Warshall's algorithms, what a negative cycle does to each, and the orders of a graph without cycles |
| [Maximum flow](notes/maximum-flow.md) | the residual graph, the Edmonds-Karp algorithm, why its last search gives a minimum cut, and a matching solved as a flow |
| [Graph colouring](notes/graph-colouring.md) | the chromatic number, what the order does to a greedy colouring, DSATUR, where it misses, and the exact search |
| [Drawing an algorithm step by step](notes/drawing-algorithms.md) | the DOT language, an observer that is called at each step, why a drawing has the whole state, how the vertices stay in their places, and how `dot` finds the places |

The books and papers are in the [algorithms and data structures references](../docs/references/algorithms-and-data-structures.md).
