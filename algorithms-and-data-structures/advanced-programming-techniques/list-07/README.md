**English** · [Português](README.pt-BR.md)

# List 7: graphs

The seventh problem list of [advanced programming techniques](../README.md), on graphs. Each number links to
the page of the problem on its judge, where its text is; a file is named after its judge and the number of its
problem.

| Judge | Problem | Title on the list | File | State | Test cases |
|---|---|---|---|---|---|
| UVa | [1174](https://onlinejudge.org/external/11/1174.pdf) | IP-TV | [`uva_1174.cpp`](uva_1174.cpp) | solution | 1 |
| UVa | [10147](https://onlinejudge.org/external/101/10147.pdf) | Highways | [`uva_10147.cpp`](uva_10147.cpp) | solution | 1 |
| UVa | [10369](https://onlinejudge.org/external/103/10369.pdf) | Artic Network | [`uva_10369.cpp`](uva_10369.cpp) | solution | 1 |
| UVa | [10369](https://onlinejudge.org/external/103/10369.pdf) | Artic Network | [`uva_10369_prim.cpp`](uva_10369_prim.cpp) | solution | 1 |
| UVa | [10600](https://onlinejudge.org/external/106/10600.pdf) | ACM Contest and Blackout | [`uva_10600.cpp`](uva_10600.cpp) | solution | 1 |

- Every problem has a **solution**. Those of this folder have test cases written for this repository and a
  comparison with brute force on random inputs, and were not sent to the judges.
- The links of UVa open the PDF of the problem.

## The problems

What each problem asks, in words of this repository; the judge has the full text.

### UVa 1174: IP-TV

Links between up to 2000 cities, known by their names, have a cost from 1 to 30, and there are up to 50 000 of
them. The answer is the lowest total cost of a set of links that joins all the cities.

**Technique:** minimum spanning tree with Kruskal's algorithm and union-find, and a map from names to numbers;
O(n log n) for n links.

### UVa 10147: Highways

Up to 750 towns are points on a plane, and some pairs already have a highway. The answer is a set of new
straight highways, with the lowest total length, that makes every town reachable from every other, or a
message when none is needed. Any set with the lowest length is accepted.

**Technique:** minimum spanning tree with Prim's algorithm, where the highways that exist have length zero,
and lengths compared by their squares; O(n^2) for n towns.

### UVa 10369: Artic Network

P outposts, up to 500, get radios with the same range D, and S of them also get a satellite channel, which
talks to the other satellite channels at any distance. The answer is the smallest D with which every outpost
can reach every other, with two decimal places.

**Technique:** Kruskal's algorithm stopped when S groups are left, since the satellites join them: the last
link it takes is D; O(P^2 log P).

**Second solution:** [uva_10369_prim.cpp](uva_10369_prim.cpp) uses Prim's algorithm, O(P^2), which looks at
each pair of outposts once and keeps no list of links. Every pair is a link here, so sorting them all, as
Kruskal's algorithm does, costs more than growing the tree. On the largest input it took 0.06 s, and
uva_10369.cpp 0.26 s: the median of five runs, in the container and on a busy laptop, so only the proportion
says something.

### UVa 10600: ACM Contest and Blackout

Fewer than 100 schools need power, and some pairs of them can be connected at a given cost. The answer is the
cost of the cheapest plan that connects them all and the cost of the second cheapest plan, which is the same
when two plans tie.

**Technique:** second best spanning tree: Kruskal's algorithm once, and then once without each link of the
first tree; O(m log m + n m) for n schools and m connections.

The [README of the work](../README.md) describes the twelve lists and the lessons, and the [technique
index](../../../competitive-programming/techniques/README.md) lists these files by technique. From the root of
the repository, the tests of the work run with:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques test
```
