**English** · [Português](pages-and-indexes.pt-BR.md)

# Pages and indexes

A table may be much larger than the memory, and a disk is read a block at a time, so a database system keeps its tables in
pages of a fixed size and counts how many of them each query reads. This note shows what is inside a page, where a value that
does not fit goes, how an index finds a row with a few reads, and when reading the whole table is better.

**Before reading:** what a table, a row and a column are, and what a [B-tree](../../algorithms-and-data-structures/notes/balanced-trees.md)
does in memory.
**In this repository:** the [DBMS simulator](../dbms-simulator/README.md), and the
[B-tree](../../algorithms-and-data-structures/data-structures/b-tree/README.md) of the data structures area.

## The page as the unit of cost

A **page** is a block of bytes of a fixed size, often 4096 or 8192. The system reads a whole page to get one row of it, and
writes a whole page to change one byte. Finding a row inside a page that is in memory takes much less time than bringing the
page from a disk, so the **cost of a query** is taken to be the number of pages that move between the disk and the memory.

The pages that were used a short time ago stay in memory, in a **cache** that database systems call the buffer pool. When it
is full, it gives up a page, for example the one that was used the longest ago (LRU, "least recently used"). The same query
reads fewer pages when the cache is warm, so a count needs to say what was in the cache before it. In the simulator, the
answer is "nothing": every statement starts with an empty cache.

### Worked example

A table has 20,000 rows of about 85 bytes, in pages of 4096. 47 rows fit in each page, with their slots, so the table has

$$
B = \left\lceil \frac{20000}{47} \right\rceil = 426 \text{ pages.}
$$

A **full scan** reads the 426 pages, to find one row or all of them.

### In the code

`src/paged_file.c` has the cache and three counters for each file: `requests`, `reads` and `writes`. `file_read()` counts a
request each time, and a read only when the page is not in the cache.

## The slotted page

The rows of a table have different lengths, because of the texts in them. If the address of a row were its offset in the
file, every row that grows or goes away would change the address of others, and every index that points to them would be
wrong.

A **slotted page** has one more step in between. After the header comes a directory of **slots**, each one with the offset and
the length of a record. The records are at the other end of the page, and the free bytes are in the middle. The address of a
row, its **row identifier**, is the pair (page, slot).

### How it works

```text
insert(page, record):
    slot ← the first empty slot, or a new one at the end of the directory
    if there are not enough free bytes in the whole page: refuse
    if they are enough, but not together: move every record to the end of the page, and correct the slots
    copy the record to the end of the free bytes
    slot ← (offset, length)

delete(page, slot):
    slot ← (0, 0), which means empty
```

Moving the records inside the page does not change the address of any row: only the slots know the offsets.

### Worked example

A page of 256 bytes with three rows, as `.page pets 1` draws it. `H` is the header, `S` the slots and each letter a record:

```text
[HHHHSSSS......................................ccccccbbbbbbaaaaaa]  4 bytes each
slot  offset  bytes  row
   0     230     26  1, Capivara, calm
   1     206     24  2, Duck, <600 bytes from page 1 of pets.values>
   2     185     21  3, Yeti, shy
```

Slot 1 is deleted. The Yeti stays in slot 2, and the 24 bytes in the middle are free:

```text
[HHHHSSSS......................................cccccc.....aaaaaaa]  4 bytes each
   1       -      -  empty
```

A new row of 58 bytes takes slot 1, and its record goes to the end of the free bytes in the middle of the page:

```text
[HHHHSSSS.......................bbbbbbbbbbbbbbbcccccc.....aaaaaaa]  4 bytes each
   1     127     58  4, Boto, hahahahahahahahahahahaha... (40 bytes)
```

The 24 bytes between the records are used when a record needs them: then all of them move together.

### Cost

Inserting and deleting change one page. The directory takes 4 bytes for each row in this format.

### In the code

`rows_insert()`, `rows_get()` and `rows_delete()`, in `src/page.c`, work on a page in memory. `src/table.c` chooses the page: the
one that took the last row, then one from a list of pages that became half empty, and then a new one at the end of the file.

## Values that do not fit

A page has to hold whole records, and a text may be longer than a page. Even a text that fits is a problem when it is long:
one row in each page turns a full scan into one read for each row.

So a long value goes **out of the row**, to a file of its own, as a chain of pages. The row keeps its length and the number of
its first page. PostgreSQL does the same with a table of chunks that it calls TOAST.

### Worked example

With pages of 256 bytes, the row of the Duck has a biography of 600 bytes. The row may take a quarter of a page, 64 bytes, and
it does not fit, so the biography goes to the file of values. Each page there has 16 bytes of header and 240 of the value:

```mermaid
flowchart LR
    R["row 2: id 2, Duck,<br/>600 bytes from page 1"] --> A["page 1<br/>240 bytes"] --> B["page 2<br/>240 bytes"] --> C["page 3<br/>120 bytes"]
```

`SELECT id, name` reads 1 page, the one of the row. `SELECT id, biography` reads 4.

### Cost

A value of $L$ bytes takes $\lceil L / (P - 16) \rceil$ pages of $P$ bytes. They are read only when the value is needed: when the
column is selected, or when a condition has to compare its bytes. Two texts of different lengths are not equal, and the
length is in the row.

### In the code

`plan_record()`, in `src/record.c`, chooses which texts go out, and `src/values.c` has the chains.

## The B+ tree

An index is a second structure that finds rows by the value of a column. A sorted file would allow a binary search, but that
reads $\log_2 B$ pages, and inserting in the middle moves half of the file. A **B+ tree** has the order of a sorted file in
pages that can split and join.

- The **leaves** have all the keys in order, each one with the address of its row, and each leaf has a link to the next.
- The **inner pages** have **separators**: copies of keys that only say which way to go. The child after a separator has the
  keys that are equal to it or come after it.
- Every page but the root is at least half full, and all the leaves are on the same level.

This is what is different from a B-tree, which has each key once, with its row, in a node of any level. The inner pages of a
B+ tree have no row addresses, so they can have more separators, which makes the tree shorter; and a range, after one
way down, only follows links. A separator may also stay after its key is deleted: it is still a right border.

### How it works

```text
search(first, last):
    page ← root
    while page is not a leaf:
        page ← the child after the last separator that is not greater than first, or the first child
    go through the leaf, and through the links, until a key greater than last

insert(key):
    go down to the leaf, and put the key in its place
    while the page has a key too many:
        cut it in two, and give the parent the border between the halves:
            a copy of the first key on the right, if it is a leaf; the middle key itself, if it is not
    if the root was cut, a new root has the two halves as children

delete(key):
    go down to the leaf, and take the key out
    while the page has fewer keys than half and is not the root:
        take one from a sibling that has more than half, and correct the separator,
        or join the two, and take the separator out of the parent
    if the root has only one child, that child is the root
```

### Worked example

With pages of 128 bytes, a leaf has at most 8 keys and an inner page at most 6. The keys are the numbers of buses. The first
five, 50, 10, 90, 30 and 70, are one leaf, which is the root. Then come 20, 40 and 60, and the leaf is full:

```text
10 20 30 40 50 60 70 90
```

80 does not fit. With it there are 9 keys: the first 5 stay, the other 4 go to a new leaf, and a copy of 60, the first key on
the right, goes to a new root. Another bus 30 finds its place on the left:

```mermaid
flowchart TB
    R["60"] --> A["10 20 30 30 40 50"] & B["60 70 80 90"]
    A -->|"next"| B
```

After 32 buses more, the tree has three levels:

```mermaid
flowchart TB
    R["34"] --> M1["15 | 21 | 30"] & M2["40 | 45 | 60"]
    M1 --> L1["10 11 12 13 14"] & L2["15 16 17 18 20"] & L3["21 22 23 24 25 26 27 28"] & L4["30 30 31 32 33"]
    M2 --> L5["34 35 36 37 38"] & L6["40 41 42 43 44"] & L7["45 46 47 48 50"] & L8["60 70 80 90"]
    L1 --> L2 --> L3 --> L4 --> L5 --> L6 --> L7 --> L8
```

The two rows with 30 have different keys, because a key is the value together with the page and the slot of the row. A search
for "any 30" starts just before the first of them. From the root, it goes to the left of 34; then to the left of the separator
30, which is the first bus 30 with its address; and the leaf that it finds, the one from 21 to 28, has nothing for it but the
link to the next one, where both are. That is 4 pages of the index. A search for 32 reads 3.

### Cost

Let a leaf have from $m$ to $M$ keys and an inner page from $c$ to $C$ children. A tree with $h$ levels has at least
$2 c^{h-2} m$ keys, when $h \geq 2$, and at most $C^{h-1} M$. With pages of 4096 bytes and keys of 14 bytes, $m = 145$,
$M = 291$, $c = 114$ and $C = 227$, so a tree with three levels has

```math
\text{from } 2 \times 114 \times 145 = 33\,060 \text{ to } 227^2 \times 291 = 14\,994\,939 \text{ keys.}
```

| Operation | Pages read |
|---|---|
| Search for one key | $h$, and one leaf more when the key is at the border of a leaf |
| Range with $k$ keys | $h$ and about $k / m$ leaves, at most |
| Insertion, deletion | $h$, and a sibling for each level that needs it |
| Split | writes 2 pages and the parent |

### In the code

`insert_below()` and `delete_below()`, in `src/bplus_tree.c`, call themselves for the child, and look at what happened to it on the
way back. `tree_check()` has the rules above, one `if` for each. The test compares the tree with `b_tree.c` after thousands of
random operations.

## Full scan or index

After the index gives the addresses, the rows have to be read. Finding one row costs $h + 1$ pages. Finding $k$ rows costs
$h$, some leaves and the pages of the rows, and here the order of the file matters:

- if the rows are in the order of the index, as when they were inserted in that order, the $k$ rows are in about
  $k B / n$ pages, one after the other. An index whose table is in its order is **clustered**;
- if not, each row may be in a different page, and when the cache is smaller than the table a page may be read more than
  once. That is up to $k$ reads.

The full scan always costs $B$. So an index that is not clustered is worth it only when $k$ is smaller than about $B$, the
number of **pages**, and not of rows.

### Worked example

The table of 20,000 rows in 426 pages again, with a cache of 16 pages, measured by `make costs`:

| Rows found | Part of the table | Full scan | Index, rows in a mixed order | Index, rows in order |
|---:|---:|---:|---:|---:|
| 2 | 0.01% | 426 | 4 | 3 |
| 200 | 1% | 426 | 203 | 9 |
| 400 | 2% | 426 | 405 | 14 |
| 1,000 | 5% | 426 | 1,009 | 30 |
| 20,000 | 100% | 426 | 20,129 | 563 |

At 2% of the rows the mixed table already costs the same both ways. At 100%, even the table in order is better without the
index, which costs its own leaves too. A database system keeps statistics about the values of each column to guess $k$ before
it chooses; the simulator does not, and shows both with `.compare`.

## Files that were damaged

A page that comes from a disk may be wrong: a write that stopped, a bad sector, another program. Each page has a **checksum**
of its other bytes, here a CRC-32, written with it and computed again when it is read. A CRC-32 notices every change of up to
32 bits in a row, and misses a random change once in about $2^{32}$ times. The page also has its own number, because a right
page in the wrong place has a right checksum.

A checksum says that the bytes are the ones that were written, and not that they make sense. A program that uses the numbers
in a page as offsets still has to check that they are inside of it.

## Common mistakes

- **Comparing counts with a warm cache.** The second run of a query reads fewer pages because of the first. Empty the cache, or
  say what was in it.
- **Expecting an index to make every query faster.** Look at how many rows the query finds, and at how many pages the table
  has.
- **Taking the middle key out of a leaf when it splits**, as in a B-tree. The key disappears from the leaves, and a range does
  not find it. In a leaf the border is copied; in an inner page it moves.
- **Keeping the offset of a record as the address of its row.** It changes when the page is compacted.
- **Writing a C structure to the file as it is.** The compiler may put spare bytes between the fields, and the order of the
  bytes of a number depends on the machine. Write each field in its place.

## Check yourself

1. A page has 100 free bytes in four pieces of 25, and one empty slot. Can it take a record of 90 bytes? Does the address of any
   row change?
2. In the tree with three levels, which pages does a search for the buses from 36 to 41 read? Try `.compare` with it, after the
   statements of `tests/sessions/index.sql`.
3. Why does the tree of the worked example keep the separator 60 if the bus 60 is deleted?
4. A table has 1,000,000 rows in 10,000 pages, and an index with 3 levels that is not clustered. A query finds 0.5% of the
   rows. Which way costs less?
5. Insert the numbers from 1 to 1000 in order in an indexed table, and look at `.tree`. Why are almost all the leaves half
   full?

## References

The ISBNs and DOIs, and where each entry was checked, are in the
[databases references](../../docs/references/databases.md).

- ELMASRI, R.; NAVATHE, S. B. Sistemas de banco de dados. 4. ed. Pearson Addison Wesley, 2005. For how records are stored in
  files, and for B-trees and B+ trees as indexes.
- GARCIA-MOLINA, H.; ULLMAN, J. D.; WIDOM, J. Database systems: the complete book. 2nd ed. Pearson Prentice Hall, 2009. For the
  cost of a query in pages read.
- RAMAKRISHNAN, R.; GEHRKE, J. Sistemas de gerenciamento de banco de dados. 3. ed. McGraw-Hill, 2008. For pages of records with
  slots, the buffer pool, and the comparison of ways to organise a file.
- COMER, D. The ubiquitous B-tree. ACM Computing Surveys, 11(2), 1979. For the variants of the B-tree, the B+ tree among them.
- BAYER, R.; MCCREIGHT, E. M. Organization and maintenance of large ordered indexes. Acta Informatica, 1(3), 1972. For the first
  B-trees.
- THE POSTGRESQL GLOBAL DEVELOPMENT GROUP. PostgreSQL 17 Documentation. The page on TOAST, for the values that PostgreSQL keeps
  out of the row.
