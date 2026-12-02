**English** · [Português](README.pt-BR.md)

# C versions of the RISC-V programs

The eight programs of [computer-organization/riscv](../README.md) in C11, routine for routine: the
minimum, the swap and the selection sort of an array, the recursive factorial and Fibonacci, multiplication
by shifts and adds, the times table and Floyd's triangle. For the same input they print the same bytes as
the RISC-V programs, which the tests check against the same expected files.

| | |
|---|---|
| Area | [Computer organization](../../README.md) |
| Language and tools | C11, gcc, make, clang-format, Valgrind |
| Runs in | `c-cpp` |

## What it asks

A C version of each recursive routine, factorial and Fibonacci, to compare with the assembly, which gives
the same results for the same inputs. The other programs have one too, so that every case of the RISC-V
work is compared.

## Contents

| File | What it holds | RISC-V counterpart |
|---|---|---|
| [array.c](array.c), [array.h](array.h) | `read_values`, `print_array`, `min_index`, `swap`, `selection_sort` | [lib/array.s](../lib/array.s) |
| [recursion.c](recursion.c), [recursion.h](recursion.h) | `factorial`, `fibonacci` and `fib_calls` | [lib/recursion.s](../lib/recursion.s) |
| [arithmetic.c](arithmetic.c), [arithmetic.h](arithmetic.h) | `multiply` | [lib/arithmetic.s](../lib/arithmetic.s) |
| [io.c](io.c), [io.h](io.h) | `read_int_between`, `read_int`, `digit_count`, `print_padded`; also used by the [Stirling triangles in C](../../stirling-triangles/c-version/README.md) | [lib/io.s](../lib/io.s) |
| [programs/](programs/) | one program per exercise, with the names of the RISC-V ones | [programs/](../programs/) |
| [Makefile](Makefile) | builds every program and the unit tests in `build/` | |
| [tests/](tests/) | `unit_tests.c`, the expected files of its own checks and the script that runs them | |

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run computer-organization/riscv/c-versions test     # build, check the format, run every case
./run computer-organization/riscv/c-versions shell    # open a shell in the c-cpp image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. In the shell, `make` builds the programs,
and `build/sort` runs one.

### Natively

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` and `make` from the package manager | `make && build/sort` |
| macOS | the Xcode command line tools (`xcode-select --install`) | `make CC=cc && build/sort` |
| Windows | WSL, with the Linux requirements | the Linux command |

The commands were checked inside the container, and not natively on any system.

### Example

```text
$ build/fibonacci < ../tests/input/fibonacci.example.in
Recursive Fibonacci. Type n (0 to 24).
fib(10) = 55, computed in 177 calls
```

## Concepts

- **The same algorithm, written twice.** Each C function has the loop and the branches of its assembly
  routine, so the outputs can be compared byte for byte; `selection_sort` also passes `values + i` to
  `min_index`, the pointer arithmetic that the assembly does with `slli` and `add`.
- **Wrapping like a register.** `multiply` works on `uint32_t`, whose arithmetic is defined modulo
  $2^{32}$, and converts back to `int32_t` at the end; in signed C arithmetic an overflow would be undefined.
- **Comparison with a reference.** The unit tests compare each routine with a reference written another
  way: the C operator `*`, the length that `snprintf` writes, loops for the factorial and Fibonacci, a plain
  scan for the minimum, and `qsort` for the sort.

The assembly side is explained in [RISC-V: memory access, recursion and the stack](../../notes/riscv-memory-and-recursion.md).

## Tests

`tests/run-tests.sh` builds with `gcc -std=c11 -Wall -Wextra -Wpedantic -Werror`, through `make`, and runs:

- `format`: the C files follow the `.clang-format` of the repository;
- `unit-tests`: `multiply` against the C product on 100 edge pairs and 100000 pseudo-random ones,
  `digit_count` against `snprintf`, `factorial` and `fibonacci` against loops (with the call count
  $`2\,\text{fib}(n+1) - 1`$), and `min_index`, `swap` and `selection_sort` on 2000 pseudo-random arrays
  each, the sort against `qsort`. The numbers come from a fixed xorshift generator, so each run is the same;
- `valgrind`: the unit tests again, under Valgrind, which must find no invalid read and no leak;
- one check per case of [`../tests/cases.txt`](../tests/cases.txt): the C program reads
  `../tests/input/<case>.in`, and its output must equal `../tests/expected/<case>.txt`, the file the RISC-V
  program is checked against.

## Limitations

- `scanf` reads integers separated by any blank, not only one per line as the RISC-V programs need; on text
  that is not a number, the C programs print `Expected an integer.` and end with status 1, where RARS stops
  with a runtime error.
- The programs read at most 32 values, as the RISC-V ones do.
- There is no cross-compiler in the images, so the C code is not compiled to RISC-V here; it runs on the
  processor of the container.

## References

- PATTERSON, David A.; HENNESSY, John L. Computer organization and design RISC-V edition: the hardware
  software interface. 2nd ed. Morgan Kaufmann/Elsevier, 2021.

See the [computer organization references](../../../docs/references/computer-organization.md).
