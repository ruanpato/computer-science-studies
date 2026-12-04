**English** · [Português](README.pt-BR.md)

# List 8: Dijkstra, Bellman-Ford and Floyd-Warshall

The eighth problem list of [advanced programming techniques](../README.md), on Dijkstra, Bellman-Ford and
Floyd-Warshall. Each number links to the page of the problem on its judge, where its text is; a file is named
after its judge and the number of its problem.

| Judge | Problem | Title on the list | File | State | Test cases |
|---|---|---|---|---|---|
| URI | [1148](https://judge.beecrowd.com/en/problems/view/1148) | Países em Guerra | [`uri_1148.cpp`](uri_1148.cpp) | solution | 1 |
| URI | [1391](https://judge.beecrowd.com/en/problems/view/1391) | Quase Menor Caminho | [`uri_1391.cpp`](uri_1391.cpp) | solution | 2 |
| URI | [1423](https://judge.beecrowd.com/en/problems/view/1423) | A aventura de Super Mário | [`uri_1423.cpp`](uri_1423.cpp) | solution | 1 |
| URI | [1655](https://judge.beecrowd.com/en/problems/view/1655) | 106 Milhas Para Chicago | [`uri_1655.cpp`](uri_1655.cpp) | solution | 1 |
| URI | [1972](https://judge.beecrowd.com/en/problems/view/1972) | Nêmesis | [`uri_1972.cpp`](uri_1972.cpp) | solution | 2 |
| URI | [1972](https://judge.beecrowd.com/en/problems/view/1972) | Nêmesis | [`uri_1972_buckets.cpp`](uri_1972_buckets.cpp) | solution | 2 |

- Every problem has a **solution**. Those of this folder have test cases written for this repository and a
  comparison with brute force on random inputs, except 1391, which has test cases only, and were not sent to
  the judges.
- The pages of beecrowd ask for a sign-in.

## The problems

What each problem asks, in words of this repository; the judge has the full text.

### URI 1148: Países em Guerra

Letters between up to 500 cities follow agreements, each with a direction and a time in hours. Between two
cities that can send letters to each other, by any route, a letter arrives at once. The answer to each of up
to 100 questions is the shortest time from one city to another, or a message when there is no way.

**Technique:** strongly connected components, so that each country becomes one vertex, and then Dijkstra's
algorithm for each question; O(n^2) for a question about n cities, with a matrix instead of a priority queue
because every pair may have an agreement.

### URI 1423: A aventura de Super Mário

A map has up to 50 villages and 50 castles joined by roads. A walk takes a unit of time for each unit of
length. Magic boots cover up to L units in no time, at most K times, from a place to another, and never go
past a castle. The answer is the shortest time from the last castle to village 1.

**Technique:** Floyd-Warshall's algorithm through every place, for the walks, and through villages only, for
the runs, and then the best time to each place with one more use of the boots; O(n^3 + K n^2) for n places.

### URI 1655: 106 Milhas Para Chicago

Each street between two of up to 100 intersections has a chance, in percent, of being used without being
caught. The answer is the chance of the safest way from the first intersection to the last, with six decimal
places.

**Technique:** Dijkstra's algorithm with products instead of sums, which works because no chance is above 1;
O(n^2) for n intersections. The judge accepts a difference of a millionth, and so does the test.

### URI 1972: Nêmesis

In a maze of up to 500 x 500 positions some are walls, some are free, and some have a beast that costs 1 to 9
of energy to defeat. The answer is the least energy from one position to another, in the four directions, or a
fixed word when there is no way.

**Technique:** Dijkstra's algorithm on the positions, with a priority queue; O(p log p) for p positions.

**Second solution:** [uri_1972_buckets.cpp](uri_1972_buckets.cpp) uses Dijkstra's algorithm with ten buckets
in place of the priority queue (Dial's algorithm), O(p + e) for an answer of e. A step costs at most 9, so the
open positions always fit in ten energies in a row. On the largest input it took 0.02 s, and uri_1972.cpp 0.12
s: the median of five runs, in the container and on a busy laptop, so only the proportion says something.

The [README of the work](../README.md) describes the twelve lists and the lessons, and the [technique
index](../../../competitive-programming/techniques/README.md) lists these files by technique. From the root of
the repository, the tests of the work run with:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques test
```
