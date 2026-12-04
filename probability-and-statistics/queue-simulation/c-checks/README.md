**English** · [Português](README.pt-BR.md)

# The simulated queue beside the CPU scheduler

A CPU with its ready queue is a queue with one server. The CPU scheduling simulator of
[operating-systems/cpu-scheduling](../../../operating-systems/cpu-scheduling/README.md), in C, and the event loop of the [folder
above](../README.md), in Python, get the same workloads, and have to agree on when each process starts, finishes and how long it
waits.

| | |
|---|---|
| Area | [Probability and statistics](../../README.md) |
| Language and tools | Python 3.12 or newer, with the standard library only; GCC, for the scheduler (C11) |
| Runs in | `c-cpp` |

It is a work of its own because it needs a C compiler, and the image of the Python work has none.

## What it asks

- the scheduler, as it is, and the simulated queue, over the same files;
- the same times, process by process, and the same averages;
- the same files refused.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run probability-and-statistics/queue-simulation/c-checks test   # build the scheduler and run the 5 checks
./run probability-and-statistics/queue-simulation/c-checks shell  # a shell in the c-cpp image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. There is no `run` nor `demo`: the interface is the one of the
folder above.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | GCC and Python 3.12 or newer | `sh run-checks.sh` |
| macOS | the same, with GCC from Homebrew in the place of `gcc` | the same |
| Windows | WSL, with the packages of Linux | the same |

The checks ran in the container, with GCC 14 and Python 3.13. Nothing was run natively.

### Example

After `test`, inside the container (`shell`), the scheduler prints what `python -m queueing workload ... --csv` prints in the
folder above:

```text
$ build/schedule run ../../../operating-systems/cpu-scheduling/workloads/office-microwave.txt --policy fcfs --csv
process,arrival,burst,priority,start,finish,waiting,turnaround,response
lasagna,0,7,3,0,7,0,7,0
noodles,2,4,2,7,11,5,9,5
coffee,4,1,1,11,12,7,8,7
popcorn,5,4,2,12,16,7,11,7
fish,6,3,4,16,19,10,13,10
```

## Concepts

- **The same queue.** The processes are the customers, the bursts are the service times, and `fcfs` is the order of the line.
  Processes that arrive together are served in the order of the file.
- **Two ways to count.** The scheduler adds up the waits of the processes and divides by the time. The simulated queue counts the
  time with each number of customers inside. Little's law says that the results are equal.
- **Whole numbers.** The times are whole, so the comparison has no tolerance, and many events share an instant.

The note of both works is [Queues and discrete-event simulation](../../notes/queueing.md).

## Tests

`run-checks.sh` runs five checks:

- `build`: the scheduler builds with `-Wall -Wextra -Wpedantic -Werror`;
- `saved`: the files of `../tests/cpu-scheduling`, which the Python tests read, are what the scheduler prints now, for its four
  samples and for a workload of 40 processes that its `generate` makes;
- `random`: 300 workloads of 1 to 120 processes have the same times in both programs, to the last byte. In them, 4,129 arrivals
  are at the same instant as another one;
- `summary`: the use of the CPU and the average length of the ready queue, with the two decimals that the scheduler prints;
- `wrong`: thirteen wrong files are refused by both, and where the scheduler names a line, the queue names the same one.

When the output of the scheduler changes, `sh run-checks.sh --record` writes the saved files again.

```sh
./run probability-and-statistics/queue-simulation/c-checks test
```

## Limitations

- Only `fcfs` is compared. The simulated queue has no other order.
- The scheduler has one CPU, so the queues with more servers are checked in the folder above, against another algorithm.
- Context switches cost nothing, as in the scheduler.

## References

The references are the ones of the [folder above](../README.md#references).
