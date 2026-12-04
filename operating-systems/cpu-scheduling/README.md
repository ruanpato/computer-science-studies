**English** · [Português](README.pt-BR.md)

# CPU scheduling simulator

A simulator of how an operating system shares one CPU among processes. It reads a workload with the arrival, the
burst and the priority of each process, schedules it with a policy chosen on the command line, draws the Gantt
chart in the terminal and reports the waiting, turnaround and response times. It can also run every policy on the
same workload and compare them in one table.

| | |
|---|---|
| Area | [Operating systems](../README.md) |
| Language and tools | C (C11), GCC, Make, AddressSanitizer, clang-format |
| Runs in | `c-cpp` |

## What it asks

Simulate the classic scheduling policies on workloads read from a file:

- a workload file with the arrival time, the burst time and the priority of each process;
- first come, first served; shortest job first, without and with preemption; priority; and round-robin with a
  configurable quantum;
- the Gantt chart of each run in the terminal;
- the waiting, turnaround and response times of each process, and their averages;
- a comparison of all the policies on the same workload, in one table.

## Contents

| File | What it holds |
|---|---|
| [workload.h](workload.h), [workload.c](workload.c) | reads, generates and writes workloads |
| [scheduler.h](scheduler.h), [scheduler.c](scheduler.c) | the table of policies, the simulation loop and the measures |
| [report.h](report.h), [report.c](report.c) | the Gantt chart, the tables and the account of each instant |
| [main.c](main.c) | the command line |
| [seeded_random.h](seeded_random.h), [seeded_random.c](seeded_random.c) | random numbers that depend only on the seed |
| [support.h](support.h), [support.c](support.c) | memory, numbers read with a range, and colours |
| [workloads/](workloads/) | four sample workloads, each with a comment about what it shows |
| [tests/](tests/) | unit tests, a second simulator to compare with, and sessions with their expected outputs |
| [demo.sh](demo.sh) | the scripted session of `./run ... demo` |

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run operating-systems/cpu-scheduling test     # build, check the format, run the unit tests and the sessions
./run operating-systems/cpu-scheduling run run workloads/office-microwave.txt --policy rr --quantum 2
./run operating-systems/cpu-scheduling run compare workloads/office-microwave.txt
./run operating-systems/cpu-scheduling demo     # a scripted session, without input
./run operating-systems/cpu-scheduling shell    # a shell where build/schedule runs
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `./run <folder> run` starts `build/schedule` and
appends its own arguments, hence the two `run` above; paths are relative to this folder.

### Natively

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` and `make`; `clang-format` and `script` (util-linux) for the tests | `make && build/schedule help`, and `make test` |
| macOS | the Xcode command line tools | `make && build/schedule help` |
| Windows | WSL, with the Linux requirements | the Linux commands |

The commands were checked on Linux, inside the container, and not on macOS or Windows. `make test` is not expected
to pass on macOS, whose `script` takes other options.

### Commands

| Command | What it does |
|---|---|
| `run WORKLOAD` | schedules with one policy and prints the Gantt chart, the sequence, the times of each process and a summary of the CPU |
| `compare WORKLOAD` | every policy on the same workload, with the best value of each column marked |
| `quanta WORKLOAD` | round-robin with a quantum of 1, 2, 4 and so on up to the longest burst, next to FCFS |
| `generate` | writes a random workload to standard output |
| `help` | the commands, the policies and the options |

`WORKLOAD` is a file, or `-` for standard input.

| Option | Commands | Meaning | Default |
|---|---|---|---|
| `--policy NAME` | `run` | `fcfs`, `sjf`, `srtf`, `priority`, `priority-preemptive`, `rr` or `multilevel` | `fcfs` |
| `--quantum N` | `run`, `compare` | the quantum of `rr` and `multilevel` | 4 |
| `--ageing N` | `run`, `compare` | how long a process waits before `multilevel` moves it up one queue | 10 |
| `--explain` | `run` | what happens at each instant, with the ready queue | off |
| `--csv` | `run` | only the times of each process, as comma-separated values | off |
| `--width N` | `run` | the columns of the chart | 72 |
| `--seed N`, `--count N` | `generate` | the seed and the number of processes | 1, 8 |
| `--mean-gap N`, `--mean-burst N` | `generate` | the mean time between arrivals and the mean burst | 4, 5 |
| `--priorities N` | `generate` | the priorities go from 1 to N | 3 |
| `--no-color` | all | no colours; the `NO_COLOR` variable does the same | colours on a terminal |

### Example

```text
$ build/schedule run workloads/office-microwave.txt --policy rr --quantum 2
Workload: workloads/office-microwave.txt, 5 processes
Policy: round-robin (rr, quantum 2)

Gantt chart (# running, . waiting; 3 columns per unit of time)
         0     2     4     6     8     10    12    14    16    18
         |-----|-----|-----|-----|-----|-----|-----|-----|-----|--
lasagna  ######......######.....................######.........###
noodles        ######.........######
coffee               ......###
popcorn                 ............######............######
fish                       ...............######............###

Sequence (the numbers are the instants of the changes)
  0 [lasagna] 2 [noodles] 4 [lasagna] 6 [coffee] 7 [noodles] 9
  [popcorn] 11 [fish] 13 [lasagna] 15 [popcorn] 17 [fish] 18
  [lasagna] 19

Processes
process  arrival  burst  priority  start  finish  waiting  turnaround  response
lasagna        0      7         3      0      19       12          19         0
noodles        2      4         2      2       9        3           7         0
coffee         4      1         1      6       7        2           3         2
popcorn        5      4         2      9      17        8          12         4
fish           6      3         4     11      18        9          12         5
average                                              6.80       10.60      2.20

CPU
busy for 100.00 % of the 19 units of time, with 10 context switches
0.2632 processes finished per unit of time; 1.79 in the ready queue on average
```

```text
$ build/schedule compare workloads/office-microwave.txt --quantum 2 --ageing 4
Workload: workloads/office-microwave.txt, 5 processes

policy                                waiting     turnaround       response   longest wait       switches
fcfs                                     5.80           9.60           5.80             10*             4*
sjf                                      4.80           8.60           4.80             10*             4*
srtf                                     3.80*          7.60*          1.20*            12              6
priority                                 5.20           9.00           5.20             10*             4*
priority-preemptive                      4.40           8.20           2.40             10*             6
rr, quantum 2                            6.80          10.60           2.20             12             10
multilevel, quantum 2, ageing 4          5.20           9.00           1.80             11              9

Averages of the waiting, turnaround and response times; * marks the smallest of a column.
```

## The workload file

One process per line, with the fields separated by spaces or tabs:

```text
# name     arrival  burst  priority
lasagna          0      7         3
noodles          2      4         2
coffee           4      1
```

| Field | What it is |
|---|---|
| name | up to 15 letters, digits, `-`, `_` or `.`, different in each line |
| arrival | the instant at which the process enters the ready queue, from 0 to 1,000,000,000 |
| burst | how long it needs the CPU, at least 1; the bursts of a file add up to at most 10,000,000 |
| priority | from 0, the most urgent, to 99; optional, and 0 when it is missing |

- Times are whole numbers of a unit that the file chooses: a millisecond, a minute. The simulator only adds and
  compares them.
- `#` starts a comment, which goes to the end of the line, and empty lines are skipped. Lines may end with LF or
  CRLF. A file holds from 1 to 10,000 processes.
- The lines may come in any order. The order matters only between processes that arrive at the same instant.

The same file describes a queue with one server: the customers are the processes, the service times are the
bursts, and `fcfs` is the order of the line. The [simulation of queues](../../probability-and-statistics/queue-simulation/README.md)
of probability and statistics reads these files and
[compares itself](../../probability-and-statistics/queue-simulation/c-checks/README.md) with this program:
`run --csv` prints the time each process started, finished and waited, and the summary of the
CPU gives the utilisation and the average length of the queue, from time 0 to the end of the last process.
`generate` draws the times between arrivals and the bursts from geometric distributions, the counterpart of the
exponential ones when time is counted in whole units: a gap of 0 or more, with mean `--mean-gap`, and a burst of 1
or more, with mean `--mean-burst`. The ratio of the second to the first is the load of the CPU.

## Concepts

### The policies and their trade-offs

| Policy | Who runs next | Good at | Pays with |
|---|---|---|---|
| `fcfs`, first come, first served | who arrived first, to the end | simplicity; nobody is passed over | a long process holds back all the short ones behind it, the convoy effect |
| `sjf`, shortest job first | the shortest burst, to the end | the smallest average waiting time when everybody arrives together | has to know the bursts; long processes may starve |
| `srtf`, shortest remaining time first | the shortest remaining time; a shorter arrival takes the CPU | the smallest average waiting time of all, whatever the arrivals | the same, and more context switches |
| `priority`, without preemption | the most urgent priority, to the end | says what matters | an urgent arrival waits for the current burst; the least urgent may starve |
| `priority-preemptive` | the most urgent priority; a more urgent arrival takes the CPU | urgent processes start at once | the least urgent starve sooner |
| `rr`, round-robin | the front of the queue, for at most a quantum | a short response time for everybody | long waiting and turnaround times, and many context switches |
| `multilevel`, with ageing | a round-robin queue per priority; a long wait moves a process up one queue | urgent first, and nobody is forgotten | two numbers to choose, the quantum and the ageing time |

### The choice of the quantum

A short quantum answers fast and switches a lot; a quantum as long as the longest burst is FCFS. `quanta` shows what
happens in between.

### The rules for ties

A schedule is the same on every machine because every tie has a rule:

1. Between two processes that the policy finds equal (the same burst, remaining time or priority), the one that
   arrived first runs first. If they also arrived together, the one that comes first in the file does.
2. A tie never takes the CPU from the running process: preemption needs a strictly shorter or more urgent process.
3. In `rr` and `multilevel`, the order is the place in line. When several things happen at the same instant, those
   who arrive get in line first, in the order of the file; then the process whose quantum ended; then, in
   `multilevel`, those who move up, from the most urgent queue to the least.
4. If nobody else is ready when a quantum ends, the same process goes on with a new quantum, and that is not a
   context switch.
5. In `multilevel`, a process that loses the CPU to a more urgent one goes to the end of its own queue and will have
   a whole quantum again. Ageing moves a process up to the most urgent priority of the workload, and the count
   starts again at each move; after it runs, the process returns to the queue of its own priority.

### One loop, and policies as parameters

The seven policies share the same simulation loop. Each one is a row of the table `policies` of
[scheduler.c](scheduler.c): a key that says who goes first, and whether it preempts, has a quantum and ages. The
[cache simulator](../../computer-organization/cache-simulator/README.md) is built in the same way, with its
replacement policies chosen by parameter, and so is the [page replacement simulator](../page-replacement/README.md),
which also uses the random numbers, the colours and the reading of options of this one.

The full explanation, with each schedule of the example worked by hand, is in
[CPU scheduling](../notes/cpu-scheduling.md).

## Tests

`tests/run-tests.sh`, which `make test` runs after the build, checks:

- the format of the sources, with the `.clang-format` of the repository;
- the unit tests of [tests/unit_tests.c](tests/unit_tests.c), twice, the second time with AddressSanitizer and
  UndefinedBehaviorSanitizer. They hold the office microwave solved by hand for every policy, with the sequence, the
  times of each process and the averages; one small workload for each rule of the ties; and the idle CPU;
- in the same unit tests, the comparison with [tests/reference.c](tests/reference.c), a second simulator that
  advances one unit of time at a time and searches a plain list: on 2000 random workloads, both must give the CPU to
  the same process in every unit of time, for every policy;
- properties of 500 random workloads: each process gets exactly its burst, every policy finishes at the same
  instant, none waits less on average than `srtf`, and `rr` with a huge quantum is `fcfs`. For six processes that arrive
  together, `sjf` is compared with all the 720 orders;
- sessions of the command line, among them the wrong ones, whose output is compared with `tests/expected/`; each says
  in one sentence what it shows;
- the demo, which must play to its end.

```sh
./run operating-systems/cpu-scheduling test
```

A failed session prints the difference between the expected output and the one it got. `sh tests/run-tests.sh
--record` writes the expected files again after a change that is meant.

## Limitations

- There is one CPU, and each process has a single burst: no input and output, and so no blocked processes.
- A context switch takes no time. The reports count the switches, so that their cost can be judged.
- `sjf` and `srtf` know the bursts beforehand, which a real system can only estimate.
- Times are whole numbers.
- The ready queue is an array in order: entering it takes a time proportional to the processes it passes, which is
  slow with thousands of processes waiting at once.
- The chart and the table of processes are printed for up to 40 processes, and the colours repeat after twelve.
- The priority of a process never changes, except for the ageing of `multilevel`.

## Beyond the assignment

- A multilevel queue with ageing:
  `build/schedule run workloads/starvation.txt --policy multilevel --ageing 5`, next to the same workload with
  `--policy priority-preemptive`.
- What happens at each instant and the ready queue it leaves: `--explain`.
- The way from a quantum of 1 to FCFS: `build/schedule quanta workloads/convoy.txt`.
- A colour for each process in the chart, on a terminal.
- Random workloads from a seed, the same on every system:
  `build/schedule generate --seed 87 --count 10 | build/schedule run - --policy srtf`.
- The CPU utilisation, the throughput, the context switches and the average length of the ready queue.
- The times of each process as comma-separated values: `--csv`.

## References

- SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. Fundamentos de sistemas operacionais. 8. ed. LTC, 2010.
- TANENBAUM, A. S. Sistemas operacionais modernos. 3. ed. Prentice-Hall do Brasil, 2010.
- SCHRAGE, L. A proof of the optimality of the shortest remaining processing time discipline. Operations Research,
  16(3), 687–690, 1968.
- STEELE, G. L.; LEA, D.; FLOOD, C. H. Fast splittable pseudorandom number generators. OOPSLA 2014, 453–472, for the
  generator of random numbers.

Where and when each entry was checked is in the
[operating systems references](../../docs/references/operating-systems.md).
