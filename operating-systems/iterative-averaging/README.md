**English** · [Português](README.pt-BR.md)

# Iterative averaging

An array whose two ends are fixed at 0 and 1, and whose inner cells are replaced, again and again, by the
mean of their two neighbours, until the values settle on a straight line from 0 to 1. The array is split
among threads, and a barrier keeps every thread on the same iteration.

| | |
|---|---|
| Area | [Operating systems](../README.md) |
| Language and tools | C (GNU C11), POSIX threads and barriers, GCC, Make, Valgrind (Memcheck), clang-format |
| Runs in | `c-cpp` |

## What it asks

The array has $n$ inner cells, which start at 0, and two fixed ends: cell $0$ holds 0 and cell $n + 1$
holds 1. Each iteration computes, for every inner cell,

$$
x_j^{(k+1)} = \frac{x_{j-1}^{(k)} + x_{j+1}^{(k)}}{2}, \qquad 1 \le j \le n
$$

from the values of the iteration before, never from values already updated in this one. The work is divided
among $t$ threads, each one owning a slice of consecutive cells.

- the number of cells, of threads and of iterations come from the command line;
- each thread updates its slice, and no thread starts an iteration before all of them finished the one
  before;
- the program prints the $n + 2$ cells, ends included, after the last iteration.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run operating-systems/iterative-averaging test          # build, check the format and run the checks
./run operating-systems/iterative-averaging run 10 4 1000 # 10 cells, 4 threads and 1000 iterations
./run operating-systems/iterative-averaging shell         # open a shell in the c-cpp image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` and `make` from the package manager; `valgrind` and `clang-format` for the tests | `make && build/iterative_averaging 10 4 1000`, and `make test` |
| macOS | the Xcode command line tools | not expected to build: macOS does not implement POSIX barriers (`pthread_barrier_t`) |
| Windows | WSL, with the Linux requirements | the Linux commands |

The commands were checked on Linux, inside the container, and not on macOS or Windows.

### Example

Five cells and two threads, after three iterations, and ten cells after a thousand:

```text
$ build/iterative_averaging 5 2 3
0.000000 , 0.000000 , 0.000000 , 0.125000 , 0.250000 , 0.625000 , 1.000000 ,
$ build/iterative_averaging 10 4 1000
0.000000 , 0.090909 , 0.181818 , 0.272727 , 0.363636 , 0.454545 , 0.545455 , 0.636364 , 0.727273 , 0.818182 , 0.909091 , 1.000000 ,
```

After enough iterations cell $j$ holds $j / (n + 1)$: here $1/11 \approx 0.090909$, $2/11 \approx 0.181818$
and so on.

## Concepts

- **Two arrays.** Each iteration reads one array and writes the other, and the two swap roles in the next
  one, so a cell is never computed from a neighbour that was already updated in the same iteration.
- **Barrier.** `pthread_barrier_wait` blocks each thread until a fixed number of threads have called it,
  and then lets them all go. The barrier here counts the threads that compute plus `main`, so no thread
  reads a neighbour's slice before its owner finished writing it.
- **Slices.** With $n$ cells and $t$ threads each slice has $\lceil n / t \rceil$ cells, the last one
  perhaps fewer; when $t$ does not divide $n$ well, fewer threads are created than were asked for.

The full explanation, with a diagram of the iterations, is in
[synchronising threads](../notes/synchronisation.md#barriers).
[Parallel programs and their speedup](../../distributed-systems/parallel-speedup/README.md) shares work in slices with OpenMP
and with MPI, and measures what more threads bring.

## Tests

`tests/run-tests.sh`, which `make test` runs, compares with `tests/expected/`:

- `build-iterative_averaging`: the build with `gcc -std=gnu11 -Wall -Wextra -Wpedantic` prints no warning;
- `format`: the file follows the `.clang-format` of the repository;
- `averaging-one-iteration` and `averaging-two-iterations`: two cells and one thread, after one and two
  iterations, which tells whether the result comes from the right array;
- `averaging-ten-cells`: ten cells and four threads after a thousand iterations, the straight line above;
- `averaging-missing-arguments`: the message for fewer than three arguments;
- `averaging-memcheck`: one iteration under Memcheck, the memory error detector of Valgrind, which must
  find no read of an uninitialised value.

```sh
./run operating-systems/iterative-averaging test
```

A failed check prints the difference between the expected file and what the program printed.

## Limitations

- The arguments are not checked: with zero threads the program stops with a segmentation fault.
- `main` does not join the threads, which end after the last barrier.
- The arrays live on the stack, so their size is bounded by the stack of the process.
- With fewer than three arguments it prints "missing arguments" and ends with exit status 0.

## References

- SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. Fundamentos de sistemas operacionais. 8. ed. LTC, 2010.
- OLIVEIRA, R. S.; CARISSIMI, A. S.; TOSCANI, S. S. Sistemas operacionais. 4. ed. Bookman, 2010.
- TANENBAUM, A. S. Sistemas operacionais modernos. 3. ed. Prentice-Hall do Brasil, 2010.
- TANENBAUM, A. S.; WOODHULL, A. S. Sistemas operacionais: projeto e implementação. 3. ed. Bookman, 2008.
- The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024), for each POSIX call.

Where and when each entry was checked is in the
[operating systems references](../../docs/references/operating-systems.md).
