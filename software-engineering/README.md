**English** · [Português](README.pt-BR.md)

# Software engineering and project management

A scheduling system for a veterinary clinic, from 2019: PHP pages over a MariaDB database, where clients
register and employees see their appointments and reports. The text of the pages and the sample rows are
in Portuguese; the file names, the schema and the comments are in English. Each folder below is a work of
its own, with its README and its tests. The second one documents the first and tests it against its requirements.
The third is a case study of a team project run with Scrum, also from 2019.

| Work | What it shows | Runs in |
|---|---|---|
| [veterinary-clinic](veterinary-clinic/README.md) | a PHP and MariaDB web system: registration with a CPF check, login with password hashes and sessions, the appointments and reports of an employee, and a relational schema with foreign keys | `node`, with the `web` service |
| [veterinary-clinic-documentation](veterinary-clinic-documentation/README.md) | the documents of that system as text next to the code: requirements with identifiers, use cases, a test plan, and test cases that a person and a browser follow by the same sentences, with the recorded results and a traceability table | `node`, with the `web` service |
| [scrum-case-study](scrum-case-study/README.md) | the account of a 2019 team project run with Scrum: vision, roles, backlog, sprints, review and retrospective, with its estimates against the actual time and a burndown that stood still and fell at once | `python` |

From the root of the repository:

```sh
./run software-engineering/veterinary-clinic test    # start the web service, check the style and run the recorded and end-to-end tests
./run software-engineering/veterinary-clinic run     # load the database with the sample data and print the address of the login page
./run software-engineering/veterinary-clinic-documentation test    # check the documents and run every test case against the system
./run software-engineering/veterinary-clinic-documentation demo    # follow one requirement from its sentence to the browser
./run software-engineering/scrum-case-study test     # check the case study against its data
./run --stop-services                                # stop the service when done
```

While the `web` service runs, the login page is at
<http://127.0.0.1:8080/software-engineering/veterinary-clinic/login.php>, only on this machine; the
employees `teste` and `corujinha` log in with the password `local-only`. On Windows PowerShell, use
`.\run.ps1` with the same arguments.

## Concepts

| Note | What it explains |
|---|---|
| [Requirements, data model and tests of a web system](notes/requirements-data-model-and-tests.md) | use cases, the mapping of a conceptual model to tables and the redundancy it can hide, sessions, password hashes and bound queries, the CPF check digits, and tests at three levels traced back to the use cases |
| [Testable requirements, traceability and test cases](notes/testable-requirements-and-traceability.md) | how to write a requirement that can be tested, how to tie it to use cases and test cases and find what is missing, equivalence classes and boundary values, and test cases that a program reads from the document |
| [Scrum, estimates and burndown](notes/scrum.md) | the pieces of Scrum and what changed between the guides of 2017 and 2020, the Definition of Done, planning poker, the signed and the absolute error of estimates, and the review queue that a burndown does not see |

The books and manuals are in the [software engineering references](../docs/references/software-engineering.md).
