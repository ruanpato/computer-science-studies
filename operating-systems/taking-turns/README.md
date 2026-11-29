**English** · [Português](README.pt-BR.md)

# Taking turns

Three threads add 1 to a shared counter, one after the other in a fixed order, 0, 1, 2, 0, 1, 2…, until it
reaches 100. Two programs do it: one waits for its turn by trying a mutex over and over, the other sleeps
on a condition variable until another thread wakes it.

| | |
|---|---|
| Area | [Operating systems](../README.md) |
| Language and tools | C (GNU C11), POSIX threads, GCC, Make, Valgrind (Helgrind), clang-format |
| Runs in | `c-cpp` |

## What it asks

A counter shared by three threads has to go from 1 to 100 with each thread adding 1 in its turn: thread 0
writes 1, thread 1 writes 2, thread 2 writes 3, thread 0 writes 4, and so on. Mutual exclusion alone is not
enough, since it keeps two threads from writing at once but says nothing about who goes next; each thread
also has to wait until the thread before it has written.

- three threads and one counter, protected by a mutex;
- each thread prints its id and the value it wrote;
- the turns follow the order of the ids, and the program stops at 100;
- `increment_with_mutex_semaphore.c` waits for the turn with `pthread_mutex_trylock`, and
  `increment_with_mutex_variables.c` with a condition variable.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run operating-systems/taking-turns test     # build, check the format and run the checks
./run operating-systems/taking-turns run      # run the version with a condition variable
./run operating-systems/taking-turns shell    # open a shell in the c-cpp image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. In the shell,
`build/increment_with_mutex_semaphore` runs the other version.

### Natively

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` and `make` from the package manager; `valgrind` and `clang-format` for the tests | `make && build/increment_with_mutex_variables`, `build/increment_with_mutex_semaphore`, and `make test` |
| macOS | the Xcode command line tools | `make && build/increment_with_mutex_variables`; the other version calls `sem_init`, which macOS does not implement |
| Windows | WSL, with the Linux requirements | the Linux commands |

The commands were checked on Linux, inside the container, and not on macOS or Windows.

### Example

```text
$ build/increment_with_mutex_variables
Thread 0 : global = 1
Thread 1 : global = 2
Thread 2 : global = 3
Thread 0 : global = 4
...
Thread 2 : global = 99
Thread 0 : global = 100
```

Both versions print the same hundred lines, in the same order, on every run.

## Concepts

- **Critical section.** `counter++` reads the counter, adds 1 and writes it back; two threads that do it at
  the same time can both read the same value, and one increment is lost. The code between taking a mutex
  and freeing it runs in one thread at a time.
- **Waiting for a turn by trying.** In `increment_with_mutex_semaphore.c` a thread takes the mutex with
  `pthread_mutex_trylock`, looks at whose turn it is, and frees it again if it is not its own; when it is,
  it keeps the mutex, writes and frees it. The thread never sleeps, so it keeps a core busy while it waits.
- **Condition variable.** In `increment_with_mutex_variables.c` a thread whose turn has not come calls
  `pthread_cond_wait`, which frees the mutex and sleeps in one step, and takes the mutex back before it
  returns. The thread checks the turn again in a `while` loop after it wakes up, since the thread woken by
  `pthread_cond_signal` may not be the one whose turn it is; such a thread passes the signal on before it
  sleeps again.

The full explanation, with a diagram of the turns, is in
[synchronising threads](../notes/synchronisation.md#condition-variables).

## Tests

`tests/run-tests.sh`, which `make test` runs, compares with `tests/expected/`:

- `build-increment_with_mutex_semaphore` and `build-increment_with_mutex_variables`: the build with
  `gcc -std=gnu11 -Wall -Wextra -Wpedantic` prints no warning;
- `format`: both files follow the `.clang-format` of the repository;
- `increment-semaphore` and `increment-variables`: the hundred lines, in their order, and the exit status;
- `increment-semaphore-helgrind`: the version with `pthread_mutex_trylock` under Helgrind, the thread error
  detector of Valgrind, with fair scheduling, with no possible data race.

```sh
./run operating-systems/taking-turns test
```

A failed check prints the difference between the expected file and what the program printed.

## Limitations

- Both programs end through `exit(1)` when the counter reaches 100, even though they finish as intended.
- `increment_with_mutex_semaphore.c` waits for its turn in a busy loop, and the semaphore it initialises is
  never used.
- `increment_with_mutex_variables.c` signals its condition variable after unlocking the mutex, and wakes one
  thread at a time, so a turn can take a few wake-ups to reach the right thread.

## References

- SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. Fundamentos de sistemas operacionais. 8. ed. LTC, 2010.
- OLIVEIRA, R. S.; CARISSIMI, A. S.; TOSCANI, S. S. Sistemas operacionais. 4. ed. Bookman, 2010.
- TANENBAUM, A. S. Sistemas operacionais modernos. 3. ed. Prentice-Hall do Brasil, 2010.
- TANENBAUM, A. S.; WOODHULL, A. S. Sistemas operacionais: projeto e implementação. 3. ed. Bookman, 2008.
- The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024), for each POSIX call.

Where and when each entry was checked is in the
[operating systems references](../../docs/references/operating-systems.md).
