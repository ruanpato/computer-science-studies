**English** · [Português](README.pt-BR.md)

# List 9: Ford-Fulkerson, bipartite matching and flows

The ninth problem list of [advanced programming techniques](../README.md), on Ford-Fulkerson, bipartite
matching and flows. Each number links to the page of the problem on its judge, where its text is; a file is
named after its judge and the number of its problem.

| Judge | Problem | Title on the list | File | State | Test cases |
|---|---|---|---|---|---|
| URI | [1362](https://judge.beecrowd.com/en/problems/view/1362) | Minha Camiseta Me Serve | [`uri_1362.cpp`](uri_1362.cpp) | solution | 1 |
| URI | [1447](https://judge.beecrowd.com/en/problems/view/1447) | Back to the Future | [`uri_1447.cpp`](uri_1447.cpp) | solution | 3 |
| URI | [1490](https://judge.beecrowd.com/en/problems/view/1490) | Torres que Atacam | [`uri_1490.cpp`](uri_1490.cpp) | solution | 1 |
| URI | [2014](https://judge.beecrowd.com/en/problems/view/2014) | Grupos Sanguineos | [`uri_2014.cpp`](uri_2014.cpp) | solution | 2 |
| UVa | [11380](https://onlinejudge.org/external/113/11380.pdf) | Down Went The Titanic | [`uva_11380.cpp`](uva_11380.cpp) | solution | 1 |
| URI | [2914](https://judge.beecrowd.com/en/problems/view/2914) | Procurando pelo Fator de Risco | [`uri_2914.cpp`](uri_2914.cpp) | solution | 2 |

- A **solution** solves its problem; a **stub** is a `main` that returns at once; a file that **does not
  compile** is skipped by the Makefile, which names it; **no file** means the list names the problem and this
  folder has no file for it.
- A row with no title is a file of this folder whose problem the list does not name.
- The links were written from the number of each problem; those of UVa open the PDF of the problem, and those
  of beecrowd were not opened one by one.

## The problems

What each problem asks, in words of this repository; the judge has the full text.

### URI 1362: Minha Camiseta Me Serve

There are N shirts, up to 36, the same number of each of six sizes, and up to 30 volunteers, each of whom fits
two sizes. The question is whether everyone can get a shirt that fits.

**Technique:** bipartite matching with augmenting paths, where a size is taken by as many volunteers as it has
shirts; O(m^2) for m volunteers.

### URI 1447: Back to the Future

A group of D friends travels from the first of up to 100 cities to the last one. Between two cities there is
at most one route, used in either direction, with a price for each person and the same number K of free seats
in all of them. The answer is the lowest total price, or a word when the seats are not enough.

**Technique:** minimum cost flow with successive shortest paths, each found by Dijkstra's algorithm with
potentials; O(n^3) for n cities, since each path but the last fills a route out of the first city.

### URI 1490: Torres que Atacam

A chess board of up to 100 x 100 squares has pawns in some of them. Two rooks attack each other when they
share a row or a column and no pawn stands between them. The answer is the largest number of rooks on free
squares with no attack.

**Technique:** maximum bipartite matching with Hopcroft and Karp's algorithm, between the stretches of rows
and the stretches of columns that the pawns cut, where each free square is an edge; O(n^3) for a board of n x
n.

### URI 2014: Grupos Sanguineos

Blood groups are sets of antigens, in a world with N parents, N alleles in each individual and N antigens, up
to 100. An allele carries one antigen or none, and a child gets one allele from each parent. Given the groups
of the parents, the answer for each of up to 40 groups is whether a child can have it.

**Technique:** bipartite matching with augmenting paths, between the antigens of the group asked and the
parents that have them; the empty group needs only that no parent has every antigen. O(q n^3) for q groups and
n parents.

### UVa 11380: Down Went The Titanic

A map of up to 30 x 30 squares shows people standing on floating ice, water that nobody crosses, floating ice
that drowns behind the first person to leave it, icebergs where one can pass but not stay, and large woods
where P people can stay. People walk in the four directions, and an ice or an iceberg holds one at a time. The
answer is the largest number of people that end on a wood.

**Technique:** maximum flow with Dinic's algorithm, with each square split into an entrance and an exit so
that the ice lets one person through; O(E f) for E edges and f people.

### URI 2914: Procurando pelo Fator de Risco

Each of up to 50 000 questions gives N and K, up to 100 000, and asks how many numbers from 2 to N have no
prime divisor above K.

**Technique:** Fenwick tree over the largest prime divisor of each number, found with a sieve, and the
questions answered in order of N; O(m log m + q log q) for numbers up to m and q questions.

The [README of the work](../README.md) describes the twelve lists and the lessons, and the [technique
index](../../../competitive-programming/techniques/README.md) lists these files by technique. From the root of
the repository, the tests of the work run with:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques test
```
