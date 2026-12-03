**English** · [Português](log-structured-merge-trees.pt-BR.md)

# Log-structured merge trees

A B+ tree keeps each key in its place, and each change has to reach that place. A log-structured merge tree, or LSM-tree, does
the opposite: it writes changes wherever it is cheap to write them, and puts them in order later, many at a time. This text
shows how the pieces fit, what each one costs, and when each of the two structures is the better index.

**Before reading:** what a page is and how a B+ tree works, in [pages and indexes](pages-and-indexes.md), and what a Bloom
filter answers, in [randomised algorithms](../../probability-and-statistics/notes/randomised-algorithms.md).
**In this repository:** the [key-value store](../lsm-store/README.md), and the [DBMS simulator](../dbms-simulator/README.md),
whose B+ tree it is compared with.

## Writing in place, or writing later

A row of 84 bytes is in a page of 4096. To insert it in a B+ tree that is larger than the memory, the system reads the leaf
where the key belongs, changes 84 bytes of it, and writes 4096 back: 48 bytes for each byte of the row. If the next row belongs
to the same leaf, the two share the write. When the keys come in a mixed order they almost never do.

An LSM-tree **waits**. The changes stay in a sorted table in memory until there are enough of them to fill many pages, and then
all those pages are written at once, each one full of new rows. The order between this piece and the older ones is made later,
by **merging** sorted files, which reads and writes them from beginning to end.

### Worked example

100,000 rows of 84 bytes, 1,000 in each change, in a mixed order, measured by `make costs`:

| | Pages written for each row | Bytes written for each byte of the rows |
|---|---:|---:|
| B+ tree, with a cache of 64 KiB | 0.987 | $0.987 \times 4096 / 84 \approx 48$ |
| LSM-tree, with a memtable of 64 KiB | 0.151 | $0.151 \times 4096 / 84 \approx 7$ |

With 1,000 rows instead of 100,000 the tree fits in the cache, each of its pages is written once, and it writes less than the
LSM-tree: 0.029 pages for each row against 0.047. Waiting is worth it when the index is larger than the memory.

## The memtable and the sorted files

The **memtable** has the newest entries, in the order of their keys. An entry is a key with a value, or a key with a
**tombstone**, which says that it was deleted. Any sorted structure would do, and a **skip list** is a simple one: a sorted
linked list in which some nodes, chosen by chance, are also in a second list, some of these in a third one, and so on. A search
goes right in the highest list while the next key is smaller, then goes down:

```text
level 2   head ----------------------------> jacana ---------> end
level 1   head ---------> capybara --------> jacana ---------> end
level 0   head -> boto -> capybara -> caiman -> jacana -> tapir -> end
```

Looking for `caiman`: at level 2 the next is `jacana`, too far; at level 1 it goes to `capybara`, and then `jacana` is too far;
at level 0 the next one is `caiman`. When one node in four goes up a level, the expected number of steps is proportional to
$\log n$, whatever the order of the insertions.

When the memtable is large enough it is **flushed**: its entries are written, in order, to a **sorted file** that never changes
again. Because the entries are in order, one key for each page is enough to find any of them: that is the **sparse index**.

### Worked example

A file of three pages, where the index says that page 0 starts with `anteater`, page 1 with `jacana` and page 2 with `sloth`.
The key `ocelot` is after `jacana` and before `sloth`, so it is in page 1 or nowhere. One page is read, and the index of 100,000
keys of 8 bytes has only about 2,100 of them, which fit in memory.

### In the code

`memtable_put()` and `find()` in `src/memtable.c`; `writer_add()`, `run_open()` and `run_get()` in `src/run.c`. The command
`.run 6 0` shows the index and the entries of a file.

## The log

Until the flush, the memtable is only in memory, and a power cut would take it. So each change goes first to the end of a file,
the **write-ahead log**, and the store says "done" only after the disk has it. The log has the changes in the order in which
they came, which is useless for a search and perfect for this: after a crash, reading it from the beginning makes the same
memtable. After the flush, the sorted file has everything, and the log can go.

Writing to the end of a file is not enough. The system keeps the bytes in memory and writes them when it wants, and `fsync` is
how a program waits for the disk. A file also has a name, which is in the folder, and the folder needs its own `fsync`.

### Worked example

Three changes are in the log, and the machine stops while the fourth is being written. The last record is cut in its middle:

```text
[header][put capybara ...][put tapir ...][put boto ...][put tou
                                                        ^ the checksum does not match the bytes that are there
```

The store reads three records, finds one that is wrong and is the last, and drops it. Nobody was told that the toucan was saved.
If a wrong record has a right one after it, this explanation does not work, because a record is only written after the one
before it was synced. Then the file was damaged by something else, and that is an error.

### Replacing files

A flush and a merge change several files, and a crash may come between any two steps. What makes them happen at once is a small
file, the **manifest**, with the list of the files that are the store. The new files are written and synced first; then a new
manifest is written beside the old one and takes its name, and renaming a file is a single step; and only then the old files are
removed. Whoever opens the store after a crash finds one of the two lists, whole, and removes the files that are not in it.

### In the code

`log_write()` and `read_records()` in `src/log.c`, `manifest_write()` in `src/manifest.c`, and `install()` in `src/store.c`. The
test `crash_test.c` stops the store between every two steps, and shows what is lost when one of the syncs is missing.

## Looking in many places

The same key may be in the memtable and in several files. The newest entry is the right one, so a lookup goes from the newest to
the oldest and **stops at the first answer**, which may be a tombstone.

```text
get(key):
    if the memtable has an entry of the key: return its value, or "not there" for a tombstone
    for each sorted file, from the newest to the oldest:
        if the key is before the first or after the last key of the file: continue
        if the Bloom filter of the file says no: continue
        read the page that the sparse index points to
        if it has an entry of the key: return its value, or "not there" for a tombstone
    return "not there"
```

Without filters, a key that is not there costs a page of each file. A **Bloom filter** in memory says "no" without reading
anything, and is never wrong when it does. It is wrong with "perhaps" for a share $p$ of the other keys. So, with $f$ files, a
key that is not there costs $f p$ pages on average, and one that is there costs about one page, for the file that has it, and
$p$ for each newer file.

### Worked example

50,000 rows in 5 files, and filters with 10 bits for each key and 7 hash functions:

```math
p = \left(1 - e^{-7/10}\right)^7 \approx 0.00819 \qquad f p = 5 \times 0.00819 \approx 0.041 \text{ pages}
```

The store read 0.041 pages for each key that was not there. Without filters it read 4.997: almost one for each file, since few
keys are outside of the first and last ones. The filters cost 61 KiB of memory.

A **range** has to ask every file, because a filter knows keys and not ranges. It opens all of them at its first key and
repeats: take the smallest of the current keys, give it once with the value of the newest source that has it, and move every
source that has that key one step. Tombstones take part, and are not shown. Here, from `boto` on:

| Source, from the newest | Entries |
|---|---|
| memtable | `capybara` = gift shop |
| file 4 | `boto` is deleted, `capybara` = fountain |
| file 2 | `boto` = pink, `jacana` = on water |

1. The smallest key is `boto`. The newest source that has it is file 4, with a tombstone. Nothing is shown, and files 4 and 2
   move.
2. The smallest is `capybara`. The memtable is the newest, so the result has "gift shop", and the memtable and file 4 move.
3. The smallest is `jacana`, which only file 2 has.

### In the code

`store_get()` in `src/store.c` is the pseudocode above, and `merge_next()` in `src/merge.c` is the list. `.trace KEY` prints
what each place answered.

## Merging files

Each flush makes a new file, and with more files a lookup has more places to ask, and more space is taken by values that were
replaced. A **compaction** merges some files into one, with the same iterator of the ranges, and keeps only the newest entry of
each key.

The files are in **levels**, each one $T$ times larger than the one above, where $T$ is the **fan-out**. With $N$ bytes of data
and a memtable of $M$ bytes, there are about $L = \log_T (N / M)$ levels. There are two policies:

- **leveling**: a level has one file. What comes from above is merged with it, and when the result is too large for the level,
  the file of the next level takes part in the same merge, so that nothing is written twice on the way;
- **tiering**: a level has up to $T$ files. When there are $T$, they become one file of the next level.

### When a deletion ends

The tombstone hides the old values of its key, so it has to live longer than all of them. A merge may drop it only when no file
**older** than the ones being merged can have the key. If the merge takes the oldest file, all the tombstones go.

### Worked example

Tiering with $T = 2$, as in `tests/sessions/tombstones.txt`. A dagger is a tombstone. Two flushes, of `macaw tapir` and of
`armadillo`, give two files of level 1, which are merged into one of level 2. Two more, of `capybara` and of `otter`, do the
same, and then level 2 has two files, which become one of level 3:

```text
level 3   armadillo capybara macaw otter tapir
```

The `macaw` was written four times by now: to the log, and to a file of each level. Then `macaw` and `heron` are deleted, and
the memtable is flushed. The filter of the file says that it has no `heron`, so that tombstone is dropped at once. The other one
stays:

```text
level 1   macaw†
level 3   armadillo capybara macaw otter tapir
```

`sloth` is written and flushed, and level 1 has two files again. They are merged into one of level 2, and the tombstone has to
stay, because the file of level 3 is older and has the key:

```text
level 2   macaw† sloth
level 3   armadillo capybara macaw otter tapir
```

If it were dropped here, the next lookup of `macaw` would go to level 3 and find a bird that was deleted. Two more flushes, of
`toucan` and `jacana`, fill level 1, then level 2, then level 3, and the last merge takes the oldest file. The macaw and its
tombstone go together:

```text
level 4   armadillo capybara jacana otter sloth tapir toucan
```

### In the code

`choose()` in `src/store.c` says which files to merge, for both policies, and `older_may_have()` is the rule of the tombstones.
`store_test.c` turns the rule off and sees the deleted key come back.

## The three costs

Each structure pays in three ways, and each one is a ratio, called an **amplification**:

- **write amplification**: bytes written to the disk for each byte that was changed;
- **read amplification**: pages read for each thing that was asked for;
- **space amplification**: bytes of the files for each byte that is alive.

Each entry goes down through the $L$ levels. With tiering it is written once in each one. With leveling, a file that arrives at
a level is merged with what is already there, so an entry is written again each time that something arrives, up to $T$ times
before it goes down. The number of files is the other side of the same choice:

| | Leveling | Tiering |
|---|---|---|
| Write amplification of the merges | up to about $T L$ | about $L$ |
| Files to ask | $L$ | up to $T L$ |
| A key that is not there, with filters | $p L$ pages | up to $p T L$ pages |
| Space taken by old values | a small part, about $1/T$ | up to $T$ times the data |

In both policies a larger $T$ means fewer levels. With tiering this is fewer writes and more files. With leveling it is fewer
files, and more writes in each level.

### Worked example

20,000 rows of 84 bytes are 1.68 MB, 26 memtables of 64 KiB, and they got 200,000 random changes. This is what was measured,
with the log and the flushes, which write each byte about once each, in the write amplification too:

| | Write | Files | 100 rows in order, pages | Space |
|---|---:|---:|---:|---:|
| Leveling, $T = 4$ | 6.71 | 2.5 | 5.4 | 1.42 |
| Leveling, $T = 10$ | 9.63 | 1.9 | 4.5 | 1.28 |
| Tiering, $T = 4$ | 4.53 | 7.1 | 14.1 | 3.51 |
| Tiering, $T = 10$ | 3.37 | 10.8 | 17.7 | 3.52 |

No row is the best in every column. From the first to the last line, the store writes half as much, and a range reads three
times as many pages. One key costs about one page in all of them, thanks to the filters.

The numbers are below the limits of the table above, because random changes replace each other: an entry that is replaced before
it goes down is never written in the lower levels.

### In the code

`measure_setting()` in `lsm_costs.c` measures them, and the [README of the store](../lsm-store/README.md#what-it-costs) has all
the tables. `.costs` shows the write and space amplification of the open store.

## B+ tree or LSM-tree

Both give sorted keys, lookups and ranges. They pay at different moments: the B+ tree when it writes, to have each key in one
known place, and the LSM-tree later, in merges, and a little in each lookup.

- **Many writes, in a mixed order, and more data than memory**: the LSM-tree. It also writes in large pieces, from beginning to
  end, which most disks do faster than many small writes in different places.
- **Mostly reads, or many ranges**: the B+ tree. It asks one place, and needs no filter.
- **Everything fits in memory**: the B+ tree writes each changed page once, and has nothing to merge.
- **Every change has to take the same time**: the B+ tree. In the LSM-tree one change out of hundreds waits for a flush and some
  merges, if they are not done by somebody else meanwhile.
- **Space**: it depends. The pages of a B+ tree are from half to two thirds full after many splits. The files of an LSM-tree are
  full, with old values among the good ones, and a merge needs room for its result before it gives back the room of its sources.

The comparison also depends on memory. The LSM-tree of the example above answers with one page where the B+ tree reads four, but
its indexes and filters take 151 KiB of memory for 100,000 rows, and the tree started with an empty cache. With its inner pages
in memory the tree would read two.

## Common mistakes

- **Dropping a tombstone because its key is not in the files being merged.** The key may be in an older file. The bug shows up
  much later, as a deleted key that came back.
- **Merging files that are not neighbours in age.** The result has no place in the order: it is newer than some file for one key
  and older for another.
- **Syncing the file and not the folder.** After a power cut the bytes are on the disk and the file has no name. `crash_test`
  finds this one in only 15 of 2,592 crashes, which is why nobody finds it by hand.
- **Removing the old files before the new manifest is on the disk.** A crash in between leaves a list with files that are not
  there.
- **Trusting the log after an `fsync` that failed.** Some of the bytes may have been thrown away. Open the store again, and look
  at what is there.
- **Looking in the older file after an error in the newer one.** The older one may have a value that was replaced. The answer
  has to be the error.
- **Comparing two structures without saying what is in memory.**

## Check yourself

1. In the example of the tombstones, what would `scan` show if the file of level 2 were lost? And if the one of level 3 were?
2. A store has 8 files, and filters with 6 bits for each key, which are wrong 5.6% of the time. How many pages does a key that
   is not there cost? And with 10 bits? Compare with `.costs` after some lookups.
3. Why can a flush drop a tombstone, when nothing is merged?
4. In `install()`, move the loop that removes the merged files to before `write_manifest()`. Which test notices, and what does
   it say?
5. A table gets its rows in the order of their keys and is never changed. Which structure writes less? Give the program a few
   hundred lines like `put 0001 x`, in order, with a small memtable, and look at the write amplification of `.costs`.
6. With leveling, why is the merge of a full level done together with the next one, and not one after the other?

## References

The DOIs, and where each entry was checked, are in the [databases references](../../docs/references/databases.md).

- O'NEIL, P.; CHENG, E.; GAWLICK, D.; O'NEIL, E. The log-structured merge-tree (LSM-tree). Acta Informatica, 33(4), 1996. For
  the idea, and for the analysis of why the sizes of the levels should grow by a constant factor.
- LUO, C.; CAREY, M. J. LSM-based storage techniques: a survey. The VLDB Journal, 29(1), 2020. For leveling, tiering, and the
  cost of each one, and for what later systems added.
- CHANG, F. et al. Bigtable: a distributed storage system for structured data. ACM Transactions on Computer Systems, 26(2),
  2008. For a system that works this way, with the names memtable and compaction.
- DAYAN, N.; ATHANASSOULIS, M.; IDREOS, S. Monkey: optimal navigable key-value store. SIGMOD, 2017. For how to share the memory
  among the filters of the levels. The store of this repository gives the same bits to each key.
- PUGH, W. Skip lists: a probabilistic alternative to balanced trees. Communications of the ACM, 33(6), 1990. For the skip list
  and its analysis.
- COMER, D. The ubiquitous B-tree. ACM Computing Surveys, 11(2), 1979. For the B+ tree.
- LINUX MAN-PAGES. fsync(2), version 6.19. For what is on the disk when `fsync` returns, and for the folder.
