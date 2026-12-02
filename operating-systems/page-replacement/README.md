**English** · [Português](README.pt-BR.md)

# Page replacement simulator

A simulator of demand paging: it replays the pages that a process refers to, in a memory with a fixed number
of frames, and counts the page faults under FIFO, LRU, optimal and clock replacement. It shows the frames
after each reference, compares the fault rate of every policy for each number of frames, points out where more
frames mean more faults, and also reads the memory traces of the
[cache simulator](../../computer-organization/cache-simulator/README.md).

| | |
|---|---|
| Area | [Operating systems](../README.md) |
| Language and tools | C (C11), GCC, Make, AddressSanitizer, clang-format |
| Runs in | `c-cpp` |

## What it asks

Simulate virtual memory with paging on strings of page references:

- reference strings read from a file, and generated from a seed with a model of locality;
- FIFO, LRU, optimal and clock replacement, chosen by parameter;
- the page faults and the fault rate, for each policy and number of frames;
- the contents of the frames after each reference, in a verbose mode;
- a table of the fault rate against the number of frames, for all the policies;
- Belady's anomaly for FIFO, with a string that shows it.

## Contents

| File | What it holds |
|---|---|
| [references.h](references.h), [references.c](references.c) | reads page numbers and traces, and generates strings with locality |
| [memory.h](memory.h), [memory.c](memory.c) | the table of policies, the paging loop and the working set |
| [report.h](report.h), [report.c](report.c) | the frames after each reference, the tables and the plot |
| [main.c](main.c) | the command line |
| [strings/](strings/) | three sample strings, each with a comment about what it shows |
| [tests/](tests/) | unit tests, second versions of the algorithms to compare with, and sessions with their expected outputs |
| [demo.sh](demo.sh) | the scripted session of `./run ... demo` |

The random numbers, the colours and the reading of options come from the
[CPU scheduling simulator](../cpu-scheduling/README.md), in the folder next to this one.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run operating-systems/page-replacement test     # build, check the format, run the unit tests and the sessions
./run operating-systems/page-replacement run run strings/cookbook.txt --policy clock --verbose
./run operating-systems/page-replacement run table strings/belady.txt
./run operating-systems/page-replacement demo     # a scripted session, without input
./run operating-systems/page-replacement shell    # a shell where build/paging runs
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `./run <folder> run` starts `build/paging` and
appends its own arguments, hence the two `run` above; paths are relative to this folder.

### Natively

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` and `make`; `clang-format` and `script` (util-linux) for the tests | `make && build/paging help`, and `make test` |
| macOS | the Xcode command line tools | `make && build/paging help` |
| Windows | WSL, with the Linux requirements | the Linux commands |

The commands were checked on Linux, inside the container, and not on macOS or Windows. `make test` is not
expected to pass on macOS, whose `script` takes other options.

### Commands

| Command | What it does |
|---|---|
| `run STRING` | counts the faults of one policy with one number of frames |
| `table STRING` | the faults and the fault rate of every policy, one row for each number of frames |
| `plot STRING` | the same fault rates as a plot |
| `working-set STRING` | a memory that keeps the pages of the last references, for windows of 1, 2, 4 and so on |
| `generate` | writes a random string to standard output |
| `help` | the commands, the policies and the options |

`STRING` is a file, or `-` for standard input.

| Option | Commands | Meaning | Default |
|---|---|---|---|
| `--policy NAME` | `run` | `fifo`, `lru`, `optimal` or `clock` | `lru` |
| `--frames N` | `run` | the number of frames, up to 1024 | 3 |
| `--verbose` | `run` | the contents of the frames after each reference, for up to 16 frames | off |
| `--min-frames N`, `--max-frames N` | `table`, `plot` | the first and the last number of frames | 1, and one for each page up to 64 |
| `--step N` | `table`, `plot` | from one number of frames to the next | what gives about 16 rows |
| `--page-size N` | all but `generate` | the file is a trace of memory accesses, and a page has N bytes, a power of two from 16 | off |
| `--seed N`, `--count N` | `generate` | the seed and the number of references | 1, 200 |
| `--pages N`, `--locality N` | `generate` | the pages of the process, and how many neighbouring ones it uses at a time | 20, 4 |
| `--stay N`, `--strays N` | `generate` | the mean number of references before it moves to other pages, and the percentage of references to any page | 40, 5 |
| `--no-color` | all | no colours; the `NO_COLOR` variable does the same | colours on a terminal |

### The files

A reference string is a file of page numbers, from 0 to 999,999,999, separated by spaces, tabs or line ends.
`#` starts a comment that goes to the end of the line. With `--page-size`, the file is a trace in the
[format of the cache simulator](../../computer-organization/cache-simulator/traces/README.md): one access per
line, with its kind, its address and its size. The program divides each address by the size of the page, and
an access that crosses the end of a page refers to both. Both kinds of file hold up to 1,000,000 references.

### Example

```text
$ build/paging run strings/cookbook.txt --policy clock --verbose
References: strings/cookbook.txt, 12 to 5 pages
Policy: clock, or second chance (clock), 3 frames

Reference by reference (' a page used since the hand last passed, > where the hand is)
    #  page    0   1   2
    1     3   >3'  -   -   fault: a free frame
    2     1   >3'  1'  -   fault: a free frame
    3     4   >3'  1'  4'  fault: a free frame
    4     1   >3'  1'  4'  hit
    5     2    2' >1   4   fault: 3 leaves, not used since the hand last passed
    6     1    2' >1'  4   hit
    7     5   >2'  1   5'  fault: 4 leaves, not used since the hand last passed
    8     1   >2'  1'  5'  hit
    9     3    3' >1   5   fault: 2 leaves, not used since the hand last passed
   10     2    3'  2' >5   fault: 1 leaves, not used since the hand last passed
   11     5    3'  2' >5'  hit
   12     2    3'  2' >5'  hit

Page faults
7 of 12 references, a fault rate of 58.33 %
5 at the first use of a page, and 2 to bring back a page that had left
```

## Belady's anomaly

More memory may mean more page faults. The references `1 2 3 4 1 2 5 1 2 3 4 5`, in
[strings/belady.txt](strings/belady.txt), show it with FIFO, and with the clock too:

```text
$ build/paging table strings/belady.txt
References: strings/belady.txt, 12 to 5 pages

        page faults                              fault rate
frames     fifo       lru   optimal     clock         fifo        lru    optimal      clock
     1       12        12        12        12     100.00 %   100.00 %   100.00 %   100.00 %
     2       12        12         9        12     100.00 %   100.00 %    75.00 %   100.00 %
     3        9        10         7         9      75.00 %    83.33 %    58.33 %    75.00 %
     4       10!        8         6        10!     83.33 %    66.67 %    50.00 %    83.33 %
     5        5         5         5         5      41.67 %    41.67 %    41.67 %    41.67 %

Belady's anomaly: fifo has 9 faults with 3 frames and 10 with 4.
Belady's anomaly: clock has 9 faults with 3 frames and 10 with 4.
With one frame for each of the 5 pages, a page faults only at its first use: 41.67 %.
```

With four frames, FIFO has hits on pages 1 and 2 right at the beginning of the second round, and so they stay
the oldest ones: page 5 takes the place of page 1, page 1 that of page 2, and each page leaves right before it
is needed. LRU never does this, because what it keeps in a small memory is always a part of what it keeps in a
larger one, and neither does the optimal policy. The
[note](../notes/page-replacement.md#more-frames-more-faults-beladys-anomaly) follows both memories step by
step.

## Concepts

- **Paging.** Virtual memory is divided into pages and physical memory into frames of the same size. Using a
  page that is in no frame is a page fault: the operating system brings it from the disk, and if there is no
  free frame another page leaves.
- **The policies.** When a page has to leave, FIFO chooses the one that came first; LRU, the one not used for
  the longest; the optimal policy, the one whose next use is the farthest, which only a simulation can know;
  and the clock goes around the frames, gives a second chance to the pages used since it last passed, and
  takes the first that was not.
- **Policies as parameters.** The paging loop is the same for all of them, and each policy is a row of the
  table `policies` of [memory.c](memory.c) with the function that chooses the frame, as in the
  [cache simulator](../../computer-organization/cache-simulator/README.md) and in the
  [CPU scheduling simulator](../cpu-scheduling/README.md).
- **The fault rate** is the number of faults divided by the number of references. The first use of each page
  always faults, so no policy goes below the number of different pages.
- **Locality.** A process uses a few pages at a time and now and then moves to others. Past the size of the
  locality, more frames help little. The working set, the pages of the last $\tau$ references, follows that
  size as it changes.

The choices that change the numbers: frames are taken in order while there are free ones; the clock sets the
bit of a page when it brings it in, and after a replacement the hand stays at the next frame; and when the
optimal policy finds several pages that will not be used again, the one in the frame with the smallest number
leaves, which changes the contents but not the number of faults.

The full explanation, with each policy worked by hand, is in
[virtual memory and page replacement](../notes/page-replacement.md).

## Tests

`tests/run-tests.sh`, which `make test` runs after the build, checks:

- the format of the sources, with the `.clang-format` of the repository;
- the unit tests of [tests/unit_tests.c](tests/unit_tests.c), twice, the second time with AddressSanitizer and
  UndefinedBehaviorSanitizer. They hold the cookbook solved by hand for every policy, with each fault and each
  page that leaves, Belady's anomaly and a loop;
- in the same unit tests, the comparison with [tests/reference.c](tests/reference.c), which has the four
  policies with plain lists, LRU from the distances between uses, and the working set from its definition:
  they must agree on 2000 random strings for every number of frames, and on 1000 for every window;
- the property of the optimal policy: on those strings it never has more faults than the others, and on 500
  short ones it has as many as the best of all the possible choices of pages, found by trying them all;
- other properties: more frames never mean more faults with LRU and the optimal policy, and with one frame or
  with one for each page all the policies are equal;
- sessions of the command line, among them the wrong ones, whose output is compared with `tests/expected/`;
  each says in one sentence what it shows;
- the demo, which must play to its end.

```sh
./run operating-systems/page-replacement test
```

A failed session prints the difference between the expected output and the one it got.
`sh tests/run-tests.sh --record` writes the expected files again after a change that is meant.

## Limitations

- There is one process, and its frames are only its own: processes do not compete for the memory.
- Reads and writes are the same, so there is no dirty page to write back to the disk, and no policy prefers a
  clean one.
- It counts faults and not time: the cost of a fault, the disk and the translation of addresses (the page
  table, the TLB) are not simulated.
- LRU is exact. A real system approximates it, as the clock does.
- The page that leaves is found by looking at every frame, which is slow with hundreds of frames and a million
  references.
- In a trace, instructions and data share the same frames.
- The model of locality is simple: the localities have one size and are runs of neighbouring pages.
- `table` and `plot` look for Belady's anomaly only between the rows that they show; `--step 1` shows them
  all.

## Beyond the assignment

- A plot of the fault rate against the number of frames, in the terminal:
  `build/paging generate --seed 88 --count 2000 --pages 60 | build/paging plot - --min-frames 2 --max-frames 16 --step 1`.
- The working set of Denning, next to LRU with as many frames: `build/paging working-set strings/karaoke.txt`.
- The traces of the cache simulator as references to pages, such as a matrix read by columns:
  `build/paging table ../../computer-organization/cache-simulator/traces/matrix-columns.trace --page-size 256`.
- The reason why each page leaves, and the bits and the hand of the clock, in the verbose mode.
- Every case of Belady's anomaly in a table is marked and explained.

## References

- SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. Fundamentos de sistemas operacionais. 8. ed. LTC, 2010.
- TANENBAUM, A. S. Sistemas operacionais modernos. 3. ed. Prentice-Hall do Brasil, 2010.
- BELADY, L. A. A study of replacement algorithms for a virtual-storage computer. IBM Systems Journal, 5(2),
  78–101, 1966.
- BELADY, L. A.; NELSON, R. A.; SHEDLER, G. S. An anomaly in space-time characteristics of certain programs
  running in a paging machine. Communications of the ACM, 12(6), 349–353, 1969.
- MATTSON, R. L.; GECSEI, J.; SLUTZ, D. R.; TRAIGER, I. L. Evaluation techniques for storage hierarchies. IBM
  Systems Journal, 9(2), 78–117, 1970.
- DENNING, P. J. The working set model for program behavior. Communications of the ACM, 11(5), 323–333, 1968.

Where and when each entry was checked is in the
[operating systems references](../../docs/references/operating-systems.md).
