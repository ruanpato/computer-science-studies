**English** · [Português](README.pt-BR.md)

# The model of the online store

The entity-relationship model of the [store schema](../store-schema/README.md), and the normal forms applied to each of its
four tables, in one document: [model.md](model.md). A program compares the diagrams with the tables that PostgreSQL has, looks
for rows against each functional dependency, computes the keys and the normal forms, splits the tables and joins them back.

| | |
|---|---|
| Area | [Databases](../README.md) |
| Language and tools | Markdown with Mermaid; SQL on PostgreSQL 17; Python 3 with psycopg2; `unittest` and ruff |
| Runs in | `python`, with the `postgres` service |

Python fits because the sets of attributes of the theory are its `frozenset`, and the code reads like the definitions.

## What it asks

- Find the entities, the attributes, the keys and the relationships of the schema, and draw them with their cardinalities.
- Map the model to tables, and compare them with the schema.
- List the functional dependencies of each table, and look for sample rows against them.
- Check each table against 1NF, 2NF, 3NF and BCNF, and decompose it where it breaks one.
- Explain each normal form with a small case of the schema.

## Contents

| File | What it has |
|---|---|
| [model.md](model.md) | **the document**: entities, diagrams, mapping, dependencies, normal forms and the decomposed tables |
| [dependencies.toml](dependencies.toml) | the dependencies, with which ones the schema declares and which ones are assumptions |
| [sql/sample_data.sql](sql/sample_data.sql) | invented rows for the original tables |
| [sql/normalised_schema.sql](sql/normalised_schema.sql), [sql/migrate.sql](sql/migrate.sql) | the decomposed tables, and the copy of the rows |
| [sql/anomalies.sql](sql/anomalies.sql) | what goes wrong in tables that break the forms |
| [store_model/dependencies.py](store_model/dependencies.py) | closures, candidate keys, normal forms, decomposition and the lossless join |
| [store_model/mermaid.py](store_model/mermaid.py), [catalog.py](store_model/catalog.py) | the diagrams of a Markdown file, the tables of PostgreSQL, and their comparison |
| [store_model/database.py](store_model/database.py), [view.py](store_model/view.py), [cli.py](store_model/cli.py) | the queries, the output and the commands |

The original schema is read from [create_schema.sql](../store-schema/create_schema.sql), which stays as it is.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run databases/store-model test                     # start PostgreSQL, the unit tests and the runs of the command line
./run databases/store-model demo                     # play a scripted session, without input
./run databases/store-model run                      # list the commands
./run databases/store-model run forms                # the normal form of each table
./run databases/store-model run decompose address    # split one table, and join it back
./run databases/store-model shell                    # open a shell in the same image
./run --stop-services                                # stop the service when done
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

| Command | What it does |
|---|---|
| `diagram [files]` | maps the first diagram of a document to tables, and compares it with the original schema; compares the second one with the decomposed schema |
| `dependencies [table]` | looks for rows against each dependency, and shows two against each one that was rejected; `--sql` shows the queries |
| `forms [table]` | the candidate keys, the highest normal form, and what breaks the next one |
| `decompose [table]` | the splits, the keys of each part, the dependencies that no table has any more, and the rows joined back |
| `anomalies` | runs `sql/anomalies.sql` and shows each statement with its answer |

`--no-color`, before the command, and the `NO_COLOR` variable turn the colours off. `diagram`, `dependencies` and `decompose` end
with an error when something does not match.

Each command starts the database `store_model` over and leaves it there, with the schemas `original`, `normalised` and `variants`.
While the service runs, psql opens it:

```sh
docker compose --profile postgres exec postgres psql -U study store_model
```

### Natively

With a PostgreSQL server and a user that can create databases, in this folder:

| System | Requirements | Run |
|---|---|---|
| Linux | Python 3.13 or newer; `psycopg2` (`python3-psycopg2`); `ruff` for the tests | `PGHOST=localhost PGUSER=<user> PGPASSWORD=<password> PGDATABASE=postgres python3 -m store_model forms`; `sh tests/run-tests.sh` with the same variables |
| macOS | the same, with `psycopg2-binary` from PyPI and PostgreSQL from Homebrew (`brew install postgresql@17`) | the same |
| Windows | the same as Linux, in WSL | the same |

The scripts call `python`, which has to be Python 3. These commands were checked inside the container, with Python 3.14 and PostgreSQL
17.12, and not on a native install.

### Example

```text
$ ./run databases/store-model run forms address
table    1NF  2NF  3NF  BCNF  with the primary key as the only dependency
address  yes  yes  yes  no    BCNF

address
  candidate keys:
    {address_id}
    {postal_code, street, number}
    {street, number, city, state}
  breaks BCNF: {postal_code} -> {city, state}
    the left side contains no key, and the right side is part of one
```

## What comes out

| Table | Highest normal form | What happens to it |
|---|---|---|
| `customer` | BCNF | stays |
| `product` | 1NF: the description, the weight and the category depend on the name and the brand, and not on the colour | split into `product_model` and `product` |
| `address` | 3NF: the city and the state depend on the postal code | split into `place` and `address`; one dependency is no longer inside one table |
| `purchase_order` | BCNF | stays |

These forms follow from **assumptions** about what the columns mean, which the schema does not declare. With the primary keys alone, the
four tables are in BCNF. [model.md](model.md#4-functional-dependencies) lists them, one by one.

## Concepts

- **The entity-relationship model.** Entities with attributes and an identifier, and relationships with a minimum and a maximum on each
  side. A relationship between one and many becomes a foreign key in the table of the many.
- **Functional dependencies.** $X \to Y$ when two rows that are equal in $X$ are always equal in $Y$. Rows can refute one, and never prove it.
- **Closure and keys.** $X^+$ is everything that $X$ determines. A candidate key determines the whole table, and no part of it does.
- **Normal forms.** 1NF: no lists in a column. 2NF: no dependency on a part of a key. 3NF: none on something that is not a key. BCNF: the
  same, without the exception for the columns that are in a key.
- **Decomposition.** Splitting on the left side of what breaks the form gives back the same rows when joined. It may leave a dependency with
  its columns in two tables.

The full explanation is in [entities, relationships and normal forms](../notes/entities-and-normal-forms.md).

## Tests

```sh
./run databases/store-model test
```

- **The theory.** On 400 relations made at random, with up to five attributes, the closure is compared with every pair of rows that
  respects the dependencies, and the normal form with the definitions. The parts of each decomposition are in BCNF, and rows made at
  random come back from the join.
- **The diagrams.** The two documents match PostgreSQL, and each kind of mistake, such as a column, a type, a key or a cardinality, is
  found when it is put in a diagram. `tests/wrong-model.md` has several.
- **The claims.** The query behind each answer is compared with a comparison of every two rows. The documents have exactly the
  dependencies of `dependencies.toml`, and the normal forms that the program finds.
- **The command line.** The output of each command is compared with [tests/expected](tests/expected/), and the demo plays to the end.

A failure prints the difference. The tests use the databases `test_store_model` and `test_store_model_unit`, and drop them.

## Limitations

- The assumptions are a reading of the names of the columns. Nobody from a store confirmed them.
- The program reads the part of the Mermaid notation that these diagrams use, and refuses other lines. Mermaid has no mark for a key of
  several columns, so those are compared with the candidate keys and not with the diagram.
- The mapping covers entities and relationships between one and many, which is what this schema has.
- For 1NF the program sees that a column has a simple type. A text with a list inside looks like any other text.
- Every subset of the columns is tried, so the theory part is for tables of a dozen or so columns.
- The decomposed tables keep the types of the original ones, with prices in `REAL` and the password as text.

## Beyond the assignment

- **The theory as a program**, and not only a document: `forms` and `decompose` compute what the document says, and change with
  `dependencies.toml`. Change a line there and see what moves.
- **Denormalised variants in SQL**: `anomalies` shows the update, insertion and deletion anomalies next to the decomposed tables, a list
  inside a column, and what BCNF does not enforce.
- **What is true by chance**: `dependencies` counts the pairs of columns that look like a dependency in the sample rows, and are not claimed.
- **The diagrams cannot drift**: a change in the schema or in a diagram breaks the test.

## References

- HEUSER, C. A. Projeto de banco de dados. 6. ed. Bookman, 2009.
- ELMASRI, R.; NAVATHE, S. B. Sistemas de banco de dados. 4. ed. Pearson Addison Wesley, 2005.
- RAMAKRISHNAN, R.; GEHRKE, J. Sistemas de gerenciamento de banco de dados. 3. ed. McGraw-Hill, 2008.
- CHEN, P. P. The entity-relationship model: toward a unified view of data. ACM Transactions on Database Systems, 1(1), 1976.
- AHO, A. V.; BEERI, C.; ULLMAN, J. D. The theory of joins in relational databases. ACM Transactions on Database Systems, 4(3), 1979.

Where and when each entry was checked is in the [databases references](../../docs/references/databases.md).
