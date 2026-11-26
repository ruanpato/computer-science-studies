**English** · [Português](README.pt-BR.md)

# Operating systems

Concurrency in C with POSIX threads: avoiding a deadlock, the dining philosophers, threads taking turns,
a barrier and the sleeping barber.

| | |
|---|---|
| Area | Operating systems |
| Language and tools | C (GNU C11), POSIX threads and semaphores, GCC |
| Runs in | `c-cpp` |

## Contents

| Folder | Program | What it does | Synchronisation |
|---|---|---|---|
| [assignment-1](assignment-1/) | `deadlock.c` | two threads that need the same two locks in opposite order, written so that they never wait for each other forever | mutexes; `pthread_mutex_trylock`, releasing the first lock when the second is taken |
| [assignment-2](assignment-2/) | `philosopher.c` | the dining philosophers, for a number of philosophers read from the input, with how many ate and how many ate at the same time | a semaphore per fork and one that lets at most n - 1 philosophers sit at the table |
| | `trabalho2.c` | the dining philosophers with five philosophers who think, get hungry and eat, forever, in colours | a semaphore per philosopher and one used as a mutex over the shared states |
| [assignment-3](assignment-3/) | `increment_with_mutex_variables.c` | three threads that take turns adding 1 to a shared counter, up to 100 | a mutex and a condition variable |
| | `increment_with_mutex_semaphore.c` | the same turns | a mutex taken with `pthread_mutex_trylock` when it is the thread's turn; the semaphore is initialised and not used |
| [assignment-4](assignment-4/) | `trabalho4.c` | one-dimensional iterative averaging: each value becomes the mean of its neighbours, round after round, with the array split among threads | a barrier between rounds |
| [assignment-5](assignment-5/) | `trabalho5.c` | the sleeping barber: customers arrive, wait on a chair or leave when the chairs are full | semaphores for the customers and the barber, and a mutex |

Each folder from 2 to 5 also has a short note (`trabalhoN.md`) with the command to build and run it.

## How to run

The folder is one work: `run-each.sh` builds every program with the threads library into `build/`, then
runs each one three times and checks that every run finishes, that is, that no run deadlocks.
`trabalho2.c` never ends on its own; it runs for sixteen seconds and passes when all five philosophers ate.

In a container, from the root of the repository:

```sh
./run operating-systems test
```

One program by hand, natively or in `./run operating-systems shell`:

```sh
mkdir -p build
gcc -o build/trabalho5 assignment-5/trabalho5.c -lpthread && build/trabalho5 4 10     # 4 chairs, 10 customers
gcc -o build/trabalho4 assignment-4/trabalho4.c -lpthread -lm && build/trabalho4 10 4 1000   # size, threads, rounds
printf '5\n' | ./build/philosopher                                                    # after building it the same way
```

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` from the package manager | `sh run-each.sh` |
| macOS | Xcode Command Line Tools; `timeout` and `stdbuf` from GNU coreutils | `sh run-each.sh` |
| Windows | WSL, with the Linux requirements | `sh run-each.sh` |

The commands were checked on Linux, inside the container, and not on macOS or Windows. macOS does not
implement unnamed POSIX semaphores (`sem_init`), so programs 2, 3 and 5 are not expected to work there
natively.

## Limitations

- `deadlock.c` ends with exit status 1, and the two increment programs end through `exit(1)` when the
  counter reaches 100, even though they finish as intended.
- `trabalho2.c` has no way to stop other than interrupting it.
- Several programs build with compiler warnings (`deadlock.c` 6, `trabalho5.c` 3).
- `run-each.sh` checks that the programs finish, not what they print.
- The folder's `.gitignore` ignores every file without an extension.
