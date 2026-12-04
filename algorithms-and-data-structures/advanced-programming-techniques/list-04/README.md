**English** · [Português](README.pt-BR.md)

# List 4: backtracking, greedy algorithms and divide and conquer

The fourth problem list of [advanced programming techniques](../README.md), on backtracking, greedy algorithms
and divide and conquer. Each number links to the page of the problem on its judge, where its text is; a file
is named after its judge and the number of its problem.

| Judge | Problem | Title on the list | File | State | Test cases |
|---|---|---|---|---|---|
| URI | [1843](https://judge.beecrowd.com/en/problems/view/1843) | O Enigma do Príncipe | [`uri_1843.cpp`](uri_1843.cpp) | solution | 2 |
| UVa | [183](https://onlinejudge.org/external/1/183.pdf) | Bit maps | [`uva_183.cpp`](uva_183.cpp) | solution | 1 |
| UVa | [10026](https://onlinejudge.org/external/100/10026.pdf) | Shoemaker's Problem | [`uva_10026.cpp`](uva_10026.cpp) | solution | 1 |

- A **solution** solves its problem; a **stub** is a `main` that returns at once; a file that **does not
  compile** is skipped by the Makefile, which names it; **no file** means the list names the problem and this
  folder has no file for it.
- The links were written from the number of each problem; those of UVa open the PDF of the problem, and those
  of beecrowd were not opened one by one.

## The problems

What each problem asks, in words of this repository; the judge has the full text.

### URI 1843: O Enigma do Príncipe

A board of up to 4 x 5 cells has up to ten colours. A click on a cell gives its colour to the top left corner
and to every cell that the corner reaches, in the four directions, through cells of its old colour or of the
new one. The answer is the fewest clicks that leave the board with one colour.

**Technique:** breadth-first search over states: the cells outside the region of the corner keep their first
colours, so a state is the region, in 20 bits, and its colour; at most 10 * 2^20 states, and far fewer in
practice. The topic of the list names backtracking; here two orders of clicks often meet in the same state,
which the search visits once.

### UVa 183: Bit maps

A bitmap of up to 200 x 200 bits comes in one of two formats and has to be written in the other. The first
lists the bits by rows. The second writes one bit for a region whose bits are all equal, and otherwise a D and
the four quarters of the region, where an odd row or column goes to the first quarters. The symbols are in
lines of 50.

**Technique:** divide and conquer: both directions follow the same division in quarters, one writing the
symbols and the other reading them; O(n log n) for n bits.

### UVa 10026: Shoemaker's Problem

A shoemaker has up to 1000 jobs and does one at a time. Job i takes T days, and costs a fine of S cents for
each day before it starts. The answer is the order of the jobs with the lowest total fine, and the first in
lexicographic order among the tied ones.

**Technique:** greedy, by an exchange argument: swapping two neighbours changes the total only by T_i S_j -
T_j S_i, so the jobs go by T / S, compared without a division; O(n log n) for n jobs.

The [README of the work](../README.md) describes the twelve lists and the lessons, and the [technique
index](../../../competitive-programming/techniques/README.md) lists these files by technique. From the root of
the repository, the tests of the work run with:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques test
```
