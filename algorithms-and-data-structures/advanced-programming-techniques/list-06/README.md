**English** · [Português](README.pt-BR.md)

# List 6: BFS, DFS and Dijkstra

The sixth problem list of [advanced programming techniques](../README.md), on BFS, DFS and Dijkstra. Each
number links to the page of the problem on its judge, where its text is; a file is named after its judge and
the number of its problem.

| Judge | Problem | Title on the list | File | State | Test cases |
|---|---|---|---|---|---|
| URI | [1298](https://judge.beecrowd.com/en/problems/view/1298) | Corrija o labirinto | [`uri_1298.cpp`](uri_1298.cpp) | solution | 1 |
| URI | [1706](https://judge.beecrowd.com/en/problems/view/1706) | Pontes Mágicas | [`uri_1706.cpp`](uri_1706.cpp) | solution | 1 |
| URI | [1908](https://judge.beecrowd.com/en/problems/view/1908) | Multicampi | [`uri_1908.cpp`](uri_1908.cpp) | solution | 2 |
| URI | [1910](https://judge.beecrowd.com/en/problems/view/1910) | Ajude Clotilde | [`uri_1910.cpp`](uri_1910.cpp) | solution | 1 |
| URI | [1954](https://judge.beecrowd.com/en/problems/view/1954) | Caminhos Evolucionários Possíveis | [`uri_1954.cpp`](uri_1954.cpp) | solution | 3 |
| URI | [1955](https://judge.beecrowd.com/en/problems/view/1955) | See Word | [`uri_1955.cpp`](uri_1955.cpp) | solution | 3 |
| UVa | [10765](https://onlinejudge.org/external/107/10765.pdf) | Doves and bombs | [`uva_10765.cpp`](uva_10765.cpp) | solution | 1 |

- A **solution** solves its problem; a **stub** is a `main` that returns at once; a file that **does not
  compile** is skipped by the Makefile, which names it; **no file** means the list names the problem and this
  folder has no file for it.
- The links were written from the number of each problem; those of UVa open the PDF of the problem, and those
  of beecrowd were not opened one by one.

## The problems

What each problem asks, in words of this repository; the judge has the full text.

### URI 1298: Corrija o labirinto

A pond is a grid of 2N rows and 2N + 1 columns of cells, with a barrier two metres long at fixed points, where
each one can be turned between vertical and horizontal. A machine has to go from the top left cell to the
bottom left one through every cell exactly once. The answer is the fewest barriers to turn, for N up to 300.

**Technique:** spanning tree, with union-find: a barrier is an edge of one of two graphs, each the dual of the
other, depending on how it is turned, and the machine can pass when those of the first graph form a spanning
tree. The program keeps as many of them as a forest takes; O(N^2) barriers, each with two searches of almost
constant time.

### URI 1706: Pontes Mágicas

Up to 1000 towers play one of two sounds, A or B, and touching a bridge between two towers changes the sound
of both. The question is whether some touches leave every tower on A. There are up to 4000 bridges.

**Technique:** parity in each connected part, with union-find: a touch never changes whether the number of
towers on B in a part is odd, and an even number can be brought to zero two by two; O(n + m log n) for n
towers and m bridges.

### URI 1908: Multicampi

Up to 1000 transport lines go back and forth through up to 100 places each, out of 10 000. A ticket is paid
when boarding a line, whatever the distance. The answer is the fewest tickets from place 1 to the last one,
which can always be reached.

**Technique:** breadth-first search in a graph whose vertices are the places and the lines, so that each line
is opened once instead of joining all of its places two by two; O(n + s) for n places and s stops.

### URI 1910: Ajude Clotilde

A remote control goes from a channel to the next one, the previous one, twice or three times its number, or
half of an even number. The channels go from 1 to 100 000, and up to 100 of them may not be shown on the way.
The answer is the fewest presses from one channel to another, or -1.

**Technique:** breadth-first search over the channels, where each button is an edge; O(c) for c channels.

### URI 1954: Caminhos Evolucionários Possíveis

Arcs say which of up to 100 000 individuals may be a parent of which. Two individuals are of one species when
each may be an ancestor of the other. The answer is the number of paths of species from the one of individual
S to the one of individual T, modulo 10^9 + 7, with up to a million arcs.

**Technique:** strongly connected components with Kosaraju's algorithm, which finds them in topological order,
and then a sum over the arcs between two species, each counted once; O(n + m log m) for n individuals and m
arcs. The searches keep their own stack, for paths of 100 000 vertices.

### URI 1955: See Word

A table says which pairs of up to 1000 orcas share a dialect. The question is whether they fit in two tanks so
that any two orcas in the same tank share one.

**Technique:** two colours by breadth-first search, in the graph of the pairs that share nothing; O(n^2) for n
orcas.

### UVa 10765: Doves and bombs

A connected railway network has up to 10 000 stations with at most 10 lines each. The value of a station is
the number of separate parts the network falls into without it. The answer is the m stations of highest value,
with the value of each, and the smaller number first among tied stations.

**Technique:** articulation points by depth-first search: a subtree that reaches nothing above a station
becomes a part of its own without it; O(n + e + n log n) for n stations and e lines.

The [README of the work](../README.md) describes the twelve lists and the lessons, and the [technique
index](../../../competitive-programming/techniques/README.md) lists these files by technique. From the root of
the repository, the tests of the work run with:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques test
```
