**English** · [Português](requirements.pt-BR.md)

# Requirements

What the [scheduling system of the veterinary clinic](../../veterinary-clinic/README.md) has to do, and how well. The
list was read from the system as it is: its pages, its menu, its forms and its schema. A link of the menu that leads
nowhere, or a form that cannot be sent, names something that the system is meant to do, so it is here too, with the
state *not met*.

## How to read them

- **Identifier.** `FR` is a functional requirement, something that the system does. `NFR` is a non-functional one, a
  quality of how it does it. An identifier never changes and is never used again.
- **State.** *Met* when every test case of the requirement passes, and *not met* when one fails. The states are those of
  the [last recorded run](results.md), and a script compares them.
- **Source.** The file of the system where the requirement shows.

The [use cases](use-cases.md) say who needs each requirement, the [test cases](test-cases.md) check them, and the
[traceability table](traceability.md) joins the three.

## The system in short

| Who | What they do |
|---|---|
| Visitor | opens the home page, registers, logs in |
| Client | a person with animals, registered by the page; the system calls this type `Cliente` |
| Employee | a veterinarian, for example; sees their own appointments, and the reports |
| Keeper of the database | puts in the database what no page does: employees, animals, appointments and reports |

| Data | What is kept |
|---|---|
| user | CPF (the Brazilian taxpayer number, which identifies the person), name, birth date, phone, e-mail, password, type |
| employee | a user with a professional registration and a role |
| animal | name, species, breed, owner |
| appointment | date and time, duration, type, status, value, animal, client, employee, description |
| report | the text about an appointment |
| address | the address of a user; no page reads or writes it |

The [README of the system](../../veterinary-clinic/README.md#data-model) draws the whole schema.

## Registration

### FR-01: A visitor registers as a client

With a full name, a CPF, a phone, a birth date, an e-mail and a password typed twice, a visitor becomes a client and
goes to the home page.

- State: met.
- Source: [register.php](../../veterinary-clinic/register.php).

### FR-02: A CPF that is not valid is refused

The registration accepts a CPF of eleven digits, not all equal, whose last two are the check digits of the others. Any
other one is refused, with the message "CPF inválido.".

- State: met.
- Source: the function `validateCpf` of [register.php](../../veterinary-clinic/register.php).

### FR-03: A CPF can be typed with spaces and marks

What is not a digit is ignored, and the database keeps the eleven digits.

- State: met.
- Source: [register.php](../../veterinary-clinic/register.php).

### FR-04: A CPF or an e-mail that is taken is refused

Each one has its own message: "O CPF já foi cadastrado." and "Email já cadastrado.".

- State: met.
- Source: [register.php](../../veterinary-clinic/register.php).

### FR-05: The password has to be typed the same twice

Otherwise the registration is refused, with the message "As senhas não são iguais.".

- State: met.
- Source: [register.php](../../veterinary-clinic/register.php).

### FR-06: A refused registration keeps what was typed

The form comes back with the name, the CPF, the phone, the birth date and the e-mail, so that only what is wrong is
typed again. The passwords are in [NFR-07](#nfr-07-a-password-never-comes-back-to-the-page).

- State: met.
- Source: [register.php](../../veterinary-clinic/register.php).

## Login

### FR-07: An employee logs in

With the e-mail and the password, the employee goes to the list of appointments.

- State: met.
- Source: [login.php](../../veterinary-clinic/login.php).

### FR-08: A login with wrong data is refused

A wrong password shows "Senha errada", an unknown e-mail shows "Email não encontrado", and neither opens a session.

- State: met.
- Source: [login.php](../../veterinary-clinic/login.php).

### FR-09: A client logs in

With the e-mail and the password, the client goes to the page of the clients.

- State: not met. The login page accepts the password and stays where it is, without a session.
- Source: the branch for `Cliente` of [login.php](../../veterinary-clinic/login.php), which is empty, and
  [logout.php](../../veterinary-clinic/logout.php), which sends a client to `schedule.php`.

## Appointments

### FR-10: An employee sees how many appointments are open and closed

An appointment with the status `Em Aberto` is open, and with any other one it is closed.

- State: met.
- Source: [appointments.php](../../veterinary-clinic/appointments.php).

### FR-11: An employee sees the list of appointments

The list has the number, the date and time, the status, the owner, the animal and the species of each appointment, the
latest first.

- State: met.
- Source: [appointments.php](../../veterinary-clinic/appointments.php).

### FR-12: The list has only the appointments of the employee who logged in

- State: met.
- Source: the queries of [appointments.php](../../veterinary-clinic/appointments.php).

### FR-13: The number of an appointment opens its report

- State: not met. The numbers are buttons outside a form, and pressing one does nothing.
- Source: the buttons `btn-report` of [appointments.php](../../veterinary-clinic/appointments.php), and the code that
  waits for them.

### FR-14: A client schedules an appointment

- State: not met. The page does not exist.
- Source: `schedule.php`, named in [logout.php](../../veterinary-clinic/logout.php) as the page of the clients.

### FR-15: An appointment that is stored is seen by its employee

From the moment it is in the database, the appointment is in the list and in the count of the employee it names.

- State: met.
- Source: [appointments.php](../../veterinary-clinic/appointments.php) and the table `appointment` of
  [database.sql](../../veterinary-clinic/database.sql).

### FR-16: An appointment names an animal, a client and an employee that exist

The database refuses any other one. A client is not an employee.

- State: met.
- Source: the foreign keys of `appointment`, in [database.sql](../../veterinary-clinic/database.sql).

## Reports

### FR-17: An employee reads the report of an appointment

The page has the name, the owner, the species and the breed of the animal, and the text of the report.

- State: met. The page is reached by posting the number, because of
  [FR-13](#fr-13-the-number-of-an-appointment-opens-its-report).
- Source: [report.php](../../veterinary-clinic/report.php).

### FR-18: An appointment without a report opens a page without errors

- State: not met. The page shows the warnings of PHP in the place of the animal and of the owner.
- Source: [report.php](../../veterinary-clinic/report.php), which reads a row that may not be there.

### FR-19: An employee writes the report of an appointment

With the value, the status and a description.

- State: not met. The button of the form sends nothing, and the page named by the form does not exist.
- Source: the form of [report.php](../../veterinary-clinic/report.php).

### FR-20: The menu leads to the reports and to the profile

- State: not met. Neither page exists.
- Source: the items "Relatórios" and "Perfil" of the menu, in
  [appointments.php](../../veterinary-clinic/appointments.php) and [report.php](../../veterinary-clinic/report.php).

### FR-21: An appointment has one report at most

- State: not met. The table has no primary key and accepts a second row.
- Source: the page of the report, which shows one text, and the table `report` of
  [database.sql](../../veterinary-clinic/database.sql).

## Access and logout

### FR-22: "Sair" ends the session

- State: not met. The item of the menu opens the home page, and the session goes on.
- Source: the item "Sair" of the menu, in [appointments.php](../../veterinary-clinic/appointments.php).

### FR-23: The logout address ends the session

`logout.php?logout` ends the session and goes to the login page.

- State: met.
- Source: [logout.php](../../veterinary-clinic/logout.php).

### FR-24: The pages of the employees ask for a login

Without a session, the list and the report lead to the login page.

- State: met.
- Source: [appointments.php](../../veterinary-clinic/appointments.php) and
  [report.php](../../veterinary-clinic/report.php).

## Security

### NFR-01: The database does not keep the passwords

It keeps the result of a slow hash with a salt, made by `password_hash`.

- State: met.
- Source: [register.php](../../veterinary-clinic/register.php).

### NFR-02: What is typed never changes a query

A quotation mark or a piece of SQL in a field is only text.

- State: met.
- Source: the prepared statements of every page.

### NFR-03: What is stored is shown as text

A mark of HTML in a name or in a report is shown as it was typed, and is never a part of the page.

- State: not met. The pages write the values as they come from the database, so a name can carry a script to the page of
  an employee.
- Source: [appointments.php](../../veterinary-clinic/appointments.php) and
  [report.php](../../veterinary-clinic/report.php).

### NFR-04: Only employees open the pages of the employees

- State: not met. The pages ask for a session and not for an employee, and a registration opens a session.
- Source: the type of the user, in [login.php](../../veterinary-clinic/login.php) and in the table `user`.

### NFR-05: An employee reads only the reports of their own appointments

- State: not met. Any number that is posted opens its report.
- Source: [FR-12](#fr-12-the-list-has-only-the-appointments-of-the-employee-who-logged-in), which the list follows and
  [report.php](../../veterinary-clinic/report.php) does not.

### NFR-06: The login changes the identifier of the session

An identifier that someone knew before the login is worth nothing after it.

- State: not met. The cookie is the same.
- Source: [login.php](../../veterinary-clinic/login.php).

### NFR-07: A password never comes back to the page

- State: not met. A refused registration comes back with the first password in both fields, and in the HTML.
- Source: [register.php](../../veterinary-clinic/register.php).

## Use by everyone

### NFR-08: The pages declare the language of their text

A screen reader picks the voice by it. The pages are in Brazilian Portuguese, `pt-BR`.

- State: not met. They declare `br`, which is the code of Breton.
- Source: the `html` element of every page.

### NFR-09: Every image of a page loads

- State: not met. The logo is not in the folder of the system.
- Source: `cat_logo.png`, named by the pages.

### NFR-10: Every field is tied to its label

Pressing the label goes to the field, and a screen reader says the name of the field.

- State: not met. The labels name identifiers that the fields do not have.
- Source: the forms of [login.php](../../veterinary-clinic/login.php) and
  [register.php](../../veterinary-clinic/register.php).
