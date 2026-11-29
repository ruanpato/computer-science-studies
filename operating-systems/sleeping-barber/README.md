**English** · [Português](README.pt-BR.md)

# Sleeping barber

A barber shop with one barber and a few chairs for waiting. The barber sleeps while nobody is there; a
customer who arrives wakes the barber up or sits down to wait, and leaves if every chair is taken. The
program runs the shop with threads and semaphores and prints the average wait.

| | |
|---|---|
| Area | [Operating systems](../README.md) |
| Language and tools | C (GNU C11), POSIX threads and semaphores, GCC, Make, Valgrind (Helgrind), clang-format |
| Runs in | `c-cpp` |

## What it asks

The barber and every customer are threads. The barber has to sleep when there is no customer, without
spinning, and wake up when one arrives; a customer has to find out whether a chair is free and take it in
one step, so that two customers never take the same chair; and the barber and the customer have to meet
for each haircut.

- the number of chairs and of customers come from the command line, with more customers than chairs;
- a customer arrives every 100 ms, and each haircut takes a random time from 0 to 400 ms;
- each customer either waits and is served, or leaves because the chairs are full;
- at the end the program prints the average time a customer waited and how many had to leave.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run operating-systems/sleeping-barber test       # build, check the format and run the checks
./run operating-systems/sleeping-barber run 4 10   # 4 chairs and 10 customers
./run operating-systems/sleeping-barber shell      # open a shell in the c-cpp image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` and `make` from the package manager; `valgrind` and `clang-format` for the tests | `make && build/sleeping_barber 4 10`, and `make test` |
| macOS | the Xcode command line tools | not expected to work: macOS does not implement unnamed POSIX semaphores (`sem_init`) |
| Windows | WSL, with the Linux requirements | the Linux commands |

The commands were checked on Linux, inside the container, and not on macOS or Windows.

### Example

Two chairs and six customers:

```text
$ build/sleeping_barber 2 6
Customer[pid = 131396710606528] is waiting.
Available seats: 1
Customer[pid = 131396702213824] is waiting.
Available seats: 0
A Customer left.
Customer was served.
Customer[pid = 131396710606528] is being served.
Customer was served.
Customer[pid = 131396702213824] is being served.
Customer[pid = 131396685428416] is waiting.
Available seats: 1
Customer[pid = 131396605572800] is waiting.
Available seats: 0
Customer was served.
Customer[pid = 131396685428416] is being served.
Customer was served.
Customer[pid = 131396605572800] is being served.
Customer was served.

------------------------------------------------
Average customers' waiting time: 227.200000 ms.
Number of customers that were forced to leave: 1
```

The haircuts take random times, so who sits, who leaves and the average change from run to run; the barber
and the customer print at about the same moment, in either order.

## Concepts

- **Counting the customers with a semaphore.** `customer_ready` starts at 0 and each customer who sits
  posts it, so its count is the number of customers waiting. The barber calls `sem_wait` on it: with no
  customer the count is 0 and the barber sleeps inside `sem_wait`, without using the processor.
- **Meeting for the haircut.** The barber posts `barber_ready` when it frees a chair, and the customer waits
  on it, so each customer is called by the barber once.
- **A semaphore as a lock.** `seats_lock` starts at 1 and is taken around every read and write of the free
  chairs and of the counters, which makes "is there a chair? then take it" one step.

The full explanation, with a diagram of the shop, is in
[synchronising threads](../notes/synchronisation.md#the-sleeping-barber).

## Tests

`tests/run-tests.sh`, which `make test` runs, compares with `tests/expected/`:

- `build-sleeping_barber`: the build with `gcc -std=gnu11 -Wall -Wextra -Wpedantic` prints no warning;
- `format`: the file follows the `.clang-format` of the repository;
- `barber`: four chairs and ten customers; since who sits depends on the random haircuts, the check counts
  the kinds of line: every customer sat or left, everyone who sat was served, and the printed count of
  those who left matches;
- `barber-helgrind`: the same shop under Helgrind, the thread error detector of Valgrind, with no possible
  data race;
- `barber-same-count` and `barber-one-argument`: the messages for as many chairs as customers and for a
  missing argument.

```sh
./run operating-systems/sleeping-barber test
```

A failed check prints the difference between the expected file and what the program printed.

## Limitations

- The sum of the waits is kept in a `time_t`, so each wait is cut to whole milliseconds.
- It refuses as many chairs as customers, or more, and ends with exit status 0 after the message.
- With zero chairs every customer leaves and the barber waits for a customer forever.

## References

- SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. Fundamentos de sistemas operacionais. 8. ed. LTC, 2010.
- OLIVEIRA, R. S.; CARISSIMI, A. S.; TOSCANI, S. S. Sistemas operacionais. 4. ed. Bookman, 2010.
- TANENBAUM, A. S. Sistemas operacionais modernos. 3. ed. Prentice-Hall do Brasil, 2010.
- TANENBAUM, A. S.; WOODHULL, A. S. Sistemas operacionais: projeto e implementação. 3. ed. Bookman, 2008.
- The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024), for each POSIX call.

Where and when each entry was checked is in the
[operating systems references](../../docs/references/operating-systems.md).
