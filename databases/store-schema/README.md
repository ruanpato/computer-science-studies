**English** · [Português](README.pt-BR.md)

# Online store schema

The DDL of the database of an online store: customers, products, delivery addresses and orders, each in a
table with its primary key, and an order that points to the customer, the product and the address it
belongs to. It shows how tables, keys and foreign keys are declared in PostgreSQL.

| | |
|---|---|
| Area | [Databases](../README.md) |
| Language and tools | SQL on PostgreSQL 17, loaded with `psql` |
| Runs in | `c-cpp`, with the `postgres` service |

## What it asks

- Create the tables an online store needs to sell products: its customers, its products, the addresses
  it delivers to and the orders.
- Give each table a primary key, and link each order to its customer, its product and its address.

## Contents

| File | What it holds |
|---|---|
| [create_schema.sql](create_schema.sql) | creates the database `iMarket2017` and the tables `customer`, `product`, `address` and `purchase_order`, with three foreign keys from `purchase_order` |

```mermaid
erDiagram
    customer ||--o{ purchase_order : "places"
    product ||--o{ purchase_order : "is in"
    address ||--o{ purchase_order : "receives"
    customer {
        SERIAL customer_code PK
        VARCHAR name
        VARCHAR email
        VARCHAR password
        BIGINT cpf
    }
    product {
        INTEGER product_code PK
        VARCHAR name
        REAL price
        INTEGER stock
        CHAR promotion
    }
    address {
        SERIAL address_id PK
        INTEGER postal_code
        VARCHAR street
        VARCHAR city
    }
    purchase_order {
        SERIAL order_id PK
        DATE purchase_date
        DATE delivery_date
        REAL final_value
        INTEGER customer_code FK
        INTEGER product_code FK
        INTEGER address_id FK
    }
```

The diagram leaves out some columns: `product` also has a description, a colour, a weight, a category, a
brand and two image names, and `address` has a number and a state.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run databases/store-schema test     # start PostgreSQL, load the schema and check its tables and keys
./run databases/store-schema run      # load it into the database store_schema and list them
./run --stop-services                 # stop the service when done
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. While the service runs, open the database
with `docker compose --profile postgres exec postgres psql -U study store_schema`.

### Natively

With a PostgreSQL server and a user that can create databases, in this folder:

| System | Requirements | Load the schema |
|---|---|---|
| Linux | `postgresql` and `postgresql-client` from the package manager | `createdb store && psql -v ON_ERROR_STOP=1 -d store -f create_schema.sql` |
| macOS | PostgreSQL from Homebrew (`brew install postgresql@17`) | the same |
| Windows | WSL, with the Linux requirements | the same |

To run the test natively, see [the README of the area](../README.md#natively). These commands were checked
inside the container, with `psql` and PostgreSQL 17.12, and not on a native install.

### Example

```text
$ ./run databases/store-schema run
-- schema
   table_name
----------------
 address
 customer
 product
 purchase_order
(4 rows)

          conname           |   from_table   | to_table
----------------------------+----------------+----------
 fk_address                 | purchase_order | address
 fk_purchase_order_customer | purchase_order | customer
 fk_purchase_order_product  | purchase_order | product
(3 rows)

Loaded store-schema into the database store_schema. From the root of the repository, while the service runs:
  docker compose --profile postgres exec postgres psql -U study store_schema
./run --stop-services stops PostgreSQL.
```

## Concepts

- **Tables and types.** Each column has a type and, where it cannot be empty, `NOT NULL`: `VARCHAR(n)`
  for text of at most `n` characters, `INTEGER` and `BIGINT` for whole numbers, `REAL` for prices and
  `DATE` for days.
- **Primary keys.** `CONSTRAINT pk_customer PRIMARY KEY` names the key of each table. `SERIAL` makes a
  column that numbers new rows by itself; `product_code` is a plain `INTEGER`, so each product needs a code.
- **Foreign keys.** `FOREIGN KEY (customer_code) REFERENCES customer (customer_code)` makes PostgreSQL
  refuse an order whose customer does not exist.

The full explanation is in [DDL, triggers and PL/pgSQL](../notes/ddl-triggers-and-plpgsql.md), with this
schema as its worked example of keys. The complete model, with every column, the normal form of each table and sample
rows, is in [the model of the online store](../store-model/README.md).

## Tests

```sh
./run databases/store-schema test
```

The test creates an empty database, loads `create_schema.sql` with `ON_ERROR_STOP`, and compares the
tables and foreign keys PostgreSQL then lists with [../tests/schema.expected](../tests/schema.expected).
The [shared tests](../README.md#shared-tests) explain the scripts.

## Limitations

- `CREATE DATABASE iMarket2017` creates the database, but `psql` stays connected to the current one, so
  the tables are created there.
- An order holds one product and no quantity.
- Prices and order values are `REAL`, a floating-point type, so a value such as 10.10 is stored as the
  nearest binary fraction; `postal_code` is an `INTEGER`, which drops the leading zeros of a postal code.
- `password` holds the password as text.
- The schema has no sample rows.
