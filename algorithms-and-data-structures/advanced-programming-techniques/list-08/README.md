**English** · [Português](README.pt-BR.md)

# List 8: Dijkstra, Bellman-Ford and Floyd-Warshall

The eighth problem list of [advanced programming techniques](../README.md), on Dijkstra, Bellman-Ford and
Floyd-Warshall. Each number links to the page of the problem on its judge, where its text is; a file is named
after its judge and the number of its problem.

| Judge | Problem | Title on the list | File | State | Test cases |
|---|---|---|---|---|---|
| URI | [1148](https://judge.beecrowd.com/en/problems/view/1148) | Países em Guerra | [`uri_1148.cpp`](uri_1148.cpp) | solution | 1 |
| URI | [1391](https://judge.beecrowd.com/en/problems/view/1391) | Quase Menor Caminho | [`uri_1391.cpp`](uri_1391.cpp) | solution | 2 |
| URI | [1423](https://judge.beecrowd.com/en/problems/view/1423) | A aventura de Super Mário | [`uri_1423.cpp`](uri_1423.cpp) | does not compile | 0 |
| URI | [1655](https://judge.beecrowd.com/en/problems/view/1655) | 106 Milhas Para Chicago | [`uri_1655.cpp`](uri_1655.cpp) | does not compile | 0 |
| URI | [1972](https://judge.beecrowd.com/en/problems/view/1972) | Nêmesis | [`uri_1972.cpp`](uri_1972.cpp) | does not compile | 0 |

- A **solution** solves its problem; a **stub** is a `main` that returns at once; a file that **does not
  compile** is skipped by the Makefile, which names it; **no file** means the list names the problem and this
  folder has no file for it.
- The links were written from the number of each problem; those of UVa open the PDF of the problem, and those
  of beecrowd were not opened one by one.

## The problems

What each problem asks, in words of this repository; the judge has the full text.

### URI 1148: Países em Guerra

Letters between up to 500 cities follow agreements, each with a direction and a time in hours. Between two
cities that can send letters to each other, by any route, a letter arrives at once. The answer to each of up
to 100 questions is the shortest time from one city to another, or a message when there is no way.

**Technique:** strongly connected components, so that each country becomes one vertex, and then Dijkstra's
algorithm for each question; O(n^2) for a question about n cities, with a matrix instead of a priority queue
because every pair may have an agreement.

The [README of the work](../README.md) describes the twelve lists and the lessons, and the [technique
index](../../../competitive-programming/techniques/README.md) lists these files by technique. From the root of
the repository, the tests of the work run with:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques test
```
