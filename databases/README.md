**English** · [Português](README.pt-BR.md)

# Databases

SQL and PL/pgSQL from 2017 and 2018: the schema of an online store, and functions and triggers that audit
changes to a table and raise salaries. A C file from 2019 starts a DBMS simulator. Table and column names are
in Portuguese.

| | |
|---|---|
| Area | Databases |
| Language and tools | SQL and PL/pgSQL on PostgreSQL 17; C11 and GCC for the simulator |
| Runs in | `c-cpp`, plus the `postgres` service |

## Contents

| Folder | Topic | Files |
|---|---|---|
| [schema](schema/) | DDL: tables, primary keys and foreign keys | 1 script |
| [triggers/functions/audit-trigger](triggers/functions/audit-trigger/) | an audit trigger in PL/pgSQL | 2 scripts, 1 text file |
| [triggers/functions/salary-raise](triggers/functions/salary-raise/) | functions in PL/pgSQL and a trigger that changes the new row | 4 scripts |
| [triggers](triggers/) | notes with both trigger exercises | 1 text file |
| [dbms-simulator](dbms-simulator/) | the start of a DBMS simulator | 1 C file |

| File | What it does |
|---|---|
| `schema/create_schema.sql` | creates the database `iMarket2017` and the tables `cliente`, `produto`, `endereco` and `pedido`; each order points to a customer, a product and an address |
| `audit-trigger/employee.sql` | creates the table `empregado` with eight sample employees, and the table `auditoria` |
| `audit-trigger/trigger_func.sql` | creates `auditoriaTrig()` and a trigger that, before each insert, update or delete on `empregado`, writes a row to `auditoria` with the event (1, 2 or 3) and the date |
| `salary-raise/update_n.sql` | `atualizaN(id, percent)` raises the salary of one row of `dados` by a percentage |
| `salary-raise/update_salary.sql` | `atualiza10()` raises every salary in `dados` by 10% |
| `salary-raise/function_trigger.sql` | `atualizaN10()`, a trigger function that adds 10% to the salary of the new row |
| `salary-raise/trigger_func.sql` | the trigger `impostoSalario`, which runs `atualizaN10()` before each insert on `dados` |
| `triggers/trigger_exercises.txt` | the first exercise again, and the second: tables of flights and bookings, a function `transacao()` that takes the seats of a booking, and the start of its trigger |
| `audit-trigger/trigger_exercises.txt` | a copy of `triggers/trigger_exercises.txt` |
| `dbms-simulator/dbms.c` | an empty `main`; the simulator is built in a later work |

## How to run

### In a container

From the root of the repository:

```sh
./run databases test       # load every script into a new database and check the results
./run --stop-services      # stop PostgreSQL when done
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. To try the scripts by hand, while the service
runs:

```sh
docker compose --profile postgres exec postgres psql -U study study
```

### Natively

The scripts need a PostgreSQL server (17 was tested) and a user that can create databases; the simulator
needs a C compiler. In this folder:

| System | Requirements | Load and run |
|---|---|---|
| Linux | `postgresql`, `postgresql-client` and `gcc` from the package manager | see below |
| macOS | PostgreSQL from Homebrew (`brew install postgresql@17`) and the Xcode Command Line Tools | see below |
| Windows | WSL, with the Linux requirements | see below |

```sh
createdb store
psql -v ON_ERROR_STOP=1 -d store -f schema/create_schema.sql
mkdir -p build && gcc -std=c11 -Wall -Wextra -o build/dbms dbms-simulator/dbms.c && build/dbms
PGHOST=localhost PGUSER=<user> PGPASSWORD=<password> PGDATABASE=postgres sh tests/run-tests.sh
```

These commands were checked inside the container, with `psql` and PostgreSQL 17.12, and not on a native
install.

## Tests

[tests/run-tests.sh](tests/run-tests.sh) creates an empty database for each case, loads the scripts in
order with `ON_ERROR_STOP`, runs a few queries and compares what they print with `tests/<case>.expected`:

- `schema`: the four tables and the three foreign keys of `pedido`;
- `auditoria`: inserts, updates and deletes one employee and reads the three rows the trigger wrote;
- `dados`: runs `atualiza10()` and `atualizaN(2, 50)` on three rows, inserts a fourth through the trigger and
  reads the salaries.

It then runs the simulator. A failure shows which script did not load, with the error of PostgreSQL, or the
difference from the expected output.

## Limitations

- The functions in `dados` use a table named `dados` that is not in the repository. The test creates the
  smallest one they work on, with an `id` and a `salary`, in [tests/data_table.sql](tests/data_table.sql).
- The audit trigger writes the name of the employee in the column `usuario`, not the database user.
- `CREATE DATABASE iMarket2017` creates the database, but `psql` stays connected to the current one, so the
  tables are created there.
- The second exercise of `triggers/trigger_exercises.txt` does not load: the notes use `//` comments, the trigger is
  not finished, and `transacao()` checks the seats of whichever flight the table returns first, not of the
  flight of the booking.
- `dbms.c` does nothing yet.
