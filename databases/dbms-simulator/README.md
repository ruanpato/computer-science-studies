**English** · [Português](README.pt-BR.md)

# DBMS simulator

A small storage engine in C: tables in files of fixed-size pages, long values in pages of their own, and a B+ tree as the
index. It understands five statements of SQL and tells, after each one, how many pages it read and wrote, so that a full
scan and an index lookup can be compared by what they cost.

| | |
|---|---|
| Area | [Databases](../README.md) |
| Language and tools | C11, GCC, Make, AddressSanitizer, UBSan and clang-format; Python 3 for one of the tests |
| Runs in | `c-cpp` |

## What it asks

A program that stores tables the way a database system does:

- a file made of pages of the same size, each one with a header, a directory of slots and the records;
- create a table, insert rows, select them with a condition and delete them;
- a value that is longer than a page, stored outside of the row;
- an index on one column, as a B+ tree in pages, with search, insertion and range scan;
- the number of pages that each query reads, with the index and without it.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run databases/dbms-simulator test     # build it and run the tests
./run databases/dbms-simulator run      # open the program
./run databases/dbms-simulator demo     # play a scripted session, without input
./run databases/dbms-simulator shell    # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `run` keeps the tables in `build/database`, or in the
folder that it receives, and takes `--page-size`, `--cache` and `--no-color`; `run --help` describes them. In `shell`,
`make costs` measures the index on tables of up to 100,000 rows.

### Natively

In this folder:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` and `make`; `python3` and `clang-format` for the tests | `make && build/dbms my-database`, `make test`, `sh demo.sh` |
| macOS | the Xcode Command Line Tools (`xcode-select --install`) | the same |
| Windows | WSL, with the Linux requirements | the same |

These commands were checked on Linux, inside the container, and not on macOS or in WSL.

### Example

```text
$ ./run databases/dbms-simulator run
The tables are in build/database. Type .help for help and .quit to leave.
dbms> CREATE TABLE lost_items (id INTEGER, item TEXT, story TEXT);
Table lost_items created, with pages of 4096 bytes.
dbms> INSERT INTO lost_items VALUES (1, 'tuba', 'it plays by itself at night'),
  ...   (2, 'jar of pequi', REPEAT('the smell arrived in the next town. ', 200));
2 rows inserted.
pages read: 0, found in the cache: 1, written: 5 (0 index, 2 table, 3 values)
dbms> SELECT id, item FROM lost_items WHERE id = 2;
id  item
 2  jar of pequi
1 row found.
pages read: 1 (0 index, 1 table, 0 values), found in the cache: 0
dbms> SELECT * FROM lost_items WHERE id = 2;
id  item          story
 2  jar of pequi  the smell arrived in the next town. the ... (7200 bytes)
1 row found.
pages read: 3 (0 index, 1 table, 2 values), found in the cache: 0
```

### The statements

```sql
CREATE TABLE table (column INTEGER, column TEXT);
CREATE INDEX ON table (column);
INSERT INTO table VALUES (1, 'it''s a text'), (2, REPEAT('ha', 5000));
SELECT * FROM table WHERE column >= 3 AND column <> 5;
SELECT column, column FROM table WHERE column BETWEEN 3 AND 8;
SELECT COUNT(*) FROM table;
DELETE FROM table WHERE column = 'a text';
```

An `INTEGER` has 64 bits and a sign; a `TEXT` has up to 16 MiB of any bytes, compared byte by byte. The conditions are
joined by `AND`. `REPEAT` makes a long text out of a short one, to try long values without typing them.

Commands that start with a dot look inside: `.tables`, `.page lost_items 1`, `.page lost_items.values 1`,
`.page lost_items.index 1`, `.tree lost_items`, `.check`, `.compare SELECT ...;`, `.index off`, `.cache 16`. `.help`
explains them.

## What counts as a page read

- A page is **read** when its bytes come from the file. It is **found in the cache** when it is asked for and is already in
  memory. It is **written** when its bytes go to the file.
- The cache keeps up to 16 pages of the three files of a table (`--cache`, `.cache`), and gives up the one that was used the
  longest ago. **It starts empty in every statement**, so the numbers depend on the statement and on the table, and not on
  what ran before.
- The header of each file, page 0, is read when the database opens and stays in memory. It does not count as a read. Writing
  it counts as a write.
- The pages that a statement changes are written when the cache needs the room, and the others at its end, with the headers
  that changed.
- The operating system has a cache of its own, and a disk may read more or less than one page at a time. The program counts
  what it asks for, not time.

With $B$ pages of rows, an index with $h$ levels and $k$ rows found:

| Way | Pages read |
|---|---|
| Full scan | exactly $B$ |
| Index, one row | $h + 1$; or $h + 2$, when the key is the first or the last one of its leaf, and the leaf beside it is read too |
| Index, a range | $h$, the other leaves of the range, and up to $k$ pages of rows |
| Any of them, when the long values are asked for | and the pages of each value of the rows found |

`make costs` counts them. Pages have 4096 bytes, the cache 16 pages, and a row an id and a text of 70 bytes:

| Rows | Pages of rows | Pages of the index | Levels | Read by a full scan | Read by the index, on average |
|---:|---:|---:|---:|---:|---:|
| 100 | 3 | 1 | 1 | 3 | 2.00 |
| 1,000 | 22 | 5 | 2 | 22 | 3.01 |
| 10,000 | 213 | 65 | 2 | 213 | 3.02 |
| 100,000 | 2,128 | 517 | 3 | 2,128 | 4.01 |

A range is another story. The index gives the rows in the order of their ids, and if the rows are in another order in the
file, each one may be in a page that is not in the cache any more. This is a table of 20,000 rows in 426 pages. The flat
line is the full scan; the one that crosses it is the index, over rows in a mixed order; the one at the bottom is the index,
over rows that were inserted in the order of their ids:

```mermaid
xychart-beta
    title "Pages read by a range, in a table of 426 pages"
    x-axis "rows found" [2, 20, 100, 200, 400, 1000]
    y-axis "pages read" 0 --> 1050
    line [426, 426, 426, 426, 426, 426]
    line [4, 22, 103, 203, 405, 1009]
    line [3, 3, 5, 9, 14, 30]
```

With 2% of the rows, the index already costs as much as the full scan. A database system keeps statistics to choose. This
one always uses the index when a condition is about a range of its column, and `.compare` and `.index off` show the other
way.

The index also has a price when rows are inserted. With one row in each `INSERT`, in a table of 100,000 rows, the program
reads and writes 3 pages without the index and 8 with it. `build/index_costs --csv` prints these numbers for another program
to read: the [key-value store on an LSM-tree](../lsm-store/README.md) puts its own next to them.

## The files

A database is a folder, and a table is up to three files: `lost_items.table` with the rows, `lost_items.values` with the long
values and `lost_items.index` with the tree. All three are arrays of pages; page $n$ starts at byte $n \times$ the page size,
which is a power of two from 128 to 32,768 and is chosen when the table is created.

Every number is a little-endian integer. The only signed ones are the values of the `INTEGER` columns, in two's complement,
here called `i64`; the others are `u8`, `u16`, `u32` and `u64`.

### Every page

| Offset | Type | Field |
|---:|---|---|
| 0 | `u32` | CRC-32 of the bytes from 4 to the end of the page (the one of zlib and PNG) |
| 4 | `u32` | the number of the page |
| 8 | `u8` | type: 1 header of the file, 2 rows, 3 part of a long value, 4 leaf, 5 inner page of the tree, 6 free |
| 9 | `u8` | in the tree, the level, 0 for a leaf; in a page of rows, 1 when it is in the list of pages with room |
| 10 | `u16` | count: slots, keys or bytes |
| 12 | `u32` | link: the number of another page, or 0 for none |

### Page 0, the header of the file

| Offset | Type | Field |
|---:|---|---|
| 16 | 8 bytes | `DBMSPAGE` |
| 24 | `u8` | version of the format: 1 |
| 25 | `u8` | kind of the file: 1 rows, 2 values, 3 index |
| 26 | `u16` | page size |
| 28 | `u32` | number of pages, page 0 included |
| 32 | `u32` | first page of the list of free pages; in the file of rows, of the list of pages with room; 0 for none |
| 36 | `u64` | number of rows, of long values or of keys |
| 44 | `u32` | file of rows: the page that takes the next row, or 0; index: the root |
| 48 | `u8` | file of rows: number of columns, from 1 to 16 |
| 49 | `u8` | file of rows: the column with the index, from 0, or 255 for none |
| 50 | | file of rows, for each column: a `u8` with its type (1 `INTEGER`, 2 `TEXT`), a `u8` with the length of its name, and the name |

### A page of rows

```mermaid
flowchart LR
    subgraph page ["a page of rows, from its first byte to its last"]
        direction LR
        H["header<br/>bytes 0 to 15"] --- R["u16: where<br/>the records start"] --- S0["slot 0"] --- S1["slot 1"] --- S2["slot 2"] --- F["free bytes"] --- R2["record 2"] --- R1["record 1"] --- R0["record 0"]
    end
    S0 -.-> R0
    S1 -.-> R1
    S2 -.-> R2
```

| Offset | Type | Field |
|---:|---|---|
| 16 | `u16` | where the records start: the lowest offset of a record |
| $18 + 4i$ | `u16`, `u16` | slot $i$: the offset of its record and its length, or two zeros for an empty slot |

The slots grow to the right and the records to the left, from the end of the page. A row is known by its page and its slot,
and that does not change while it exists: its record can move inside the page, and only the slot has to know.

A record has the values of the columns, in order:

| Value | Bytes |
|---|---|
| `INTEGER` | an `i64` |
| `TEXT` in the row | a `u8` with 0, a `u16` with the length, and the text |
| `TEXT` outside of the row | a `u8` with 1, a `u32` with the length, and a `u32` with the first page in the file of values |

While a row takes more than a quarter of a page, its longest text goes out of it.

### A page of a long value

The bytes of the value start at 16, as many as the count says. Every page of a value is full but the last, and the link goes
to the next one.

### A page of the tree

A key has 14 bytes: the value of the column, an `i64`; the page of the row, a `u32`; and its slot, a `u16`. The keys are in
the order of the value, then of the page, then of the slot, so that rows with the same value have different keys.

| Page | From byte 16 on |
|---|---|
| Leaf | the keys, one after the other; the link goes to the leaf on the right |
| Inner page | a `u32` with the first child, and then, for each key, the key and a `u32` with the child after it |

A leaf of 4096 bytes has up to 291 keys, and an inner page up to 226 keys and 227 children.

### What is checked

A page that comes from a file has to have the right checksum, the right number, a type that can be where it is, and slots and
counts that stay inside of it. A file that is shorter than its header says does not open. What is wrong becomes a sentence
such as `lost_items.table is damaged: page 1: its checksum is wrong`, and the other tables still work. `.check` reads
everything and also checks what is between the pages: the rules of the tree, the long values, the lists of free pages, that
no page is lost or used twice, and that the index has one key for each row.

## Concepts

- **Slotted page.** The rows have different lengths, and the slots give them an address that does not depend on where their
  bytes are. Inserting and deleting change one page.
- **Long values out of the row.** The row keeps the address of the value. A query that does not need the value does not read
  its pages, and a page still holds at least a few rows.
- **B+ tree.** Every key is in a leaf, and the leaves are linked from left to right. The inner pages hold copies of some
  keys, only to say which way to go. With a fan-out of more than 100, three levels are enough for millions of rows.
- **Full scan or index.** The scan costs all the pages, always. The index costs its height and the pages of the rows found,
  which is little for a few rows and may be more than the scan for many.

```mermaid
flowchart TB
    R["inner page: 60"] --> A & B
    A["leaf: 10 20 30 30 40 50"] -->|"next leaf"| B["leaf: 60 70 80 90"]
    A -.->|"30: page 1, slot 3<br/>30: page 3, slot 1"| T["pages of rows"]
```

### The B-tree and the B+ tree

The [B-tree](../../algorithms-and-data-structures/data-structures/b-tree/README.md) of the data structures area is in memory
and counts nodes where this tree counts pages. These are the differences:

| | B-tree, `b_tree.c` | B+ tree, `src/bplus_tree.c` |
|---|---|---|
| A key is | in one node, of any level, with its row | in a leaf, with its row; the inner pages have copies |
| A search | ends where the key is, perhaps at the root | always goes down to a leaf |
| A range | goes up and down between the levels | goes down once, and then follows the links between the leaves |
| A split | takes the middle key out of the node | copies the first key of the right leaf to the parent |
| A child is | a pointer | the number of a page |
| The size of a node | a minimum degree | what fits in a page, which is more keys in a leaf than in an inner page |
| Equal keys | are refused | are different by their page and slot |
| A full node is split | on the way down, before it is needed | on the way back, when the key below did not fit |

The full explanation, with a tree that grows page by page, is in
[pages and indexes](../notes/pages-and-indexes.md).

### The source files

| File | What it has |
|---|---|
| [dbms.c](dbms.c) | the program: options, statements and commands |
| [src/page.c](src/page.c) | what is in a page, in memory only: the header, the checksum and the slots |
| [src/paged_file.c](src/paged_file.c) | a file of pages, the cache and the counts |
| [src/bplus_tree.c](src/bplus_tree.c) | the index |
| [src/values.c](src/values.c) | the long values |
| [src/record.c](src/record.c) | from a row to its bytes, and back |
| [src/table.c](src/table.c), [src/database.c](src/database.c), [src/table_check.c](src/table_check.c) | what the statements do, the files of a table, and the check |
| [src/sql.c](src/sql.c), [src/output.c](src/output.c) | from a text to a statement, and what is printed |
| [index_costs.c](index_costs.c) | the measurement |

## Tests

`make test` builds the test programs with AddressSanitizer and UBSan and runs them. A failed check prints its file, its line
and the condition that was false.

- `pages_test`: a page compared with its expected bytes, and 2000 random insertions and deletions in a page of each size,
  compared with a model.
- `sql_test`: where a statement ends, what it means, what is refused, and 100,000 random mixtures of words and symbols.
- `tree_test`: 16,000 random insertions and deletions in trees with small pages, with the check of every rule after each one.
  Each range has to have the entries that the B-tree of the data structures area has. Keys with the same value are compared
  with a sorted array, and the test breaks the rules on purpose to see the check notice.
- `table_test`: 1650 random statements, with pages from 128 to 4096 bytes, texts with lengths around the limits of a row and
  of a page, and caches from 1 page on. After each one, the check runs, and a random `SELECT` has to find the rows of a model
  with the index and without it. Other tests compare the counts of pages with the formulas above, empty a table and fill it
  again, and run out of disk.
- `damage_test`: the three files cut at many lengths and with each of their bytes changed, which is always noticed, and 5000
  times with wrong content in a page whose checksum was written again, which must not crash the program.
- `format_test.py`: a second reader of the files, in Python, written from the description above. It has to find the rows that
  were inserted and the same keys in the index.
- `tests/sessions/`: recorded sessions, with the ordinary program and with the checked one.

```sh
./run databases/dbms-simulator test
```

`sh tests/run-tests.sh --record` writes the expected sessions again from what the program prints now.

## Limitations

- Nothing protects a change that stops in the middle, by a power cut or a full disk. The files may then disagree: the table
  is not used any more until the database opens again, and `.check` says what is wrong. There are no transactions and no log;
  the work [transactions](../transactions/README.md) shows how they would repair it.
- One program at a time: nothing stops two of them from opening the same folder, and they would damage it.
- The SQL is small: no `UPDATE`, `DROP`, `NULL`, `OR`, `ORDER BY`, joins or expressions, and only the types `INTEGER` and
  `TEXT`. The rows come in the order of their pages, or of the index.
- A table has one index, on an `INTEGER` column. It is built one key at a time, so its pages are from half to
  about two thirds full, and not packed.
- The index is used whenever it can be, also when the full scan would read fewer pages.
- The cache is searched one page after the other, so a very large one makes the program slower even when it reads less.
- The pages that a deletion empties are used again, but the files never get shorter.
- The checksum notices accidents, and not somebody who changes a page and writes the checksum again.

## Beyond the assignment

- **Pages and trees drawn in the terminal**, with a map of the bytes: `.page lost_items 1` and `.tree lost_items`.
- **Both ways side by side**, with `.compare SELECT * FROM lost_items WHERE id = 2;`, which also checks that the rows are the
  same.
- **The costs measured**, with bars in the terminal, or as CSV: `make costs` and `build/index_costs --csv`.
- **Checksums and a check of the whole table**, with `.check`. The last step of the demo changes one byte of a file.
- **Deletion in the tree**, with pages that borrow keys or join, and pages that are used again.

## References

- ELMASRI, R.; NAVATHE, S. B. Sistemas de banco de dados. 4. ed. Pearson Addison Wesley, 2005.
- GARCIA-MOLINA, H.; ULLMAN, J. D.; WIDOM, J. Database systems: the complete book. 2nd ed. Pearson Prentice Hall, 2009.
- RAMAKRISHNAN, R.; GEHRKE, J. Sistemas de gerenciamento de banco de dados. 3. ed. McGraw-Hill, 2008.
- COMER, D. The ubiquitous B-tree. ACM Computing Surveys, 11(2), 1979.
- BAYER, R.; MCCREIGHT, E. M. Organization and maintenance of large ordered indexes. Acta Informatica, 1(3), 1972.

Where and when each entry was checked is in the [databases references](../../docs/references/databases.md).
