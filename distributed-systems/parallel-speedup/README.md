**English** · [Português](README.pt-BR.md)

# Parallel programs and their speedup

Two problems with a sequential program, one with OpenMP and one with MPI: the multiplication of two matrices, which splits by
itself, and the prefix sum, which looks as if it could not be split at all. Every number of threads and processes gives the same
bits as the sequential program. A study measures them all, works out speedup, efficiency and the serial part of Amdahl's law, and
draws the charts.

| | |
|---|---|
| Area | [Distributed systems](../README.md) |
| Language and tools | C11, OpenMP (GCC 14.2), Open MPI 5.0, Make; Valgrind, sanitizers and `clang-format` in the tests |
| Runs in | `c-cpp` |

The programs are in C because OpenMP and MPI are defined for it, and because nothing in the language comes between the loops and the
memory, which decides much of what is measured here.

## What it asks

- a sequential program for each problem, as the baseline;
- the same with OpenMP and with MPI, with any number of threads and processes;
- run times for several sizes and several numbers of workers, as the median of repeated runs;
- speedup and efficiency from these times, with charts;
- a look at the results with Amdahl's law.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run distributed-systems/parallel-speedup test                  # every test
./run distributed-systems/parallel-speedup demo                  # nine scenes, without input
./run distributed-systems/parallel-speedup run study             # all sizes and workers; minutes, and quiet ones are best
./run distributed-systems/parallel-speedup run study --quick     # the same in small, in seconds
./run distributed-systems/parallel-speedup run multiply --size 512 --workers 1,2,4
./run distributed-systems/parallel-speedup run scan --size 4Mi --workers 1,2,4 --runs 11
./run distributed-systems/parallel-speedup run explain           # the parallel prefix sum, step by step
./run distributed-systems/parallel-speedup shell                 # a shell in the c-cpp image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The processes of MPI run inside the one container, which needs no
network for them.

### Natively

From this folder:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc`, `make`, `openmpi-bin` and `libopenmpi-dev` (Debian and Ubuntu); the tests also want `valgrind`, `clang-format` and `python3` | `make`, `build/speedup study`, `make test`, `make demo` |
| macOS | Homebrew: `gcc` and `open-mpi` (the `gcc` of Xcode is Clang, without OpenMP) | `export OMPI_CC=gcc-N`, `make CC=gcc-N` with the version that Homebrew installed for `N`, then `build/speedup study` |
| Windows | WSL with a Linux distribution | the Linux commands, inside WSL |

The commands were checked inside the container, and not natively on any system. `make test` is for Linux only: the library that stands
in for OpenMP under Helgrind uses the barriers of POSIX, which macOS does not have.

Open MPI does not start more processes than there are cores, unless it is told to. `speedup` tells it, with `--oversubscribe`, and adds
`--bind-to none`, so that the processes may move between the cores as threads do.

### Commands

```text
multiply     time the multiplication of two random matrices with several numbers of workers
scan         the same for the prefix sum of an array of random numbers
kernels      the three orders of the loops of the multiplication, in one thread
join         the step between the processes of the prefix sum: a chain, doubling and MPI_Scan
study        all of this for several sizes, also with more work for more workers; writes a table and charts
report FILE  the tables and charts of a study that was written before
explain      the parallel prefix sum of a few numbers, step by step
limits       what Amdahl's law and the counts of the additions allow
rounding     what a parallel prefix sum does to doubles
```

`--size`, `--workers`, `--runs`, `--kernel`, `--join`, `--seed` and `--out` choose what is measured; `speedup help` lists them.
Colours turn off with `--no-color` or the `NO_COLOR` variable. The exit status is 1 when a result is not that of the sequential
program or a program does not run, and 2 after a mistake in the command.

`speedup` starts the programs with MPI by itself. Without it, `mpirun --oversubscribe -n 4 build/speedup-mpi scan --size 1000` does.

### Example

```text
$ speedup explain --size 10 --workers 3
The prefix sum of 10 numbers: each one becomes the sum of itself and all before it.

With 3 threads: 4 blocks, one more than threads

              block 0     block 1     block 2     block 3
  numbers     6 2 1       6 8 3       9 5         1 5
  step 1      6 8 9       sum 17      sum 14
              (thread 0)  (thread 1)  (thread 2)
  between                 left: 9     left: 26    left: 40
  step 2                  15 23 26    35 40       41 46
                          (thread 0)  (thread 1)  (thread 2)

  Additions: 10 in the plain loop. Here 15, of which 6 after one another:
  at most 1.67 times as fast, when every addition takes the same time.
  ...
```

## The programs

| File | What it has |
|---|---|
| [`split.h`](src/split.h) | which rows or numbers belong to which worker |
| [`matrix.c`](src/matrix.c) | the three orders of the loops, for any part of the rows |
| [`matrix_openmp.c`](src/matrix_openmp.c), [`matrix_mpi.c`](src/matrix_mpi.c) | who does which rows; with MPI also `MPI_Scatterv`, `MPI_Bcast` and `MPI_Gatherv` |
| [`scan.c`](src/scan.c) | the loop, and the two things that a block needs: its sum, and its prefix sums after what is to its left |
| [`scan_openmp.c`](src/scan_openmp.c), [`scan_mpi.c`](src/scan_mpi.c) | the two steps over blocks; with MPI also the chain, the doubling and `MPI_Scan` |
| [`measure.c`](src/measure.c), [`stats.c`](src/stats.c), [`report.c`](src/report.c), [`chart.c`](src/chart.c) | the runs, the median and the serial part, the tables, and the charts as SVG |

## Concepts

- **Matrix multiplication.** Each element of $c = ab$ is a sum of $n$ products and needs no other element. The workers get rows of
  $c$. With $n^3$ products and $p$ workers, the limit of the speedup is $p$ when $p$ divides $n$. With MPI about $n^2$ numbers are
  sent for each matrix, against $n^3/p$ products for a process, so that larger matrices suffer less from the messages.
- **The order of the loops.** All three orders do the same products. The textbook goes down the columns of $b$, where each number is
  in another line of the cache. The second goes along the rows, and the third does that in tiles of 64 × 512 numbers (256 KiB),
  which stay in the cache until all rows have used them.
- **Prefix sum.** $y_i = x_0 + \dots + x_i$. The loop does $n$ additions, each of which needs the one before. The parallel one takes
  two steps over blocks: first the sum of each block, then the prefix sums of each block, which begin with the sum of all that is to
  its left. That is nearly every addition twice.
- **Speedup and efficiency.** $S_p = T_1 / T_p$ with the time $T_1$ of the sequential program, and $E_p = S_p / p$.
- **Amdahl's law.** With a part $f$ of the sequential time that cannot be shared, $S_p = 1 / (f + (1-f)/p) < 1/f$. Solved for $f$ it
  gives the serial part that would explain a measured speedup.

### What the prefix sum can gain

This is known before anything is measured. With OpenMP there are $p + 1$ blocks, of which each thread handles one in each step. The
longest chain of additions has $2n/(p+1)$ of them instead of $n$:

```math
S_p \le \frac{p + 1}{2} \qquad \text{and with MPI, where a process keeps its block, } S_p \le \frac{p}{2}
```

So 4 threads are 2.5 times as fast at best, and two processes never faster than one, when every addition takes the same time. They
do not quite, as the [results](#what-amdahls-law-says-and-what-it-does-not) show. The column `limit` of every table has these
numbers, which come from the counted additions of the worker that has most of them. The tests check the counts.

### Why one sums doubles and the other integers

The multiplication uses doubles. An element gets its products in the order $k = 0, 1, 2, \dots$ in all three orders of the loops, and
one worker does all of them. The roundings are then always the same, and so are the bits. (The compiler must not join a product and a
sum into one operation with one rounding in some places and not in others: that is `-ffp-contract=off`.)

The prefix sum groups its additions by blocks. With doubles, other blocks round differently, and the result would depend on the number of
workers. `speedup rounding` shows it. Integers of 64 bits that wrap around have no such trouble: the sum modulo $2^{64}$ is the same for
every grouping. That is why every run can be compared with the sequential program, bit by bit.

The full explanation, with worked examples, is in [Parallel programs and their speedup](../notes/parallel-programs-and-speedup.md).

## Results

These are the tables of one run of

```sh
./run distributed-systems/parallel-speedup run study
```

on a laptop with an Intel Core i7-13620H. It has ten cores, of which six are fast and run two threads each, and so 16 logical
processors. The container runs in the virtual machine of Docker Desktop on Windows, which shows them as 8 cores with two threads
each, with 15.8 GB of memory. The caches of the second level have 9.5 MiB in all, and the one of the third, which all cores share,
has 24 MiB. GCC 14.2 with `-O3`.

**Other programs ran meanwhile.** They kept two or three of the 16 processors busy, and not always the same. That is why each time is the
median of 11 runs and comes with the fastest and the slowest, which are often far apart. What differs by a fifth says little here. The
run before it, in which the others took three or four processors, had the same shape, with 4.31 instead of 5.24 for the
multiplication with 8 threads, and 1.90 instead of 1.83 for the prefix sum. Your own numbers will be others.

The time of a program covers the computation, and for MPI also the copies between the processes, but not the start of `mpirun` or of
the threads. Before the clock starts, the team is complete and has met at a barrier. Each of the 11 rounds goes through all the
programs with threads, so that a busy moment hits all of them.

### The order of the loops

`speedup kernels` alone does this part, in one thread:

```text
      size  loops      median, ms  ns per product  times the fastest
       256  textbook        10.39           0.619               4.67
       256  rows             4.22           0.252               1.90
       256  blocked          2.22           0.133               1.00
       512  textbook       319.73           2.382              14.89
       512  rows            42.98           0.320               2.00
       512  blocked         21.47           0.160               1.00
      1024  textbook      3623.46           3.375              21.05
      1024  rows           322.44           0.300               1.87
      1024  blocked        172.18           0.160               1.00
```

The order of the books does the same products and needs up to 21 times as long. From 256 to 512 rows it loses most: a column of $b$ then
touches 512 lines of the cache, 4096 bytes apart, which compete for the same few places of the first cache. Along the rows that is over, and
the tiles gain another factor of two, since $b$ with 1024 rows has 8 MiB and a tile 256 KiB. All the speedups below are against the program
with tiles. Against the textbook, everything would look 21 times as good.

### Matrix multiplication, 1024 × 1024

The `serial` column is the serial part that would explain the speedup by Amdahl's law, and `no copies` is the speedup of MPI without the
time for sending $a$ and $b$ and for collecting $c$. The rows of the dynamic schedule are cut here. It made
little difference: 4.99 with 8 threads and 5.68 with 12.

```text
  program          workers     size     median   fastest   slowest  speedup  limit efficiency   serial no copies
  sequential             1     1024    212.843   170.700   247.306
  OpenMP                 1     1024    189.939   163.122   254.685     1.12   1.00      112 %
  OpenMP                 2     1024     90.206    81.053   129.643     2.36   2.00      118 %  -15.2 %
  OpenMP                 3     1024     70.438    60.282    98.253     3.02   2.99      101 %   -0.4 %
  OpenMP                 4     1024     64.047    49.939    74.331     3.32   4.00       83 %    6.8 %
  OpenMP                 6     1024     50.404    46.893    60.043     4.22   5.99       70 %    8.4 %
  OpenMP                 8     1024     40.611    38.192    54.016     5.24   8.00       66 %    7.5 %
  OpenMP                12     1024     39.325    29.942    76.021     5.41  11.91       45 %   11.1 %
  OpenMP                16     1024     57.512    43.013    90.386     3.70  16.00       23 %   22.2 %
  MPI                    1     1024    164.492   155.221   180.226     1.29   1.00      129 %               1.31
  MPI                    2     1024    104.806    85.180   124.994     2.03   2.00      102 %   -1.5 %      2.08
  MPI                    3     1024     88.448    78.836   106.164     2.41   2.99       80 %   12.3 %      2.50
  MPI                    4     1024     66.132    48.114    84.292     3.22   4.00       80 %    8.1 %      3.49
  MPI                    6     1024     59.252    54.260    62.213     3.59   5.99       60 %   13.4 %      4.02
  MPI                    8     1024     53.131    46.847    67.134     4.01   8.00       50 %   14.2 %      4.55
  MPI                   12     1024     55.955    46.462    78.741     3.80  11.91       32 %   19.6 %      4.67
  MPI                   16     1024    133.135    86.280   199.942     1.60  16.00       10 %   60.1 %      2.36

  The serial part that fits best in Amdahl's law:
  OpenMP                   9.1 %  with 16 workers the law gives  6.78, measured  3.70; never more than 11.0
  OpenMP, dynamic         10.1 %  with 16 workers the law gives  6.38, measured  3.96; never more than 9.9
  MPI                     22.3 %  with 16 workers the law gives  3.68, measured  1.60; never more than 4.5
  MPI without the copies  15.1 %  with 16 workers the law gives  4.89, measured  2.36; never more than 6.6
```

```mermaid
xychart-beta
    title "Multiplication of 1024 x 1024: speedup"
    x-axis "threads or processes" ["1", "2", "3", "4", "6", "8", "12", "16"]
    y-axis "times as fast" 0 --> 16
    line [1.00, 2.00, 2.99, 4.00, 5.99, 8.00, 11.91, 16.00]
    line [1.12, 2.36, 3.02, 3.32, 4.22, 5.24, 5.41, 3.70]
    line [1.29, 2.03, 2.41, 3.22, 3.59, 4.01, 3.80, 1.60]
```

The upper line is the limit by the rows of the busiest worker, the next one OpenMP, and the lowest one MPI. The charts of the program,
with a legend, all sizes and the efficiency, are in `build/study/` after a study.

### Prefix sum of 32Mi numbers

```text
  program          workers     size     median   fastest   slowest  speedup  limit efficiency   serial no copies
  sequential             1     32Mi     32.385    28.259    39.231
  OpenMP                 1     32Mi     31.686    30.215    41.373     1.02   1.00      102 %
  OpenMP                 2     32Mi     26.479    23.369    32.523     1.22   1.50       61 %   63.5 %
  OpenMP                 3     32Mi     22.575    19.967    28.763     1.43   2.00       48 %   54.6 %
  OpenMP                 4     32Mi     20.572    19.079    28.028     1.57   2.50       39 %   51.4 %
  OpenMP                 6     32Mi     18.133    17.333    38.181     1.79   3.50       30 %   47.2 %
  OpenMP                 8     32Mi     17.674    15.191    39.367     1.83   4.50       23 %   48.1 %
  OpenMP                12     32Mi     20.602    15.428    47.939     1.57   6.50       13 %   60.3 %
  OpenMP                16     32Mi     49.002    37.386    69.215     0.66   8.50        4 %  > 100 %
  MPI                    1     32Mi     68.587    59.257    76.623     0.47   1.00       47 %               1.01
  MPI                    2     32Mi     84.195    80.572    95.114     0.38   1.00       19 %  > 100 %      0.98
  MPI                    3     32Mi     77.545    74.184    89.983     0.42   1.50       14 %  > 100 %      1.19
  MPI                    4     32Mi     82.048    76.557    96.699     0.39   2.00       10 %  > 100 %      1.33
  MPI                    6     32Mi     78.139    72.562    85.359     0.41   3.00        7 %  > 100 %      1.50
  MPI                    8     32Mi     80.494    74.367    90.179     0.40   4.00        5 %  > 100 %      1.79
  MPI                   12     32Mi    160.526   107.686   243.122     0.20   6.00        2 %  > 100 %      1.73
  MPI                   16     32Mi    176.868   132.914   287.664     0.18   8.00        1 %  > 100 %      1.72

  The serial part that fits best in Amdahl's law:
  OpenMP                  73.3 %  with 16 workers the law gives  1.33, measured  0.66; never more than 1.4
  MPI                    none: it is slower than the sequential program
  MPI without the copies  61.1 %  with 16 workers the law gives  1.57, measured  1.72; never more than 1.6
```

```mermaid
xychart-beta
    title "Prefix sum of 32Mi numbers: speedup"
    x-axis "threads or processes" ["1", "2", "3", "4", "6", "8", "12", "16"]
    y-axis "times as fast" 0 --> 9
    line [1.00, 1.50, 2.00, 2.50, 3.50, 4.50, 6.50, 8.50]
    line [1.02, 1.22, 1.43, 1.57, 1.79, 1.83, 1.57, 0.66]
    line [0.47, 0.38, 0.42, 0.39, 0.41, 0.40, 0.20, 0.18]
```

Again the limit, $(p+1)/2$ here, then OpenMP, then MPI with the copies.

### More work for more workers

The same for problems that grow with the workers, so that each has as much to do as one had at first. The speedup is that of the
work: how many times as much was done in a unit of time. The tables are cut to some numbers of workers. `limit` falls behind the
number of workers where the rows cannot be shared evenly, and for the prefix sum.

```text
  program          workers     size     median   fastest   slowest  speedup  limit efficiency no copies
  sequential             1      384      9.724     8.103    14.121
  OpenMP                 1      384      9.714     8.081    13.111     1.00   1.00      100 %
  MPI                    1      384      9.300     8.228    14.591     1.05   1.00      105 %      1.07
  OpenMP                 2      484     15.904     8.281    20.311     1.22   2.00       61 %
  MPI                    2      484     16.646    13.372    17.757     1.17   2.00       58 %      1.23
  OpenMP                 4      610     13.876    11.014    16.863     2.81   3.99       70 %
  MPI                    4      610     17.028    13.733    19.516     2.29   3.99       57 %      2.65
  OpenMP                 8      768     16.914    16.221    19.714     4.60   8.00       57 %
  MPI                    8      768     28.079    23.110    40.501     2.77   8.00       35 %      3.64
  OpenMP                16      968     52.012    41.829    71.491     2.99  15.87       19 %
  MPI                   16      968    106.264    57.244   164.030     1.47  15.87        9 %      3.05
```

```text
  program          workers     size     median   fastest   slowest  speedup  limit efficiency no copies
  sequential             1      2Mi      2.137     1.801     2.382
  OpenMP                 1      2Mi      1.963     1.853     2.448     1.09   1.00      109 %
  MPI                    1      2Mi      4.665     4.169     6.258     0.46   1.00       46 %      1.04
  OpenMP                 2      4Mi      3.364     3.190     3.660     1.27   1.50       64 %
  MPI                    2      4Mi     11.167     9.001    16.247     0.38   1.00       19 %      0.92
  OpenMP                 4      8Mi      5.442     4.325     6.666     1.57   2.50       39 %
  MPI                    4      8Mi     20.101    17.731    25.017     0.43   2.00       11 %      1.49
  OpenMP                 8     16Mi      8.705     8.112     9.901     1.96   4.50       25 %
  MPI                    8     16Mi     37.348    34.888    43.059     0.46   4.00        6 %      1.94
  OpenMP                16     32Mi     52.970    25.307    80.007     0.65   8.50        4 %
  MPI                   16     32Mi    140.897   107.017   263.339     0.24   8.00        2 %      1.58
```

### The step between the processes

What `speedup join` measures: each process has one number and wants the sum of those to its left.

```text
  processes  how                     messages median, µs
          4  a chain                        3        0.48
          4  doubling the distance          5        0.37
          4  MPI_Scan                                0.66
          8  a chain                        7        1.47
          8  doubling the distance         17        0.89
          8  MPI_Scan                                1.56
         16  a chain                       15        7.15
         16  doubling the distance         49      979.88
         16  MPI_Scan                               17.22
```

Doubling sends more messages and waits for fewer of them, and from 4 to 12 processes it was the fastest of the three. With 8 of them
`MPI_Scan`, a single line of code, took 1.8 times as long. With 16, more than there were free processors, a message waits until its
receiver is running again, and the 980 µs say no more than that. All of them take microseconds, and the sums of a block of 32Mi
numbers milliseconds: for large arrays it does not matter which one is used.

### What Amdahl's law says, and what it does not

For the multiplication with OpenMP, a serial part of 9.1 % fits best. With it the law promises 6.78 with 16 threads, and no more
than 11 with any number. Measured were 3.70. The program has no such part: the threads share all of the products, and only the start
and the end of the team are serial. So the 9.1 % is a name for something else. The column `serial` shows that as well. A real serial
part would stay the same from row to row. Here it begins below zero, is near 7 % from 4 to 8 threads, 11 % with 12 and 22 % with 16.
What grows with the threads, and the law does not know:

- **The processors are not 16 equal ones.** Six cores are faster than the other four, and a second thread on a core shares its
  arithmetic with the first. The static schedule gives everybody as many rows, and the end waits for the slowest. The dynamic one
  lets the faster cores do more, and yet gained little here.
- **The others.** With 16 threads every processor is needed, and two or three of them had something else to do. One thread that has
  to wait holds up all. That is the likely reason why everything is slower with 16 than with 12.
- **The memory.** The three matrices have 24 MiB, as much as the last cache. What does not fit comes from a memory that all threads
  share.
- **The clock.** One busy core can run faster than ten, and then the sequential time is better than a fair share. This was not
  measured.

For MPI there is one more, **the copies**. With 8 processes, the speedups of 4.01 and of 4.55 without them mean 53.1 and 46.8 ms:
6.3 ms for sending $a$ and $b$ and collecting $c$. Amdahl's law has no place for them, because they depend on the size and on the
number of processes. The processes are also slower than the threads without the copies, which took 40.6 ms. A likely reason is that
each of them has a $b$ of its own: eight of them are 64 MiB, which do not fit in the cache that the threads fill with one. With 512
rows, where eight are 16 MiB, MPI without the copies was as fast as OpenMP: 4.49 and 4.46 with 8.

**The prefix sum** looks like a program with a serial part of one half: 51, 47 and 48 % with 4, 6 and 8 threads, almost as constant
as the law would have it. And yet nothing there is serial but a few additions. A part of it is the algorithm. At its limit of
$(p+1)/2$ it would look like 20 % with 4 threads and 11 % with 8 already. The rest is the memory. The two steps read the array twice
and write another one, 768 MiB. In 17.7 ms with 8 threads that is 46 GB each second, and the loop in one thread, which reads once
and writes once, has 17. Adding costs next to nothing, and more cores cannot add what has not arrived.

With MPI the prefix sum was never faster than the loop, in any size. 256 MiB go to the processes and 256 MiB come back, which takes
longer than adding the numbers where they are. Without the copies 8 processes were 1.79 times as fast, with a limit of 4. That is
what MPI is good for here: an array that is spread over the processes already, and perhaps too large for one of them.

**Above the limit.** The array of 256Ki numbers has 2 MiB, and stays in the caches. There 2 threads were 2.16 times as fast and 4
threads 3.46 times, with limits of 1.5 and 2.5. The limit counts additions as if all were alike, and they are not. In the sum of a
block the compiler adds two numbers at a time (`paddq` in the machine code), because the order is free, and stores nothing. The
prefix sums wait for each other, and each of them is stored. So the first step costs less than half of the work, as long as the
numbers are near. With 32Mi of them the memory decides, and this is gone.

For the matrices there is no such excuse: 2 threads are 2.36 times as fast with 1024 rows, where 2 is the limit. The sequential program took
212.8 ms in the median and 170.7 ms at its fastest, so that somebody else had slowed it down. The law and the counts are about work, and a
measurement is also about the neighbours.

**Too many workers for a small problem** are worse than one. The 256Ki numbers take 0.26 ms in sequence, 0.07 ms with 8 threads, and
9.5 and 30 ms with 12 and 16. At each barrier all wait for the last one, and if the system has given its processor to another
program, that takes some milliseconds, however little there is to add.

## Tests

`tests/run-tests.sh` builds everything, runs the checks, and compares the output with the files in `tests/expected/`. After a change on
purpose, `sh tests/run-tests.sh --record` inside `./run ... shell` writes them again. A failure prints the difference.

No test looks at a time or a speedup. They look at results, at the counts of the work, and at tables made from measurements that were
[invented](tests/measurements.csv) so that they can be worked out by hand.

- **Results and work** (`threads`, `processes`): 1 to 17 threads and 1 to 17 processes against the sequential program, bit by bit,
  with sizes that the workers do not divide, with more workers than rows, and with the sizes 0 and 1. The products and additions of
  the busiest worker, and the number of messages of the chain and of the doubling, are those of the formulas.
- **Data races** (`races`): Helgrind follows the programs with OpenMP and finds none. Three copies with a mistake, without the
  barrier, without waiting for the offsets and without the reduction, must have one each.
- **Memory** (`...-sanitizers`, `...-memcheck`): both programs with the address and undefined behaviour sanitizers and under
  Memcheck, the one with MPI in five and in three processes. A copy that forgets to free a block must be caught (`processes-leak`).
- **The tables and charts** (`report`, `charts`, `chart-points`), **the lessons** (`explain`, `limits`, `rounding`) and **the
  mistakes** in commands, with their messages and exit statuses.
- **From end to end** (`multiply`, `scan`, `mpirun`, `broken`, `study`): whole commands, a quick study among them, and what happens
  when a result differs, a program is missing or there is no `mpirun`.

```sh
./run distributed-systems/parallel-speedup test
```

### What was not checked

- **The library of GCC under Helgrind.** It puts its threads in order with atomic instructions and system calls, which Helgrind does
  not understand: it reports races in a correct program of ten lines. So the tests link the programs with
  [`openmp_on_pthreads.c`](tests/openmp_on_pthreads.c), which offers the same functions made of POSIX threads. That checks the
  directives and the loops, and not the library that the programs use otherwise.
- **ThreadSanitizer.** It does not start in the container here, where the addresses of the memory are not laid out as it expects.
- **The inside of Open MPI.** It leaves memory behind and sends padding that was never written. [`openmpi.supp`](tests/openmpi.supp)
  has three rules for that, with the reason for each, and no other finding is silenced. The leaks are left to Memcheck, and turned
  off in the address sanitizer.
- **Two computers.** All processes ran on one.

## Limitations

- The matrices are square, of at most 8192 rows, and the arrays have at most 256Mi numbers.
- Every process with MPI holds all of $b$. Algorithms that split $b$ as well, such as Cannon's or SUMMA, need less memory and send
  less.
- The input starts in process 0 and the result ends there. For the prefix sum that costs more than it can save. The column
  `no copies` shows the time without it, for blocks that are with the processes already.
- The multiplication does not use the tricks of a library for linear algebra: no packed tiles, no loops written for the registers of
  one processor. The compiler makes of the loops what it can for any processor with 64 bits.
- Threads and processes are not tied to cores. The system moves them as it likes, and the caches that they filled stay behind.

## Beyond the assignment

- **The multiplication in blocks** against the plain orders of the loops: `run kernels --size 256,512,1024`.
- **Strong and weak scaling**, each with its chart: the same problem for more workers, and more of it for more workers. Both are in
  `study`.
- **A dynamic schedule** for the rows, 8 at a time, for cores that are not all as fast. It is in every table of the multiplication.
- **Three ways for the processes to add up their sums**: a chain, doubling the distance, and `MPI_Scan`. `run join`.
- **The parallel prefix sum step by step**, for any few numbers: `run explain --size 10 --workers 3`.
- **What the laws allow** and **what blocks do to doubles**: `run limits` and `run rounding`.
- **The study again from its table**, without measuring: `run report build/study/measurements.csv`.

## Related works

- [Iterative averaging](../../operating-systems/iterative-averaging/README.md): threads of POSIX that meet at a barrier in each step.
- [Linear algebra](../../mathematics-for-computing/linear-algebra/README.md): what matrices are multiplied for.
- [Cache simulator](../../computer-organization/cache-simulator/README.md): the hits and misses behind the order of the loops.

## References

- AMDAHL, G. M. Validity of the single processor approach to achieving large scale computing capabilities. AFIPS, 1967.
- GUSTAFSON, J. L. Reevaluating Amdahl's law. Communications of the ACM, 31(5), 1988.
- KARP, A. H.; FLATT, H. P. Measuring parallel processor performance. Communications of the ACM, 33(5), 1990.
- HILLIS, W. D.; STEELE, G. L. Data parallel algorithms. Communications of the ACM, 29(12), 1986.
- LAM, M. S.; ROTHBERG, E. E.; WOLF, M. E. The cache performance and optimizations of blocked algorithms. ASPLOS IV, 1991.
- The MPI standard, version 4.1, the OpenMP specification, version 5.2, and the manual of Helgrind.

See the [distributed systems references](../../docs/references/distributed-systems.md).
