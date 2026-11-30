**English** · [Português](README.pt-BR.md)

# Flask REST API

A first REST API in Python, with Flask and Flask-RESTful: one resource, `/api/Hello`, that answers `GET`
and `POST`, an application factory, and a helper that lists and adds people in PostgreSQL through
SQLAlchemy. The schema and the sample data, made-up people in made-up sectors, come in SQL files. The work
shows routes, resources and blueprints, and how values reach the database as bound parameters.

| | |
|---|---|
| Area | [Self-study](../README.md) |
| Language and tools | Python 3, Flask, Flask-RESTful, Flask-SQLAlchemy, SQLAlchemy 2, psycopg2, PostgreSQL, ruff |
| Runs in | `python`, with the `postgres` service of [compose.yaml](../../compose.yaml) |

## What it asks

Build the start of a REST API over a database of people and the sectors they work in.

- an application that groups its routes under `/api` and answers `GET` and `POST` on `/api/Hello` with a
  JSON message;
- a schema of people, contacts, sectors and addresses in PostgreSQL, with sample data and queries;
- a helper that lists every person and adds a new one with a contact;
- a model of a person that will validate the fields before adding them.

## Contents

| File | What it holds |
|---|---|
| [run.py](run.py) | `create_app`, which builds the application, registers the blueprint under `/api` and binds the database; run directly, it starts the development server |
| [app.py](app.py) | the blueprint `api` and the route of `Hello` |
| [config.py](config.py) | the settings of Flask-SQLAlchemy |
| [model.py](model.py) | the `db` of Flask-SQLAlchemy |
| [resources/hello.py](resources/hello.py) | the resource `Hello` |
| [resources/helpers/database.py](resources/helpers/database.py) | `Database`, which connects to PostgreSQL and runs one query at a time |
| [resources/helpers/person_helper.py](resources/helpers/person_helper.py) | `HelperPerson`, with `createPerson` and `getAllPersons` |
| [resources/models/person.py](resources/models/person.py) | `Person`, whose validation is not written yet |
| [resources/extra/](resources/extra/) | the schema (`database.sql`, and the pgModeler model `database.dbm`), 86 people, 8 sectors and 165 links between them (`insert.sql`), and three queries (`select.sql`) |
| [LICENSE](LICENSE) | the MIT License of the code of this folder |

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run self-study/flask-restful-api test     # start the postgres service and run the checks
./run self-study/flask-restful-api shell    # open a shell in the python image, in the network of the service
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `./run` starts the `postgres` service when it
is not running and leaves it running. The tests make the schema `flask_restful_api` again on each run and
touch nothing else in the database.

To send requests to the development server, start it in the shell and ask it from the same shell; the image
has no `curl`, so Python asks:

```sh
python run.py &
python -c 'import urllib.request; print(urllib.request.urlopen("http://127.0.0.1:5000/api/Hello").read().decode())'
```

The server listens on `127.0.0.1:5000` inside the container only.

### Natively

In this folder, with a PostgreSQL server of your own:

| System | Requirements | Run |
|---|---|---|
| Linux | Python 3 and PostgreSQL from the package manager, then `python3 -m pip install -r ../../containers/python/packages/requirements.txt` | `python3 run.py`, then `curl http://127.0.0.1:5000/api/Hello` |
| macOS | Python 3 from [python.org](https://www.python.org/downloads/) or Homebrew, PostgreSQL, and the same `pip` command | the same |
| Windows | Python 3 from [python.org](https://www.python.org/downloads/), PostgreSQL, and `py -m pip install -r ..\..\containers\python\packages\requirements.txt` | `py run.py`, then `curl.exe http://127.0.0.1:5000/api/Hello` |

The connection takes its settings from the variables of libpq: set `PGHOST`, `PGUSER`, `PGPASSWORD` and
`PGDATABASE` to your server, and `PGOPTIONS='-c search_path=flask_restful_api'`. Then
`python3 tests/load_sql.py` makes the schema and loads the sample data, and `sh tests/run-tests.sh` runs the
checks; without the variables, the tests use the credentials of `compose.yaml` and the host `postgres`.

The `pip` command and `tests/client.py` were checked on Linux, inside a container with a virtual
environment; the tests against PostgreSQL were checked inside the container, with the service of
`compose.yaml`, and not with a server of another machine, on macOS or on Windows.

### Example

The development server and one request, in the shell of the container, without the colours (the
debugger PIN changes from run to run):

```text
$ python run.py &
 * Serving Flask app 'run'
 * Debug mode: on
WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
 * Running on http://127.0.0.1:5000
Press CTRL+C to quit
 * Restarting with stat
 * Debugger is active!
 * Debugger PIN: 748-791-824
$ python -c 'import urllib.request; print(urllib.request.urlopen("http://127.0.0.1:5000/api/Hello").read().decode())'
127.0.0.1 - - [30/Nov/2026 05:32:26] "GET /api/Hello HTTP/1.1" 200 -
{
    "message": "Hello, World!"
}
```

The same server answers `POST /api/Hello` with 200 and the same message, `PUT /api/Hello` with 405, and
`GET /api/People` with 404.

And the person helper on the sample data, from `tests/expected/people.txt`, without the lines that
`Database` prints for each query:

```text
getAllPersons: 86 people, keys ['id', 'name', 'title', 'birthday', 'id_Contact']
     {'id': 1, 'name': 'Rafael Cardoso Pinto', 'title': 'Dr.', 'birthday': '04/03/1977', 'id_Contact': 1}
createPerson(Zeca Marreco): 1
createPerson(Joana D'Arc Pinguim): 1
getAllPersons: 88 people, keys ['id', 'name', 'title', 'birthday', 'id_Contact']
     {'id': 88, 'name': "Joana D'Arc Pinguim", 'title': 'Ms.', 'birthday': '31/01/1990', 'id_Contact': 88}
```

## Concepts

- **HTTP.** A request has a method and a path, and the response a status code: 200 for a request that
  worked, 404 for a path with no route, 405 for a method that the resource does not take.
- **Resources and REST.** A resource of Flask-RESTful is a class whose methods are named after the HTTP
  methods; `api.add_resource(Hello, "/Hello")` routes it, and the blueprint puts the route under `/api`.
- **An application factory.** `create_app` builds a new application on each call, so the tests build one and
  send requests with `app.test_client()`, without a server.
- **Bound parameters.** `createPerson` writes `:name`, `:title`, `:email` and `:birthday` in its `INSERT` and
  hands the values over apart, so an apostrophe in a name is just a character.
- **Transactions.** `executeQuery` commits after each query and rolls back after a failed one.

The full explanation is in [HTTP, scraping and a REST API](../notes/http-scraping-and-rest.md#resources-and-rest).

## Tests

`tests/run-tests.sh` sets the variables of libpq to the service of `compose.yaml` and compares with
`tests/expected/`:

- `format` and `lint`: the files follow `ruff format` and pass `ruff check` with the settings of
  [ruff.toml](ruff.toml);
- `imports`: each module of the API loads;
- `hello`: the `get` and `post` methods of `Hello` return the message;
- `client`: the application of `create_app` answers `GET` and `POST` on `/api/Hello` with 200;
- `sql`: the schema and the sample data load into the schema `flask_restful_api`, with the number of rows of
  each table, and the three queries of `select.sql` return 165, 25 and 3 rows;
- `people`: `getAllPersons` lists the 86 people, `createPerson` adds two, one with an apostrophe in the name,
  and another connection then counts 88.

```sh
./run self-study/flask-restful-api test
```

The expected files do not show the e-mail addresses. A failed check prints the difference between the
expected file and what the API printed.

## Limitations

- Only `/api/Hello` is routed: the person helper and the model of a person are not reachable through the
  API.
- `Person.createPerson` does not validate nor add anything yet, and returns `None`.
- `createPerson` finds the id of the new person by name, so with two people of the same name it takes the
  first one. Each of its four queries is committed on its own, so a failure halfway leaves the rows already
  written.
- `getAllPersons` returns one list per column, e-mail addresses included, and writes the birthdays as
  day/month/year.
- Importing `person_helper` connects to the database at once, and `Database` prints a line for each query.
- The tables `Address`, `City` and `Country` exist but have no data.
- `run.py` starts the development server of Flask in debug mode, which is not meant for production.
- [requirements.txt](requirements.txt) and [Pipfile](Pipfile) pin versions for Python 3.6, among them Flask
  1.0.0 and psycopg2 2.7.5, and Flask-Script, Flask-Migrate and marshmallow, which the code does not import.
  The image runs Python 3.14 with the versions of
  [containers/python/packages/requirements.txt](../../containers/python/packages/requirements.txt); the
  pinned versions were not tried.

## References

- FIELDING, R. T.; TAYLOR, R. N. Principled design of the modern Web architecture. ACM Transactions on
  Internet Technology, 2(2), 115–150, 2002.
- RFC 9110: HTTP Semantics. 2022.
- GRINBERG, M. Flask Web Development. 2. ed. O'Reilly, 2018.
- The documentation of Flask 3.1, Flask-RESTful 0.3.10, Flask-SQLAlchemy 3.1, SQLAlchemy 2.1 and
  PostgreSQL 17.

Where and when each entry was checked is in the [self-study references](../../docs/references/self-study.md).
