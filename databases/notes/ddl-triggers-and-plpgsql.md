**English** · [Português](ddl-triggers-and-plpgsql.pt-BR.md)

# DDL, triggers and PL/pgSQL

A relational database keeps its data in tables that SQL declares (DDL, the data definition language), and
it can run code of its own, written in PL/pgSQL in PostgreSQL, when a row changes. This note follows the
tables of an online store and three triggers: one that audits changes, one that raises a salary and one
that takes the seats of a flight booking.

**Before reading:** what a table, a row and a column are, and the statements `SELECT`, `INSERT`, `UPDATE`
and `DELETE`.
**In this repository:** the works of [databases](../README.md): the
[online store schema](../store-schema/README.md) and the [functions and triggers](../triggers/README.md).

## Tables and keys

`CREATE TABLE` names a table and its columns, and gives each column a type: `INTEGER` for whole numbers,
`VARCHAR(50)` for text of at most 50 characters, `DATE` for a day, `REAL` for a number with a fraction.
`NOT NULL` forbids an empty value. Two kinds of constraint tie the rows together:

- a **primary key** is a column, or a set of columns, whose value is different in every row and never
  empty, so it identifies one row;
- a **foreign key** is a column whose value must be the primary key of a row of another table, so it
  points to that row.

`SERIAL` is an `INTEGER` whose default value comes from a sequence, so each new row gets the next number
without naming it.

### Worked example: an order without its customer

[store-schema/create_schema.sql](../store-schema/create_schema.sql) declares the customers and the orders:

```sql
CREATE TABLE customer (
    customer_code SERIAL CONSTRAINT pk_customer PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    ...
);

CREATE TABLE purchase_order (
    order_id SERIAL CONSTRAINT pk_purchase_order PRIMARY KEY,
    ...
    customer_code INTEGER NOT NULL,
    CONSTRAINT fk_purchase_order_customer FOREIGN KEY (customer_code) REFERENCES customer (customer_code),
    ...
);
```

```mermaid
erDiagram
    customer ||--o{ purchase_order : "places"
    customer {
        SERIAL customer_code PK
        VARCHAR name
    }
    purchase_order {
        SERIAL order_id PK
        INTEGER customer_code FK
    }
```

With the tables empty, an order for customer 42 is refused, because no row of `customer` has that key:

```text
=> INSERT INTO purchase_order (delivery_date, purchase_date, final_value, customer_code, product_code, address_id)
   VALUES ('2017-12-01', '2017-11-20', 99.9, 42, 1, 1);
ERROR:  insert or update on table "purchase_order" violates foreign key constraint "fk_purchase_order_customer"
DETAIL:  Key (customer_code)=(42) is not present in table "customer".
```

The error names the constraint, which is why the schema names each one with `CONSTRAINT`; without a name,
PostgreSQL makes one up. An order needs its customer, its product and its address to exist first, so they
are inserted in that order, and a customer with orders cannot be deleted while they point to it.

### In the code

`purchase_order` has three foreign keys, one to each of the other tables. `product_code` is a plain
`INTEGER` primary key, without `SERIAL`, so each product is inserted with its code.

## Functions in PL/pgSQL

A function stores a block of code in the database under a name. Its body is a string, written between
`$$` and `$$` so that the quotes inside need no escaping, in a language named at the end:

```sql
CREATE FUNCTION update_n(INTEGER, REAL)
RETURNS VOID AS $$
BEGIN
    UPDATE data
    SET salary = salary + salary * (($2) / 100)
    WHERE id = $1;
END;
$$ LANGUAGE plpgsql;
```

The arguments have no names here, so the body reads them by position, `$1` and `$2`. `RETURNS VOID` means
the function returns nothing, and `SELECT update_n(2, 50);` calls it: psql prints a column with an empty
value. A raise by $p$ percent turns a salary $s$ into

$$
s' = s + s \cdot \frac{p}{100}
$$

### Worked example: two raises

[triggers/functions/salary-raise](../triggers/functions/salary-raise/) has `update_10()`, which multiplies
every salary by 1.1, and `update_n(id, percent)`. The test runs both on a table of three rows:

| `id` | salary at the start | after `SELECT update_10();` | after `SELECT update_n(2, 50);` |
|---|---|---|---|
| 1 | 1000 | 1100 | 1100 |
| 2 | 2000 | 2200 | 3300 |
| 3 | 3000 | 3300 | 3300 |

For row 2, $2200 + 2200 \cdot 50/100 = 3300$. The column is `REAL`, a floating-point type that keeps
about six significant digits, so these values print as whole numbers.

## Triggers

A trigger ties a function to a table and to the events that fire it:

```sql
CREATE TRIGGER salary_tax
BEFORE INSERT ON data
FOR EACH ROW EXECUTE PROCEDURE update_n_10();
```

- `BEFORE` runs the function before the row is written; `AFTER`, once it has been written.
- `INSERT`, `UPDATE` and `DELETE`, joined by `OR`, are the events.
- `FOR EACH ROW` runs the function once per row the statement touches; `FOR EACH STATEMENT` runs it once
  per statement.
- `EXECUTE PROCEDURE` is the older spelling of `EXECUTE FUNCTION`, which PostgreSQL 11 introduced; both
  are accepted.

A trigger function takes no arguments and is declared `RETURNS TRIGGER`. Inside it, `NEW` is the row being
inserted or the new version of an updated row, `OLD` is the row being deleted or the old version of an
updated row, and `TG_OP` holds the name of the event: `'INSERT'`, `'UPDATE'` or `'DELETE'`.

### How it works

For each row of an `INSERT` on a table with a `BEFORE ... FOR EACH ROW` trigger:

1. PostgreSQL builds the new row from the values of the statement.
2. It calls the trigger function with that row as `NEW`.
3. If the function returns `NULL`, the row is skipped: nothing is written and the statement moves on.
4. Otherwise it writes the row the function returned, with any change the function made to it, and checks
   the constraints of the table.
5. Then it runs the `AFTER` triggers, whose return value is ignored.

For a `DELETE`, the function has to return a row that is not `NULL`, by convention `OLD`, for the delete
to go on.

### Worked example: a trigger that changes the new row

`update_n_10()` changes the salary of `NEW` and returns it:

```sql
CREATE FUNCTION update_n_10()
RETURNS TRIGGER AS $$
BEGIN
    NEW.salary = NEW.salary * 1.1;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
```

`INSERT INTO data VALUES (4, 4000);` builds the row (4, 4000), the trigger turns it into (4, 4400), and
(4, 4400) is the row stored. The statement never said 4400.

### Worked example: a trigger that audits

[audit_trig()](../triggers/functions/audit-trigger/trigger_func.sql) runs before each insert, update and
delete on `employee` and writes a row to `audit`, with a code for the event and the date:

| `TG_OP` | row written to `audit` | event | the function returns |
|---|---|---|---|
| `'INSERT'` | `NEW` | 1 | `NEW` |
| `'UPDATE'` | `NEW` | 2 | `NEW` |
| `'DELETE'` | `OLD` | 3 | `OLD` |

The test inserts Iara with a salary of 4000, raises it to 4400 and deletes her. `audit` then holds three
rows for employee 9: (4000, event 1), (4400, event 2) and (4400, event 3). The delete writes `OLD`, since a
deleted row has no new version.

### Worked example: a trigger that refuses a row

`transaction()`, in the second exercise of the
[notes](../triggers/trigger_exercises.txt), runs before each booking:

```mermaid
flowchart TD
    A[INSERT INTO bookings] --> B[read and lock the row of the flight of NEW]
    B --> C{free seats >= passengers?}
    C -- yes --> D[take the seats and add 50 to the price]
    D --> E[RETURN NEW: the booking is stored]
    C -- no --> F[RETURN NULL: the booking is skipped]
```

Flight 1 has 10 free seats and a price of 1090; flight 2 has 3 seats and a price of 10090. A booking of 5
passengers on flight 1 passes the check, leaves 5 seats and a price of 1140, and is stored. A booking of 5
on flight 2 fails the check: the function returns `NULL`, psql reports `INSERT 0 0`, and neither the
flight nor `bookings` changes.

### Two bookings at the same time

`transaction()` reads the free seats and then updates them. Without a lock, two sessions that book the
last three seats of flight 2 at the same time can both read 3 before either has taken them, and the flight
ends with -3:

```mermaid
sequenceDiagram
    participant A as session A
    participant DB as available_flights
    participant B as session B
    A->>DB: read flight 2: 3 seats
    B->>DB: read flight 2: 3 seats
    A->>DB: take 3 seats (row locked until A commits)
    B->>DB: take 3 seats: waits for A
    A->>DB: commit, 0 seats
    B->>DB: takes 3 seats: -3
```

`transaction()` reads with `SELECT * INTO r FROM available_flights WHERE num_flight = NEW.num_flight FOR
UPDATE;`, which locks the row as it reads it, so the second session waits at its read, then sees 0 seats
and its booking is refused. The test `flights-concurrent` books the last three seats from two sessions at
the same time, and flight 2 ends with 0 seats and one booking.

## Common mistakes

- **A trigger function without `RETURN`.** PostgreSQL stops the statement with "control reached end of
  trigger procedure without RETURN".
- **Changing `NEW` in an `AFTER` trigger.** The row is already written, so the change is lost: an
  `AFTER INSERT` version of `update_n_10()` leaves 4000 in the table.
- **`SELECT ... INTO` without `WHERE`.** It reads whichever row the table returns first, not the one the
  trigger is about.
- **A reserved word as a name.** `CREATE TABLE order (...)` is a syntax error; the schema calls the table
  `purchase_order`.
- **Money in `REAL`.** A floating-point type stores the nearest binary fraction; `NUMERIC(10, 2)` keeps
  cents exact, as `DECIMAL(10, 2)` does for the salaries of `employee`.
- **Reading and then updating without a lock.** Two sessions can read the same value. `FOR UPDATE` on the
  read prevents it, and so does a single `UPDATE` whose `WHERE` checks the seats, followed by
  `IF NOT FOUND THEN RETURN NULL;`.

## Check yourself

1. What does PostgreSQL answer to an order whose `address_id` is not in `address`, and which constraint
   does the error name?
2. Why does the test expect 4400 for the row of `data` inserted with 4000?
3. In a `DELETE`, `NEW` is `NULL`. What happens to a delete on `employee` if `audit_trig()` returns `NEW`
   in its `'DELETE'` branch?
4. After `./run databases/triggers run`, book 10 seats on flight 1 in psql. What do `available_flights`
   and `bookings` show, and why?
5. Recreate `salary_tax` as `AFTER INSERT`, insert a row with a salary of 1000 and read it back. Which
   salary is stored?

## References

The ISBNs and where each entry was checked are in the
[databases references](../../docs/references/databases.md).

- ELMASRI, R.; NAVATHE, S. B. Sistemas de banco de dados. 4. ed. Pearson Addison Wesley, 2005. For the
  relational model, keys, SQL and triggers.
- HEUSER, C. A. Projeto de banco de dados. 6. ed. Bookman, 2009. For designing a schema, in a book written
  in Portuguese.
- SILBERSCHATZ, A.; KORTH, H. F.; SUDARSHAN, S. Sistema de banco de dados. 5. ed. Elsevier, 2006. For SQL,
  integrity constraints, triggers and concurrency control.
- RAMAKRISHNAN, R.; GEHRKE, J. Sistemas de gerenciamento de banco de dados. 3. ed. McGraw-Hill, 2008. For
  transactions and locks.
- THE POSTGRESQL GLOBAL DEVELOPMENT GROUP. PostgreSQL 17 Documentation. The pages on constraints, PL/pgSQL,
  trigger functions, `CREATE TRIGGER` and the locking clause of `SELECT`, for PostgreSQL 17.12.
