**English** · [Português](requirements-data-model-and-tests.pt-BR.md)

# Requirements, data model and tests of a web system

A small web system goes through the same steps as a large one: someone says what it must do, those
requirements become a model of the data and a set of pages, and tests show which requirements the pages
meet. This note follows the steps through the scheduling system of a veterinary clinic, and through the
ideas the pages use on the way: sessions, password hashes, bound queries and a check digit.

**Before reading:** what a table, a primary key and a foreign key are, as in
[DDL, triggers and PL/pgSQL](../../databases/notes/ddl-triggers-and-plpgsql.md), and how a form posts its
fields, as in [HTML, CSS and forms](../../web-development/notes/html-css-and-forms.md).
**In this repository:** [veterinary-clinic](../veterinary-clinic/README.md), and
[veterinary-clinic-documentation](../veterinary-clinic-documentation/README.md), with the whole list of its requirements
and use cases.

## Requirements and use cases

A **requirement** says what a system must do or how well. A *functional* requirement names a behaviour
("a client registers with a name, a CPF and a password"); a *non-functional* one names a quality that cuts
across behaviours ("passwords are never stored in clear", "a page answers in less than a second"). A
**use case** groups the functional requirements around one goal of one **actor**, a role that someone or
something plays from outside the system.

### How it works

1. List the actors: who uses the system, and which other systems it talks to.
2. For each actor, list its goals. Each goal is a use case, named by a verb and an object.
3. For each use case, write the main flow, step by step, and the alternative flows: errors and choices.
4. Write the non-functional requirements apart, and attach each to the use cases it constrains.
5. Give every use case an identifier, so that pages, tables and tests can point back to it.

How to write a requirement that a test can answer, and how to keep the ties between them, is in
[Testable requirements, traceability and test cases](testable-requirements-and-traceability.md).

### Worked example

The clinic has two actors, the client and the employee. Their goals give six use cases:

```mermaid
flowchart LR
    client([Client]) --- UC1[UC1 Register]
    client --- UC2[UC2 Log in]
    employee([Employee]) --- UC2
    employee --- UC3[UC3 See the appointments]
    employee --- UC4[UC4 Schedule an appointment]
    employee --- UC5[UC5 Read a report]
    client --- UC6[UC6 Log out]
    employee --- UC6
```

The main flow of UC1, *Register*:

1. The client opens the registration page and types a name, a CPF, a phone, a birth date, an e-mail and a
   password twice.
2. The system checks the CPF digits, that the two passwords are equal, and that no user has the CPF or the
   e-mail.
3. The system stores the client, opens a session for them and shows the home page.

Its alternative flows start at step 2: an invalid CPF, two different passwords, or a CPF or an e-mail
already taken each show the form again, with a message next to the field. A non-functional requirement
attached to it: the stored password must not reveal the typed one.

### In the code

Each use case maps to a page: UC1 to `register.php`, UC2 to `login.php`, UC3 to `appointments.php`, UC5 to
`report.php`, UC6 to `logout.php`. UC4 has no page, which the README of the work lists as a limitation;
its tests schedule an appointment with an `INSERT`.

## From a conceptual model to tables

A **conceptual model** names the things the system keeps (entities), what is known about each
(attributes) and how they relate (relationships), with the **cardinality** of each relationship: how many
of one side can be linked to one of the other. The **relational schema** turns that model into tables.

### How it works

1. Each entity becomes a table; an attribute that identifies it becomes the primary key.
2. A one-to-many relationship becomes a foreign key on the "many" side: each animal stores the CPF of its
   owner.
3. A one-to-one relationship becomes a foreign key that is also unique, often the primary key: an
   employee is keyed by the CPF of a user.
4. A many-to-many relationship, or one that joins three entities, becomes a table of its own, whose rows
   hold the foreign keys and the attributes of the relationship.
5. Check that each non-key column depends on the whole key and on nothing else (third normal form).

### Worked example

An appointment links an animal, a client and an employee, and has a date, a duration, a status and a
value. It becomes the table `appointment`, with three foreign keys:

```mermaid
erDiagram
    user ||--o{ animal : owns
    user ||--o| employee : "is also"
    animal ||--o{ appointment : "is seen in"
    user ||--o{ appointment : "brings"
    employee ||--o{ appointment : attends
    appointment ||--o{ report : "is described by"
```

Step 5 finds a redundancy. The owner of an appointment follows from its animal: the functional dependency

```math
\texttt{fk\_animal\_id} \rightarrow \texttt{fk\_owner\_cpf}
```

holds through `animal`, so `appointment.fk_user_cpf` repeats what the animal already says, and nothing
keeps the two equal. The pages read both: the list of `appointments.php` takes the name from
`appointment.fk_user_cpf`, and `report.php` from the owner of the animal. A query finds the rows where
they differ:

```sql
SELECT a.appointment_id, a.fk_user_cpf, n.fk_owner_cpf
FROM appointment a JOIN animal n ON n.animal_id = a.fk_animal_id
WHERE a.fk_user_cpf <> n.fk_owner_cpf;
```

With the sample data it returns no row; an `UPDATE` of one animal's owner would make it return its
appointments.

### Cost

A foreign key needs an index on the referenced column, and InnoDB adds one on the referencing column, so
checking a key on insert and joining by it take $O(\log n)$ page reads in a B-tree of $n$ rows instead of
a scan of the table.

### In the code

`database.sql` declares the keys at its end, with `ALTER TABLE ... ADD CONSTRAINT ... FOREIGN KEY`. The
README of the work draws the whole schema, with every column.

## Sessions, password hashes and bound queries

HTTP keeps no memory between two requests. A **session** is the memory a server keeps for one browser: PHP
stores an array, `$_SESSION`, under a random identifier and sends the identifier in a cookie; the browser
sends it back with every request, and `session_start` loads the array again.

```mermaid
sequenceDiagram
    participant B as Browser
    participant L as login.php
    participant A as appointments.php
    participant D as MariaDB
    B->>L: POST input-email, input-password
    L->>D: SELECT user_email, user_password, user_type, user_cpf WHERE user_email = ?
    D-->>L: the e-mail, the hash, the type and the CPF
    L-->>B: 302 to appointments.php, with the session cookie
    B->>A: GET, with the session cookie
    A->>D: counts and list WHERE fk_employee_cpf = ?
    A-->>B: 200, the page of that employee
```

The password never travels to the database to be compared. `register.php` stores the result of
`password_hash`, which picks a random salt, hashes the password with it many times (bcrypt, with the cost
written in the hash) and returns the algorithm, the cost, the salt and the hash in one text; `login.php`
reads that text and calls `password_verify`, which hashes the typed password with the same salt and cost
and compares. Two users with the same password get different hashes.

Every query sends its values apart from its text: `prepare` sends the text with `?` in place of each
value, `bind_param` gives the values, and the server never reads a value as SQL. Glued into the text, an
e-mail typed as `x' OR '1'='1` would turn the `WHERE` of the login into a condition true for every row.

## A check digit: the CPF

A CPF has nine digits and two **check digits**, computed from the others, so that a typing error is caught
before the database is queried. With $d_1, \dots, d_9$ the first nine digits:

```math
v_1 = \left( 10 \sum_{i=1}^{9} (11 - i)\, d_i \bmod 11 \right) \bmod 10
\qquad
v_2 = \left( 10 \sum_{i=1}^{10} (12 - i)\, d_i \bmod 11 \right) \bmod 10, \quad d_{10} = v_1
```

Since $10 \equiv -1 \pmod{11}$, multiplying by 10 is the same as the usual rule "eleven minus the
remainder, and 0 when that gives 10 or 11".

### Worked example

Take the nine digits 1 2 3 4 5 6 7 8 9.

| $i$ | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| $d_i$ | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | $v_1$ |
| weight for $v_1$ | 10 | 9 | 8 | 7 | 6 | 5 | 4 | 3 | 2 | |
| product | 10 | 18 | 24 | 28 | 30 | 30 | 28 | 24 | 18 | |
| weight for $v_2$ | 11 | 10 | 9 | 8 | 7 | 6 | 5 | 4 | 3 | 2 |

The products add up to 210, and $2100 \bmod 11 = 10$, so $v_1 = 10 \bmod 10 = 0$. With $d_{10} = 0$,
the second sum is $11 + 20 + 27 + 32 + 35 + 36 + 35 + 32 + 27 + 0 = 255$, and $2550 \bmod 11 = 9$, so
$v_2 = 9$. The check digits are 0 and 9.

A CPF of eleven equal digits passes this arithmetic (eleven 1s give $v_1 = v_2 = 1$), so the code refuses
it apart.

### In the code

`validateCpf`, in `register.php`, keeps only the digits, refuses any length but 11 and any run of one
repeated digit, and then computes both check digits in one loop:

```php
for ($t = 9; $t < 11; $t++) {
    for ($d = 0, $c = 0; $c < $t; $c++) {
        $d += $cpf[$c] * (($t + 1) - $c);
    }
    $d = ((10 * $d) % 11) % 10;
```

## Tests at three levels

A **unit test** checks one function alone; an **integration test** checks that parts work together, such
as a page and its database; a **system** or **end-to-end test** drives the whole system as a user would,
through its interface. A **characterisation test** records what a program does today and fails when that
changes: it does not say the behaviour is right, only that it is the same, which makes it the safety net
for changing code that has no other tests.

### Worked example

The tests of the clinic trace back to the use cases:

| Use case | Recorded cases (`tests/check_pages.py`) | End-to-end steps (`tests/end_to_end.py`) |
|---|---|---|
| UC1 Register | `register-new-client`, `register-taken-cpf-and-email`, `register-invalid-cpf-and-passwords`, `register-cpf-with-spaces` | a client registers and is stored with a hash |
| UC2 Log in | `login-employee`, `login-client`, `login-wrong-password`, `login-unknown-email` | a wrong password keeps the employee out; the right one opens the appointments |
| UC3 See the appointments | `login-employee`, `sample-data` | two open and one closed consultation |
| UC4 Schedule an appointment | none: no page | an `INSERT` becomes the third open consultation and the first line |
| UC5 Read a report | `report-of-appointment`, `sample-data` | appointment 4 opens its report |
| UC6 Log out | `logout-without-login`, `logout-employee`, `logout-with-parameter` | after `logout.php?logout`, the appointments send to the login |

Each recorded case starts from a new database, posts or opens a few pages and writes what each page shows
into `tests/expected/<case>.txt`. A change to a page makes the case print the difference, line by line;
`--record` writes the files again when the change is meant. The style check is the unit level of the
pages: each one parses with `php -l` and follows PSR-12.

## Common mistakes

- Taking a session as proof of login: `session_start` always makes `$_SESSION` exist, so a page has to
  check the key it set (`$_SESSION['user']`), as `appointments.php` does.
- Keeping the session identifier across the login. `login.php` does not call `session_regenerate_id`, so an
  identifier known before the login stays valid after it.
- Storing a fast hash, such as SHA-256, of a password: it has no salt and no cost, so a table of common
  passwords reverses it.
- Storing a fact twice, as `appointment.fk_user_cpf` and the owner of the animal, without a constraint
  that keeps both equal.
- Writing a test that only checks the status code: a page that answers 200 with an SQL error inside is
  still broken.

## Check yourself

1. Why does `appointments.php` read the CPF of the employee from the session and not from a field of the
   request?
2. Compute the check digits of the nine digits 1 1 1 4 4 4 7 7 7, then type a CPF with them in the
   registration form of the work.
3. Load `sample-data.sql`, change the owner of animal 5 to client `7` with an `UPDATE`, and run the query of
   the redundancy above. Which appointments does it return, and what do the list and the report show for
   them?
4. Which tables would change if an animal could have two owners?

## References

- PRESSMAN, R. S. Engenharia de software: uma abordagem profissional. 7. ed. AMGH, 2011. Requirements
  engineering, use cases and the levels of testing.
- SOMMERVILLE, I. Engenharia de software. 8. ed. Pearson Prentice Hall, 2007. Requirements, system models
  and testing.
- WAZLAWICK, R. S. Engenharia de software: conceitos e práticas. Elsevier, 2013. Requirements, use cases
  and testing, in a shorter book.
- PHP manual: [password_hash](https://www.php.net/manual/en/function.password-hash.php),
  [prepared statements](https://www.php.net/manual/en/mysqli.quickstart.prepared-statements.php) and
  [sessions](https://www.php.net/manual/en/book.session.php).

The entries are in the [software engineering references](../../docs/references/software-engineering.md).
