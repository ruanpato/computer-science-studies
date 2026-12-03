**English** · [Português](cache-memory.pt-BR.md)

# Cache memory

Main memory is large and slow next to the processor; a cache is a small, fast memory that keeps copies
of the blocks used lately, so that most accesses never reach main memory. Where a block may go, which
block leaves when the cache is full and when a write reaches memory decide how often that works. This
note follows those three choices on small traces, worked out by hand.

**Before reading:** binary and hexadecimal numbers, and how a program reads and writes memory, as in
[MIPS assembly and the calling convention](mips-calling-convention.md).
**In this repository:** the [cache simulator](../cache-simulator/README.md), and the
[traces](../cache-simulator/traces/README.md) of RISC-V programs that it replays. What a miss does to the instructions
around it is in [the five-stage pipeline](pipelining.md).

## Locality and the memory hierarchy

Programs do not touch memory at random. They come back to what they used a moment ago (**temporal
locality**: the instructions of a loop, a counter) and they use what lies next to it (**spatial
locality**: the next element of an array). A memory hierarchy builds on both: a few fast levels close
to the processor, each holding a part of the slower and larger level below it.

```mermaid
flowchart LR
    P[processor] <--> C[cache: small, fast]
    C <--> M[main memory: large, slower]
    M <--> D[disk: largest, slowest]
```

Data moves between the cache and memory in **blocks** of $B$ bytes, never one byte at a time: a miss
brings the whole block in, and the neighbours of the byte that was asked for come along, which is what
spatial locality pays for.

## Where a block goes: the address and the mapping

The cache has $L$ **lines**, each holding one block, grouped in $S$ **sets** of $W$ lines (the
**ways**), so $L = S \cdot W$. A block may go to any line of one set, and only of that set. An address
of $A$ bits splits into three fields:

```math
\underbrace{\text{tag}}_{A - \log_2 S - \log_2 B \text{ bits}}
\;\Big|\;
\underbrace{\text{index}}_{\log_2 S \text{ bits}}
\;\Big|\;
\underbrace{\text{offset}}_{\log_2 B \text{ bits}}
```

The offset picks the byte inside the block, the index picks the set, and the tag is stored in the line
to tell which of the many blocks that share the set is there. Each line also keeps a **valid bit** (it
holds a block at all) and, with write-back, a **dirty bit** (its block was changed).

- **Direct mapping** is $W = 1$: $S = L$, and each block has exactly one possible line.
- **Fully associative** is $W = L$: one set, no index bits, and a block may go to any line.
- **$W$-way set-associative** lies in between.

### How an access works

```mermaid
flowchart TD
    A[address] --> F[split into tag, index, offset]
    F --> S[look at the W lines of set index]
    S --> Q{a valid line with this tag?}
    Q -- yes --> H[hit: read or write the line]
    Q -- no --> I{an invalid line in the set?}
    I -- yes --> L[load the block into it]
    I -- no --> V[the policy picks a victim; if dirty, write it back]
    V --> L
    L --> H
```

### Worked example: the split

A cache of 1 KiB with blocks of $B = 32$ bytes and $W = 2$ ways has $L = 1024 / 32 = 32$ lines and
$S = 16$ sets. With 32-bit addresses the offset has $\log_2 32 = 5$ bits, the index $\log_2 16 = 4$ and
the tag $32 - 4 - 5 = 23$. For the address `0x10010044`:

| Field | Bits | Value |
|---|---|---|
| offset | the low 5 | `0x44` mod 32 = 4 |
| index | the next 4 | `0x10010044` >> 5 = `0x800802`, whose low 4 bits are 2 |
| tag | the high 23 | `0x10010044` >> 9 = `0x80080` |

So the byte is at offset 4 of the block `0x10010040`–`0x1001005f`, which may go to either line of set 2.
`python -m cachesim explain 0x10010044 --cache-size 1KiB --block-size 32 --ways 2` prints the same.

### Worked example: direct against two ways

A cache of 64 bytes in blocks of 16 has 4 lines. Take the reads of the addresses `0x00`, `0x04`, `0x10`,
`0x40`, `0x00`, `0x44`, `0x14`, `0x80`, `0x0c`. With blocks of 16 bytes, the block of an address is the
address without its last hexadecimal digit: blocks 0, 0, 1, 4, 0, 4, 1, 8, 0.

| # | block | direct: set = block mod 4 | 2 ways, LRU: set = block mod 2 |
|---|---|---|---|
| 1 | 0 | miss; set 0 holds 0 | miss; set 0: [0] |
| 2 | 0 | hit | hit |
| 3 | 1 | miss; set 1 holds 1 | miss; set 1: [1] |
| 4 | 4 | miss; 4 replaces 0 in set 0 | miss; set 0: [0 4] |
| 5 | 0 | miss; 0 replaces 4 | hit; [4 0] |
| 6 | 4 | miss; 4 replaces 0 | hit; [0 4] |
| 7 | 1 | hit | hit |
| 8 | 8 | miss; 8 replaces 4 | miss; 0 was used longest ago: [4 8] |
| 9 | 0 | miss; 0 replaces 8 | miss; 4 leaves: [8 0] |
| | | **2 hits, 7 misses** | **4 hits, 5 misses** |

Blocks 0 and 4 fight for set 0 of the direct-mapped cache while three of its four lines sit almost
unused. Two ways let them live side by side.

## Which block leaves: replacement policies

In a direct-mapped cache there is no choice. With $W > 1$ ways and a full set, a **replacement policy**
picks the victim:

| Policy | Evicts | Keeps per line |
|---|---|---|
| LRU, least recently used | the line used longest ago | the time of its last use |
| FIFO, first in, first out | the line that came in first | the time it came in |
| MRU, most recently used | the line used last | the time of its last use |
| LFU, least frequently used | the line with the fewest uses since it came in (ties: LRU) | a use count |
| random | any line | nothing |

LRU bets on temporal locality. MRU bets against it, which wins when a loop walks over more data than
the cache holds: the block just used is the one needed furthest in the future.

### Worked example: four policies on one set

A fully associative cache of 2 lines and the blocks 0, 1, 0, 2, 0, 1, 1, 2, 0:

| # | block | LRU | FIFO | MRU | LFU |
|---|---|---|---|---|---|
| 1 | 0 | miss | miss | miss | miss |
| 2 | 1 | miss | miss | miss | miss |
| 3 | 0 | hit | hit | hit | hit (0 has 2 uses) |
| 4 | 2 | miss, evicts 1 | miss, evicts 0 | miss, evicts 0 | miss, evicts 1 (1 use) |
| 5 | 0 | hit | miss, evicts 1 | miss, evicts 2 | hit |
| 6 | 1 | miss, evicts 2 | miss, evicts 2 | hit | miss, evicts 2 |
| 7 | 1 | hit | hit | hit | hit |
| 8 | 2 | miss, evicts 0 | miss, evicts 0 | miss, evicts 1 | miss, evicts 1 (2 uses against 3) |
| 9 | 0 | miss, evicts 1 | miss, evicts 1 | hit | hit |
| | | **3 hits** | **2 hits** | **4 hits** | **4 hits** |

### More lines, more misses: FIFO

It seems obvious that a larger cache never misses more. For LRU it is true: an LRU cache of $n + 1$
lines always holds what one of $n$ lines holds, so a hit in the small one is a hit in the large one.
FIFO has no such property. The blocks 1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5 in a fully associative FIFO cache:

- with 3 lines: 1, 2, 3, 4, 1, 2 and 5 miss; 1 and 2 hit; 3 and 4 miss; 5 hits: **9 misses**;
- with 4 lines: 1, 2, 3 and 4 miss; 1 and 2 hit; then 5, 1, 2, 3, 4 and 5 all miss: **10 misses**.

This is known as Belady's anomaly; the same trace under LRU gives 10 misses with 3 lines and 8 with 4.

## When a write reaches memory: write policies

- **Write-through**: every write goes to the cache and to memory. Memory is always up to date, and
  every write costs memory traffic.
- **Write-back**: a write changes only the line and sets its dirty bit; the block goes to memory when
  the line is evicted (or flushed). Several writes to one block cost one write-back.

On a **write miss**, **write-allocate** brings the block in first and then writes it, and
**no-write-allocate** sends the write to memory and leaves the cache as it was. Write-back usually comes
with write-allocate, and write-through with no-write-allocate.

### Worked example

A direct-mapped cache of 2 lines of 16 bytes (set = block mod 2) and the accesses `W 0x00`, `W 0x04`,
`R 0x10`, `W 0x20`, `R 0x00`, `W 0x14` (blocks 0, 0, 1, 2, 0, 1):

| | write-back, allocate | write-through, no allocate |
|---|---|---|
| `W 0x00` | miss: load 0, dirty | miss: write to memory |
| `W 0x04` | hit, dirty | miss: write to memory |
| `R 0x10` | miss: load 1 into set 1 | miss: load 1 |
| `W 0x20` | miss: 0 is dirty, write it back; load 2, dirty | miss: write to memory |
| `R 0x00` | miss: 2 is dirty, write it back; load 0 | miss: load 0 into the empty set 0 |
| `W 0x14` | hit, 1 dirty | hit: write to memory too |
| hits | 2 | 1 |
| blocks read / written back | 4 / 2 | 2 / 0 |
| words written to memory | 0 | 4 |
| dirty lines at the end | 1 | 0 |

## Measuring a cache

The **hit rate** is hits over accesses and the **miss rate** $m$ is its complement. With the time of a
hit $t_{\text{hit}}$ and the extra time of a miss $t_{\text{penalty}}$, the **average memory access
time** is

$$
T = t_{\text{hit}} + m \cdot t_{\text{penalty}}
$$

Misses come in three kinds, the "three Cs":

- **compulsory**: the first access to a block; no cache of any size avoids it;
- **capacity**: the block was in the cache but the cache is too small for what the program uses;
  counted as the misses that a fully associative LRU cache of the same size would also have;
- **conflict**: the misses left, caused by blocks that share a set while other sets have room.

More ways remove conflict misses, a larger cache removes capacity misses, and larger blocks remove
compulsory misses as long as spatial locality holds.

### Worked example: rows against columns

The [traces](../cache-simulator/traces/README.md) of two RISC-V programs fill a 16 x 16 matrix of words
(1 KiB) and add it up, one by rows and one by columns. Their 524 data accesses in a direct-mapped cache
of 256 bytes with 16-byte blocks:

| Walk | Misses | Compulsory | Capacity | Conflict | $T$ with $t_{\text{hit}} = 1$, $t_{\text{penalty}} = 50$ |
|---|---|---|---|---|---|
| rows | 129 | 65 | 64 | 0 | 13.31 cycles |
| columns | 513 | 65 | 64 | 384 | 49.95 cycles |

By rows, each 16-byte block serves four consecutive words: one miss and three hits. By columns, each
access is 64 bytes after the one before, the 16 words of a column fall into only 4 of the 16 sets, and
each block is gone before the next column comes back for its neighbour.

## In the code

- [cachesim/config.py](../cache-simulator/cachesim/config.py): `CacheConfig.split` computes the three
  fields with shifts and masks, and `block_address` puts them back together.
- [cachesim/cache.py](../cache-simulator/cachesim/cache.py): `Cache.access` follows the flowchart above;
  `_free_way` takes the first invalid line or asks the policy; `_cause` gives each miss its kind, with a
  shadow fully associative LRU cache kept in an `OrderedDict`.
- [cachesim/policies.py](../cache-simulator/cachesim/policies.py): each policy picks its victim from the
  times and counts that the cache keeps in every line.
- [tests/test_cache.py](../cache-simulator/tests/test_cache.py): the worked examples of this note,
  checked access by access.

## Common mistakes

- Taking the index from the high bits of the address. The index comes right above the offset, so that
  consecutive blocks fall into different sets.
- Keeping the tag as long as the address minus the offset. Every index bit is a bit the tag no longer
  needs, since all the blocks of a set agree on it.
- Counting a write-back as part of the write that caused it. It happens later, when the dirty line
  leaves, and it may never happen if the line is never evicted.
- Expecting more ways to always help. With FIFO, a larger cache can miss more; with any policy, more
  ways in a cache of the same size means fewer sets.

## Check yourself

1. A cache of 4 KiB with 64-byte blocks is 4-way set-associative, with 32-bit addresses. How many bits
   do the tag, the index and the offset have? Check with `python -m cachesim explain 0 --cache-size 4KiB
   --block-size 64 --ways 4`.
2. Repeat the four-policy example with 3 lines instead of 2. Which accesses miss now, under each
   policy, and which kind of miss are they? Write the nine reads in a trace file and check with
   `python -m cachesim step <file> --cache-size 48 --mapping fully-associative --policy fifo`.
3. Why does the ping-pong trace (`traces/ping-pong.trace`) miss on every access with
   `--cache-size 64 --mapping direct`, but not with `--ways 2`? Which kind of miss disappears?

## References

- PATTERSON, David A.; HENNESSY, John L. Organização e projeto de computadores. 3. ed. Rio de Janeiro:
  Campus, 2005. The chapter on the memory hierarchy: locality, direct-mapped and set-associative caches,
  write policies and the effect of the cache on performance.
- STALLINGS, William. Arquitetura e organização de computadores. 8. ed. São Paulo: Pearson, 2010. The
  chapter on cache memory: mapping functions, replacement algorithms and write policies, with worked
  address splits.
- HENNESSY, John L.; PATTERSON, David A. Arquitetura de computadores: uma abordagem quantitativa. 5. ed.
  Rio de Janeiro: Elsevier, 2014. The review of the memory hierarchy: the average memory access time
  and the three kinds of misses.
- MONTEIRO, Mario A. Introdução à organização de computadores. 5. ed. Rio de Janeiro: LTC, 2007. The
  memory subsystem and cache memory, in Portuguese.
- TANENBAUM, Andrew S. Organização estruturada de computadores. 5. ed. São Paulo: Pearson Prentice Hall,
  2007. Cache memory as part of the memory of a computer, between the processor and main memory.
