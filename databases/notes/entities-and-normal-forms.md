**English** · [Português](entities-and-normal-forms.pt-BR.md)

# Entities, relationships and normal forms

An entity-relationship model says what a database is about: the things, what is known of each one, and how they go
together. Functional dependencies say which of those facts determine others, and the normal forms use them to find a fact
that is written in more than one place. This note goes from the model to the tables, and from the tables to better ones.

**Before reading:** tables, primary keys and foreign keys, in
[DDL, triggers and PL/pgSQL](ddl-triggers-and-plpgsql.md).
**In this repository:** [the model of the online store](../store-model/model.md), where everything here is applied to the
four tables of the [store schema](../store-schema/README.md), and its [program](../store-model/README.md), which computes
the closures, the keys, the forms and the splits of this note.

## Entities and relationships

An **entity** is a kind of thing that the database keeps: a customer, a product. It has **attributes**, such as a name, and
an **identifier**: one or more attributes that are different for each one. A **relationship** ties entities together, as in
*a customer places an order*.

The **cardinality** of a relationship says how many of one side go with one of the other, as a minimum and a maximum. It
is asked twice, once from each side:

- How many orders can one customer have? None, or any number.
- How many customers does one order have? Exactly one.

```mermaid
erDiagram
    customer ||--o{ purchase_order : "places"
```

The symbol next to an entity answers for it. The mark that touches the entity is the maximum, and the other is the minimum:
`||` is one and at least one, `o|` is one or none, `o{` is many or none, and `|{` is many and at least one.

### How it works: from the model to tables

| In the model | In the tables |
|---|---|
| an entity | a table, with the identifier as its primary key |
| a relationship between one and many | a foreign key in the table of the many. It is `NOT NULL` when the one is always there |
| a relationship between one and one | a foreign key with `UNIQUE`, in either table, or a single table for both |
| a relationship between many and many | a table of its own, with a foreign key to each side. The two together are its primary key |
| an attribute with many values | a table of its own, with the identifier and one value in each row |

The foreign key goes to the side of the many because a column holds one value. An order has one customer, so its row has
room for it. A customer has many orders, and no number of columns is enough for them.

### Worked example

Each order of the store has one product. If an order could have several, and a product be in several orders, the
relationship would be between many and many. Each pair becomes a row:

```text
order_item (order_id, product_code)        order 1 with the products 11 and 31:  (1, 11)  (1, 31)
```

Now there is also a place for what belongs to the pair and to neither side, such as the quantity.

### In the code

[`map_to_tables`](../store-model/store_model/catalog.py) applies the first two rules to the diagram of a Markdown file, and
[`relationships_of`](../store-model/store_model/catalog.py) goes the other way: from `NOT NULL`, `UNIQUE` and the foreign
keys of PostgreSQL to the cardinalities.

## Functional dependencies

$X \to Y$ says that two rows that are equal in the columns $X$ are equal in the columns $Y$ too:

$$
t_1[X] = t_2[X] \implies t_1[Y] = t_2[Y]
$$

It is said of every row that the table may ever have. So it comes from what the data means, and not from the rows that are
there. Rows can **refute** a dependency: two cities with the same name in different states are enough against
`city` $\to$ `state`. They cannot **prove** one. In a table with a single row, every dependency is true.

### How it works: the closure

Some dependencies follow from others. If the postal code determines the city, and the city determined its mayor, the postal code
would determine the mayor. The **closure** $X^+$ is everything that $X$ determines:

```text
closure(X, dependencies)
    known = X
    while some dependency L -> R has L inside known, and R not inside it
        known = known + R
    return known
```

$X \to Y$ follows from the dependencies when $Y$ is inside $X^+$. A **superkey** is a set whose closure is the whole table. A
**candidate key** is a superkey from which no column can be taken. One of the candidate keys is chosen as the primary key,
and the others are as good as it. A column that is in some candidate key is **prime**.

### Worked example

The dependencies of an address, which the [model](../store-model/model.md#4-functional-dependencies) explains:

1. `address_id` $\to$ everything;
2. `postal_code` $\to$ `city`, `state`;
3. `street`, `number`, `city`, `state` $\to$ `postal_code`;
4. `postal_code`, `street`, `number` $\to$ `address_id`.

Is {`street`, `number`, `city`, `state`} a key?

| Step | Dependency used | Known |
|---|---|---|
| start | | `street`, `number`, `city`, `state` |
| 1 | 3 | and `postal_code` |
| 2 | 4 | and `address_id`: the whole table |

It is a superkey, and without any one of the four columns nothing more is known, so it is a candidate key. And {`postal_code`,
`street`}? Dependency 2 adds `city` and `state`, and then nothing else applies. Without the number, it is no key.

### Cost

Each round of the loop uses at least one dependency for the first time, so with $n$ dependencies the closure takes at most $n$
rounds over them, $O(n^2)$ tests of "is inside"; Beeri and Bernstein give an algorithm in linear time. Finding every candidate key tries the subsets of the columns, and a table of $m$
columns has $2^m$. `product` has 12 columns, and 4,096 closures take no time. There are tables with exponentially many candidate keys,
so no algorithm lists them all quickly in every case.

### In the code

[`closure` and `candidate_keys`](../store-model/store_model/dependencies.py). The tests compare the closure with the definition: a
pair of rows is described by the set of columns in which it is equal, so every pair that respects the dependencies can be tried.

## The normal forms

A fact that is written in two rows can be changed in one of them. The normal forms forbid, one step after the other, the
dependencies that write a fact more than once. Each form includes the ones before it.

| Form | The table may not have | Small case of the store |
|---|---|---|
| 1NF | a column with a list or a table inside | an order with the text `'11, 31'` in `product_codes` |
| 2NF | a column in no key that depends on a part of a candidate key | the description of a product, which depends on its name and brand, and not on its colour |
| 3NF | a column in no key that depends on something that is not a superkey | an order with the name of its customer, which depends on the code of the customer |
| BCNF | anything that depends on something that is not a superkey | the city of an address, which depends on its postal code |

"Depends on" leaves the obvious cases out: a column always determines itself.

### First normal form

An order keeps its products in a text:

| `order_id` | `product_codes` |
|---|---|
| 1 | `11, 31` |
| 3 | `12, 112` |

Who bought the product 11? `LIKE '%11%'` also finds the order 3, because of the product 112. A foreign key cannot look inside the
text, and there may be no product 112 at all. With one row for each product, `product_code = 11` is the question, and the foreign key
works.

### Second normal form

A product of the store is a model in one colour. The name and the brand say the model:

| `brand` | `name` | `color` | `description` | `price` |
|---|---|---|---|---|
| Nimbus & Sons | Drizzle Denier | black | Keeps the rain out and the in-laws in | 39.5 |
| Nimbus & Sons | Drizzle Denier | yellow | Keeps the rain out and the in-laws in | 44.5 |

The key is `brand`, `name` and `color`. The price needs the three. The description needs two of them, and is written once for each
colour. In two tables, (`brand`, `name`, `description`) and (`brand`, `name`, `color`, `price`), it is written once.

A table in which every candidate key is a single column is always in 2NF, because such a key has no smaller part that
determines anything.

### Third normal form

An order that also keeps the e-mail of its customer:

| `order_id` | `customer_code` | `email` |
|---|---|---|
| 2 | 5 | saci@whirlwind |
| 3 | 5 | saci@whirlwind |

The key has one column, so this is in 2NF. The order determines the customer, and the customer determines the e-mail: the e-mail depends
on the key **through** something that is not a key. Three things go wrong, and they are called **anomalies**:

- **update**: Saci changes the e-mail, one row is changed, and now there are two;
- **insertion**: a customer who has not ordered anything has no row to be in;
- **deletion**: the last order of a customer goes away, and takes the e-mail with it.

### Boyce-Codd normal form

3NF has an exception: the column on the right may be prime. In an address, `postal_code` $\to$ `city` uses it. The postal code is not
a superkey, and the city is in the candidate key {`street`, `number`, `city`, `state`}, so the table is in 3NF:

| `postal_code` | `street` | `number` | `city` | `state` |
|---|---|---|---|---|
| 2000 | Only Street | 7 | Mudville | Upper Nowhere |
| 2000 | The Other Street | 7 | Mudville | Upper Nowhere |

The repetition is the same as before. BCNF has no exception: the left side of every dependency is a superkey.

### In the code

[`violations`](../store-model/store_model/dependencies.py) finds the lowest form that each dependency breaks. The tests compare it with
the definitions above, written with every subset of the columns, on 400 sets of dependencies made at random.

## Splitting a table

### How it works

Take a dependency $X \to Y$ that breaks a form, in a table $R$:

1. the first part is $X^+$ inside $R$: $X$ and everything that it determines;
2. the second part is $R$ without what $X$ determines, and **with** $X$;
3. repeat in each part, with the dependencies that hold inside it.

Two questions are asked of a split.

**Does the join give back the same rows?** It does, for any rows, when the common columns are a superkey of one of the parts:

$$
R_1 \cap R_2 \to R_1 \quad \text{or} \quad R_1 \cap R_2 \to R_2
$$

Here the common columns are $X$, and $X$ determines the whole first part. So this way of splitting is always **lossless**.

**Can every dependency still be checked inside one table?** Not always. A table can always be split into parts in 3NF without
losing any dependency. With BCNF there are tables for which that is impossible.

### Worked example

A split on the wrong column, the state, of the addresses:

| `postal_code` | `state` | | `state` | `city` |
|---|---|---|---|---|
| 1000 | Upper Nowhere | | Upper Nowhere | Port Yesterday |
| 2000 | Upper Nowhere | | Upper Nowhere | Mudville |

There were two facts: 1000 is in Port Yesterday, and 2000 in Mudville. The join has four rows, and in two of them each postal code
is in the city of the other. The state determines neither the postal code nor the city, so nothing made this split right. A
wrong split does not lose rows. It makes some up, and nobody can tell them from the true ones.

Now the right one, on `postal_code`, as in the [model](../store-model/model.md#5-the-normal-forms-table-by-table): `place`
(`postal_code`, `city`, `state`) and `address` (`address_id`, `postal_code`, `street`, `number`). The common column is the key of
`place`, so no row is made up. But the dependency 3, {`street`, `number`, `city`, `state`} $\to$ `postal_code`, has its left side in two
tables. No key of either refuses one building with two postal codes. BCNF took away a repetition, and with it a rule that the
database could enforce.

### When to stop

3NF or BCNF is a choice between what the database enforces and what it repeats. A copy can also be kept on purpose, so that a query needs
no join: that is a **denormalised** table, and someone has to keep the copies equal. What looks like a copy may not be one. The value of
an order is what was paid on that day, and the price of the product is what it costs now.

### In the code

[`decompose`](../store-model/store_model/dependencies.py) splits, `lossless` is the chase, a general test for any number of parts, and `is_kept`
says whether a dependency can still be checked. The command `decompose` also copies rows and joins them back in PostgreSQL.

## Common mistakes

- **Reading dependencies from the rows.** With few rows, many are true by accident. In the six sample products, the name determines the
  category.
- **Looking only at the primary key.** A table with a number as its primary key has no part of it to depend on, and the other candidate keys
  still have.
- **A number as the primary key, and nothing else.** `address_id` is different in each row, so the same address can be there ten times. The
  key that means something needs `UNIQUE`.
- **Splitting without keeping the left side in both parts.** The join has nothing to join on.
- **Taking BCNF as always better.** Check which dependency is lost.

## Check yourself

1. In the notation of the diagrams, what would `customer |o--o{ purchase_order` change in `create_schema.sql`?
2. Compute the closure of {`postal_code`, `number`} in an address. Which columns are missing?
3. Someone decides that the colours of a product always cost the same. Which dependency changes, and where does the price go? Change
   [`dependencies.toml`](../store-model/dependencies.toml), and run `decompose product`. Why does `dependencies product` complain?
4. `A, B → C` and `C → B`: what are the candidate keys, and which is the highest normal form?
5. A table with two columns is always in BCNF. Why?

## References

The ISBNs and the DOIs, and where each entry was checked, are in the
[databases references](../../docs/references/databases.md).

- HEUSER, C. A. Projeto de banco de dados. 6. ed. Bookman, 2009. For the entity-relationship model and its rules of mapping, in a book
  written in Portuguese.
- ELMASRI, R.; NAVATHE, S. B. Sistemas de banco de dados. 4. ed. Pearson Addison Wesley, 2005. For the mapping, and for the normal forms with
  every candidate key.
- RAMAKRISHNAN, R.; GEHRKE, J. Sistemas de gerenciamento de banco de dados. 3. ed. McGraw-Hill, 2008. For closures, BCNF, 3NF and the
  properties of a decomposition.
- CHEN, P. P. The entity-relationship model: toward a unified view of data. ACM Transactions on Database Systems, 1(1), 1976. For the model as
  it was proposed.
- CODD, E. F. A relational model of data for large shared data banks. Communications of the ACM, 13(6), 1970. For relations, and for the first
  normal form, which the paper calls normal form.
- BEERI, C.; BERNSTEIN, P. A. Computational problems related to the design of normal form relational schemas. ACM Transactions on Database
  Systems, 4(1), 1979. For how expensive the questions about keys and BCNF are.
- AHO, A. V.; BEERI, C.; ULLMAN, J. D. The theory of joins in relational databases. ACM Transactions on Database Systems, 4(3), 1979. For the
  test that a join gives back the rows.
