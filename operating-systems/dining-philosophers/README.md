**English** · [Português](README.pt-BR.md)

# Dining philosophers

Philosophers sit around a table with one fork between each pair of neighbours, and a philosopher needs
both forks next to them to eat. Two programs solve it in two ways: one with a semaphore per fork and a
limit on how many may sit at the table, the other with a state per philosopher that only a neighbour can
change to "eating".

| | |
|---|---|
| Area | [Operating systems](../README.md) |
| Language and tools | C (GNU C11), POSIX threads and semaphores, GCC, Make, Valgrind (Helgrind), AddressSanitizer, clang-format |
| Runs in | `c-cpp` |

## What it asks

$n$ philosophers alternate between thinking and eating. Between each two of them lies one fork, so there
are $n$ forks, and a philosopher eats only while holding the fork on the left and the fork on the right.
If every philosopher picks up the left fork at the same moment, all of them wait for the right one forever.
The programs have to let the philosophers eat without that deadlock, and without two neighbours eating at
the same time.

- `philosopher.c`: reads the number of philosophers, from 2 to 101, gives each one a name drawn from a list
  of 101 philosophers, lets each one think and eat once, and prints how many ate and the most that ate at
  the same time;
- `philosopher_states.c`: five philosophers who think, get hungry and eat forever, with each state in its
  own colour.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run operating-systems/dining-philosophers test     # build, check the format and run the checks
./run operating-systems/dining-philosophers run      # run philosopher.c, which asks for the number
./run operating-systems/dining-philosophers shell    # open a shell in the c-cpp image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. In the shell, `build/philosopher_states`
runs the second program until Ctrl+C.

### Natively

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` and `make` from the package manager; `valgrind`, `clang-format` and GNU coreutils for the tests | `make && build/philosopher`, `build/philosopher_states`, and `make test` |
| macOS | the Xcode command line tools | not expected to work: macOS does not implement unnamed POSIX semaphores (`sem_init`) |
| Windows | WSL, with the Linux requirements | the Linux commands |

The commands were checked on Linux, inside the container, and not on macOS or Windows.

### Example

```text
$ printf '3\n' | build/philosopher
Please type the amount of philosophers:
-> [THINKING] - {0} Max Stirner IS THINKING
[INFO]     ! PHILOSOPHERS EATING: 1
[EATING]   @ {0} Max Stirner IS EATING
[THINKING] - {1} Jaegwon Kim IS THINKING
[FINISHED] # {0} Max Stirner HAS FINISHED EATING
[INFO]     ! PHILOSOPHERS EATING: 1
[EATING]   @ {1} Jaegwon Kim IS EATING
[THINKING] - {2} Antony Flew IS THINKING
[FINISHED] # {1} Jaegwon Kim HAS FINISHED EATING
[INFO]     ! PHILOSOPHERS EATING: 1
[EATING]   @ {2} Antony Flew IS EATING
[FINISHED] # {2} Antony Flew HAS FINISHED EATING

[INFO]     ! PHILOSOPHERS ALREADY EAT: 3
[INFO]     ! PHILOSOPHERS EATING AT SAME TIME: 1
```

The first seconds of `build/philosopher_states`, without the colours:

```text
Philosopher 1 is thinking
...
Philosopher 5 is thinking
Philosopher 1 is hungry
Philosopher 1 picks up forks 1 and 2
Philosopher 1 is eating
Philosopher 3 is hungry
Philosopher 3 picks up forks 3 and 4
Philosopher 3 is eating
Philosopher 4 is hungry
Philosopher 2 is hungry
Philosopher 5 is hungry
Philosopher 1 puts down forks 1 and 2
Philosopher 1 is thinking
```

The names, and the order in which the philosophers eat, change from run to run.

## Concepts

- **A semaphore per fork.** A semaphore holds a count: `sem_wait` takes one unit, blocking while the count
  is 0, and `sem_post` gives one back. A fork is a semaphore that starts at 1, so only one philosopher can
  hold it.
- **At most $n - 1$ at the table.** In `philosopher.c`, the semaphore `desk` starts at $n - 1$ and a
  philosopher takes a unit of it before picking up the forks. With one seat always empty, the waits for
  forks cannot close a cycle around the table, so at least one philosopher always gets both forks.
- **A state per philosopher.** In `philosopher_states.c`, a hungry philosopher eats only if neither
  neighbour is eating; otherwise it waits on its own semaphore, which a neighbour posts when it puts its
  forks down and finds that the hungry one can eat now. The states are read and changed only with the
  mutex `table` locked.

The full explanation, with a diagram of each solution, is in
[synchronising threads](../notes/synchronisation.md#the-dining-philosophers).

## Tests

`tests/run-tests.sh`, which `make test` runs, compares with `tests/expected/`:

- `build-philosopher` and `build-philosopher_states`: the build with `gcc -std=gnu11 -Wall -Wextra
  -Wpedantic` prints no warning;
- `format`: both files follow the `.clang-format` of the repository;
- `philosopher-5` and `philosopher-retry`: each philosopher's lines without the names, sorted, the count of
  those who ate, and whether at most $\lfloor n / 2 \rfloor$ ate at the same time; the second check types 1
  first, which is asked again;
- `philosopher-helgrind`: five philosophers under Helgrind, the thread error detector of Valgrind, with no
  possible data race;
- `philosopher-asan`: `philosopher.c` built with AddressSanitizer and UndefinedBehaviorSanitizer, which must
  report nothing while the names are shuffled;
- `dining-forever`: sixteen seconds of `philosopher_states`, after which all five must have eaten, and the
  log, printed with the states locked, must never show two neighbours eating at the same time.

```sh
./run operating-systems/dining-philosophers test
```

A failed check prints the difference between the expected file and what the program printed.

## Limitations

- In `philosopher.c` each philosopher thinks and eats only once.
- `philosopher.c` clears the screen with `clear`, which prints "TERM environment variable not set." when
  `TERM` is empty; the tests set it to `dumb`.
- `philosopher_states.c` stops only when it is interrupted.
- Nothing in `philosopher_states.c` stops a philosopher from staying hungry for a long time while the two
  neighbours keep eating in turn.

## References

- SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. Fundamentos de sistemas operacionais. 8. ed. LTC, 2010.
- OLIVEIRA, R. S.; CARISSIMI, A. S.; TOSCANI, S. S. Sistemas operacionais. 4. ed. Bookman, 2010.
- TANENBAUM, A. S. Sistemas operacionais modernos. 3. ed. Prentice-Hall do Brasil, 2010.
- TANENBAUM, A. S.; WOODHULL, A. S. Sistemas operacionais: projeto e implementação. 3. ed. Bookman, 2008.
- The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024), for each POSIX call.

Where and when each entry was checked is in the
[operating systems references](../../docs/references/operating-systems.md).
