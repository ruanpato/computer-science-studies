**English** · [Português](test-plan.pt-BR.md)

# Test plan

How the [test cases](test-cases.md) show which of the [requirements](requirements.md) the
[scheduling system](../../veterinary-clinic/README.md) meets, what they run on, and how a person or a program follows
them.

## Goal

Each requirement gets an answer, *met* or *not met*, that anyone can get again by following the same steps. A case that
fails is a result of the test and not a problem of it: the system is tested as it is, and nothing in it changes here.

## What is tested

| Part | Cases | Level |
|---|---|---|
| registration, login and logout | TC-01 to TC-12, TC-24 and TC-25 | system: the pages and the database together |
| list of appointments and report | TC-13 to TC-15, TC-18 to TC-21 and TC-23 | system |
| rules that the database keeps | TC-17 and TC-22 | integration: SQL commands against the schema |
| who can open what | TC-26 to TC-28 | system |
| language, images and labels | TC-29 to TC-32 | system |

What is not tested:

- `consultation.php`, which is a layout with placeholder texts and has no rule to check.
- The look of the pages. Bootstrap comes from another site, and the automatic run does without it.
- How fast the pages are, and how many people can use them at the same time.
- Other browsers. The automatic run uses Chromium.
- The functions alone. The style and the syntax are checked by the
  [tests of the system](../../veterinary-clinic/README.md#tests), which also record what each page shows.

## How the cases were chosen

- **One case for each requirement, at least.** The [traceability table](traceability.md) shows which, and a script fails
  when one has none.
- **Equivalence classes.** The values of a field are split into groups that the system treats alike, and one value of
  each group is tried. For the CPF of TC-01 to TC-04:

  | Class | Value | Expected |
  |---|---|---|
  | eleven digits with the right check digits | `31415926590` | accepted |
  | the same, with spaces and a mark | `271 828 182 - 05` | accepted, as `27182818205` |
  | ten digits | `3141592659` | refused |
  | twelve digits | `314159265900` | refused |
  | the first check digit is wrong, and the second follows from it | `31415926581` | refused |
  | the second check digit is wrong, and the first is right | `31415926591` | refused |
  | eleven equal digits, with the right check digits | `11111111111` | refused |
  | one that a user already has | `31415926590`, again | refused |

- **Boundary values.** Ten and twelve digits are the neighbours of eleven, where a comparison with the wrong sign shows.
- **The way around.** For each thing that a person may not do, a case tries it: to open a page without a login, to ask
  for the report of someone else, to type SQL in a field.
- **One thing at a time.** In TC-17, each command is the one that TC-15 shows to work, with one value changed. So the
  refusal comes from that value.

## Environment

| Part | What is used |
|---|---|
| System | the folder `software-engineering/veterinary-clinic`, served by the `web` service of the repository, with Apache and PHP |
| Database | MariaDB, in the service `web-db`, loaded with `database.sql`, `sample-data.sql` and the password `local-only` for everyone |
| Browser | Chromium in the automatic run; any recent one by hand, in a window at least 800 pixels wide, so that the menu is open |

The people and the animals are invented. The CPFs of the cases are the digits of $\pi$ and of $e$ with their check
digits, and those of the sample data have from one to three digits.

### Start of each case

A new database with the sample data, and a browser without the cookie of the system. A case does not depend on another
one, and can run alone or in any order.

## How to follow a case by hand

1. Load the database and start the system. This is also how to go back to the start before the next case:

   ```sh
   ./run software-engineering/veterinary-clinic run
   ```

2. Open a private window of the browser at <http://127.0.0.1:8080/software-engineering/veterinary-clinic/>, and a new
   one for each case. The pages that the cases name are in this folder.
3. Follow the numbered steps, in order, and look at what the lines under each step say.
4. The case passes when all of them are true. At the first one that is not, the case fails: write down which one, and
   what was there in its place.

Some steps need more than a press of a button:

| Step | How to do it |
|---|---|
| Log in as `x` | open `login.php`, fill in "Email" with `x` and "Senha" with `local-only`, and press "Entrar" |
| Register `n`, with the CPF `c`, the e-mail `e` and the passwords `p` and `q` | open `register.php`, fill in "Nome Completo" with `n`, "CPF" with `c`, "Celular" with `12345`, "Data de nascimento" with 3 February 2001, "Email" with `e`, "Senha" with `p` and "Confirmar senha" with `q`, and press "Confirmar cadastro" |
| Fill in a date | in the way of the browser: `2001-02-03` is the year, the month and the day |
| Run in the database | in `./run software-engineering/veterinary-clinic shell`, start `mariadb -h web-db -u study -p study`, with the local password of [containers/README.md](../../../containers/README.md), type the command and a semicolon. An answer of a case has the columns divided by a vertical bar |
| Post `field=value` to `page` | send a form that the page does not have, with the lines below in the console of the browser |
| Copy the value of the cookie | in the developer tools, under the storage of the site |
| The page declares the language, every field is tied to its label | in the developer tools, the attribute `lang` of `html`; and press each label, which has to take the cursor to its field |

```js
const f = document.body.appendChild(document.createElement("form"));
Object.assign(f, { method: "post", action: "appointments.php" }).append(
  Object.assign(document.createElement("input"), { name: "btn-report", value: "13" }),
);
f.submit();
```

## How the automatic run follows them

The [runner](../scripts/run-cases.js) reads the steps from [test-cases.md](test-cases.md), and has no list of its own.
It understands only the sentences of [phrases.js](../scripts/phrases.js), and stops when a case says something else. It
finds a field by its label and a button by its name, as a person does.

```sh
./run software-engineering/veterinary-clinic-documentation run                  # every case
./run software-engineering/veterinary-clinic-documentation run TC-18 TC-24      # two of them, step by step
```

## Results and what is done with them

- The result of a run is in [results.md](results.md), with the date, the commit and a digest of the code it ran on. The
  runner writes the file with `--record`.
- The state of each requirement is written by a person in [requirements.md](requirements.md), and the check fails when
  it is not what the results say.
- `test` runs every case again and compares. It fails when a case that passed fails, and also when one that failed
  passes: then the system got better, and the documents have to say so.
- When the code changes, the digest changes and the check asks for a new record.

To record a run after a change that is meant, from the root of the repository:

```sh
git log -1 --format=%h -- software-engineering/veterinary-clinic ':!*.md'
./run software-engineering/veterinary-clinic-documentation run --record <the commit above>
./run software-engineering/veterinary-clinic-documentation test
```

## What can go wrong

| Risk | What is done |
|---|---|
| A case fails because of the case before it | each one starts from a new database and without cookies |
| A case passes because the page is empty | a check that something is not there comes with one of what is |
| The English and the Portuguese cases drift apart | a script compares the steps by their meaning and their values |
| A document says that a requirement is met when it is not | the states are compared with the results, and the results with a new run |
| The run depends on the internet | the addresses of Bootstrap are blocked |
