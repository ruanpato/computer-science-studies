**English** · [Português](README.pt-BR.md)

# Veterinary clinic scheduling system

A small PHP and MySQL web application for a veterinary clinic: clients register and log in, and an
employee sees the counts and the list of their appointments and the report of each one. It shows sessions,
prepared statements, password hashing and a relational schema with foreign keys. The text of the pages is
in Portuguese.

| | |
|---|---|
| Area | Software engineering and project management |
| Language and tools | PHP 8 with mysqli, MariaDB (MySQL dialect), HTML with Bootstrap 4, CSS; php-cs-fixer and prettier |
| Runs in | `node`, with the `web` service (Apache with PHP, and MariaDB) |

## What it asks

A web system for a veterinary clinic, built from a relational model of its data:

- clients register with their name, CPF, phone, birth date, e-mail and password, and log in;
- employees log in and see their open and closed consultations and the list of their appointments;
- each appointment links an animal, its owner and an employee, and may have a report.

## Contents

| File | What it holds |
|---|---|
| [database.sql](database.sql) | the schema (`user`, `employee`, `animal`, `appointment`, `report`, `address`) and the sample rows |
| [dbconnect.php](dbconnect.php) | the connection, from the variables `DB_HOST`, `DB_NAME`, `DB_USER` and `DB_PASSWORD` |
| [index.php](index.php) | the home page, with links to the login and the registration |
| [login.php](login.php) | the login form; an employee goes to the appointments |
| [register.php](register.php) | the registration form, which checks the CPF digits, the passwords and an e-mail or CPF already taken |
| [appointments.php](appointments.php) | the counts of open and closed consultations and the list of appointments of the employee |
| [report.php](report.php) | the animal, the owner and the text of the report of the appointment picked |
| [consultation.php](consultation.php) | the layout of the consultation page, with placeholder texts |
| [logout.php](logout.php) | ends the session with `?logout`; otherwise sends a client to `schedule.php` and an employee to the appointments |
| [style.css](style.css), [datetime-picker.js](datetime-picker.js) | the style of the forms, and a date picker set to Brazilian Portuguese |
| [tests/](tests/) | the loader of the database, the recorded cases, the style check and the end-to-end test |

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run software-engineering/veterinary-clinic test     # start the web service, check the style and run the cases
./run software-engineering/veterinary-clinic run      # load the database and print the address of the login page
./run --stop-services                                  # stop the service when done
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. Both commands create the database of the
service again, with the sample data. The employee logs in with the e-mail `teste` and the client with
`cliente`, both with the password `local-only`, which `tests/test-passwords.sql` sets.

### Natively

The pages need PHP with the `mysqli` extension and a MariaDB or MySQL server. Create a database, load the
schema and the test passwords into it, and serve the repository with the PHP built-in server, from its root:

```sh
mariadb -u <user> -p -e "CREATE DATABASE veterinary_clinic"
mariadb -u <user> -p veterinary_clinic < software-engineering/veterinary-clinic/database.sql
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

The built-in server was checked inside the `web` image, against the database of the service, and not on
Linux, macOS or Windows.

### Example

```text
$ ./run software-engineering/veterinary-clinic run
== Starting the services: web
The scheduling system is served, with the sample data loaded. Open the login page in a browser:
  http://127.0.0.1:8080/software-engineering/veterinary-clinic/login.php
The employee logs in as teste and the client as cliente, both with the password local-only.
./run --stop-services stops the web service.
$ curl -s -o /dev/null -w '%{http_code} %{redirect_url}\n' -d 'input-email=teste&input-password=local-only&btn-log-in=' http://127.0.0.1:8080/software-engineering/veterinary-clinic/login.php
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
- **CPF check digits.** `validateCpf` computes the two last digits from the nine first, each as a weighted
  sum modulo 11, and refuses a CPF of one repeated digit.

## Tests

```sh
./run software-engineering/veterinary-clinic test
```

- `tests/check_pages.py` runs 18 cases, each from a new database: the home, login and registration pages,
  logins with a wrong password, an unknown e-mail, a client and an employee, the appointments and report
  pages with and without a session, four registrations and the logout. For each request it records the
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
- The sample users of `database.sql` have no usable password hash; `tests/test-passwords.sql` sets one.
- `datetime-picker.js` is not included by any page, and no page uses a date picker.
- The pages declare `lang="br"`, which is not a language code, and three of them close `</html>` twice.
- The `die` message of `dbconnect.php` reads `$conn->conn_error`, which does not exist; since PHP 8.1,
  `mysqli` throws an exception on a failed connection before that line.
