**English** · [Português](README.pt-BR.md)

# Operating systems

Concurrency in C with POSIX threads: two threads that avoid a deadlock, the dining philosophers, threads
taking turns, an iterative computation held together by a barrier, and the sleeping barber. And two
simulators of what the operating system decides by itself: which process gets the CPU, and which page leaves the
memory. And a small shell, where the processes, the pipes and the signals are the real ones. Each folder below is a
work of its own, named after the problem it solves, with its README, its Makefile and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [deadlock-avoidance](deadlock-avoidance/README.md) | two threads that take two mutexes in opposite order without waiting for each other forever | `c-cpp` |
| [dining-philosophers](dining-philosophers/README.md) | the dining philosophers twice: with a semaphore per fork and at most $n - 1$ at the table, and with a state per philosopher | `c-cpp` |
| [taking-turns](taking-turns/README.md) | three threads that add to a counter in a fixed order, with `pthread_mutex_trylock` and with a condition variable | `c-cpp` |
| [iterative-averaging](iterative-averaging/README.md) | each cell of an array becomes the mean of its neighbours, with the array split among threads and a barrier between iterations | `c-cpp` |
| [sleeping-barber](sleeping-barber/README.md) | a barber who sleeps until a customer arrives, and customers who wait on a chair or leave | `c-cpp` |
| [cpu-scheduling](cpu-scheduling/README.md) | a simulator of CPU scheduling with seven policies, from first come, first served to a multilevel queue with ageing, with Gantt charts in the terminal | `c-cpp` |
| [page-replacement](page-replacement/README.md) | a simulator of demand paging with FIFO, LRU, optimal and clock replacement, the fault rate for each number of frames, Belady's anomaly and the working set | `c-cpp` |
| [unix-shell](unix-shell/README.md) | a small shell with pipelines, redirections, variables and job control, compared with `sh` line by line, and a trace that shows each `fork`, `dup2` and `waitpid` | `c-cpp` |

From the root of the repository:

```sh
./run operating-systems/dining-philosophers test       # build, check the format and run the checks of one work
./run operating-systems/sleeping-barber run 4 10       # run a program: 4 chairs and 10 customers
./run operating-systems/cpu-scheduling demo            # play a scripted session of the scheduling simulator
./run operating-systems/page-replacement demo          # the same for the page replacement simulator
./run operating-systems/unix-shell run                 # open the shell; exit or Ctrl-D leaves it
./run --all test                                       # test every work of the repository
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. In each folder, `make` builds the programs
of the work and `make test` runs its checks; the README of each work gives the native commands. The checks
for data races use Helgrind, because the ThreadSanitizer of GCC 14 stops with "unexpected memory mapping"
in the container on WSL 2.

## Concepts

| Note | What it explains |
|---|---|
| [Synchronising threads](notes/synchronisation.md) | race conditions and mutexes, the four conditions of a deadlock, semaphores, condition variables and barriers, with a diagram for each problem of this area |
| [CPU scheduling](notes/cpu-scheduling.md) | bursts and the ready queue, waiting, turnaround and response times, and the classic policies worked by hand on one workload |
| [Virtual memory and page replacement](notes/page-replacement.md) | pages, frames and faults, the four policies worked by hand on one string, why more frames may fault more, and the working set |
| [Processes, descriptors and pipes](notes/processes-and-descriptors.md) | how a shell starts programs, what each child inherits, why a pipeline may never end, zombies, and who gets Ctrl-C |

The books and manuals are in the [operating systems references](../docs/references/operating-systems.md).
