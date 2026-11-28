**English** · [Português](README.pt-BR.md)

# Operating systems

Concurrency in C with POSIX threads: avoiding a deadlock, the dining philosophers, threads taking turns,
a barrier and the sleeping barber. Each folder is named after the problem its programs solve.

| | |
|---|---|
| Area | Operating systems |
| Language and tools | C (GNU C11), POSIX threads and semaphores, GCC, Valgrind (Helgrind and Memcheck), clang-format |
| Runs in | `c-cpp` |

## Contents

| Folder | Program | What it does | Synchronisation |
|---|---|---|---|
| [deadlock-avoidance](deadlock-avoidance/) | `deadlock.c` | two threads that need the same two locks in opposite order, written so that they never wait for each other forever | mutexes; each thread frees its first lock before it tries the second with `pthread_mutex_trylock` |
| [dining-philosophers](dining-philosophers/) | `philosopher.c` | the dining philosophers, for a number of philosophers read from the input, each with a name drawn from a list of 101, with how many ate and how many ate at the same time | a semaphore per fork, one that lets at most n - 1 philosophers sit at the table, and a mutex over the counters |
| | `philosopher_states.c` | five philosophers who think, get hungry and eat, forever, in colours | a state per philosopher, a mutex over the states, and a semaphore per philosopher that a neighbour posts when it can eat |
| [taking-turns](taking-turns/) | `increment_with_mutex_variables.c` | three threads that take turns adding 1 to a shared counter, up to 100 | a mutex and a condition variable |
| | `increment_with_mutex_semaphore.c` | the same turns | a mutex taken with `pthread_mutex_trylock` and kept when it is the thread's turn; the semaphore is initialised and not used |
| [iterative-averaging](iterative-averaging/) | `iterative_averaging.c` | one-dimensional iterative averaging: each value becomes the mean of its neighbours, round after round, with the array split among threads | a barrier between rounds |
| [sleeping-barber](sleeping-barber/) | `sleeping_barber.c` | the sleeping barber: customers arrive, wait on a chair or leave when the chairs are full, and the program prints the average wait | semaphores for the customers, the barber and the seats, and a mutex over the service |

## How to run

The folder is one work. In a container, from the root of the repository (see the
[running guide](../docs/running.md) for the first-time setup):

```sh
./run operating-systems test     # build, check the format and compare what each program prints
./run operating-systems shell    # open a shell in the c-cpp image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. One program by hand, in that shell or
natively, from this folder:

```sh
mkdir -p build
# 4 chairs and 10 customers
gcc -o build/sleeping_barber sleeping-barber/sleeping_barber.c -lpthread && build/sleeping_barber 4 10
# 10 cells, 4 threads and 1000 rounds
gcc -o build/iterative_averaging iterative-averaging/iterative_averaging.c -lpthread -lm &&
    build/iterative_averaging 10 4 1000
# 5 philosophers
gcc -o build/philosopher dining-philosophers/philosopher.c -lpthread && printf '5\n' | build/philosopher
```

| System | Requirements | Build and run the tests |
|---|---|---|
| Linux | `gcc`, `valgrind` and `clang-format` from the package manager | `sh tests/run-tests.sh` |
| macOS | Xcode Command Line Tools; `timeout` and `stdbuf` from GNU coreutils | the `gcc` commands above |
| Windows | WSL, with the Linux requirements | `sh tests/run-tests.sh` |

The commands were checked on Linux, inside the container, and not on macOS or Windows. macOS does not
implement unnamed POSIX semaphores (`sem_init`), so the dining philosophers, the turns with a semaphore and
the sleeping barber are not expected to work there natively.

### Example

```text
$ build/iterative_averaging 2 1 2
0.000000 , 0.250000 , 0.500000 , 1.000000 ,
```

## Tests

`tests/run-tests.sh` builds each program with `gcc -std=gnu11 -Wall -Wextra -Wpedantic`, which must print
no warning, checks the format with `clang-format`, runs each program and compares what it prints with
`tests/expected/`. The threads print in any order, with ids and names that change from run to run, so each
check keeps what does not change:

- `deadlock`: the sorted lines, with the thread ids replaced, and the exit status;
- `philosopher-5` and `philosopher-retry`: each philosopher's lines without the names, sorted, the count of
  those who ate, and whether at most n / 2 ate at the same time; the second one also types an amount below
  2 first;
- `increment-semaphore` and `increment-variables`: the hundred lines, which come in a fixed order;
- `averaging-*`: the cells after one, two and a thousand rounds, and the message for missing arguments;
- `barber`, `barber-same-count` and `barber-one-argument`: how many customers sat or left, whether everyone
  who sat was served and whether the printed count of those who left matches, and the messages for wrong
  arguments;
- `dining-forever`: sixteen seconds of `philosopher_states`, after which all five must have eaten, and the
  log, printed with the states locked, must show no two neighbours eating at the same time.

Four checks run a program under Helgrind, the thread error detector of Valgrind, and count what it
reports: the unlocks of a mutex that was not locked in `deadlock.c`, and the possible data races of five
philosophers, of the turns with a semaphore and of the barber with four chairs and ten customers; two
of them use fair scheduling, which interleaves the threads. One check runs the averaging under Memcheck
and counts its errors, and one builds `philosopher.c` with AddressSanitizer. Each count must be 0.

`sh tests/run-tests.sh --record` writes the expected files again after a change that is meant.

## Limitations

- `deadlock.c` ends with exit status 1, and the two increment programs end through `exit(1)` when the
  counter reaches 100, even though they finish as intended.
- `philosopher_states.c` has no way to stop other than interrupting it.
- `increment_with_mutex_semaphore.c` waits for its turn in a busy loop, and
  `increment_with_mutex_variables.c` signals its condition variable after unlocking the mutex.
- `iterative_averaging.c` does not check its arguments, so with zero threads the size of a slice is
  undefined; and main does not join the threads, which end after the last barrier.
- `philosopher.c` clears the screen with `clear`, which prints "TERM environment variable not set." when
  `TERM` is empty; the tests set it to `dumb`.
- `sleeping_barber.c` keeps the sum of the waits in a `time_t`, so each wait is cut to whole milliseconds,
  and it refuses as many chairs as customers or more.
- The ThreadSanitizer of GCC 14 stops with "unexpected memory mapping" in the container on WSL 2, so the
  data races are checked with Helgrind.
- The folder's `.gitignore` ignores every file without an extension.

## Credits

- `deadlock-avoidance/deadlock.c`: The starter code came with the assignment.
