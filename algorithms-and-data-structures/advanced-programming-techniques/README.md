**English** · [Português](README.pt-BR.md)

# Advanced programming techniques

Solutions in C++, and one in Python, to problems of the URI Online Judge and of the UVa Online Judge, in
twelve lists on data structures, greedy algorithms, graphs, flows and number theory, and notes of nine
lessons. Most files of the lists are stubs that were never filled in; twelve solutions solve their problem.

| | |
|---|---|
| Area | Algorithms and data structures |
| Language and tools | C++17 and Python 3; GCC, Make, clang-format, Valgrind and ruff |
| Runs in | `c-cpp` |

## Contents

Each file is named after its judge and the number of its problem, such as `uri_1215.cpp` or
`uva_10284.cpp`.

| Folder | Topic | Solutions | Stubs | Do not compile |
|---|---|---|---|---|
| [lesson-01](lesson-01/) | a priority queue | `uri_1633.cpp`, `uri_1633_stdio.cpp` | | |
| [lesson-02](lesson-02/) | a Fenwick tree (binary indexed tree) | `uri_1804.cpp` | | |
| [lesson-03](lesson-03/) to [lesson-08](lesson-08/) | notes: spanning trees, shortest paths, flows, dynamic programming, suffix arrays, geometry | | | |
| [lesson-09](lesson-09/) | convex hull | | | `uva_109.cpp` |
| [list-01](list-01/) | ad hoc | | all ten | |
| [list-02](list-02/) | sets and maps | `uri_1215.cpp`, `uri_1851.cpp`, `uri_1861_one_map.cpp`, `uri_1861_two_maps.cpp`, `uri_2018.py` | | |
| [list-03](list-03/) | Fenwick trees and union-find | | all five | |
| [list-04](list-04/) | backtracking, greedy, divide and conquer | | all three | |
| [list-05](list-05/), [list-06](list-06/) | dynamic programming; BFS, DFS and Dijkstra | | | |
| [list-07](list-07/) | graphs | | | all four |
| [list-08](list-08/) | Dijkstra, Bellman-Ford, Floyd-Warshall | `uri_1391.cpp` | | the other four |
| [list-09](list-09/) | Ford-Fulkerson, bipartite matching, flows | | | all five |
| [list-10](list-10/) | | | all five | |
| [list-11](list-11/) | | `uri_1602_bitset.cpp`, `uri_1602_bool_array.cpp`, `uri_1634.cpp` | `uri_1356.cpp`, `uri_1904.cpp` | |
| [list-12](list-12/) | | | `uri_1127.cpp`, `uri_1284.cpp`, `uri_1491.cpp`, `uri_1904.cpp` | `uri_1406.cpp`, `uri_1859.cpp` |

- **Solutions** solve their problem and have test cases.
- **Stubs** are a `main` that returns at once, kept as they were written.
- **Do not compile**: the stubs of lists 7 to 9 have no `main` or start with `int int main()`, the two files
  of list 12 that are empty, and `uva_109.cpp`, a draft of a convex hull that calls functions it does not
  define. The Makefile leaves them out of the build by name.
- Three folders hold two versions of one problem: `uri_1633` and `uri_1633_stdio` include the C++ headers or
  the C ones, `uri_1861_two_maps` and `uri_1861_one_map` count with two maps or with one, and
  `uri_1602_bitset` and `uri_1602_bool_array` sieve with a `bitset` or with an array of `bool`.

What a solution prints is the output format its problem asks for, so the words it prints stay in Portuguese
where the problem is in Portuguese; the names in the code are in English.

The [technique index](../../competitive-programming/techniques/README.md) lists the solutions, stubs and
drafts of these lists and lessons by technique, with those of the URI Online Judge works.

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

## Tests

[run-tests.sh](run-tests.sh) runs each solution on every input in `tests/<file>/` and compares what it prints
with the recorded output next to it; a C++ solution runs from `build/` and also under Valgrind with the leak
check, and the Python one with `python3`. There are 32 cases: one or more for each solution, the inputs of
the stubs of list 1, which print nothing, and the same inputs for both versions of 1633, 1861 and 1602.
`tests/known-warnings.txt` and `tests/known-memory-errors.txt` are empty.

`uri_2018.py` passes `ruff check` and `ruff format --check`, which run in the `python` image; the test of this
work does not run them, since it runs in `c-cpp`.

## Limitations

- Most problems of the lists have only a stub, and lists 5 and 6 have no code.
- The solutions read their input as the problem gives it and do not check it.
- The recorded outputs describe what each solution prints today; they were not checked against the judges.
