**English** · [Português](README.pt-BR.md)

# Databases

SQL and PL/pgSQL from 2017 and 2018: the schema of an online store, and functions and triggers that audit
changes to a table and raise salaries. A C file from 2019 starts a DBMS simulator. The names of tables,
columns, functions and triggers are in English; the sample rows are as written, in Portuguese.

| | |
|---|---|
| Area | Databases |
| Language and tools | SQL and PL/pgSQL on PostgreSQL 17; C11 and GCC for the simulator |
| Runs in | `c-cpp`, plus the `postgres` service |

## Contents

| Folder | Topic | Files |
|---|---|---|
| [store-schema](store-schema/) | DDL: tables, primary keys and foreign keys | 1 script |
| [triggers/functions/audit-trigger](triggers/functions/audit-trigger/) | an audit trigger in PL/pgSQL | 2 scripts, 1 text file |
| [triggers/functions/salary-raise](triggers/functions/salary-raise/) | functions in PL/pgSQL and a trigger that changes the new row | 4 scripts |
| [triggers](triggers/) | notes with both trigger exercises | 1 text file |
| [dbms-simulator](dbms-simulator/) | the start of a DBMS simulator | 1 C file |

| File | What it does |
|---|---|
| `store-schema/create_schema.sql` | creates the database `iMarket2017` and the tables `customer`, `product`, `address` and `purchase_order`; each order points to a customer, a product and an address |
| `audit-trigger/employee.sql` | creates the table `employee` with eight sample employees, and the table `audit` |
| `audit-trigger/trigger_func.sql` | creates `audit_trig()` and the trigger `audit_trigger` that, before each insert, update or delete on `employee`, writes a row to `audit` with the event (1, 2 or 3) and the date |
| `salary-raise/update_n.sql` | `update_n(id, percent)` raises the salary of one row of `data` by a percentage |
| `salary-raise/update_salary.sql` | `update_10()` raises every salary in `data` by 10% |
| `salary-raise/function_trigger.sql` | `update_n_10()`, a trigger function that adds 10% to the salary of the new row |
| `salary-raise/trigger_func.sql` | the trigger `salary_tax`, which runs `update_n_10()` before each insert on `data` |
| `triggers/trigger_exercises.txt` | the first exercise again, and the second: the tables `available_flights` and `bookings`, a function `transaction()` that takes the seats of a booking from its flight or refuses it, and the trigger `purchase` that runs it before each booking |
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
psql -v ON_ERROR_STOP=1 -d store -f store-schema/create_schema.sql
mkdir -p build && gcc -std=c11 -Wall -Wextra -Wpedantic -o build/dbms dbms-simulator/dbms.c && build/dbms
PGHOST=localhost PGUSER=<user> PGPASSWORD=<password> PGDATABASE=postgres sh tests/run-tests.sh
```

These commands were checked inside the container, with `psql` and PostgreSQL 17.12, and not on a native
install.

## Tests

[tests/run-tests.sh](tests/run-tests.sh) creates an empty database for each case, loads the scripts in
order with `ON_ERROR_STOP`, runs a few queries and compares what they print with `tests/<case>.expected`:

- `schema`: the four tables and the three foreign keys of `purchase_order`;
- `audit`: inserts, updates and deletes one employee and reads the three rows the trigger wrote;
- `data`: runs `update_10()` and `update_n(2, 50)` on three rows, inserts a fourth through the trigger and
  reads the salaries;
- `flights`: loads the second exercise from the notes, without the lines that start with `//`, books five
  seats on flight 1, which has ten free, and five on flight 2, which has three, and reads the seats, the
  prices and the bookings: the first is taken and the second refused.

It then checks that `dbms.c` follows [.clang-format](../.clang-format) and runs the simulator. A failure
shows which script did not load, with the error of PostgreSQL, or the difference from the expected output.

## Limitations

- The functions in `salary-raise` use a table named `data` that is not in the repository. The test creates the
  smallest one they work on, with an `id` and a `salary`, in [tests/data_table.sql](tests/data_table.sql).
- The audit trigger writes the name of the employee in the column `user_name`, not the database user.
- `CREATE DATABASE iMarket2017` creates the database, but `psql` stays connected to the current one, so the
  tables are created there.
- The notes in `trigger_exercises.txt` mark each exercise with a `//` line, which is not SQL, so they load
  only without those lines.
- `dbms.c` does nothing yet.
