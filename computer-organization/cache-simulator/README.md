**English** · [Português](README.pt-BR.md)

# Cache memory simulator

A simulator of a main memory and a cache in front of it, whose size, block size, mapping, replacement
policy and write policy are chosen on the command line. It replays traces of memory accesses, such as
the ones RARS records for the RISC-V programs of this repository and for the programs that the
[Tatu compiler](../../compilers/back-end/README.md) generates, counts hits and misses, says why each
miss happened, and shows the lines of every set with their valid bit, dirty bit, tag and policy
counter.

| | |
|---|---|
| Area | [Computer organization](../README.md) |
| Language and tools | Python 3.10 or newer, standard library only; ruff |
| Runs in | `python` |

It is in Python, like the [five-stage pipeline](../pipeline-simulator/README.md) of this area, which imports the
`cachesim` package and sends its memory accesses to two of these caches, one for instructions and one for data.

## What it asks

Build a model of main memory and of a cache whose organisation is a parameter, and use it to replay
recorded program runs:

- main memory, blocks, sets and lines with configurable sizes;
- direct, set-associative and fully associative mapping;
- the replacement policies LRU (the default), FIFO, MRU, LFU and random;
- write-back and write-through;
- the number of accesses, hits and misses, in absolute numbers and in percentages;
- the contents of the cache set by set: valid bit, dirty bit, tag and the counter of the policy;
- access traces read from a file, so that recorded runs can be replayed.

## Contents

| File | What it holds |
|---|---|
| [cachesim/config.py](cachesim/config.py) | `CacheConfig`: the geometry and the policies, and the split of an address into tag, index and offset |
| [cachesim/memory.py](cachesim/memory.py) | `MainMemory`: bytes read and written a block at a time |
| [cachesim/policies.py](cachesim/policies.py) | the five replacement policies and their counters |
| [cachesim/cache.py](cachesim/cache.py) | `Cache`: lookup, fill, eviction, write-back and write-through, statistics and the cause of each miss |
| [cachesim/trace.py](cachesim/trace.py) | reads and writes traces |
| [cachesim/view.py](cachesim/view.py), [cachesim/cli.py](cachesim/cli.py) | the tables and the command line |
| [traces/](traces/README.md) | the trace format, sample traces and the RISC-V programs they were recorded from; a work of its own |
| [tests/](tests/) | unit tests, hand-worked traces, a list-based model for comparison, and the end-to-end runs |
| [demo.sh](demo.sh) | the scripted session of `./run ... demo` |

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run computer-organization/cache-simulator test    # format, lint, unit and end-to-end tests
./run computer-organization/cache-simulator run run traces/snack-drawer.trace
./run computer-organization/cache-simulator demo    # a scripted session, without input
./run computer-organization/cache-simulator shell   # a shell where python -m cachesim runs
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `./run <folder> run` starts
`python -m cachesim` and appends its own arguments, hence the two `run` above; paths are relative to
this folder.

### Natively

In this folder, with Python 3.10 or newer and nothing else installed:

| System | Requirements | Run |
|---|---|---|
| Linux | Python 3.10+ | `python3 -m cachesim run traces/snack-drawer.trace` |
| macOS | Python 3.10+ | `python3 -m cachesim run traces/snack-drawer.trace` |
| Windows | Python 3.10+ | `py -m cachesim run traces/snack-drawer.trace` |

`python3 -m unittest discover -s tests` runs the unit tests; `sh tests/run-tests.sh` runs everything and
also needs ruff. The commands were checked in the container, and the simulator and unit tests also with
Python 3.12 on Windows through `uv run --no-project python`.

### Commands

| Command | What it does |
|---|---|
| `run TRACE` | replays the trace and prints the statistics, the memory traffic and the cache contents |
| `step TRACE` | replays it one access at a time: the fields of the address, the outcome and the set afterwards |
| `compare TRACE` | the hit rate of every policy for every number of ways, for one cache size |
| `explain ADDRESS` | splits an address into tag, index and offset and says where its block may go |

| Option | Meaning | Default |
|---|---|---|
| `--cache-size SIZE` | bytes of data in the cache: `256`, `4KiB` | 1 KiB |
| `--block-size SIZE` | bytes per block, a power of two | 16 |
| `--mapping` | `direct`, `set-associative` or `fully-associative` | set-associative |
| `--ways N` | lines per set of a set-associative cache | 4 |
| `--policy` | `lru`, `fifo`, `mru`, `lfu` or `random` | lru |
| `--write` | `write-back` or `write-through` | write-back |
| `--write-allocate`, `--no-write-allocate` | whether a write miss brings the block in | allocate with write-back only |
| `--memory-size SIZE` | bytes of main memory, a power of two | 4 GiB (32-bit addresses) |
| `--seed N` | seed of the random policy | 1 |
| `--skip-fetches` | replays only the data accesses (`R` and `W`) | off |
| `--sets used\|all\|none` | `run`: which sets to show | used |
| `--flush` | `run`: writes the dirty lines back at the end | off |
| `--miss-penalty`, `--hit-time` | `run`: cycles for the average access time | not shown; 1 |
| `--limit`, `--animate`, `--delay` | `step`: how many accesses, redraw the screen, pause | all; off; Enter |
| `--no-color` | no colours; the `NO_COLOR` variable does the same | colours on a terminal |

### Example

```text
$ python -m cachesim run traces/ping-pong.trace --cache-size 64 --ways 2 --sets all
Cache: 64 B, 16-byte blocks, 2-way set-associative: 2 sets of 2 lines
Policies: LRU replacement, write-back with write-allocate
Address: 32 bits = tag 27 | index 1 | offset 4, in a main memory of 4 GiB
Trace: traces/ping-pong.trace, 16 accesses

Accesses
  access       count  hits  misses  hit rate  miss rate
  fetches (I)      0     0       0         -          -
  reads (R)       16    12       4   75.00 %    25.00 %
  writes (W)       0     0       0         -          -
  total           16    12       4   75.00 %    25.00 %

Misses by cause
  cause       misses     share
  compulsory       4  100.00 %
  capacity         0    0.00 %
  conflict         0    0.00 %

Main memory traffic
  what                 count  bytes
  blocks read              4     64
  blocks written back      0      0
  words written            0      0
  lines evicted            0      -
  dirty lines left         0      -

Cache contents (LRU: age 0 is the line used last; the oldest leaves first)
  set  way  V  D  tag        block       age
    0    0  1  0  0x0000100  0x00002000    1
         1  1  0  0x0000102  0x00002040    0
    1    0  1  0  0x0000100  0x00002010    1
         1  1  0  0x0000102  0x00002050    0
```

With `--mapping direct` the same trace misses all 16 times: the two books are exactly one cache apart.

### Using it from Python

The [pipeline simulator](../pipeline-simulator/README.md), or any other program, can drive the cache directly:

```python
from cachesim import Cache, CacheConfig

cache = Cache(CacheConfig.build(cache_size=256, block_size=16, ways=2, replacement="fifo"))
cache.memory.poke(0x10010000, (42).to_bytes(4, "little"))  # data in memory before the run
result = cache.access("R", 0x10010000, 4)  # or "I", or "W" with data=...
print(result.hit, result.set_index, result.miss_cause, result.data)
# False 0 compulsory b'*\x00\x00\x00'
print(cache.stats.hit_rate)  # 0.0
```

## Concepts

- **The address.** With blocks of $B$ bytes, $S$ sets and $A$ address bits, the low $\log_2 B$ bits are
  the offset inside the block, the next $\log_2 S$ bits are the index of the set, and the remaining
  $A - \log_2 S - \log_2 B$ bits are the tag that a line stores to say which block it holds.
- **Mapping.** A cache of $L$ lines with $W$ ways has $S = L / W$ sets. Direct mapping is $W = 1$: each
  block has one possible line. Fully associative is $W = L$: any line. In between, a block may go to any
  of the $W$ lines of its set.
- **Replacement.** When the set is full, LRU evicts the line used longest ago, FIFO the one that came in
  first, MRU the one used last, LFU the one used least often since it came in, and random any of them.
- **Writes.** Write-back marks the line dirty and writes the block to memory only when it leaves;
  write-through sends every write to memory. Write-allocate brings the block in on a write miss.
- **Misses.** A miss is compulsory when the block was never in the cache, capacity when even a fully
  associative LRU cache of the same size would have lost it, and conflict otherwise.
- **Average access time.** $T = t_{\text{hit}} + m \cdot t_{\text{penalty}}$, where $m$ is the miss rate.

The full explanation is in [cache memory](../notes/cache-memory.md). The
[page replacement simulator](../../operating-systems/page-replacement/README.md) applies the same idea of a policy
by parameter one level down, to the pages of virtual memory, and reads the traces of this one; the
[CPU scheduling simulator](../../operating-systems/cpu-scheduling/README.md) does so to decide which process runs next.

## Tests

`tests/run-tests.sh` runs, in order:

- `ruff format --check` and `ruff check` on every source;
- the unit tests of `tests/test_*.py`, with `python -m unittest`: the configuration and the address
  split, the trace reader, the cache itself, and small traces whose hits, misses, write-backs and miss
  causes were worked out by hand, access by access, in the comments of
  [tests/test_cache.py](tests/test_cache.py) (among them FIFO missing more with four lines than with
  three);
- the comparison with [tests/reference.py](tests/reference.py), a second model that keeps each set as a
  Python list: for every mapping, policy and write policy, a seeded trace of 1500 accesses and the two
  recorded RISC-V traces must give the same hit or miss on every access and the same memory traffic;
- properties of whole runs: hits and misses add up, a larger fully associative LRU cache never misses
  more, and the compulsory misses are the distinct blocks;
- end-to-end runs of the command line, each with a sentence that says what it shows, compared with
  `tests/expected/`, including the errors;
- the demo, which must play to its end.

```sh
./run computer-organization/cache-simulator test
```

A failing comparison names the first access where the two models disagree. `sh tests/run-tests.sh
--record` writes the expected files again after a change that is meant.

## Limitations

- An access must fit in one block; one that crosses the end of a block is refused with an error
  instead of being split in two.
- There is one level of cache, shared by instructions and data; `--skip-fetches` leaves the fetches out,
  but there is no separate instruction cache and no second level.
- Time is modelled only by the average access time; there is no latency per access, no write buffer
  and no prefetching.
- A write in a trace carries no value, so the bytes of the cache and of memory change only when the
  Python interface writes data.
- LFU counts uses since the block came in and breaks ties by LRU; other definitions exist.
- With a policy other than LRU, the conflict misses also include the misses caused by the policy
  itself, since the reference for capacity misses is an LRU cache.

## Beyond the assignment

- Miss causes (compulsory, capacity and conflict) for every run: `python -m cachesim run traces/ping-pong.trace --cache-size 64 --mapping direct`.
- A comparison table of the hit rate of every policy and number of ways for the same trace:
  `python -m cachesim compare traces/matrix-rows.trace --cache-size 256 --skip-fetches`.
- A step mode that shows each access and its set, and on a terminal an animated view of the whole
  cache: `python -m cachesim step traces/snack-drawer.trace --cache-size 64 --ways 2 --animate`
  (Enter steps, `q` quits; `--delay 0.5` plays it by itself).
- An explanation of the address split: `python -m cachesim explain 0x10010044 --ways 2`.
- Main memory holds real bytes: through the Python interface, a write-back cache leaves memory stale
  until the dirty line leaves, which the unit tests check.
- Memory traffic in blocks and bytes, `--flush` at the end of a run, and the average access time
  with `--miss-penalty`.
- Two RISC-V programs that do the same work by rows and by columns, recorded as traces, which show
  spatial locality: 129 misses against 513 in the same 256-byte direct-mapped cache.

## References

- PATTERSON, David A.; HENNESSY, John L. Organização e projeto de computadores. 3. ed. Rio de Janeiro:
  Campus, 2005.
- STALLINGS, William. Arquitetura e organização de computadores. 8. ed. São Paulo: Pearson, 2010.
- HENNESSY, John L.; PATTERSON, David A. Arquitetura de computadores: uma abordagem quantitativa. 5. ed.
  Rio de Janeiro: Elsevier, 2014.

See [computer organization references](../../docs/references/computer-organization.md).
