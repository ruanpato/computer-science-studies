**English** · [Português](README.pt-BR.md)

# Functions and triggers

Two trigger exercises and a set of salary functions in PL/pgSQL: a trigger that writes every insert,
update and delete on a table of employees to an audit table, functions and a trigger that raise salaries,
and a trigger that takes the seats of a flight booking or refuses it. It shows what a trigger receives,
what it can change and what its return value means.

| | |
|---|---|
| Area | [Databases](../README.md) |
| Language and tools | SQL and PL/pgSQL on PostgreSQL 17, loaded with `psql` |
| Runs in | `c-cpp`, with the `postgres` service |

## What it asks

- **Audit (exercise 1).** Keep a log of the changes to a table of employees: for each insert, update or
  delete, write the row, a code for the event and the date to an audit table.
- **Salary raises.** A function that raises every salary by 10%, another that raises the salary of one
  row by a given percentage, and a trigger that adds 10% to the salary of each new row.
- **Flight bookings (exercise 2).** Before a booking is stored, take its passengers from the free seats of
  its flight and raise the price of the flight by 50; when there are not enough seats, refuse the booking.

## Contents

| File | What it holds |
|---|---|
| [functions/audit-trigger/employee.sql](functions/audit-trigger/employee.sql) | the table `employee` with eight sample employees, and the table `audit` |
| [functions/audit-trigger/trigger_func.sql](functions/audit-trigger/trigger_func.sql) | `audit_trig()` and the trigger `audit_trigger`, which run before each insert, update or delete on `employee` and write a row to `audit` with the event (1, 2 or 3) and the date |
| [functions/salary-raise/update_salary.sql](functions/salary-raise/update_salary.sql) | `update_10()`, which raises every salary in `data` by 10% |
| [functions/salary-raise/update_n.sql](functions/salary-raise/update_n.sql) | `update_n(id, percent)`, which raises the salary of one row of `data` by a percentage |
| [functions/salary-raise/function_trigger.sql](functions/salary-raise/function_trigger.sql) | `update_n_10()`, a trigger function that adds 10% to the salary of the new row |
| [functions/salary-raise/trigger_func.sql](functions/salary-raise/trigger_func.sql) | the trigger `salary_tax`, which runs `update_n_10()` before each insert on `data` |
| [trigger_exercises.txt](trigger_exercises.txt) | notes with both exercises: the first as in `audit-trigger`, and the second, with the tables `available_flights` and `bookings`, the function `transaction()` and the trigger `purchase` |
| [functions/audit-trigger/trigger_exercises.txt](functions/audit-trigger/trigger_exercises.txt) | a copy of the notes |

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run databases/triggers test     # start PostgreSQL, fire each trigger and check the rows it leaves
./run databases/triggers run      # load the exercises into the database triggers and fire the triggers
./run --stop-services             # stop the service when done
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. While the service runs, open the database
with `docker compose --profile postgres exec postgres psql -U study triggers` and try a change of your own,
for example `UPDATE employee SET salary = 1600 WHERE id = 1;` followed by `SELECT * FROM audit;`.

### Natively

With a PostgreSQL server and a user that can create databases, in this folder:

| System | Requirements | Load the audit exercise |
|---|---|---|
| Linux | `postgresql` and `postgresql-client` from the package manager | `createdb triggers && psql -v ON_ERROR_STOP=1 -d triggers -f functions/audit-trigger/employee.sql -f functions/audit-trigger/trigger_func.sql` |
| macOS | PostgreSQL from Homebrew (`brew install postgresql@17`) | the same |
| Windows | WSL, with the Linux requirements | the same |

The salary functions load the same way, after a table `data` such as the one in
[../tests/data_table.sql](../tests/data_table.sql). To run the tests natively, see
[the README of the area](../README.md#natively). These commands were checked inside the container, with
`psql` and PostgreSQL 17.12, and not on a native install.

### Example

```text
$ ./run databases/triggers run
-- audit
 employee_id | salary  | event | user_name | today
-------------+---------+-------+-----------+-------
           9 | 4000.00 |     1 | Iara      | t
           9 | 4400.00 |     2 | Iara      | t
           9 | 4400.00 |     3 | Iara      | t
(3 rows)

-- data
 update_10
-----------

(1 row)

 update_n
----------

(1 row)

 id | salary
----+--------
  1 |   1100
  2 |   3300
  3 |   3300
  4 |   4400
(4 rows)

-- flights
 num_flight | number_of_free_seats | price
------------+----------------------+-------
          0 |                  100 |    10
          1 |                    5 |  1140
          2 |                    3 | 10090
(3 rows)

 num_flight | passenger
------------+-----------
          1 |         5
(1 row)

Loaded triggers into the database triggers. From the root of the repository, while the service runs:
  docker compose --profile postgres exec postgres psql -U study triggers
./run --stop-services stops PostgreSQL.
```

`audit` holds one row per change to Iara, the employee the test inserts, updates and deletes. In `data`,
`update_10()` raised 1000, 2000 and 3000 by 10%, `update_n(2, 50)` raised the second row by half again,
and the trigger turned the 4000 of the new row into 4400. The booking of five seats on flight 1 was taken;
the one on flight 2, which has three seats, was refused.

## Concepts

- **Functions in PL/pgSQL.** `CREATE FUNCTION ... AS $$ ... $$ LANGUAGE plpgsql` stores a block of code in
  the database; `update_n(integer, real)` reads its arguments as `$1` and `$2`.
- **Row triggers.** `BEFORE INSERT ... FOR EACH ROW` runs a function once per row, before the row is
  written. The function sees the new row as `NEW` and the old one as `OLD`, and `TG_OP` tells which
  operation fired it.
- **What the return value does.** Returning `NEW` writes the row, changed or not, as `update_n_10()` does
  with the salary; returning `NULL` skips the row, as `transaction()` does with a booking it refuses.

The full explanation is in [DDL, triggers and PL/pgSQL](../notes/ddl-triggers-and-plpgsql.md), which
follows these three triggers step by step.

## Tests

```sh
./run databases/triggers test
```

Three cases, each in a new, empty database, compared with their expected files in [../tests](../tests/):

- `audit`: inserts, updates and deletes one employee and reads the three rows the trigger wrote;
- `data`: runs `update_10()` and `update_n(2, 50)` on three rows, inserts a fourth through the trigger and
  reads the salaries;
- `flights`: loads the second exercise from the notes, books five seats on flight 1, which has ten free,
  and five on flight 2, which has three, and reads the seats, the prices and the bookings.

The [shared tests](../README.md#shared-tests) explain the scripts.

## Limitations

- The audit trigger writes the name of the employee in the column `user_name`, not the database user.
- The salary functions use a table named `data` that is not in the repository. The tests create the
  smallest one they work on, with an `id` and a `salary`, in
  [../tests/data_table.sql](../tests/data_table.sql).
- The notes mark each exercise with a `//` line, which is not SQL, so they load only without those lines,
  and `functions/audit-trigger` keeps a second copy of them.
- Two bookings of the same flight at the same time can both pass the check of `transaction()`: each reads
  the free seats before the other has taken them, and the flight ends with fewer than zero. Reading the
  row with `SELECT ... FOR UPDATE` would make the second booking wait for the first.
