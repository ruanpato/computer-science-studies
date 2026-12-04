**English** · [Português](README.pt-BR.md)

# Veterinary clinic scheduling system

A small PHP and MySQL web application for a veterinary clinic: clients register and log in, and an
employee sees the counts and the list of their appointments and the report of each one. It shows sessions,
prepared statements, password hashing and a relational schema with foreign keys. The text of the pages is
in Portuguese.

| | |
|---|---|
| Area | [Software engineering and project management](../README.md) |
| Language and tools | PHP 8 with mysqli, MariaDB (MySQL dialect), HTML with Bootstrap 4, CSS; php-cs-fixer and prettier |
| Runs in | `node`, with the `web` service (Apache with PHP, and MariaDB) |

## What it asks

A web system for a veterinary clinic, built from a relational model of its data:

- clients register with their name, CPF, phone, birth date, e-mail and password, and log in;
- employees log in and see their open and closed consultations and the list of their appointments;
- each appointment links an animal, its owner and an employee, and may have a report.

The whole list of requirements, with the use cases and the test cases that check them against this system, is in
[veterinary-clinic-documentation](../veterinary-clinic-documentation/README.md).

## Contents

| File | What it holds |
|---|---|
| [database.sql](database.sql) | the schema (`user`, `employee`, `animal`, `appointment`, `report`, `address`) and the sample rows |
| [sample-data.sql](sample-data.sql) | fictitious data that `run` loads after the schema: a second veterinarian, three clients, five animals, five appointments and two reports |
| [dbconnect.php](dbconnect.php) | the connection, from the variables `DB_HOST`, `DB_NAME`, `DB_USER` and `DB_PASSWORD` |
| [index.php](index.php) | the home page, with links to the login and the registration |
| [login.php](login.php) | the login form; an employee goes to the appointments |
| [register.php](register.php) | the registration form, which checks the CPF digits, the passwords and an e-mail or CPF already taken |
| [appointments.php](appointments.php) | the counts of open and closed consultations and the list of appointments of the employee |
| [report.php](report.php) | the animal, the owner and the text of the report of the appointment picked |
| [consultation.php](consultation.php) | the layout of the consultation page, with placeholder texts |
| [logout.php](logout.php) | ends the session with `?logout`; otherwise sends a client to `schedule.php` and an employee to the appointments |
| [style.css](style.css), [datetime-picker.js](datetime-picker.js) | the style of the forms, and a date picker set to Brazilian Portuguese |
| [tests/](tests/) | the loader of the database, the test passwords, the recorded cases, the style check and the end-to-end test |

## Screens

The pages show Portuguese text. A visitor starts at the home page. The login opens a session only for an
employee; a valid registration opens one for the new client.

| Page | Title | What it shows | Who reaches it |
|---|---|---|---|
| `index.php` | Bem vindo | two buttons, to log in and to register | anyone |
| `login.php` | Entrar | the e-mail and the password, and the error "Senha errada" or "Email não encontrado" | anyone |
| `register.php` | Registrar-se | full name, CPF, phone, birth date, e-mail, password and its confirmation, with the error of each refused field | anyone |
| `appointments.php` | Agendamentos | the counts of open and closed consultations, and a table of the appointments of the employee (number, date and time, status, owner, animal, species), the latest first | an employee with a session |
| `report.php` | Atendimento | the animal, the owner, the species and the breed, the text of the report, and a form for the value, the status and a description | an employee with a session who picked an appointment |
| `consultation.php` | Document | the layout of a consultation, with placeholder texts | anyone; no link leads to it |
| `logout.php` | none | redirects only: `?logout` ends the session | anyone |

```mermaid
flowchart LR
    index["index.php<br/>Bem vindo"] --> login["login.php<br/>Entrar"]
    index --> register["register.php<br/>Registrar-se"]
    register -- "valid registration" --> index
    login -- "employee" --> appointments["appointments.php<br/>Agendamentos"]
    login -- "client or error" --> login
    appointments -- "post of btn-report" --> report["report.php<br/>Atendimento"]
    appointments -- "Sair" --> index
    report -- "Agendamentos" --> appointments
    logout["logout.php?logout"] --> login
```

## Data model

`database.sql` creates six InnoDB tables. A user is a client or an employee, by the text of `user_type`;
an employee also has a row in `employee`, keyed by the same CPF. An appointment joins an animal, a user
and an employee; a report holds the text of an appointment; an address belongs to a user and names an
appointment.

```mermaid
erDiagram
    user ||--o| employee : "is also"
    user ||--o{ animal : owns
    user ||--o{ appointment : "brings an animal to"
    employee ||--o{ appointment : attends
    animal ||--o{ appointment : "is seen in"
    appointment ||--o{ report : "is described by"
    user ||--o| address : "lives at"
    appointment ||--o{ address : "is named by"
    user {
        varchar user_cpf PK
        date user_birth_date
        varchar user_email
        varchar user_name
        varchar user_password "password_hash"
        varchar user_type "Cliente, or a list with Veterinario"
        varchar user_phone
    }
    employee {
        varchar fk_employee_cpf PK, FK
        varchar employee_crmv
        varchar employee_description
    }
    animal {
        int animal_id PK
        varchar animal_name
        varchar animal_species
        varchar animal_breed
        varchar animal_image
        varchar fk_owner_cpf FK
    }
    appointment {
        int appointment_id PK
        datetime appointment_date
        int appointment_duration "minutes"
        varchar appointment_type
        varchar appointment_status "Em Aberto counts as open"
        double appointment_value
        int fk_animal_id FK
        varchar fk_user_cpf FK
        varchar fk_employee_cpf FK
        varchar consultation_description
    }
    report {
        int fk_appointment_id FK
        varchar report_description
    }
    address {
        varchar fk_user_cpf PK, FK
        int fk_appointment_id FK
        varchar address_postal_code
        varchar address_street
        int address_number
        varchar address_complement
        varchar address_extra_information
    }
```

`appointments.php` counts the appointments of the employee whose status is `Em Aberto` as open and every
other status as closed, and lists them with the name of the user in `fk_user_cpf`; `report.php` shows the
owner of the animal instead. No page reads or writes `address`.

### Sample data

`database.sql` keeps the rows it was written with: the employee `Veterinario` (e-mail `teste`), the client
`cliente0` (e-mail `cliente`), the animal `animal0` and three appointments of that employee, the first with
a report. [sample-data.sql](sample-data.sql) adds invented people and pets: the veterinarian Dra.
Corujinha Noturna (`corujinha`), of the night shift; Gumercinda Novelo (`gumercinda`), with the cats
Duquesa Bolota and Sir Ronronildo III; Astrogildo Bolacha Recheada (`astrogildo`), with Thor, Destruidor de
Chinelos; and Clotilde Pé-de-Moleque (`clotilde`), with the hamster Pipoca and the tortoise Lentidão. Two of
its appointments go to the first employee and three to Dra. Corujinha, so each sees a different list. The
CPFs are one digit long and the phones are extensions, so none belongs to anyone.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run software-engineering/veterinary-clinic test     # start the web service, check the style and run the cases
./run software-engineering/veterinary-clinic run      # load the database and the sample data, and print the address of the login page
./run --stop-services                                  # stop the service when done
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. Both commands create the database of the
service again from `database.sql`; `run` also loads `sample-data.sql`. The employees log in with the
e-mails `teste` and `corujinha` and the password `local-only`, which `tests/test-passwords.sql` gives to
every user. The database is the `web-db` service, with the local throwaway credentials of
[containers/README.md](../../containers/README.md).

### Natively

The pages need PHP with the `mysqli` extension and a MariaDB or MySQL server. Create a database, load the
schema, the sample data and the test passwords into it, in this order, and serve the repository with the
PHP built-in server, from its root:

```sh
mariadb -u <user> -p -e "CREATE DATABASE veterinary_clinic"
mariadb -u <user> -p veterinary_clinic < software-engineering/veterinary-clinic/database.sql
mariadb -u <user> -p veterinary_clinic < software-engineering/veterinary-clinic/sample-data.sql
mariadb -u <user> -p veterinary_clinic < software-engineering/veterinary-clinic/tests/test-passwords.sql
DB_USER=<user> DB_PASSWORD=<password> php -S 127.0.0.1:8000
```

Then open <http://127.0.0.1:8000/software-engineering/veterinary-clinic/login.php>. Without the variables,
the pages connect to `veterinary_clinic` on `localhost` as `root` with an empty password.

| System | Requirements |
|---|---|
| Linux | `php-cli`, `php-mysql` and `mariadb-server` from the package manager |
| macOS | PHP and MariaDB from Homebrew (`brew install php mariadb`) |
| Windows | PHP from [windows.php.net](https://windows.php.net/download/), with `extension=mysqli` in `php.ini`, and MariaDB from [mariadb.org](https://mariadb.org/download/); set the variables with `$env:DB_USER = "<user>"` in PowerShell |

These steps were checked against the database of the service, named `study` there, with the `mariadb`
client of the `node` image and the built-in server of the `web` image, and not on Linux, macOS or Windows.

### Example

```text
$ ./run software-engineering/veterinary-clinic run
== Starting the services: web
The scheduling system is served, with the sample data loaded. Open the login page in a browser:
  http://127.0.0.1:8080/software-engineering/veterinary-clinic/login.php
The employees teste and corujinha log in with the password local-only. The clients cliente,
gumercinda, astrogildo and clotilde have the same password, and stay on the login page.
./run --stop-services stops the web service.
$ curl -s -o /dev/null -w '%{http_code} %{redirect_url}\n' -d 'input-email=corujinha&input-password=local-only&btn-log-in=' http://127.0.0.1:8080/software-engineering/veterinary-clinic/login.php
302 http://127.0.0.1:8080/software-engineering/veterinary-clinic/appointments.php
```

## Concepts

- **Sessions.** `login.php` keeps the CPF of the employee in `$_SESSION['user']`; the other pages read it to
  know who is logged in, and send a visitor without it to the login.
- **Password hashing.** `password_hash` stores a salted hash with the cost in it, and `password_verify`
  compares a typed password with it; the password itself is never stored.
- **Prepared statements.** Every query sends its values apart from its text (`bind_param`), so a value
  typed in a form cannot change the query.
- **Relational schema.** `appointment` refers to an `animal`, to the `user` who owns it and to an
  `employee` by foreign keys; `report` adds the text of an appointment.
- **Requirements and tests.** The requirements of "What it asks" become use cases of two actors, and
  each use case is checked by a recorded case or by a step of the end-to-end test.
- **CPF check digits.** `validateCpf` computes the two last digits from the nine first, each as a weighted
  sum modulo 11, and refuses a CPF of one repeated digit.

The full explanation is in [Requirements, data model and tests of a web system](../notes/requirements-data-model-and-tests.md).

## Tests

```sh
./run software-engineering/veterinary-clinic test
```

- `tests/check_pages.py` runs 19 cases, each from a new database: the home, login and registration pages,
  logins with a wrong password, an unknown e-mail, a client and an employee, the appointments and report
  pages with and without a session, four registrations, the logout, and the list and a report of the
  second veterinarian of `sample-data.sql`, which a `LOAD` step of the case loads. For each request it records the
  status, the redirect, the text and form fields of the page and the status of each local file it
  references, and the users table where a case asks for it; `tests/expected/<case>.txt` holds what each
  case recorded. A failure prints the difference; `python3 tests/check_pages.py --record` writes the files
  again after a change that is meant.
- `tests/check_style.sh` checks that each page parses with `php -l` and follows PSR-12, and that the
  stylesheet and the script are formatted by prettier.
- `tests/end_to_end.py` registers a client, logs in as the employee, schedules an appointment for the
  animal of the client in the database and checks that it shows up on the list, opens a report and logs
  out. Each check prints the sentence it demonstrates.

## Limitations

- Pages that the links name do not exist: `reports.php`, `profile.php`, `schedule.php` (where a client goes)
  and `test.php` (the action of the forms of the report and the consultation). The logos `cat_logo.png` and
  `cat_logo_100.png` are not in the repository. All of them answer 404.
- No page creates an appointment; the appointments are rows of the database.
- A client who logs in stays on the login page, without a session; only employees log in.
- The buttons with the number of each appointment are outside a form, so they do not open the report;
  `report.php` opens after a post of `btn-report` to `appointments.php`.
- The report of an appointment without a row in `report` shows PHP warnings in place of its fields.
- The "Sair" button leads to `index.php`, which does not end the session; `logout.php?logout` does.
- `consultation.php` shows placeholder texts, and its form and the form of the report post to `test.php`.
- After a valid registration, `register.php` prints the session with `print_r` before it redirects; after a
  refused one, it fills both password fields with the first password typed.
- The sample users of `database.sql` have no usable password hash, and those of `sample-data.sql` have an
  empty one; `tests/test-passwords.sql` sets one for every user.
- In the schema, `report` has no primary key, so an appointment may have two reports; `appointment` keeps
  the CPF of a user apart from the owner of its animal, and the two may differ; `user_type` holds a list
  as text; an employee may have two appointments at the same time; the tables use `latin1`.
- The login keeps the session identifier the browser had before it; no page calls `session_regenerate_id`.
- Scheduling, in the end-to-end test, is an `INSERT` into `appointment`, since no page does it.
- `datetime-picker.js` is not included by any page, and no page uses a date picker.
- The pages declare `lang="br"`, which is not a language code, and three of them close `</html>` twice.
- The `die` message of `dbconnect.php` reads `$conn->conn_error`, which does not exist; since PHP 8.1,
  `mysqli` throws an exception on a failed connection before that line.

## Beyond the assignment

- The container run with fictitious sample data: `./run software-engineering/veterinary-clinic run`, then
  log in as `corujinha`.
- The recorded cases and the end-to-end test: `./run software-engineering/veterinary-clinic test`.

## References

- PRESSMAN, R. S. Engenharia de software: uma abordagem profissional. 7. ed. AMGH, 2011. See
  [software engineering references](../../docs/references/software-engineering.md).
- SOMMERVILLE, I. Engenharia de software. 8. ed. Pearson Prentice Hall, 2007. See
  [software engineering references](../../docs/references/software-engineering.md).
- WAZLAWICK, R. S. Engenharia de software: conceitos e práticas. Elsevier, 2013. See
  [software engineering references](../../docs/references/software-engineering.md).
- PHP Manual: password_hash, password_verify, prepared statements and sessions. See
  [software engineering references](../../docs/references/software-engineering.md).
