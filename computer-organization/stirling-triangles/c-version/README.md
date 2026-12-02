**English** · [Português](README.pt-BR.md)

# Stirling number triangles in C

The two programs of [stirling-triangles](../README.md) in C11: `triangle`, which prints the Stirling numbers of
the first or of the second kind by recursion, by memoised recursion or by loops, and `words`, which prints the
32-bit values alone. For the same input they print the same bytes as the RISC-V programs, which the tests check
against the same expected files.

| | |
|---|---|
| Area | [Computer organization](../../README.md) |
| Language and tools | C11, gcc, make, clang-format, Valgrind |
| Runs in | `c-cpp` |

## What it asks

Both triangles in C, with a recursive and an iterative version, in the same text format as the assembly. The
recurrences are in the [README of the assembly](../README.md#what-it-asks).

## Contents

| File | What it holds | RISC-V counterpart |
|---|---|---|
| [stirling.c](stirling.c), [stirling.h](stirling.h) | `stirling1`, `stirling2`, `stirling_memo`, `fill_iterative`, `fill_triangle`, `stirling1_word`, `stirling2_word` | [lib/recursive.s](../lib/recursive.s), [lib/table.s](../lib/table.s), [lib/words.s](../lib/words.s) |
| [output.c](output.c), [output.h](output.h) | `format_grouped` and `print_triangle` | [lib/wide.s](../lib/wide.s), [lib/output.s](../lib/output.s) |
| [programs/](programs/) | `triangle` and `words` | [programs/](../programs/) |
| [Makefile](Makefile) | builds the programs and the unit tests in `build/` | |
| [tests/](tests/) | `unit_tests.c`, the expected files of its own checks and the script that runs them | |

The numbers of the input are read by `read_int_between`, of the
[C versions of the RISC-V exercises](../../riscv/c-versions/README.md).

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run computer-organization/stirling-triangles/c-version test     # build, check the format, run every case
./run computer-organization/stirling-triangles/c-version run      # the triangle, reading the input from the keyboard
./run computer-organization/stirling-triangles/c-version shell    # open a shell in the c-cpp image
sh computer-organization/stirling-triangles/compare.sh            # the C and the assembly, compared line by line
```

On Windows PowerShell, use `.\run.ps1` with the same arguments; `compare.sh` needs a POSIX shell, such as Git
Bash or WSL. In the shell of the image, `make` builds the programs, and `build/words` runs the other one.

### Natively

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` and `make` from the package manager | `make && build/triangle` |
| macOS | the Xcode command line tools (`xcode-select --install`) | `make CC=cc && build/triangle` |
| Windows | WSL, with the Linux requirements | the Linux command |

The commands were checked inside the container, and not natively on any system.

### Example

```text
$ printf '2\n3\n5\n' | build/triangle
Kind: 1 (first) or 2 (second)
Method: 1 (recursive), 2 (memoised) or 3 (iterative)
Rows: 1 to 26

Stirling numbers of the second kind, iterative: row n holds k = 1 to n
 1 | 1
 2 | 1  1
 3 | 1  3  1
 4 | 1  7  6  1
 5 | 1 15 25 10 1
Recursive calls: 0
```

## Concepts

- **The same algorithm, written twice.** Each C function has the branches of its assembly routine, and counts
  its calls in the same place, so both the numbers and the counts can be compared.
- **What C hides.** `same_column * factor + …` in `uint64_t` is one line here and the eight instructions of
  `mul_add` on RV32; the frame of each call, which the assembly lays out by hand, is the work of the compiler.
- **Checking a count by counting.** The unit tests list every permutation and every partition of a few things,
  and count them by cycles and by groups, which uses the meaning of the numbers and not their recurrence.

The recurrences, the number of calls and the 64-bit arithmetic are explained in
[Stirling numbers: recursion and 64-bit integers](../../notes/stirling-recursion-and-wide-integers.md).

## Tests

`tests/run-tests.sh` runs, after `make` with `-std=c11 -Wall -Wextra -Wpedantic -Werror`:

- `format`: the C files follow the `.clang-format` of the repository;
- `unit-tests`:
  - rows 0 to 6 against the published ones;
  - $c(n, k)$ against the permutations of up to 8 things listed one by one, and $S(n, k)$ against the partitions
    of up to 10;
  - the three methods against each other, for every number of rows;
  - the number of calls against $2\binom{n}{k} - 1$ and $N(3N-1)/2$;
  - the sums of the rows against $n!$ and the Bell numbers, and the product of the two triangles, with
    alternating signs, against the identity matrix;
  - the 32-bit routines against the 64-bit ones, and `format_grouped` against `printf`;
- `valgrind`: the unit tests again, under Valgrind, which must find no invalid read and no leak;
- one check per case of [`../tests/cases.txt`](../tests/cases.txt): the C program reads
  `../tests/input/<case>.in`, and its output must equal `../tests/expected/<case>.txt`, the file the RISC-V
  program is checked against;
- `known-rows`: the first six rows that each program and method printed are the published ones.

## Limitations

- The triangles stop where those of the assembly do: 21 and 26 rows, 16 for the plain recursion, and 13 and 15
  for `words`.
- `scanf` reads integers separated by any blank, not only one per line as the RISC-V programs need; on text
  that is not a number, the C programs print `Expected an integer.` and end with status 1, where RARS stops with
  a runtime error.
- There is no cross-compiler in the images, so the C code is not compiled to RISC-V here; it runs on the
  processor of the container.

## Beyond the assignment

- **A memoised version**, method 2 of `triangle`, next to the recursive and the iterative ones that the work
  asks for.
- **Tests by enumeration and by identities**, in `tests/unit_tests.c`, described above.

## References

- GRAHAM, Ronald L.; KNUTH, Donald E.; PATASHNIK, Oren. Concrete mathematics: a foundation for computer
  science. 2nd ed. Reading: Addison-Wesley, 1994.
- OEIS Foundation. The On-Line Encyclopedia of Integer Sequences, A132393, A008277 and A000110.

See the [computer organization references](../../../docs/references/computer-organization.md).
