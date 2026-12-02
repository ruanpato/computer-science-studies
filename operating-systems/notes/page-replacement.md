**English** · [Português](page-replacement.pt-BR.md)

# Virtual memory and page replacement

Virtual memory lets a process use addresses without knowing where they are, and lets the memory of all the
processes together be larger than the memory of the machine. The price is that a page may be missing when it
is needed, and that another one has to leave to make room. This note explains paging, what a page fault costs,
the classic ways to choose the page that leaves, and why a process needs only a few of its pages at a time.

**Before reading:** binary and hexadecimal numbers, and what a process is. The note on
[cache memory](../../computer-organization/notes/cache-memory.md) tells the same story one level up, with
blocks in the place of pages.
**In this repository:** the [page replacement simulator](../page-replacement/README.md), which prints every
table of this note.

## Pages and frames

The addresses that a process uses are **virtual**. They are divided into **pages** of the same size, a power
of two such as 4096 bytes, and the physical memory is divided into **frames** of that size. Any page can be in
any frame, and the **page table** of the process says where each one is.

### How an address is translated

With pages of $2^k$ bytes, the $k$ lowest bits of an address are the **offset** inside the page, and the
others are the number of the page. Translation changes the number of the page into the number of a frame and
keeps the offset:

```mermaid
flowchart LR
    V["virtual address<br/>page | offset"] -->|page| T[page table]
    T -->|"present: frame"| P["physical address<br/>frame | offset"]
    V -->|offset| P
    T -->|not present| F[page fault]
```

### Worked example

With pages of 256 bytes, $k = 8$ and the offset has two hexadecimal digits. The address `0x10010140` is in
page `0x100101`, at offset `0x40`. If the page table says that this page is in frame 5, the physical address
is `0x540`. The address `0x10010144`, four bytes ahead, is in the same page and needs no other look at the
table.

## Demand paging

A page does not have to be in memory before somebody uses it. In **demand paging**, the entry of each page in
the table has a bit that says whether the page is present, and using a page that is not causes a **page
fault**:

1. The processor stops the instruction and gives control to the operating system.
2. The system looks for a free frame. If there is none, it chooses a page to leave, and writes it to the disk
   first if it has changed since it came.
3. It reads the missing page from the disk into the frame, while other processes run.
4. It updates the page table and starts the instruction again, which now finds the page.

The first use of each page always faults. What can be avoided are the faults that bring back a page that had
left, and their number depends on how many frames there are and on step 2: the **replacement policy**.

### What a fault costs

If an access to memory takes $t_m$, a fault takes $t_f$, and a fraction $p$ of the references fault, a
reference takes on average

```math
t = (1 - p)\,t_m + p\,t_f
```

With $t_m = 100$ ns and $t_f = 8$ ms, one fault in a thousand references gives
$`t = 0.999 \cdot 100 + 0.001 \cdot 8\,000\,000 = 8099.9`$ ns: the memory looks 81 times slower. Because a disk
is that much slower than memory, a policy that avoids a few faults pays for a lot of thinking.

## Which page leaves

A **reference string** is the list of the pages that a process uses, in order. It is all that a replacement
policy sees. The examples below use this one, with three frames: a cook reads a recipe spread over a cookbook,
on a stand that holds three open pages, and page 1 is the index.

```text
3 1 4 1 2 1 5 1 3 2 5 2
```

The first three faults fill the free frames under every policy. The policies differ from the fifth reference
on.

### First in, first out

**FIFO** throws away the page that has been in memory the longest.

```text
    #  page    0   1   2
    1     3    3   -   -   fault: a free frame
    2     1    3   1   -   fault: a free frame
    3     4    3   1   4   fault: a free frame
    4     1    3   1   4   hit
    5     2    2   1   4   fault: 3 leaves, in memory since reference 1
    6     1    2   1   4   hit
    7     5    2   5   4   fault: 1 leaves, in memory since reference 2
    8     1    2   5   1   fault: 4 leaves, in memory since reference 3
    9     3    3   5   1   fault: 2 leaves, in memory since reference 5
   10     2    3   2   1   fault: 5 leaves, in memory since reference 7
   11     5    3   2   5   fault: 1 leaves, in memory since reference 8
   12     2    3   2   5   hit
```

Nine faults. At 7 it throws away page 1, which the cook had just read and needs again at once: age says
nothing about use.

### The optimal policy

If the future were known, the best page to throw away would be the one whose next use is the farthest. At 5,
page 1 is needed at 6, page 3 at 9, and page 4 never again, so page 4 leaves.

```text
    5     2    3   1   2   fault: 4 leaves, never used again
    6     1    3   1   2   hit
    7     5    3   1   5   fault: 2 leaves, not used again until reference 10
    8     1    3   1   5   hit
    9     3    3   1   5   hit
   10     2    2   1   5   fault: 3 leaves, never used again
   11     5    2   1   5   hit
   12     2    2   1   5   hit
```

Six faults, and no choice of pages has fewer. The idea of the proof is an exchange: take any other way to
choose, and the first moment at which it throws away a page $x$ when $y$ is needed later than $x$. Throwing
away $y$ instead can only postpone the next fault, and from then on it can be made to fault no more than the
original. Changing every such moment gives the optimal policy, and the number of faults never went up.

No operating system can use this policy, because nobody knows the future. It is a ruler: it says how far from
the best a real policy is. The tests of the simulator compare it with a search that tries every page at every
fault.

### Least recently used

**LRU** bets that the near future looks like the near past: it throws away the page that has not been used for
the longest. At 7, page 1 was used at 6, page 2 at 5 and page 4 at 3, so page 4 leaves and the index stays.

```text
    5     2    2   1   4   fault: 3 leaves, last used at reference 1
    6     1    2   1   4   hit
    7     5    2   1   5   fault: 4 leaves, last used at reference 3
    8     1    2   1   5   hit
    9     3    3   1   5   fault: 2 leaves, last used at reference 5
   10     2    3   1   2   fault: 5 leaves, last used at reference 7
   11     5    3   5   2   fault: 1 leaves, last used at reference 8
   12     2    3   5   2   hit
```

Eight faults. LRU is hard to use as it is: something would have to write down the time of every single
reference, which happens in hardware and does not stop for the operating system.

### The clock

What the hardware does offer is one **reference bit** per page, set at every use. The **clock**, or second
chance, puts the frames in a circle with a hand. When a page has to leave, the hand looks at the page it
points to: if the bit is set, it clears the bit and moves on, and if it is clear, that page leaves. A page
that is used between two passages of the hand always has its bit set when the hand arrives.

In the table, `'` is a bit that is set and `>` is the hand:

```text
    4     1   >3'  1'  4'  hit
    5     2    2' >1   4   fault: 3 leaves, not used since the hand last passed
    6     1    2' >1'  4   hit
    7     5   >2'  1   5'  fault: 4 leaves, not used since the hand last passed
    8     1   >2'  1'  5'  hit
    9     3    3' >1   5   fault: 2 leaves, not used since the hand last passed
   10     2    3'  2' >5   fault: 1 leaves, not used since the hand last passed
   11     5    3'  2' >5'  hit
   12     2    3'  2' >5'  hit
```

At 5 all the bits are set, so the hand goes all the way around, clearing them, and page 3 leaves: when
everybody was used, the clock is FIFO. At 7 the hand finds page 1 used, gives it a second chance and stops at
page 4. Seven faults, here even fewer than LRU; on longer strings, the clock usually falls between FIFO and
LRU.

### Cost

With $n$ frames, the simulator finds the page that leaves in $O(n)$ for FIFO, LRU and the optimal policy, by
looking at every frame. A system does better: FIFO needs only a queue, and the clock moves its hand a few
frames at each fault. A reference that is a hit costs nothing to FIFO, one bit to the clock, and an update of
the order to LRU.

## More frames, more faults: Belady's anomaly

It seems obvious that a larger memory never faults more. With FIFO, it can:

```text
1 2 3 4 1 2 5 1 2 3 4 5
```

| # | Page | Three frames | | Four frames | |
|---|---|---|---|---|---|
| 1 | 1 | 1 | fault | 1 | fault |
| 2 | 2 | 1 2 | fault | 1 2 | fault |
| 3 | 3 | 1 2 3 | fault | 1 2 3 | fault |
| 4 | 4 | 2 3 4 | fault | 1 2 3 4 | fault |
| 5 | 1 | 3 4 1 | fault | 1 2 3 4 | hit |
| 6 | 2 | 4 1 2 | fault | 1 2 3 4 | hit |
| 7 | 5 | 1 2 5 | fault | 2 3 4 5 | fault |
| 8 | 1 | 1 2 5 | hit | 3 4 5 1 | fault |
| 9 | 2 | 1 2 5 | hit | 4 5 1 2 | fault |
| 10 | 3 | 2 5 3 | fault | 5 1 2 3 | fault |
| 11 | 4 | 5 3 4 | fault | 1 2 3 4 | fault |
| 12 | 5 | 5 3 4 | hit | 2 3 4 5 | fault |
| | | | **9 faults** | | **10 faults** |

The pages are in the order in which they came, and the first one is the next to leave. The two hits at 5 and 6
look like a gain, but they leave pages 1 and 2 as the oldest ones, and from 7 on every page leaves right
before it is needed.

### Who is safe from it

At 7, the memory with four frames holds 2, 3, 4 and 5, and the one with three holds 1, 2 and 5: the larger
memory does not have everything that the smaller one has. That is what makes the anomaly possible.

Under LRU it cannot happen. A memory of $n$ frames holds the $n$ different pages that were used last, and one
of $n + 1$ frames holds these and one more. Whatever is a hit in the smaller is a hit in the larger. The
optimal policy has the same property when its ties are decided in the same way for every size. These are
called **stack algorithms**, because the memory of each size is a part of the next one, like a stack of plates
seen from the top. The clock looks like LRU but is not one of them: on this string it also has 9 faults with
three frames and 10 with four.

## Locality and the working set

A loop uses the same pages again and again; a function works on its own data before it returns. At each moment
a process uses only a few of its pages, its **locality**, and from time to time it moves to others. So the
fault rate falls fast while the frames are fewer than the locality, and slowly after that. This is the plot of
the simulator for a process that uses 4 neighbouring pages out of 60 at a time:

```text
 60.0 % |
        |   *
 54.0 % |
        |
 48.0 % |
        |
 42.0 % |   O
        |       *
 36.0 % |       L
        |
 30.0 % |
        |
 24.0 % |       O   F
        |           C
 18.0 % |           L   F
        |           O   C   *   F
 12.0 % |               *   *   *   *   *   *   *   *   *   *   F
        |                       O   O   O   O   O   O       C   *   *
  6.0 % |                                               O   O   O   O
        |
  0.0 % |
        +------------------------------------------------------------
   frames   2   3   4   5   6   7   8   9  10  11  12  13  14  15  16
```

Denning called **working set** the pages that a process used in its last $\tau$ references, $W(t, \tau)$. If
they are in memory, the process runs almost without faults; if they do not fit, it spends its time bringing
back pages that it has just lost, and when that happens to all the processes the machine works a lot and
advances nothing: **thrashing**. The answer is not a better replacement policy but fewer processes at a time,
until the working sets of those that stay fit in memory.

### Worked example

The pages 1, 2, 3, 3, 3, 1, 2, with $\tau = 3$:

| Reference | Page | Last three references | Working set | Size | |
|---|---|---|---|---|---|
| 1 | 1 | 1 | 1 | 1 | fault |
| 2 | 2 | 1 2 | 1 2 | 2 | fault |
| 3 | 3 | 1 2 3 | 1 2 3 | 3 | fault |
| 4 | 3 | 2 3 3 | 2 3 | 2 | hit |
| 5 | 3 | 3 3 3 | 3 | 1 | hit |
| 6 | 1 | 3 3 1 | 1 3 | 2 | fault |
| 7 | 2 | 3 1 2 | 1 2 3 | 3 | fault |

While the process repeats page 3, it gives back two frames that another process can use, and it takes them
again when it needs them. The price of a short window is in references 6 and 7: the pages had left, and fault.

## In the code

[memory.c](../page-replacement/memory.c) has one loop for all the policies. Each frame remembers when its page
came, when it was used last and its reference bit, and a policy is a row of the table `policies` with a
function that chooses a frame. They are one comparison apart:

```c
// fifo                                                 the smallest goes
if (memory->frames[i].loaded < memory->frames[victim].loaded)
// lru                                                  the smallest goes
if (memory->frames[i].used < memory->frames[victim].used)
// optimal                                              the largest goes
if (next_use(memory, i) > next_use(memory, victim))
```

The optimal policy knows the future because the program reads the string once from the end to the beginning,
and writes down at each reference where the next one to the same page is. The working set is in
`follow_working_set`: at each reference one page may enter the window, and at most one leaves it.

## Common mistakes

- **Counting only the replacements.** The faults that fill the free frames count too. With 12 references to 5
  pages, no policy has fewer than 5 faults.
- **Giving FIFO the hits.** A hit does not change the order of FIFO. If it did, it would be LRU.
- **Believing that the optimal policy looks at how often a page will be used.** It looks only at the next use.
- **Clearing the bits of all the pages in the clock.** The hand clears only the bits it passes, and starts at
  the next fault from where it stopped.
- **Comparing two versions of the clock without asking for the details.** Some start a page with the bit
  clear, and the numbers of faults change.

## Check yourself

1. How many faults does LRU have with the string of Belady's anomaly and three frames? And with four? Check
   with `./run operating-systems/page-replacement run table strings/belady.txt`.
2. Five pages are used in a circle, over and over, with four frames. How many references fault under LRU?
   Which page does the optimal policy throw away at each fault?
3. With one frame, why do all the policies have the same number of faults?
4. With pages of 4096 bytes, in which page is the address `0x10010140`, and at what offset?
5. Find a reference string of your own in which FIFO has fewer faults than LRU. (A loop helps.)

## References

The ISBNs and DOIs, and where each entry was checked, are in the
[operating systems references](../../docs/references/operating-systems.md).

- SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. Fundamentos de sistemas operacionais. 8. ed. LTC, 2010. For
  demand paging, the replacement policies and thrashing.
- TANENBAUM, A. S. Sistemas operacionais modernos. 3. ed. Prentice-Hall do Brasil, 2010. For page tables, the
  policies and the working set.
- OLIVEIRA, R. S.; CARISSIMI, A. S.; TOSCANI, S. S. Sistemas operacionais. 4. ed. Bookman, 2010. For the same
  topics, in a book written in Portuguese.
- BELADY, L. A. A study of replacement algorithms for a virtual-storage computer. IBM Systems Journal, 5(2),
  78–101, 1966. For the optimal policy.
- BELADY, L. A.; NELSON, R. A.; SHEDLER, G. S. An anomaly in space-time characteristics of certain programs
  running in a paging machine. Communications of the ACM, 12(6), 349–353, 1969. For the anomaly.
- MATTSON, R. L.; GECSEI, J.; SLUTZ, D. R.; TRAIGER, I. L. Evaluation techniques for storage hierarchies. IBM
  Systems Journal, 9(2), 78–117, 1970. For the stack algorithms.
- DENNING, P. J. The working set model for program behavior. Communications of the ACM, 11(5), 323–333, 1968.
  For the working set.
