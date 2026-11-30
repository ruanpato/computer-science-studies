**English** · [Português](README.pt-BR.md)

# Software engineering and project management

A scheduling system for a veterinary clinic, from 2019: PHP pages over a MariaDB database, where clients
register and employees see their appointments and reports. The text of the pages and the sample rows are
in Portuguese; the file names, the schema and the comments are in English. The folder below is a work of
its own, with its README, its tests and a command that loads it with fictitious sample data.

| Work | What it shows | Runs in |
|---|---|---|
| [veterinary-clinic](veterinary-clinic/README.md) | a PHP and MariaDB web system: registration with a CPF check, login with password hashes and sessions, the appointments and reports of an employee, and a relational schema with foreign keys | `node`, with the `web` service |

From the root of the repository:

```sh
./run software-engineering/veterinary-clinic test    # start the web service, check the style and run the recorded and end-to-end tests
./run software-engineering/veterinary-clinic run     # load the database with the sample data and print the address of the login page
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

The books and manuals are in the [software engineering references](../docs/references/software-engineering.md).
