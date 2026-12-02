**English** · [Português](model.pt-BR.md)

# The model of the online store

What the four tables of [create_schema.sql](../store-schema/create_schema.sql) say, drawn as an
entity-relationship model, and how far each one is from the normal forms. What a normal form is, and how to
check one by hand, is in
[entities, relationships and normal forms](../notes/entities-and-normal-forms.md). The program of this folder
checks the diagrams, the dependencies and the tables below against PostgreSQL: see the [README](README.md).

## 1. Entities, attributes and identifiers

| Entity | One of them is | Identifier | Other attributes that identify one |
|---|---|---|---|
| `customer` | a person with an account in the store | `customer_code`, a number that the database gives | `cpf` and `email`, as assumed in section 4 |
| `product` | something the store sells in one colour | `product_code`, chosen by the store | `name`, `brand` and `color` together |
| `address` | a place where an order can be delivered | `address_id`, a number that the database gives | `postal_code`, `street` and `number` together; `street`, `number`, `city` and `state` together |
| `purchase_order` | one purchase of one product | `order_id`, a number that the database gives | none: the same customer can buy the same thing twice on the same day |

A CPF is the number of a person in the Brazilian taxpayer registry. `name` is not an identifier of a customer,
and neither is it one of a product: two people, or two brands, can use the same one.

## 2. Relationships and the diagram

An order ties the other three together. Each relationship is read in the two directions:

| Relationship | From the one to the orders | From the order to the one |
|---|---|---|
| a customer places orders | none or many: an account may not have ordered yet | exactly one |
| a product is in orders | none or many: nobody bought it yet | exactly one |
| an address receives orders | none or many | exactly one |

```mermaid
erDiagram
    customer ||--o{ purchase_order : "places"
    product ||--o{ purchase_order : "is in"
    address ||--o{ purchase_order : "receives"
    customer {
        SERIAL customer_code PK
        VARCHAR(50) name
        VARCHAR(30) email UK
        VARCHAR(30) password
        BIGINT cpf UK
    }
    product {
        INTEGER product_code PK
        VARCHAR(100) name
        VARCHAR(400) description
        VARCHAR(15) color
        INTEGER stock
        VARCHAR(10) weight
        VARCHAR(15) category
        REAL price
        VARCHAR(20) brand
        CHAR(1) promotion
        VARCHAR(40) img_list
        VARCHAR(40) img_promo
    }
    address {
        SERIAL address_id PK
        INTEGER postal_code
        VARCHAR(50) street
        VARCHAR(5) number
        VARCHAR(20) city
        VARCHAR(20) state
    }
    purchase_order {
        SERIAL order_id PK
        DATE purchase_date
        DATE delivery_date
        REAL final_value
    }
```

In this notation the symbol next to an entity says how many of it there are: `||` is exactly one, and `o{` is none
or many. `PK` marks the identifier, and `UK` another attribute that identifies a row by itself. The diagram is
conceptual: it has no foreign keys, because the lines already say what belongs to what.

## 3. From the model to tables

Two rules are enough here:

1. **An entity becomes a table.** Its attributes are the columns, and its identifier is the primary key.
2. **A relationship between one and many becomes a foreign key in the table of the many.** The identifier of the one
   is copied there, and cannot be empty, because each order has exactly one customer, one product and one address.

The second rule gives `purchase_order` the columns `customer_code`, `product_code` and `address_id`, and its
foreign keys. The command `diagram` applies the rules to the diagram and compares the result with what PostgreSQL
has after loading the schema:

| | The model, mapped | The schema |
|---|---|---|
| Tables, columns and types | 4 tables, 30 columns | the same |
| Primary keys | `customer_code`, `product_code`, `address_id`, `order_id` | the same |
| Foreign keys | 3, none of which can be empty | the same |
| `cpf` and `email` of a customer are unique | yes | not declared: two accounts can have the same CPF |

Two things cannot be read in the tables, and the model does not have them either:

- **An address has no owner.** A customer is tied to an address only by an order that was sent there.
- **An order has one product and no quantity.** An order with several products would be a relationship between many
  and many, which a third rule maps to a table of its own, with the identifiers of both sides as its key.
  `anomalies` shows that table, `order_item`.

## 4. Functional dependencies

`{postal_code}` determines `{city, state}` when two rows with the same postal code always have the same city and the
same state. It is a statement about what the data means, for all the rows that the table may have one day. Two kinds
of it are used here:

- a **key** is declared in the schema. PostgreSQL refuses rows against it;
- an **assumption** is how this document reads the names of the columns. The schema does not say it, and nothing
  refuses rows against it. Someone who knows the store could say that one of them is wrong, and the normal forms would
  change with it.

| Table | Dependency | Where it comes from |
|---|---|---|
| `customer` | `{customer_code} -> {name, email, password, cpf}` | key |
| | `{cpf} -> {customer_code}` | assumption: a CPF belongs to one person, and a person has one account |
| | `{email} -> {customer_code}` | assumption: a person signs in with the e-mail |
| `product` | `{product_code} -> {name, description, color, stock, weight, category, price, brand, promotion, img_list, img_promo}` | key |
| | `{name, brand} -> {description, weight, category}` | assumption: a model is its name within its brand, and its colours differ only in colour |
| | `{name, color, brand} -> {product_code}` | assumption: each colour of a model has one code |
| `address` | `{address_id} -> {postal_code, street, number, city, state}` | key |
| | `{postal_code} -> {city, state}` | assumption: a postal code belongs to one city |
| | `{street, number, city, state} -> {postal_code}` | assumption: a city has no two streets with the same name, and a building has one postal code |
| | `{postal_code, street, number} -> {address_id}` | assumption: an address is registered once, and its orders share it |
| `purchase_order` | `{order_id} -> {delivery_date, purchase_date, final_value, customer_code, product_code, address_id}` | key |

These may look true, and are not. The reasons are a reading of the data too:

| Table | Not a dependency | Because |
|---|---|---|
| `customer` | `{name} -> {cpf}` | two people can have the same name |
| | `{password} -> {customer_code}` | two people can choose the same password |
| `product` | `{name} -> {brand}` | another brand can use the same name |
| | `{brand} -> {category}` | a brand can sell socks and robot dogs |
| | `{name, brand} -> {price}` | a colour can cost more than another |
| | `{img_list} -> {product_code}` | two products can share a picture |
| `address` | `{city} -> {state}` | two states can have a city with the same name |
| | `{postal_code} -> {street}` | a small city has one postal code for all its streets |
| | `{street, city, state} -> {postal_code}` | a long avenue has several postal codes |
| `purchase_order` | `{product_code} -> {final_value}` | the price changes, and the order keeps the one that was paid |
| | `{customer_code} -> {address_id}` | a customer can send a present |
| | `{purchase_date} -> {delivery_date}` | the delivery depends on where it goes |
| | `{delivery_date, purchase_date, final_value, customer_code, product_code, address_id} -> {order_id}` | a customer can order the same thing twice on the same day |

### What the rows can say

A query finds the groups of rows that are equal on the left and not on the right:

```sql
SELECT postal_code
FROM address
GROUP BY postal_code
HAVING COUNT(DISTINCT (city, state)) > 1;
```

One group is enough to **refute** a dependency. An empty answer **proves nothing**: it says that these rows do not
contradict it, and the next one may. The [sample rows](sql/sample_data.sql) do not contradict any dependency of the
first table, and have two rows against each one of the second. They also have dependencies by accident. In them the
name of a product determines its category, as 41 other pairs of columns of `product` do, because six products are few. None of those
was taken as a dependency.

## 5. The normal forms, table by table

Under the dependencies of section 4:

| Table | 1NF | 2NF | 3NF | BCNF |
|---|---|---|---|---|
| `customer` | yes | yes | yes | yes |
| `product` | yes | no | no | no |
| `address` | yes | yes | yes | no |
| `purchase_order` | yes | yes | yes | yes |

Without the assumptions, with the primary key as the only dependency of each table, the four are in BCNF. A normal form
is not a property of the `CREATE TABLE`: it depends on what the columns mean.

### First normal form

Every column has a simple type and holds one value, and every table has a key, so the four are in 1NF. Three columns are
close to the line: `weight` is a text such as `450 g`, which holds a number and a unit, and `img_list` and `img_promo`
are two pictures. Each of those texts is used as a whole, and the two pictures have different uses and a fixed number of
columns, so none of them is a list.

### `customer` and `purchase_order`: BCNF

`customer_code`, `cpf` and `email` are three candidate keys, and each dependency has one of them on the left.
`purchase_order` has one dependency, and its left side is the key. There is nothing to split.

`final_value` looks like a copy of the price of the product. It is the price on the day of the purchase, and the one in
`product` changes, so the order needs its own.

### `product`: not in 2NF

The candidate keys are `product_code` and `name`, `color` and `brand` together. Two of those three are enough to know the
description, the weight and the category, which are in no key: a dependency on a part of a key, which 2NF does not allow.
The umbrella that comes in black and in yellow has its description written twice, and a change in one row leaves the other
behind.

Someone who looks only at the primary key, `product_code`, sees another path to the same place: the code determines the
name and the brand, which determine the description. That is a transitive dependency, and the table would stop at 2NF. The
definitions used here look at every candidate key. The split is the same.

```text
product (product_code, name, description, color, stock, weight, category, price, brand, promotion, img_list, img_promo)
    split on name, brand
product_model (name, brand, description, weight, category)
product       (product_code, name, brand, color, stock, price, promotion, img_list, img_promo)
```

Each part now has only keys on the left of its dependencies: both are in BCNF. `name` and `brand` stay in `product`, as a
foreign key to the model.

### `address`: in 3NF, and not in BCNF

This one has three candidate keys: `address_id`; `postal_code`, `street` and `number`; and `street`, `number`, `city` and
`state`. Every column is in one of them. `postal_code` determines the city and the state, and is not a key. 3NF allows
that, because the city and the state are part of a key. BCNF does not, and the repetition is there: the state of Mudville
is written once for each address of the city.

```text
address (address_id, postal_code, street, number, city, state)
    split on postal_code
place   (postal_code, city, state)
address (address_id, postal_code, street, number)
```

The split has a price. `{street, number, city, state} -> {postal_code}` has its left side in two tables now, and no key
can enforce it. The same building can be registered with two postal codes, and only a query with a join sees it.

Because the table has an `address_id`, another split keeps every dependency inside a table, with the three in BCNF:

```text
place    (postal_code, city, state)
address  (address_id, street, number, city, state)
coded_as (address_id, postal_code)
```

It writes the city and the state in each address again, and no key keeps them equal to the ones of the postal code. The
repetition moved from one table to two, where BCNF, which looks at one table at a time, does not see it.

So the choice is between problems. The schema as it was, with `UNIQUE` on each candidate key, refuses a building with two
postal codes and accepts a postal code in two cities. The decomposed one is the opposite. A store that buys a table of postal
codes wants the second, and one that types addresses in by hand may want the first.

## 6. The decomposed tables

[normalised_schema.sql](sql/normalised_schema.sql) has the result, with the same names and types, and each candidate key
declared as `PRIMARY KEY` or `UNIQUE`:

```mermaid
erDiagram
    product_model ||--o{ product : "comes in"
    place ||--o{ address : "has"
    customer ||--o{ purchase_order : "places"
    product ||--o{ purchase_order : "is in"
    address ||--o{ purchase_order : "receives"
    customer {
        SERIAL customer_code PK
        VARCHAR(50) name
        VARCHAR(30) email UK
        VARCHAR(30) password
        BIGINT cpf UK
    }
    product_model {
        VARCHAR(100) name PK
        VARCHAR(20) brand PK
        VARCHAR(400) description
        VARCHAR(10) weight
        VARCHAR(15) category
    }
    product {
        INTEGER product_code PK
        VARCHAR(100) name FK
        VARCHAR(20) brand FK
        VARCHAR(15) color
        INTEGER stock
        REAL price
        CHAR(1) promotion
        VARCHAR(40) img_list
        VARCHAR(40) img_promo
    }
    place {
        INTEGER postal_code PK
        VARCHAR(20) city
        VARCHAR(20) state
    }
    address {
        SERIAL address_id PK
        INTEGER postal_code FK
        VARCHAR(50) street
        VARCHAR(5) number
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

Two keys of several columns are not in the diagram, because Mermaid has no mark for them: `name`, `brand` and `color` of
`product`, and `postal_code`, `street` and `number` of `address`. 
The command `decompose` checks two things about each split:

- **No row is lost and none is made up.** In each split the common columns are a key of one of the parts, and that is
  enough for any rows. The sample rows are also copied by [migrate.sql](sql/migrate.sql), joined back with SQL and compared
  with the original ones.
- **Which dependencies can still be checked inside one table.** All of them, except the one of `address`.
