**English** · [Português](README.pt-BR.md)

# List 3: Fenwick trees and union-find

The third problem list of [advanced programming techniques](../README.md), on Fenwick trees and union-find.
Each number links to the page of the problem on its judge, where its text is; a file is named after its judge
and the number of its problem.

| Judge | Problem | Title on the list | File | State | Test cases |
|---|---|---|---|---|---|
| URI | [1112](https://judge.beecrowd.com/en/problems/view/1112) | Schweisen | [`uri_1112.cpp`](uri_1112.cpp) | solution | 1 |
| URI | [1477](https://judge.beecrowd.com/en/problems/view/1477) | Homem, Elefante e Rato | [`uri_1477.cpp`](uri_1477.cpp) | solution | 1 |
| URI | [1587](https://judge.beecrowd.com/en/problems/view/1587) | BIT Park | [`uri_1587.cpp`](uri_1587.cpp) | stub | 0 |
| URI | [1835](https://judge.beecrowd.com/en/problems/view/1835) | Promessa de Campanha | [`uri_1835.cpp`](uri_1835.cpp) | stub | 0 |
| URI | [1215](https://judge.beecrowd.com/en/problems/view/1215) |  | [`list-02/uri_1215.cpp`](../list-02/uri_1215.cpp) | solution | 3 |
| URI | [2018](https://judge.beecrowd.com/en/problems/view/2018) |  | [`list-02/uri_2018.py`](../list-02/uri_2018.py) | solution | 1 |

- A **solution** solves its problem; a **stub** is a `main` that returns at once; a file that **does not
  compile** is skipped by the Makefile, which names it; **no file** means the list names the problem and this
  folder has no file for it.
- A row with no title is a problem the list does not name; its solution is in [list 2](../list-02/README.md).
- The links were written from the number of each problem; those of UVa open the PDF of the problem, and those
  of beecrowd were not opened one by one.

## The problems

What each problem asks, in words of this repository; the judge has the full text.

### URI 1112: Schweisen

Weeds appear on a field of up to 1000 x 1000 positions, at most ten at a time in one of them. Between these
messages come questions: what it costs to remove every weed seen so far in a rectangle, given by two opposite
corners, at a fixed price for each. There are up to 10 000 messages.

**Technique:** a Fenwick tree in two dimensions, where a rectangle is made of four sums from the corner of the
field; O(log x log y) for a message.

### URI 1477: Homem, Elefante e Rato

Up to 100 000 players stand in a line, and all of them start with the first of three symbols. An operation
moves the players of an interval to the next symbol, in a cycle, or asks how many players of an interval use
each one. There are up to a million operations.

**Technique:** a segment tree with the three counts in each node, and the changes of a whole interval passed
down only when an operation goes below it; O(log n) for an operation on n players.

The [README of the work](../README.md) describes the twelve lists and the lessons, and the [technique
index](../../../competitive-programming/techniques/README.md) lists these files by technique. From the root of
the repository, the tests of the work run with:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques test
```
