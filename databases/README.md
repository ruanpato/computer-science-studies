**English** · [Português](README.pt-BR.md)

# Databases

SQL and PL/pgSQL from 2017 and 2018: the schema of an online store, and functions and triggers that audit
changes to a table, raise salaries and take the seats of a flight booking. The entity-relationship model of that
schema, with its normal forms checked by a program. A DBMS simulator in C, which keeps
its tables in pages, finds rows with a B+ tree and counts the pages that each query reads; a key-value
store on an LSM-tree, also in C, compared with that B+ tree page by page; and a transaction
engine in Python, with a log that repairs the database after a crash and two-phase locking. Graphs in Neo4j, a graph
database, whose answers are compared with those of C++ programs. The names of
tables, columns, functions and triggers are in English; the sample rows are as written, in Portuguese. Each
folder below is a work of its own, with its README, its tests and a command that loads it.

| Work | What it shows | Runs in |
|---|---|---|
| [store-schema](store-schema/README.md) | the tables of an online store, with primary and foreign keys | `c-cpp`, with the `postgres` service |
| [store-model](store-model/README.md) | the entity-relationship model of that schema, its functional dependencies and normal forms, and the decomposed tables, all compared with PostgreSQL | `python`, with the `postgres` service |
| [triggers](triggers/README.md) | functions and triggers in PL/pgSQL: an audit log, salary raises and flight bookings | `c-cpp`, with the `postgres` service |
| [dbms-simulator](dbms-simulator/README.md) | a storage engine in C: tables in files of pages with slots, long values in pages of their own, a B+ tree index, a small SQL and the pages read by each query | `c-cpp` |
| [lsm-store](lsm-store/README.md) | a key-value store in C: a write-ahead log, a sorted table in memory, sorted files that never change, with Bloom filters, merges with two policies, crashes at every point, and the pages written and read next to those of the B+ tree | `c-cpp` |
| [transactions](transactions/README.md) | an undo/redo log with checkpoints, crashed and repaired at every point, and strict two-phase locking with schedules and deadlocks | `python` |
| [graph-database](graph-database/README.md) | shortest paths, connected components and centrality in Cypher, on the graphs of the C++ programs and compared with them | `c-cpp`, with the `neo4j` service |

From the root of the repository:

```sh
./run databases/triggers test     # start PostgreSQL and check the scripts of one work
./run databases/triggers run      # load them into the database triggers and fire the triggers
./run --stop-services             # stop the service when done
```

While the service runs, the database that `run` loads stays, and psql opens it:

```sh
docker compose --profile postgres exec postgres psql -U study triggers
```

The simulator, the key-value store and the transaction engine need no service: `./run databases/dbms-simulator demo`,
`./run databases/lsm-store demo` and `./run databases/transactions demo` show what they do. The graphs need Neo4j,
which `./run databases/graph-database demo` starts.

The `postgres` service has the TimescaleDB extension. [Time series stored in a database](../self-study/machine-learning/time-series/README.md),
in the self-study area, uses it: a hypertable, a load that can be repeated, window queries, gap filling and a continuous
aggregate.

On Windows PowerShell, use `.\run.ps1` with the same arguments.

The full explanation is in six notes:

- [DDL, triggers and PL/pgSQL](notes/ddl-triggers-and-plpgsql.md): tables and keys, functions, and what a
  trigger can do with the row it receives;
- [entities, relationships and normal forms](notes/entities-and-normal-forms.md): cardinalities, the way from a model to
  tables, functional dependencies, 1NF to BCNF, and splitting a table;
- [pages and indexes](notes/pages-and-indexes.md): what is inside a page, long values, the B+ tree, and when
  an index costs less than reading the whole table;
- [log-structured merge trees](notes/log-structured-merge-trees.md): the memtable and the sorted files, the log, tombstones,
  merges, what they cost in writes, reads and space, and when they are better than a B+ tree;
- [transactions, recovery and locks](notes/transactions-and-recovery.md): the undo/redo log, recovery, checkpoints,
  conflict-serialisable schedules, two-phase locking and deadlocks;
- [graph databases](notes/graph-databases.md): the property graph, queries as patterns, paths with the fewest edges and
  with the lowest cost, components and centrality.

The books, papers and manuals are in the [databases references](../docs/references/databases.md).

## Shared tests

`store-schema` and `triggers` share the scripts in [tests](tests/), which take the folder of a work; the `work.toml`
of each work calls them.

| Script | What it does |
|---|---|
| [tests/cases.sh](tests/cases.sh) | lists the cases of each work: a name and the scripts to load in order, the last of which runs the queries the test compares |
| [tests/run-tests.sh](tests/run-tests.sh) | loads each case into a new, empty database with `ON_ERROR_STOP`, compares what its queries print with `tests/<case>.expected` and drops the database; with the triggers it also runs `flights-concurrent`, two sessions that book the same seats at once; without a work it runs every case, and `--record` writes the expected files |
| [tests/load.sh](tests/load.sh) | loads the cases of one work into a database named after it, prints what their queries print and leaves the database for psql |

A failure shows which script did not load, with the error of PostgreSQL, or the difference from the
expected output. The second trigger exercise is only in the notes, whose exercises start with a `//` line,
so the scripts load it from its heading on, without those lines.

### Natively

The scripts need a PostgreSQL server (17 was tested), its client `psql` and a user that can create
databases. In this folder, with the address and the user of that server:

| System | Requirements | Run the tests |
|---|---|---|
| Linux | `postgresql` and `postgresql-client` from the package manager | `PGHOST=localhost PGUSER=<user> PGPASSWORD=<password> PGDATABASE=postgres sh tests/run-tests.sh` |
| macOS | PostgreSQL from Homebrew (`brew install postgresql@17`) | the same |
| Windows | WSL, with the Linux requirements | the same |

`sh tests/load.sh <work>` takes the same variables. These commands were checked inside the container,
with `psql` and PostgreSQL 17.12, and not on a native install.
