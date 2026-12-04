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

The test has two parts. [run-tests.sh](run-tests.sh) runs each solution on every input in `tests/<file>/` and
compares what it prints with the recorded output next to it; a C++ solution runs from `build/` and also under
Valgrind with the leak check, and the Python one with `python3`. Each solution has one case or more, and both
versions of 1633, 1861 and 1602 have the same ones. `case-3` of 1215 has a word of 264 letters and a
hyphenated sign of 215 characters. `tests/known-warnings.txt` and `tests/known-memory-errors.txt` are empty.

[tests/stress.py](tests/stress.py) compares solutions with brute force. A solution takes part when
`tests/<file>/reference.py` exists: that module finds the right output by trying everything or by following
the rules of the problem step by step, and draws small random inputs. The script checks the recorded outputs
against it, and then runs the solution on 60 random inputs, always the same ones for a seed. It stops at the
first difference and shows the input. `--seed` and `--runs` choose other inputs and more of them, and
`--time` times the largest input of the problems where the time is tight:

```sh
python3 tests/stress.py --seed 7 --runs 1000
python3 tests/stress.py --time
```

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

- Most problems of the lists have only a stub, and lists 5 and 6 have no code.
- The solutions read their input as the problem gives it and do not check it.
- The recorded outputs describe what each solution prints today; they were not checked against the judges.
