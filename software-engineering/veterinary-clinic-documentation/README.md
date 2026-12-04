**English** · [Português](README.pt-BR.md)

# Documentation of the veterinary clinic system

The requirements, the use cases, the test plan and the test cases of the
[scheduling system of the veterinary clinic](../veterinary-clinic/README.md), as Markdown files next to the code. They
describe the system as it is, with what it does not do. The test cases are sentences that a person can follow in a
browser, and a program follows the same sentences, so the documents cannot say one thing while the system does another.

| | |
|---|---|
| Area | [Software engineering and project management](../README.md) |
| Language and tools | Markdown and Mermaid; JavaScript with Node.js and Chromium for the checks; prettier and eslint |
| Runs in | `node`, with the `web` service (Apache with PHP, and MariaDB) |

## What it asks

- Read the system and list what it does, who uses it and which data it keeps.
- Write the functional and the non-functional requirements, each with an identifier.
- Draw the use cases and describe their flows.
- Write a test plan, and test cases that are tied to the requirements.
- Run the test cases against the system and record what came out.

## Contents

| File | What it holds |
|---|---|
| [docs/requirements.md](docs/requirements.md) | the people, the data, 24 functional and 10 non-functional requirements, with the state and the source of each one |
| [docs/use-cases.md](docs/use-cases.md) | the use case diagram, the flows of 7 use cases, and the sequence diagrams of an appointment and of a report |
| [docs/test-plan.md](docs/test-plan.md) | what is tested and what is not, how the cases were chosen, the environment, and how to follow a case by hand |
| [docs/test-cases.md](docs/test-cases.md) | 32 test cases, as numbered steps with what to check |
| [docs/results.md](docs/results.md) | the result of each case in the last recorded run, with the date and the version of the code; written by the runner |
| [docs/traceability.md](docs/traceability.md) | from each requirement to its use cases, its test cases and its state, and back; written by the check |
| [scripts/phrases.js](scripts/phrases.js) | the sentences that a test case can have, in English and in Portuguese |
| [scripts/documents.js](scripts/documents.js), [scripts/check.js](scripts/check.js) | reads the documents, compares them, and writes the traceability table |
| [scripts/visitor.js](scripts/visitor.js), [scripts/run-cases.js](scripts/run-cases.js) | does in Chromium what the sentences say, and reports or records the results |
| [scripts/demo.js](scripts/demo.js) | the demonstration |
| [tests/](tests/) | the tests of the checks, and the command that runs everything |

Every document has a Portuguese twin, `*.pt-BR.md`, with the same identifiers, steps and values.

## What the run showed

On 4 December 2026, 16 of the 32 cases passed, and the system met 18 of the 34 requirements. The registration, the login
and the list of an employee, and the rules that the foreign keys keep, work as described. What does not:

- a client logs in and goes nowhere, and no page schedules an appointment (FR-09, FR-14);
- the number of an appointment does not open its report, and a report can be read and not written (FR-13, FR-19);
- "Sair" does not end the session (FR-22);
- a client can open the pages of the employees, and an employee the reports of another one (NFR-04, NFR-05);
- a name with HTML becomes a part of the page (NFR-03).

The [results](docs/results.md) have the other ones, and what each case saw. The system was not changed here.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run software-engineering/veterinary-clinic-documentation test           # check the documents and run every case
./run software-engineering/veterinary-clinic-documentation run            # run every case, with a line for each
./run software-engineering/veterinary-clinic-documentation run TC-18      # follow one case, step by step
./run software-engineering/veterinary-clinic-documentation demo           # one requirement, from its sentence to the browser
./run --stop-services                                                     # stop the service when done
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `run` also takes `--steps`, `--language pt`,
`--expected` and `--no-color`; `--record <commit>` writes the results again. Each case creates the database of the
service again, so the rows that were typed by hand are lost.

### Natively

The check of the documents needs only Node.js 26, in this folder:

```sh
node scripts/check.js             # every requirement has a case, the two languages agree, the links work
node scripts/check.js --write     # write the traceability table again
```

The cases also need the system running, with its database, as [its README
says](../veterinary-clinic/README.md#natively), and these programs:

| System | Requirements |
|---|---|
| Linux | Node.js 26, Chromium and the `mariadb` client, from the package manager |
| macOS | `brew install node mariadb`, and Chromium or Chrome |
| Windows | Node.js from [nodejs.org](https://nodejs.org/), MariaDB from [mariadb.org](https://mariadb.org/download/), Chrome or Edge, and Git Bash for the command below, with `sh` and `mariadb` on the `PATH` |

```sh
export DB_HOST=127.0.0.1 DB_NAME=veterinary_clinic DB_USER=<user> DB_PASSWORD=<password>
export CLINIC_URL=http://127.0.0.1:8000 CHROMIUM=<the program of the browser>
node scripts/run-cases.js
```

`DB_NAME` is dropped and created again before each case, so it has to be a database that is only for this. The commands
were checked inside the container images, with the PHP built-in server and these variables, and not on Linux, macOS or
Windows.

### Example

```text
$ ./run software-engineering/veterinary-clinic-documentation run TC-18 TC-25

TC-18: The number of an appointment opens its report (FR-13)
       Log in as `corujinha`.
       Press the button "13".
  FAIL   The page `report.php` opens, with the title "Atendimento".
          there is: `appointments.php`, "Agendamentos"

TC-25: The logout address ends the session (FR-23)
       Log in as `corujinha`.
       Open `logout.php?logout`.
  ok     The page `login.php` opens, with the title "Entrar".
       Open `appointments.php`.
  ok     The page `login.php` opens, with the title "Entrar".

1 of 2 cases pass. These show what the system does not do: TC-18.
```

## Concepts

- **Testable requirements.** A requirement is written so that someone can say yes or no to it, and each one has an
  identifier that never changes.
- **Traceability.** The identifiers tie a requirement to the use cases that need it and to the cases that check it, in
  both directions. What has no tie is found by a program.
- **Equivalence classes and boundary values.** Eight CPFs stand for all that can be typed, one for each group that the
  system has to treat alike, with the neighbours of eleven digits among them.
- **Executable specification.** The steps come from a small set of sentences. Each one is a template with the values
  between marks, and has one meaning for the reader and for the runner.
- **Failures that are expected.** A case that fails today is recorded as such. The test fails when any result changes,
  for worse or for better.

The full explanation is in
[Testable requirements, traceability and test cases](../notes/testable-requirements-and-traceability.md).

## Tests

```sh
./run software-engineering/veterinary-clinic-documentation test
```

[tests/run-tests.sh](tests/run-tests.sh) runs, in this order:

1. prettier and eslint, on the scripts and the tests;
2. `scripts/check.js`, on the documents: every requirement has a use case and a test case, everything that is named
   exists, the two languages have the same identifiers, steps, values and states, the links lead to a file and to a
   heading, the states are those of the results, and the results are of the present version of the code;
3. [tests/documents.test.js](tests/documents.test.js), which changes one thing at a time in a copy of the documents, in
   memory, and asks the check to find it, and [tests/phrases.test.js](tests/phrases.test.js), on the sentences;
4. the 32 cases against the system, compared with the recorded results.

A failure names the document and the identifier, or prints the lines of the results that are not the same any more. The
cases that fail were also run against a copy of the system with the defects mended, which is not in the repository. All
of them passed there, except TC-22, whose rule is in the schema and was checked with a command. So what they report is
the system, and not a mistake of the case.

## Limitations

- The requirements were read from the code, the menu and the schema. Nobody from a clinic was asked, so something that a
  clinic needs and the system never mentions is not here.
- A case stops at the first check that fails, and what comes after it is not known. TC-23 stops at "Relatórios" and does
  not get to "Perfil".
- The runner finds a button by its exact name and a field by the label beside it. It does not see colours, sizes or what
  is hidden behind something else.
- The value of the steps is compared between the two languages, and the prose is not. That the texts say the same was
  checked by reading.
- The record names the commit that a person types. The digest comes from the files, and only it is checked.
- The addresses of Bootstrap are blocked in the run. A defect that only shows with its script would not be seen.
- `--expected` compares also what was seen in place of the expected, which has texts of Apache, PHP and MariaDB. Another
  version of them may ask for a new record.

## Beyond the assignment

- A traceability table in both directions, written and checked by a script:
  [docs/traceability.md](docs/traceability.md).
- Test cases that run from the document: `./run software-engineering/veterinary-clinic-documentation run --steps`.
- Sequence diagrams of how an appointment is booked and of how a report is read, with the requirement that each weak
  point breaks: [docs/use-cases.md](docs/use-cases.md).
- A demonstration that follows one requirement to the browser and shows the check finding a missing case:
  `./run software-engineering/veterinary-clinic-documentation demo`.

## References

The editions and where each entry was checked are in the
[software engineering references](../../docs/references/software-engineering.md).

- PRESSMAN, R. S. Engenharia de software: uma abordagem profissional. 7. ed. AMGH, 2011.
- SOMMERVILLE, I. Engenharia de software. 8. ed. Pearson Prentice Hall, 2007.
- WAZLAWICK, R. S. Engenharia de software: conceitos e práticas. Elsevier, 2013.
