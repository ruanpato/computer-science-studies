**English** · [Português](README.pt-BR.md)

# List 6: BFS, DFS and Dijkstra

The sixth problem list of [advanced programming techniques](../README.md), on BFS, DFS and Dijkstra. Each
number links to the page of the problem on its judge, where its text is; a file is named after its judge and
the number of its problem.

| Judge | Problem | Title on the list | File | State | Test cases |
|---|---|---|---|---|---|
| URI | [1298](https://judge.beecrowd.com/en/problems/view/1298) | Corrija o labirinto |  | no file |  |
| URI | [1706](https://judge.beecrowd.com/en/problems/view/1706) | Pontes Mágicas |  | no file |  |
| URI | [1908](https://judge.beecrowd.com/en/problems/view/1908) |  |  | no file |  |
| URI | [1910](https://judge.beecrowd.com/en/problems/view/1910) | Ajude Clotilde |  | no file |  |
| URI | [1954](https://judge.beecrowd.com/en/problems/view/1954) | Caminhos Evolucionários Possíveis |  | no file |  |
| URI | [1955](https://judge.beecrowd.com/en/problems/view/1955) | See Word |  | no file |  |
| UVa | [10765](https://onlinejudge.org/external/107/10765.pdf) | Doves and bombs | [`uva_10765.cpp`](uva_10765.cpp) | solution | 1 |

- A **solution** solves its problem; a **stub** is a `main` that returns at once; a file that **does not
  compile** is skipped by the Makefile, which names it; **no file** means the list names the problem and this
  folder has no file for it.
- The links were written from the number of each problem; those of UVa open the PDF of the problem, and those
  of beecrowd were not opened one by one.

## The problems

What each problem asks, in words of this repository; the judge has the full text.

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
