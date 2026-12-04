**English** · [Português](README.pt-BR.md)

# Advanced programming techniques

Solutions in C++, and one in Python, to problems of the URI Online Judge, now beecrowd, and of the UVa Online
Judge, in twelve lists on data structures, greedy algorithms, dynamic programming, graphs, flows, counting,
number theory and strings, and notes of nine lessons. The README of each list says what its problems ask and
how they are solved; for those of list 2 and for 1391, 1602 and 1634, the technique index names the technique.

| | |
|---|---|
| Area | Algorithms and data structures |
| Language and tools | C++17 and Python 3; GCC, Make, clang-format, Valgrind and ruff |
| Runs in | `c-cpp` |

## Contents

Each file is named after its judge and the number of its problem, such as `uri_1215.cpp` or
`uva_10284.cpp`.

| Folder | Topic | Problems |
|---|---|---|
| [lesson-01](lesson-01/) | a priority queue | 1633 |
| [lesson-02](lesson-02/) | a Fenwick tree (binary indexed tree) | 1804 |
| [lesson-03](lesson-03/) to [lesson-08](lesson-08/) | notes: spanning trees, shortest paths, flows, dynamic programming, suffix arrays, geometry | |
| [lesson-09](lesson-09/) | convex hull | 109, a draft |
| [list-01](list-01/) | ad hoc | 1107, 1266, 1467, 1578, 2066, 161, 573, 10284, 11221, 11498 |
| [list-02](list-02/) | sets and maps | 1215, 1851, 1861, 2018 |
| [list-03](list-03/) | Fenwick trees and union-find | 1112, 1477, 1587, 1835, 1215 (in list-02), 2018 (in list-02) |
| [list-04](list-04/) | backtracking, greedy, divide and conquer | 1843, 183, 10026 |
| [list-05](list-05/) | dynamic programming | 1203, 1210, 1475, 1838, 2017, 10131 |
| [list-06](list-06/) | BFS, DFS and Dijkstra | 1298, 1706, 1908, 1910, 1954, 1955, 10765 |
| [list-07](list-07/) | graphs | 1174, 10147, 10369, 10600 |
| [list-08](list-08/) | Dijkstra, Bellman-Ford, Floyd-Warshall | 1148, 1391, 1423, 1655, 1972 |
| [list-09](list-09/) | Ford-Fulkerson, bipartite matching, flows | 1362, 1447, 1490, 2014, 11380, 2914 |
| [list-10](list-10/) | | 1323, 1474, 1580, 1687, 1839, 1475 (in list-05) |
| [list-11](list-11/) | | 1356, 1602, 1634, 1904 |
| [list-12](list-12/) | | 1127, 1284, 1406, 1491, 1859, 1904 (in list-11) |

- A solved problem has its file in the folder of the list, and a problem of two lists has one file, in one of
  them.
- Every problem of the lists has a solution. The Makefile skips one file by name: `uva_109.cpp`, of lesson 9,
  a draft of a convex hull that calls functions it does not define.
- Six problems have two versions. Three pairs differ in how the code is written: `uri_1633` and
  `uri_1633_stdio` include the C++ headers or the C ones, `uri_1861_two_maps` and `uri_1861_one_map` count
  with two maps or with one, and `uri_1602_bitset` and `uri_1602_bool_array` sieve with a `bitset` or with an
  array of `bool`. The other three use two techniques: the edit distance by diagonals or in a band (2017),
  Kruskal's algorithm or Prim's (10369), and Dijkstra's with a priority queue or with buckets (1972). The
  READMEs of lists 5, 7 and 8 compare them.

What a solution prints is the output format its problem asks for, so the words it prints stay in Portuguese
where the problem is in Portuguese; the names in the code are in English.

The [technique index](../../competitive-programming/techniques/README.md) lists the files of these lists and
lessons by technique, with those of the URI Online Judge works.

## How to run

The folder is one work. `make` builds every file that compiles into `build/` with `-Wall -Wextra -Wpedantic`
and stops on any warning, and `make test` runs the tests below.

In a container, from the root of the repository:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques test
```

One solution with its input, in this folder:
`make build/list-02/uri_1215 && build/list-02/uri_1215 < tests/list-02/uri_1215.cpp/case-1.in`.

Natively, in this folder:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `g++`, `make`, `python3` and `valgrind` from the package manager | `make test` |
| macOS | Xcode Command Line Tools (`xcode-select --install`), Python 3 and GNU coreutils, for `timeout`; Valgrind does not run on recent macOS, and the test skips it when it is missing | `make test` |
| Windows | WSL, with the Linux requirements | `make test` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

## Concepts

| Note | What the lists use from it |
|---|---|
| [Dynamic programming, greedy choices and divide and conquer](../notes/dynamic-programming-and-greedy.md) | lists 4 and 5, with 183, 10026 and 2017 as the examples |
| [Graphs](../notes/graphs.md) | the searches and the spanning trees of lists 6 and 7 |
| [Shortest paths and topological sort](../notes/shortest-paths.md) | list 8 |
| [Maximum flow](../notes/maximum-flow.md) | the flow and the matchings of list 9 |

## Tests

The test has two parts. [run-tests.sh](run-tests.sh) runs each solution on every input in `tests/<file>/` and
compares what it prints with the recorded output next to it; a C++ solution runs from `build/` and also under
Valgrind with the leak check, and the Python one with `python3`. Each solution has one case or more, and two
versions of a problem have the same ones. `case-3` of 1215 has a word of 264 letters and a hyphenated sign of
215 characters. `tests/known-warnings.txt` and `tests/known-memory-errors.txt` are empty.

[tests/stress.py](tests/stress.py) compares solutions with brute force. A solution takes part when
`tests/<file>/reference.py` exists: that module finds the right output by trying everything or by following
the rules of the problem step by step, and draws small random inputs. A second solution in a file with one
more word in its name uses the module of the first one. The script checks the recorded outputs against it, and
then runs the solution on 60 random inputs, always the same ones for a seed. It stops at the first difference
and shows the input. `--seed` and `--runs` choose other inputs and more of them, and `--time` times the
largest input of the problems where the time is tight:

```sh
python3 tests/stress.py --seed 7 --runs 1000
python3 tests/stress.py --time
```

The slowest ones took this long in the container, as the median of five runs, built without optimisation and
on a laptop that was doing other things. The times compare the solutions with each other and say nothing about
a judge.

| Solution | Seconds | Input |
|---|---|---|
| `list-08/uri_1148.cpp` | 2.69 | five maps of 500 cities with an agreement between every pair, and 100 questions on each |
| `list-05/uri_2017_band.cpp` | 1.71 | six strings of 100 000 letters and a limit of 100 |
| `list-03/uri_1477.cpp` | 1.71 | 13 MiB of commands |
| `list-12/uri_1491.cpp` | 1.10 | 100 000 selections in 100 000 letters |
| `list-06/uri_1954.cpp` | 0.59 | 100 000 individuals and a million arcs |
| `list-09/uri_1447.cpp` | 0.59 | twenty maps of 100 cities with a route between every pair |
| `list-12/uri_1406.cpp` | 0.57 | twenty parties of 30 songs, with names of 30 letters |
| `list-11/uri_1904.cpp` | 0.51 | the numbers from 0 to 10 million |

What a case prints goes to a temporary folder made by `mktemp`, and only the comparison reads it. Each case
may run for `CASE_TIMEOUT` seconds, 60 by default, and for twice that under Valgrind. A case that runs past
the limit fails and runs once more, and its line says how the second run went. With `CASE_TIMEOUT=1` and,
in place of `uri_1215`, a script that sleeps the first time it runs, and then one that always sleeps:

```text
FAILED  list-02/uri_1215.cpp/case-1 (ran past the limit of 1 s; a second run took 0.11 s: the machine stalled; run the test again or raise CASE_TIMEOUT)
FAILED  list-02/uri_1215.cpp/case-2 (ran past the limit of 1 s; a second run also passed it: the program does not end)
```

A case that takes more than a quarter of the limit shows its time, and the last line names the slowest case
to pass; in the container it takes under a second. `./run` does not pass `CASE_TIMEOUT` into the container,
so set it in a shell of the image:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques shell
CASE_TIMEOUT=120 make test
```

`uri_2018.py` passes `ruff check` and `ruff format --check`, which run in the `python` image; the test of this
work does not run them, since it runs in `c-cpp`.

## Limitations

- `uva_109.cpp` is a draft, outside the lists.
- The solutions read their input as the problem gives it and do not check it.
- The solutions with a `reference.py` were not sent to the judges. Their outputs agree with brute force on
  small inputs and with the rules of the text, which is not the same as being accepted. Where a text leaves a
  rule open, the README of the list says which reading the solution takes. The recorded outputs of the other
  ones say what they print today; they were not checked against the judges. 1859 compares hashes, so it could
  in theory be wrong about two codes.

## Beyond the assignment

- The comparison of the solutions with brute force on random inputs, with the same inputs for the same seed.
- Second solutions of 2017, 10369 and 1972 with another technique, and the times of both.
- The largest inputs that the problems allow, for the solutions where the time is tight.

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. See [algorithms and data structures references](../../docs/references/algorithms-and-data-structures.md), which also has the papers of the algorithms that the solutions name.
