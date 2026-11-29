**English** · [Português](README.pt-BR.md)

# Deadlock avoidance

Two threads that need the same two mutexes, each asking for them in the opposite order: the textbook
recipe for a deadlock. Here each thread lets go of its first mutex before it asks for the second, so the
two can never wait for each other forever.

| | |
|---|---|
| Area | [Operating systems](../README.md) |
| Language and tools | C (GNU C11), POSIX threads, GCC, Make, Valgrind (Helgrind), clang-format |
| Runs in | `c-cpp` |

## What it asks

Two threads share two locks. The first thread takes `mutex1` and then wants `mutex2`; the second takes
`mutex2` and then wants `mutex1`. If each one gets its first lock and then waits for the other, neither can
go on. The program has to let both threads get both locks and finish.

- two threads and two mutexes, taken in opposite order;
- each thread says which mutex it got;
- both threads end, and main reports each one as it returns.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run operating-systems/deadlock-avoidance test     # build, check the format and run the checks
./run operating-systems/deadlock-avoidance run      # run the program
./run operating-systems/deadlock-avoidance shell    # open a shell in the c-cpp image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` and `make` from the package manager; `valgrind` and `clang-format` for the tests | `make && build/deadlock`, and `make test` |
| macOS | the Xcode command line tools (`xcode-select --install`) | `make && build/deadlock` |
| Windows | WSL, with the Linux requirements | the Linux commands |

The commands were checked on Linux, inside the container, and not on macOS or Windows.

### Example

```text
$ build/deadlock
Thread ID124316791011008 got mutex1.
Thread ID124316782618304 got mutex2.
Thread ID124316782618304 got mutex1.
Thread ID124316791011008 got mutex2.
Thread ID124316791011008 returned
Thread ID124316782618304 returned
```

The ids change from run to run, and so does the order of the first lines.

## Concepts

- **Deadlock.** A set of threads is deadlocked when each one waits for something that only another one of
  them can give. It needs four conditions at once: the resources are held exclusively, a thread holds one
  while it waits for another, nothing takes a resource away from a thread, and the waits form a cycle.
- **Breaking hold and wait.** Each thread here frees its first mutex before it asks for the second, so no
  thread ever holds one mutex while it waits for the other, and no cycle of waits can form.
- **`pthread_mutex_trylock`.** It takes the mutex if it is free and returns at once with `EBUSY` if it is
  not, instead of blocking. The threads call it in a loop until the second mutex is free.

The full explanation, with a diagram of the two threads, is in
[synchronising threads](../notes/synchronisation.md#deadlock).

## Tests

`tests/run-tests.sh`, which `make test` runs, compares with `tests/expected/`:

- `build-deadlock`: the build with `gcc -std=gnu11 -Wall -Wextra -Wpedantic` prints no warning;
- `format`: `deadlock.c` follows the `.clang-format` of the repository;
- `deadlock`: the lines the program prints, sorted and with the thread ids replaced, and its exit status;
  the two threads print in any order, so the order is not checked;
- `deadlock-helgrind`: under Helgrind, the thread error detector of Valgrind, with fair scheduling, no
  thread unlocks a mutex that is not locked.

```sh
./run operating-systems/deadlock-avoidance test
```

A failed check prints the difference between the expected file and what the program printed.

## Limitations

- `main` returns 1, even though both threads finish as intended.
- The second mutex is awaited in a busy loop around `pthread_mutex_trylock`, which keeps a core busy.
- A thread never holds both mutexes at once, so this pattern does not fit work that needs both together.
- The branches that print "did not get" run only if `pthread_mutex_lock` fails, which it does not with
  these mutexes.

## Credits

- `deadlock.c`: The starter code came with the assignment.

## References

- SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. Fundamentos de sistemas operacionais. 8. ed. LTC, 2010.
- OLIVEIRA, R. S.; CARISSIMI, A. S.; TOSCANI, S. S. Sistemas operacionais. 4. ed. Bookman, 2010.
- TANENBAUM, A. S. Sistemas operacionais modernos. 3. ed. Prentice-Hall do Brasil, 2010.
- TANENBAUM, A. S.; WOODHULL, A. S. Sistemas operacionais: projeto e implementação. 3. ed. Bookman, 2008.
- The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024), for each POSIX call.

Where and when each entry was checked is in the
[operating systems references](../../docs/references/operating-systems.md).
