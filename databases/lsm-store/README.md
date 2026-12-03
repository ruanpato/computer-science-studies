**English** · [Português](README.pt-BR.md)

# Key-value store on an LSM-tree

A store of keys and values in C that never changes a file in its middle. Changes go to a log and to a sorted table in memory,
which becomes a sorted file when it is large enough, and the sorted files are merged from time to time. It survives a crash at
any point, and counts its pages like the [DBMS simulator](../dbms-simulator/README.md) does, so that the two ways to keep an
index can be compared by what they cost.

| | |
|---|---|
| Area | [Databases](../README.md) |
| Language and tools | C11, GCC, Make, AddressSanitizer, UBSan, Valgrind and clang-format; Python 3 for two of the tests |
| Runs in | `c-cpp` |

It is in C because the simulator is: the two share the header of a page, its checksum and the program that measures the B+ tree,
and a page means the same thing in both.

## What it asks

A key-value store on a log-structured merge tree:

- a sorted table in memory that takes insertions, lookups and deletions, where a deletion leaves a tombstone;
- files that never change, written from that table in the order of the keys, each one with a sparse index;
- a write-ahead log, so that a crash loses nothing that was written;
- compaction: files that are merged into one, without the values that were overwritten and the keys that were deleted;
- a Bloom filter for each file, so that a key that is not there costs almost nothing;
- the pages that it writes and reads, next to those of the B+ tree of the simulator, and when each structure is better.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run databases/lsm-store test     # build it and run the tests
./run databases/lsm-store run      # open the program
./run databases/lsm-store demo     # play a scripted session, without input
./run databases/lsm-store shell    # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `run` keeps the store in `build/store`, or in the folder that it
receives; `run --help` has the options. In `shell`, `make costs` measures everything in the section about costs, in less than a
minute.

### Natively

In this folder:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` and `make`; `python3`, `valgrind` and `clang-format` for the tests | `make && build/lsm my-store`, `make test`, `make costs`, `sh demo.sh` |
| macOS | the Xcode Command Line Tools (`xcode-select --install`) | the same; the tests skip Valgrind and clang-format when they are not there |
| Windows | WSL, with the Linux requirements | the same |

These commands were checked on Linux, inside the container, and not on macOS or in WSL.

### Example

```text
$ ./run databases/lsm-store run
A new store in build/store. Type .help for help and .quit to leave.
lsm> put capybara asleep in the fountain
pages written: 1 (1 log, 0 flush, 0 merges, 0 manifest)
lsm> put boto pink, as usual
pages written: 1 (1 log, 0 flush, 0 merges, 0 manifest)
lsm> .fill 5000
5000 sightings were written.
pages written: 168 (88 log, 40 flush, 37 merges, 3 manifest)
The memtable went to a sorted file 2 times.
1 merge read 34 pages.
Dropped on the way: 17 old values and 0 tombstones.
lsm> delete boto
pages written: 1 (1 log, 0 flush, 0 merges, 0 manifest)
lsm> .trace capybara
place       level  pages read  answer
memtable        -           0  it is not there
000006.run      1           1  found
asleep in the fountain
pages read: 1, files that a filter refused: 0
lsm> .trace boto-constrictor
place       level  pages read  answer
memtable        -           0  it is not there
000006.run      1           0  the filter says no
There is no such key.
pages read: 0, files that a filter refused: 1
```

### The commands

| Command | What it does |
|---|---|
| `put KEY VALUE`, `get KEY`, `delete KEY` | write, look up and delete. The value goes to the end of the line |
| `scan [FROM [TO]]`, `count [FROM [TO]]` | the keys in order, from `FROM` to the one before `TO`, or how many they are |
| `.trace KEY` | where a lookup looks, and what each place answers |
| `.files`, `.run FILE [PAGE]` | the memtable, the log and the files of each level; the index or the entries of one file |
| `.costs` | what was read and written since the store was opened, and the write and space amplification |
| `.flush`, `.compact` | send the memtable to a file now; merge everything into one file |
| `.check` | read every file and check it |
| `.fill COUNT` | write that many sightings of animals that nobody saw |
| `.crash` | stop the program at once, without closing the store |

A key with spaces goes between single quotes, and a quote inside of them is written twice: `'boto''s hat'`. A key has from 1
byte to a quarter of a page, and a value up to 16 MiB.

A store keeps the settings that it was created with: `--page-size` (4096), `--memtable` (65,536 bytes), `--policy` (`leveling`
or `tiering`), `--fan-out` (4) and `--bits-per-key` (10, or 0 for no filter). `--no-sync` does not wait for the disk; it is for
tests and for filling a store, because a power cut may then damage it.

## How it works

```mermaid
flowchart TB
    C["put, delete"] -->|"first, append and sync"| L["log"]
    C -->|"then, insert"| M["memtable, sorted, in memory"]
    M -->|"flush, when it is large enough"| A["level 1: sorted files"]
    A -->|"merge, when the level has too much"| B["level 2: sorted files, larger"]
    B -->|"merge"| D["level 3 ..."]
    G["get"] -.->|"from the newest to the oldest"| M -.-> A -.-> B -.-> D
```

1. **A change** goes to the end of the log, the disk says that it has it, and only then the memtable and the caller know. A
   group of changes is one record of the log: all of them happen, or none does.
2. **The memtable** is a skip list. When its entries take more than 64 KiB, they go to a new sorted file, in order, and a new
   log takes the place of the old one.
3. **A lookup** asks the memtable and then the files, from the newest to the oldest, and stops at the first one that knows the
   key. A file whose first and last keys are not around it, or whose Bloom filter says no, costs nothing. The others cost one
   page, because the first key of every page is in memory.
4. **A deletion** writes a tombstone. An older file may still have the key, and the tombstone hides it.
5. **A merge** reads some files that are next to each other in age and writes one. For each key, the newest entry stays. The
   policy says when: with `leveling` a level has one file, and what arrives is merged with it; with `tiering` a level has up to
   as many files as the fan-out, and they become one file of the next level. A file that is alone and too large for its level
   goes down without being written again.
6. **A range** reads all the files at the same time through one iterator, which gives the smallest key among them, once, with
   the value of the newest source that has it.

### When a tombstone can go

A tombstone is dropped by a merge, or by a flush, when no file that is older than the result can have its key: the key is
outside of the file, or the filter says no, and that answer is never wrong. Dropping it before is a bug that waits: the next
lookup goes past the place where the tombstone was and finds the old value. `store_test` has that case. A boto is in a file of
level 2, its tombstone is merged above it, and a switch that only the test uses drops the tombstone too early: the boto comes
back.

## Crashes

The files of a store are those that the manifest lists, and nothing else. A flush or a merge

1. writes the new files and syncs each one;
2. syncs the folder, so that their names are there;
3. writes `manifest.new`, syncs it, renames it to `manifest` and syncs the folder;
4. removes the files that are not used any more.

A crash before the rename leaves the old store, and one after it leaves the new one. What a crash leaves that is not in the
manifest is removed when the store opens. The log is not changed until the manifest has a file with everything that is in it.

**What `fsync` gives.** When it returns without an error, the bytes of the file and its size have left the cache of the system,
and the one of the disk too, if the disk obeys. It says nothing about the name of the file: that is in the folder, which has an
`fsync` of its own. When it returns an error, nobody knows what is on the disk, so the store refuses changes until it is opened
again.

**What the test does.** The store does everything to its folder through steps, such as append, sync and rename. `crash_test`
writes them down while a store works, and then builds the folder that a power cut could leave at each point between two steps.
What was synced is there. What was not is there, or is missing, or is cut, or is garbage, and each name that was not synced may
be there or not, in many combinations. Each of these folders has to open, with every change that was promised, and with the one
that was being made whole or absent. A write of the log is cut at each of its bytes, with the rest missing and with garbage in
its place. The test also breaks seven of the rules above, one at a time, for example by removing the merged files before the
manifest, and has to see something lost each time.

**What it does not prove.**

- The folders come from a model, the one at the top of `src/disk.h`. A file system or a disk that promises less than it would
  lose data, and the test would not know. No machine was turned off: programs were killed, which tests the order of the steps,
  but not `fsync`.
- The model never damages what was synced. A disk that stops in the middle of a block can damage the end of the record before
  the last one, which is in the same block. The store would then say that the log is damaged, or drop that record too.
- The end of the log after a crash is a guess. A last record that is wrong is taken for one that was being written. If the store
  was closed before, the log has a record that says so, and the same damage is an error.

## The files

A store is a folder with `manifest`, one log, the sorted files and `lock`, an empty file that stops a second program from
opening it. Every number is a little-endian unsigned integer, here `u8` to `u64`. A CRC-32 is the one of zlib and PNG.

### An entry

| Offset | Type | Field |
|---:|---|---|
| 0 | `u16` | length of the key |
| 2 | `u32` | length of the value, or `0xFFFFFFFF` for a tombstone |
| 6 | | the key, and then the value |

Keys are compared byte by byte, and one that is the beginning of another comes before it.

### The log, such as `000005.log`

It starts with 20 bytes: the letters `LSMWRLOG`, the version 1 as a `u32`, the number of the log as a `u32`, and the CRC-32 of
these 16 bytes. Then come the records:

| Offset | Type | Field |
|---:|---|---|
| 0 | `u32` | CRC-32 of the number of the log (`u32`), the offset of the record in the file (`u64`), and the bytes from 4 to its end |
| 4 | `u32` | length of what comes next |
| 8 | `u32` | number of changes; 0 in the record that closes the log |
| 12 | | the changes, as entries |

The number and the offset are in the checksum so that bytes of another log, or a value with a log inside, are not taken for a
record.

### A sorted file, such as `000006.run`

It is an array of pages with the header of 16 bytes that [every page of the simulator](../dbms-simulator/README.md#every-page)
has: CRC-32, number of the page, type, a byte that is 0 here, count and link.

| Pages | Type | From byte 16 on |
|---|---:|---|
| the first ones | 7 | entries, one after the other; the count is how many. An entry does not cross pages. One that does not fit is alone in its page, and the link is the page where it continues |
| between them | 8 | more bytes of a long entry; the count is how many, and the link is the next page, or 0 |
| then | 9 | the sparse index: for each page of type 7, its number (`u32`), and the length (`u16`) and the bytes of its first key; the count is how many of them |
| then | 10 | the Bloom filter; the count is how many bytes of it |
| the last one | 11 | the footer |

| Offset in the footer | Type | Field |
|---:|---|---|
| 16 | 8 bytes | `LSMSORTD` |
| 24 | `u8` | version of the format: 1 |
| 25 | `u8` | hash functions of the filter, or 0 without one |
| 26 | `u16` | page size |
| 28 | `u32`, `u32`, `u32` | pages of types 7 and 8; of the index; of the filter |
| 40 | `u64`, `u64` | entries; how many of them are tombstones |
| 56 | `u64` | bits of the filter |
| 64 | `u64` | bytes of the entries |
| 72 | `u32` | number of the file |
| 76 | `u16` | length of the last key |
| 78 | | the last key |

The filter has the
[format of the randomised algorithms](../../probability-and-statistics/randomised-algorithms/README.md#the-format-of-the-filter),
with the bits per key of the store times the number of entries as its size, and tombstones are keys like the others.

### The manifest

A text, which is replaced and never changed. The checksum is the CRC-32 of the lines before it, `next` is the number of the next
file, and the sorted files go from the newest to the oldest:

```text
lsm-store 1
page-size 4096
memtable 65536
policy leveling
fan-out 4
bits-per-key 10
next 7
log 5
run 6 level 1 pages 37
checksum 9509a29a
```

### What is checked

Each page has to have the right checksum, the right number and a type that can be where it is, and each length has to stay
inside of its page. What is wrong becomes a sentence with the place, such as
`park/000073.run is damaged: page 2: its checksum is wrong` or
`park/000005.log is damaged: byte 1204: the record is wrong, and there are right ones after it`. `.check` also looks at what is
between the pages: the order of the keys, the index, the counts of the footer, and that the filter has every key.

## What it costs

`make costs` counts pages, so the numbers are the same on every machine. The first two tables have the B+ tree of the simulator
next to the store, with the same rows in the same order: an id of 8 bytes and a text of 70, in pages of 4096 bytes.

### What a page means in each one

| | The simulator | The store |
|---|---|---|
| Read | a page that is not in the cache, which starts empty in every statement | a page of entries. The indexes and the filters are read when the store opens, stay in memory and are not counted |
| Memory | a cache of 16 pages, 64 KiB | a memtable of 64 KiB, and the indexes and filters: the last column of the first table |
| Written | whole pages of the table and of the index, and the headers of the files | whole pages of the sorted files, the manifest, and the pages of the log that a record touches, even by a few bytes |
| After a crash | the files may disagree: there is no log | every change is there |

### One row

Pages read to find one row, on average, after the rows were inserted in a mixed order:

| Rows | Files | Index, one row | Store, one row | Store, no row | Store, KiB in memory |
|---:|---:|---:|---:|---:|---:|
| 100 | 0 | 2.00 | 0.00 | 0.00 | 0.0 |
| 1,000 | 1 | 3.01 | 1.00 | 0.01 | 1.5 |
| 10,000 | 2 | 3.02 | 1.00 | 0.02 | 15.1 |
| 100,000 | 3 | 4.01 | 1.01 | 0.03 | 150.6 |

The store reads less here, and the reason is memory: its sparse indexes and filters take 150.6 KiB for 100,000 rows, and they
grow with the data. The index starts from an empty cache and reads its root every time. With its inner pages in memory, it would
read two pages, the leaf and the one of the row.

Pages written for each row. In the first three columns 1,000 rows come in each change, and in the others each row is a change
alone, with the pages read counted too:

| Rows | Index, 1,000 rows | Store, 1,000 rows | of them, the log | Index, one row | Store, one row | of them, the log |
|---:|---:|---:|---:|---:|---:|---:|
| 100 | 0.060 | 0.040 | 0.030 | 6.07 | 1.03 | 1.02 |
| 1,000 | 0.029 | 0.047 | 0.021 | 7.06 | 1.04 | 1.02 |
| 10,000 | 0.681 | 0.100 | 0.021 | 7.03 | 1.17 | 1.02 |
| 100,000 | 0.987 | 0.151 | 0.021 | 8.02 | 1.28 | 1.02 |

- With 1,000 rows, the **index writes less**: all its pages fit in the cache, each one is written once, and the store writes
  every row twice, to the log and to a file.
- With 100,000, each row goes to a leaf that is somewhere else, and the index writes almost a page for each row. The store
  writes 0.151, because a page of a sorted file has 48 rows and is written a few times in its life.
- With one row in each change the log costs a page each time, almost empty. That is the price of the promise that the change is
  on the disk, which the simulator does not make.

### Ranges

Pages read by a range of ids, in 20,000 rows that came in a mixed order. The store has 2 files to read together:

| Rows found | Full scan | Index, mixed rows | Index, ordered rows | Store |
|---:|---:|---:|---:|---:|
| 2 | 426 | 4 | 3 | 2 |
| 20 | 426 | 22 | 3 | 2 |
| 100 | 426 | 103 | 5 | 4 |
| 200 | 426 | 203 | 9 | 6 |
| 400 | 426 | 405 | 14 | 11 |
| 1,000 | 426 | 1,009 | 30 | 23 |
| 2,000 | 426 | 2,015 | 60 | 43 |
| 5,000 | 426 | 5,034 | 143 | 107 |
| 10,000 | 426 | 10,066 | 284 | 210 |
| 20,000 | 426 | 20,129 | 563 | 418 |

The store keeps the rows themselves in the order of the keys, as a clustered index does, so the fair comparison is with the
column of the ordered rows. The index of the simulator also reads its leaves, which the store does not have. For a short range
the store reads a page of each file, and the filters do not help, because they know keys and not ranges.

### The two policies and the fan-out

20,000 rows and then 200,000 changes of random rows, 100 at a time. The **write amplification** is the bytes written for each
byte of the changes, with the log, the flushes, the merges and the manifest. The **space amplification** is the bytes of the
files for each byte that is alive. This one, the files and the reads are means of the last half of the changes:

| Policy | Fan-out | Write amplification | Files | One row | No row | 100 rows in order | Space amplification |
|---|---:|---:|---:|---:|---:|---:|---:|
| leveling | 2 | 5.29 | 3.6 | 0.99 | 0.02 | 7.0 | 1.78 |
| leveling | 4 | 6.71 | 2.5 | 0.99 | 0.02 | 5.4 | 1.42 |
| leveling | 6 | 8.78 | 1.9 | 0.98 | 0.02 | 4.2 | 1.19 |
| leveling | 8 | 9.02 | 1.9 | 0.98 | 0.01 | 4.3 | 1.23 |
| leveling | 10 | 9.63 | 1.9 | 0.98 | 0.01 | 4.5 | 1.28 |
| tiering | 2 | 7.38 | 4.6 | 0.99 | 0.04 | 9.6 | 2.52 |
| tiering | 4 | 4.53 | 7.1 | 1.00 | 0.05 | 14.1 | 3.51 |
| tiering | 6 | 3.92 | 7.9 | 1.00 | 0.06 | 14.7 | 3.41 |
| tiering | 8 | 3.56 | 10.0 | 1.00 | 0.08 | 17.9 | 3.99 |
| tiering | 10 | 3.37 | 10.8 | 1.01 | 0.08 | 17.7 | 3.52 |

The line that goes up is `leveling`, and the one that goes down is `tiering`:

```mermaid
xychart-beta
    title "Write amplification"
    x-axis "fan-out" [2, 4, 6, 8, 10]
    y-axis "bytes written for each byte of the changes" 0 --> 10
    line [5.29, 6.71, 8.78, 9.02, 9.63]
    line [7.38, 4.53, 3.92, 3.56, 3.37]
```

`leveling` pays in writes to have few files, so ranges are short and little space is lost. `tiering` writes less and has more
files, with more old values in them. The fan-out moves each one further in its direction. With the filters, a lookup of one key
costs about one page in all of them.

### The filters

Lookups of 49,999 keys that no row has, in a store of 50,000 rows in 5 files (`tiering`, fan-out 4). A mistake is a filter that
says "perhaps" about a key that its file does not have, and the expected share of them is $`\left(1 - e^{-kn/m}\right)^k`$ for
$k$ hash functions, $m$ bits and $n$ keys:

| Bits for each key | Hash functions | Expected mistakes | Measured mistakes | Pages read | Filters, KiB |
|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 100.000% | 100.000% | 4.997 | 0.0 |
| 2 | 1 | 39.347% | 39.297% | 1.964 | 12.2 |
| 4 | 3 | 14.689% | 14.754% | 0.737 | 24.4 |
| 6 | 4 | 5.606% | 5.641% | 0.282 | 36.6 |
| 8 | 6 | 2.158% | 2.183% | 0.109 | 48.8 |
| 10 | 7 | 0.819% | 0.816% | 0.041 | 61.0 |
| 12 | 8 | 0.314% | 0.319% | 0.016 | 73.2 |
| 16 | 11 | 0.046% | 0.050% | 0.003 | 97.7 |

## B+ tree or LSM-tree

| | B+ tree | LSM-tree |
|---|---|---|
| A change | goes to the page where the key belongs, wherever it is | goes to the end of a log, and later to new files, written from beginning to end |
| What it costs to write | up to a page for each row, when the rows come in a mixed order and the index is larger than the cache | each byte a few times: 3.4 to 9.6 in the table above |
| One key | one way down, always the same | the files from the newest to the oldest; filters and indexes in memory make it about one page |
| A key that is not there | the same as one that is | almost nothing, with filters; a page of each file without them |
| A range | one way down and then the leaves, in order | all the files together |
| Space | pages that are half to two thirds full after splits | full pages, but with old values and tombstones until a merge |
| When the work happens | in each change | in bursts: the change that fills the memtable waits for the flush and the merges |
| Deletion | the key goes away | one entry more, until a merge reaches the oldest file that may have the key |

An LSM-tree is worth it when there are many more writes than reads, when the keys arrive in a mixed order, and when the index
does not fit in memory. A B+ tree is worth it when reads and ranges come first, when changes are few or in order, when
everything fits in the cache, or when each change has to take the same time.

## Concepts

- **Log-structured merge tree.** Changes are collected in memory and reach the disk sorted, in large pieces. The price is paid
  later, in merges, and by lookups, which have more than one place to look.
- **Skip list.** A sorted linked list with links that jump over nodes, chosen by chance. Searching and inserting take
  $O(\log n)$ steps on average, in any order of insertion, and reading it in order is following the lowest links.
- **Sparse index.** One key for each page is enough when the entries are in order.
- **Write-ahead log.** The change is on the disk, in a place that is cheap to write, before it is anywhere else.
- **Three amplifications.** What is written, read and stored for each byte that the caller wrote, asked for or still has. A
  structure can be good at two of them at the expense of the third.

The full explanation, with examples to follow by hand, is in
[log-structured merge trees](../notes/log-structured-merge-trees.md).

### The source files

| File | What it has |
|---|---|
| [lsm.c](lsm.c), [src/output.c](src/output.c) | the program: options, commands and tables |
| [src/store.c](src/store.c) | the store: opening, changes, lookups, flushes, and which files to merge |
| [src/memtable.c](src/memtable.c), [src/log.c](src/log.c), [src/run.c](src/run.c), [src/bloom.c](src/bloom.c) | the skip list, the log, a sorted file and its filter |
| [src/merge.c](src/merge.c) | the iterator over many sources, for ranges and merges |
| [src/manifest.c](src/manifest.c), [src/disk.c](src/disk.c) | which files the store has, and each step that changes the folder |
| [lsm_costs.c](lsm_costs.c) | the measurement |

The header of each part says what it promises. The checksum, the header of a page and the errors are the files
[page.c](../dbms-simulator/src/page.c) and [error.c](../dbms-simulator/src/error.c) of the simulator.

## Tests

`make test` builds the test programs with AddressSanitizer and UBSan and runs them. Each line says what it demonstrates, and a
failed check prints its file, its line and the condition that was false. The random tests have fixed seeds and do not depend on
the clock.

- `parts_test`: the skip list against a sorted array; the Bloom filter against the example that the randomised algorithms give
  to other programs, with no key of its own refused, and with the predicted share of mistakes.
- `files_test`: sorted files of many sizes, with entries around the limit of a page, and the log, cut at each length and with
  garbage in the place of its end.
- `store_test`: thousands of random changes, lookups, ranges, flushes, merges and reopenings, in stores with different settings,
  against a map in memory; the tombstone that goes too early; and how many times a byte may be written.
- `crash_test`: the crashes described [above](#crashes), a disk that fails at each step, and 40 programs killed at work.
- `damage_test`: each byte of each file changed, one at a time. The store either gives an error that names the file or still
  gives only right answers. Pages with wrong content and a right checksum must not crash the program.
- `format_test.py`: a second reader of the files, in Python, written from the description above, which compares the filters with
  those of `randomised/bloom.py`, bit by bit.
- `readme_test.py`: every row of the tables of this page is measured again and has to be equal.
- `tests/sessions/`: recorded sessions, with the ordinary program, with the checked one and under Valgrind.

```sh
./run databases/lsm-store test
```

`sh tests/run-tests.sh --record` writes the expected sessions again from what the program prints now.

## Limitations

- One program at a time, with one thread. There are no snapshots: a range cannot change the store while it reads.
- Flushes and merges happen inside the change that asks for them, which waits. A real system does them in other threads.
- A merge writes whole files, so for a moment the store takes up to twice its space. There is no limit to the size of a file.
- With each change alone, a log that is synced each time is slow on a real disk: `.fill` writes 100 sightings together.
- Damage in the last record of a log that was not closed looks like a crash, and that record is dropped with a message. A log
  that was cut exactly between two records looks complete.
- The settings of a store cannot change after it is created. Neither the log nor the files are compressed.
- The checksum notices accidents, and not somebody who changes a page and writes the checksum again.
- On macOS, `fsync` may leave the data in the cache of the disk, and the program does not ask for more than it.

## Beyond the assignment

- **A shell that shows the inside**: `.trace KEY` follows a lookup file by file, `.files` and `.run 6 0` show the levels and the
  pages, and `.crash` stops the program in the middle of its work.
- **Range scans with a merging iterator**: `scan boto caiman`.
- **Two policies**, `--policy tiering` and `--policy leveling`, with any fan-out.
- **Write, read and space amplification measured**, with bars in the terminal: `make costs`. `.costs` has those of the open
  store.
- **A model of power cuts**, which tries thousands of folders that a crash could leave, and shows that it notices when a rule is
  broken.

## References

- O'NEIL, P.; CHENG, E.; GAWLICK, D.; O'NEIL, E. The log-structured merge-tree (LSM-tree). Acta Informatica, 33(4), 1996.
- LUO, C.; CAREY, M. J. LSM-based storage techniques: a survey. The VLDB Journal, 29(1), 2020.
- CHANG, F. et al. Bigtable: a distributed storage system for structured data. ACM Transactions on Computer Systems, 26(2),
  2008.
- DAYAN, N.; ATHANASSOULIS, M.; IDREOS, S. Monkey: optimal navigable key-value store. SIGMOD, 2017.
- PUGH, W. Skip lists: a probabilistic alternative to balanced trees. Communications of the ACM, 33(6), 1990.
- BLOOM, B. H. Space/time trade-offs in hash coding with allowable errors. Communications of the ACM, 13(7), 1970.
- COMER, D. The ubiquitous B-tree. ACM Computing Surveys, 11(2), 1979.
- LINUX MAN-PAGES. fsync(2), version 6.19.

Where and when each entry was checked is in the [databases references](../../docs/references/databases.md), and, for the filter,
in the [references of probability and statistics](../../docs/references/probability-and-statistics.md).
