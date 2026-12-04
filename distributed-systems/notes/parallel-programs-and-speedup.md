**English** · [Português](parallel-programs-and-speedup.pt-BR.md)

# Parallel programs and their speedup

Several workers can share a computation, and then it should take less time. How much less can be worked out to some extent
before anyone looks at a clock: from the parts that only one worker can do, from the work that a parallel algorithm does twice,
and from what has to be sent around. This note does that for two problems, of which one splits by itself and the other seems
not to split at all.

**Before reading:** threads, data races and barriers ([Synchronising threads](../../operating-systems/notes/synchronisation.md)),
and what a cache does ([Cache memory](../../computer-organization/notes/cache-memory.md)). **In this repository:** [matrix
multiplication and prefix sum in parallel](../parallel-speedup/README.md), from which all the examples come, and an iteration whose
threads meet at a barrier ([iterative averaging](../../operating-systems/iterative-averaging/README.md)).

## Two kinds of workers

**Threads** live in one process and see the same memory. Nothing has to be sent: each one reads the input where it is, and writes
its part of the result where it belongs. The price is that they can be in each other's way. Two threads that touch the same place,
of which at least one writes, with nothing that puts them in order, have a **data race**, and the program has no meaning any more.

**Processes** have a memory each. They cannot race, because no one can touch what belongs to another. What one needs and another
has must travel in a **message**, also when both run on the same computer, where a message is a copy. On several computers,
nothing but messages is left.

```mermaid
flowchart LR
    subgraph shared["threads: one memory"]
        direction TB
        m[("a, b, c")]
        t0["thread 0"] --- m
        t1["thread 1"] --- m
        t2["thread 2"] --- m
    end
    subgraph messages["processes: a memory for each"]
        direction TB
        p0["process 0<br/>a, b, c"]
        p1["process 1<br/>its rows of a, b"]
        p2["process 2<br/>its rows of a, b"]
        p0 -- "rows of a, all of b" --> p1
        p0 -- "rows of a, all of b" --> p2
        p1 -- "rows of c" --> p0
        p2 -- "rows of c" --> p0
    end
```

**OpenMP** is for threads: directives in a sequential program say which parts a team of threads runs. **MPI** is for processes:
the same program is started many times, each copy asks for its number, its *rank*, and they talk through calls of a library.

### In both: who does what

The work is cut into parts, and the size of the largest part decides how long it takes. With $n$ items and $p$ workers, let
$q = \lfloor n / p \rfloor$ and $r = n \bmod p$. The first $r$ workers take $q + 1$ items, and the others $q$:

```text
worker w:  first = w × q + min(w, r)     count = q + 1 if w < r, else q
```

With 10 rows and 4 workers, the parts are 3, 3, 2 and 2 rows, which begin at the rows 0, 3, 6 and 8. Nobody has two more than
somebody else. With 2 rows and 5 workers, three workers have nothing to do, and the program has to cope with that too.

That is right when all items take the same time and all workers are as fast. If they are not, a **dynamic** schedule gives out small
portions, and whoever is done asks for the next one. In the code the two are the branches of `multiply_openmp`
([matrix_openmp.c](../parallel-speedup/src/matrix_openmp.c)), and the formula is `split`
([split.h](../parallel-speedup/src/split.h)).

## Speedup and efficiency

Let $T_1$ be the time of the sequential program and $T_p$ that of the parallel one with $p$ workers.

```math
S_p = \frac{T_1}{T_p} \qquad\qquad E_p = \frac{S_p}{p}
```

$S_p$ is the **speedup** and $E_p$ the **efficiency**, the part of the workers' time that was of use. $T_1$ is the time of a good
sequential program, and not of the parallel one with a single worker, which does things that a sequential program need not do.

Example: 100 ms in sequence, and 28.75 ms with 4 threads. The speedup is $100 / 28.75 = 3.48$ and the efficiency
$`3.48 / 4 = 87\%`$.

There are two ways of adding workers:

- **strong scaling:** the problem stays the same, and one wants the answer sooner;
- **weak scaling:** the problem grows with the workers, so that each of them has as much to do as before. One wants a larger answer
  in the same time.

## Amdahl's law

Suppose that a part $f$ of the sequential time cannot be shared, and that the rest can be, perfectly. Then

```math
T_p = f T_1 + \frac{(1 - f) T_1}{p} \qquad\qquad S_p = \frac{1}{f + \dfrac{1 - f}{p}} < \frac{1}{f}
```

With $`f = 5\%`$, 4 workers give $1 / (0.05 + 0.95 / 4) = 3.48$, and no number of workers gives more than 20. `speedup limits` prints:

```text
              Amdahl's law, with a serial part of
  workers       1 %      5 %     10 %     25 %
        4      3.88      3.48      3.08      2.29
       16     13.91      9.14      6.40      3.37
       64     39.26     15.42      8.77      3.82
     1024     91.18     19.64      9.91      3.99
```

### The other way round

Measured speedups say which serial part would explain them. Solved for $f$, the law gives the **experimentally determined serial
fraction** of Karp and Flatt:

```math
e = \frac{\dfrac{1}{S_p} - \dfrac{1}{p}}{1 - \dfrac{1}{p}}
```

For 3.48 with 4 workers that is $(0.2875 - 0.25) / 0.75 = 0.05$. The value for one $p$ says little, and the row for many of them a
lot. If $e$ stays the same while $p$ grows, a fixed part of the program is serial, as in the law. If $e$ grows, the loss comes from
something that grows with the workers, such as messages or a memory that they share.

For one $f$ from many measurements, write the law as $1/S_p - 1/p = f (1 - 1/p)$. That is a line through the origin whose slope is
$f$, and least squares give

```math
f = \frac{\sum x_p y_p}{\sum x_p^2} \qquad \text{with } x_p = 1 - \frac{1}{p},\quad y_p = \frac{1}{S_p} - \frac{1}{p}
```

This is `fit_amdahl` in [stats.c](../parallel-speedup/src/stats.c).

### When the problem grows

Gustafson looked at the same program from the other side. Often the serial part does not grow with the problem, and more workers
are there to solve larger problems. Let $s$ be the part of the time *of the parallel program* that is serial. One worker would
need $s + (1 - s) p$ times as long for the same work, so that the **scaled speedup** is $p - s (p - 1)$, a line without a ceiling.
With $`s = 5\%`$ and 64 workers it is 60.85, where Amdahl's law gives 15.42. Both are right: they speak of different problems.

## Multiplying matrices

$c = a b$ for matrices of $n \times n$: each element is a sum of $n$ products.

```math
c_{ij} = \sum_{k=0}^{n-1} a_{ik} b_{kj}
```

No element of $c$ needs another one, and so the rows of $c$ can be given to the workers, which need the same rows of $a$ and all of
$b$. The work is $n^3$ products and nothing is done twice. The limit of the speedup is $p$, as long as $p$ divides $n$. With 7 rows
and 3 workers somebody has 3 rows, and the limit is $7 / 3 = 2.33$.

### What the messages cost

With MPI, process 0 has the matrices. It sends the rows of $a$ to their processes (*scatter*), all of $b$ to everybody
(*broadcast*), and gets the rows of $c$ back (*gather*). That is about $n^2$ numbers for $a$, $n^2$ for each process with $b$, and
$n^2$ for $c$, against $n^3 / p$ products for each process. If a number takes the time $\beta$ to send and a product the time
$\gamma$, then

```math
\frac{\text{messages}}{\text{products}} \approx \frac{\beta n^2}{\gamma n^3 / p} = \frac{\beta}{\gamma} \cdot \frac{p}{n}
```

times a small factor that depends on how the broadcast is done. The messages matter less for larger matrices and more for more
processes. So the "serial part" of this program is no constant, which Amdahl's law takes it for.

### The order of the loops

A faster sequential program comes first. The three loops can be nested in any order. Two of them, for a matrix that is stored row
by row:

```text
for i, j: for k: c[i][j] += a[i][k] × b[k][j]      down a column of b: each step is n numbers further
for i, k: for j: c[i][j] += a[i][k] × b[k][j]      along a row of b: each step is the next number
```

A cache loads lines of 64 bytes, which is 8 doubles. Along a row, seven of eight numbers are there already, and the processor sees
the next lines coming. Down a column, each step needs another line, and when $n$ lines do not fit in the cache, they are gone before
the next column wants them. If the length of a row is a power of two, it is even worse, because many of these lines compete for the
same few places of the cache.

The second order still walks over all of $b$ for each row of $c$. When $b$ does not fit in the cache, it comes from further away each
time. **Blocking** (or tiling) cuts $b$ into tiles that do fit, and uses a tile for all rows before it goes to the next one:

```text
for each tile of b, with the rows K and the columns J:
    for i: for k in K: for j in J: c[i][j] += a[i][k] × b[k][j]
```

The tiles here are 64 rows of 512 numbers, 256 KiB. The products are the same, and a tile that was loaded once is used $n$ times.

### The same bits

The sum of doubles is rounded after each addition, so that another order of the additions can give other bits. In all three loops
of this work an element gets its products in the order $k = 0, 1, 2, \dots$, also when tiles come in between, because the tiles go
from the top to the bottom. And an element is worked out by one worker from its first product to its last. So the sequential
program, the threads and the processes give the same bits, and the tests can ask for exactly that.

## The prefix sum

The **prefix sum**, or *scan*, replaces each number by the sum of itself and all before it: $y_i = x_0 + x_1 + \dots + x_i$.

```text
x   6 2 1 6 8 3 9 5 1 5 3 7 5 9 9
y   6 8 9 15 23 26 35 40 41 46 49 56 61 70 79
```

The loop is `y[i] = y[i - 1] + x[i]`. Each step needs the one before it, and it looks as if nothing could be shared. But addition is
**associative**: the sum of a whole block can be worked out without knowing what is to its left, and added later.

### In two steps

Cut the array into one block more than there are threads.

1. Each thread works out the sum of a block, except for the last block. The first block has nothing to its left, so its thread
   writes the prefix sums at once.
2. One thread adds up these sums, of which there are only $p$. Then each block knows the sum of all that is to its left.
3. Each thread takes a block, except for the first one, and writes its prefix sums, beginning with what is to its left.

`speedup explain` shows it for 4 threads:

```text
              block 0     block 1     block 2     block 3     block 4
  numbers     6 2 1       6 8 3       9 5 1       5 3 7       5 9 9
  step 1      6 8 9       sum 17      sum 15      sum 15
              (thread 0)  (thread 1)  (thread 2)  (thread 3)
  between                 left: 9     left: 26    left: 41    left: 56
  step 2                  15 23 26    35 40 41    46 49 56    61 70 79
                          (thread 0)  (thread 1)  (thread 2)  (thread 3)
```

There is a barrier after step 1 and another one after the sums in between, because the next step reads what the others wrote.

### The limit

The blocks have $n / (p + 1)$ numbers, and each thread handles one in each step. That is $2n / (p + 1)$ additions one after the
other, against $n$ in the loop:

```math
S_p \le \frac{n}{2n / (p + 1)} = \frac{p + 1}{2}
```

In the example, 15 additions become 24, of which 6 are after one another: 2.5 times as fast with 4 threads, and that is the best that
can happen when every addition takes the same time.

They do not quite. In the sum of a block the order is free, and the compiler adds two numbers with one instruction and stores nothing.
The prefix sums wait for each other, and each of them is stored. If step 1 took no time at all, $p + 1$ would be the limit instead. With
few threads and an array that is in the caches, the speedup of the program lies between the two.

The half is not a fault of the program. Snir showed that a prefix sum made of $s$ additions, of which the longest chain has $d$, has
$s + d \ge 2n - 2$. In the time of $d$ additions, $p$ workers do $p d$ of them at most, so that $(p + 1) d \ge 2n - 2$. The two steps
are within a few additions of the best there is.

No part of this is serial, and yet the measurements look as if one were. Put $S_p = (p + 1) / 2$ into the formula of Karp and Flatt:

```math
e = \frac{\dfrac{2}{p + 1} - \dfrac{1}{p}}{1 - \dfrac{1}{p}} = \frac{1}{p + 1}
```

A perfect run with 4 threads looks like a serial part of 20 %, and one with 16 like 5.9 %. A value of $e$ that *falls* with more
workers is the sign of an algorithm that does more work than the sequential one.

### With processes

A process keeps its block for both steps, since sending it on would cost more than it saves. So there are $p$ blocks, and the limit
is $2n/p$ additions, $S_p \le p / 2$. Two processes are never faster than the loop: the second one has to wait for the sum of the
first.

The step in between is a prefix sum as well, with one number for each process. There are several ways:

- **a chain:** each process waits for its left neighbour, adds its own sum, and tells its right neighbour. That takes $p - 1$
  messages, and each of them waits for the one before.
- **doubling the distance:** in the first round each process sends its sum to the process 1 to the right, then to the one 2 to the
  right, then 4, and so on. After the round with the distance $d$, each one has the sum of the $2d$ processes that end in itself.
  After $\lceil \log_2 p \rceil$ rounds it has everything.

```text
              process 0   process 1    process 2    process 3
  step 1      sum 15      sum 25       sum 16       waits
  from 1                  +15 = 40     +25 = 41     +16 = 16
  from 2                               +15 = 56     +40 = 56
  between     left: 0     left: 15     left: 40     left: 56
```

```mermaid
flowchart LR
    subgraph r0["sums"]
        a0["15"]
        a1["25"]
        a2["16"]
        a3["0"]
    end
    subgraph r1["after distance 1"]
        b0["15"]
        b1["40"]
        b2["41"]
        b3["16"]
    end
    subgraph r2["after distance 2"]
        c0["15"]
        c1["40"]
        c2["56"]
        c3["56"]
    end
    a0 --> b1
    a1 --> b2
    a2 --> b3
    b0 --> c2
    b1 --> c3
```

In the round with the distance $d$, $p - d$ processes send. With 4 processes that is $3 + 2 = 5$ messages in 2 rounds, against 3
messages in 3 rounds for the chain. For 1024 processes it is 10 rounds against 1023. The library has this operation too:
`MPI_Scan`. It says what comes out, and not how it is done.

Doubling can also be used for the whole array, with each number in the role of a process. That is the algorithm of Hillis and Steele
for a machine with as many processors as numbers. It does about $n \log_2 n$ additions, and so it is of no use with a few workers:
blocks first, and doubling only between the blocks.

### When it does not pay

An addition takes less time than it takes to send the number that is added. If the array starts in process 0 and has to end there,
$2n$ numbers travel and $n$ additions are saved. No number of processes changes that. The program with MPI is of use when the blocks
are with the processes already, because they were made or read there.

Threads do not send anything, but the numbers have to come from the memory. All cores share it, and one core that only adds is
already fast enough to keep it busy. Once the array is larger than the caches, more threads wait for the same memory, and the
speedup stays low however good the algorithm is.

### Integers and doubles

The algorithm groups the additions by blocks, which is only allowed because

```math
(x + y) + z = x + (y + z)
```

For integers of 64 bits that wrap around, this holds always, and every number of workers gives the same bits. For doubles it does
not. With $2^{53}$, 1 and 1, the sum from left to right is $2^{53}$, because $2^{53} + 1$ rounds back to $2^{53}$, twice. If the two
ones meet first, the sum is $2^{53} + 2$. `speedup rounding` runs the algorithm on a million random doubles:

```text
  blocks  results with other bits  largest difference  last result
       1                        0            0.00e+00  -1331.89501627269
       4                   524288            3.41e-11  -1331.89501627265
      16                   917504            6.00e-11  -1331.89501627263
```

Nothing is wrong with any of these. But the result depends on the number of threads, and a test cannot ask for equal bits. That is
why this work sums integers.

## What the laws leave open

- **Memory.** The laws count work, as if reading were free.
- **Work is not all alike.** An addition whose order is free can be done two or four at a time. One that waits for the last result
  cannot.
- **Communication** grows with the workers, and the serial part of Amdahl's law does not.
- **Cores are not all the same.** Some processors have fast and slow cores, and two logical processors can share one core. The 16th
  worker then brings less than the second.
- **Caches grow with the cores.** Each core has some of its own. A problem that does not fit in one of them can fit in four, and the
  speedup can be more than $p$.
- **Heat.** A processor runs faster when only one core is busy, which makes $T_1$ shorter than a fair share.

## Finding data races

A race does not have to show. The wrong program may give the right answer a thousand times, because the threads happened to be in the
right order. **Helgrind** does not look at the answer. It follows every access to the memory and every operation that puts threads in
order, and says when two accesses are not in any order, whatever happened this time.

It has to know these operations, and it knows those of POSIX threads. The library of OpenMP that comes with GCC has its own, made
of atomic instructions and system calls, and Helgrind takes its barriers for nothing. The tests of this work link the program with a
small library that does the same with POSIX threads ([openmp_on_pthreads.c](../parallel-speedup/tests/openmp_on_pthreads.c)). Then no
race is left, and one appears when a barrier is taken out on purpose. A check that has never found anything has not shown that it can.

## Common mistakes

- **Comparing with a slow sequential program.** With the textbook loops as $T_1$, everything looks fast.
- **Taking the parallel program with one worker for the sequential one.** For the prefix sum, two steps with one worker would take
  $2n$ additions, and every speedup would look twice as good.
- **Leaving the copies out of the time** without saying so. Both times are of interest, and they say different things.
- **Counting on a speedup of $p$** for an algorithm that does more work than the loop.
- **Believing one measurement.** Other programs run as well. The median of several runs, and the fastest and slowest of them, say
  how much to believe.
- **Testing a speedup.** It depends on the machine and on what else it does. The results and the counts of the work do not.
- **Two threads that write next to each other.** The places differ, so that it is no race, but they share a line of the cache, which
  then travels between the cores. That is *false sharing*. Here each thread counts in a variable of its own and gives the count away
  at the end.

## Check yourself

1. A program takes 60 s, of which 6 s read a file. What is the most that 10 workers can gain, and what is the most at all?
2. The speedups with 2, 4 and 8 workers are 1.8, 2.9 and 3.9. Work out $e$ for each of them. Is a fixed serial part to blame?
3. Work the prefix sum of `3 1 4 1 5 9` out by hand with 2 threads. How many additions does each of them do?
   `speedup explain --size 6 --workers 2` shows the same for other numbers.
4. Why is the limit of the prefix sum with two processes 1, and with two threads 1.5?
5. How many messages do a chain and the doubling need with 6 processes, and in how many rounds? `speedup join --workers 6` counts
   them.
6. Take the line with `#pragma omp barrier` out of `scan_openmp.c`. How often does the program give a wrong result, and how often
   does Helgrind find the race?

## References

Where each entry was checked is in the [distributed systems references](../../docs/references/distributed-systems.md).

- AMDAHL, G. M. Validity of the single processor approach to achieving large scale computing capabilities. In: AFIPS Spring Joint
  Computer Conference, 1967. The argument behind the law.
- GUSTAFSON, J. L. Reevaluating Amdahl's law. Communications of the ACM, 31(5), 1988. The scaled speedup, in two pages.
- KARP, A. H.; FLATT, H. P. Measuring parallel processor performance. Communications of the ACM, 33(5), 1990. The serial fraction
  from measurements, and how to read it.
- HILLIS, W. D.; STEELE, G. L. Data parallel algorithms. Communications of the ACM, 29(12), 1986. Doubling the distance.
- LADNER, R. E.; FISCHER, M. J. Parallel prefix computation. Journal of the ACM, 27(4), 1980. How few additions a fast prefix sum
  can have.
- SNIR, M. Depth-size trade-offs for parallel prefix computation. Journal of Algorithms, 7(2), 1986. The bound on the additions and
  the longest chain of them.
- BLELLOCH, G. E. Scans as primitive parallel operations. IEEE Transactions on Computers, 38(11), 1989. What prefix sums are good
  for.
- LAM, M. S.; ROTHBERG, E. E.; WOLF, M. E. The cache performance and optimizations of blocked algorithms. In: ASPLOS IV, 1991.
  Tiles, and the sizes for which they do not help.
- GOLDBERG, D. What every computer scientist should know about floating-point arithmetic. ACM Computing Surveys, 23(1), 1991. Why
  the order of the additions matters.
- MESSAGE PASSING INTERFACE FORUM. MPI: a message-passing interface standard, version 4.1. The collective operations.
- OPENMP ARCHITECTURE REVIEW BOARD. OpenMP application programming interface, version 5.2. The directives.
