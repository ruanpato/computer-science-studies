**English** · [Português](use-cases.pt-BR.md)

# Use cases

What each person wants from the [scheduling system](../../veterinary-clinic/README.md), and the steps that take them
there. Each use case names the [requirements](requirements.md) that it needs. A step that the system does not do today
is marked with *(not met)* and the requirement that says so.

```mermaid
flowchart LR
    visitor(["Visitor"])
    client(["Client"])
    employee(["Employee"])
    keeper(["Keeper of the database"])

    subgraph system["Scheduling system of the veterinary clinic"]
        uc1("UC-01 Register")
        uc2("UC-02 Log in")
        uc3("UC-03 See the appointments")
        uc4("UC-04 Schedule an appointment")
        uc5("UC-05 Read a report")
        uc6("UC-06 Log out")
        uc7("UC-07 Write a report")
    end

    visitor --- uc1
    visitor --- uc2
    client -. "not met" .- uc4
    client --- uc6
    keeper --- uc4
    employee --- uc3
    employee --- uc5
    employee --- uc6
    employee -. "not met" .- uc7
    keeper --- uc7
    uc5 -. "starts from" .-> uc3
```

A client and an employee are visitors until they log in. A dotted line without an arrow is a goal that the person cannot
reach by the pages today. The keeper of the database reaches it with SQL.

## Access

### UC-01: Register

- Requirements: FR-01, FR-02, FR-03, FR-04, FR-05, FR-06, NFR-01, NFR-02, NFR-07, NFR-08, NFR-09, NFR-10.
- Actor: visitor.
- Before: the visitor has no user with this CPF or this e-mail.
- After: there is a new client, who is logged in.

Main flow:

1. The visitor opens the home page and follows "Registrar-se".
2. The system shows the form.
3. The visitor fills in the name, the CPF, the phone, the birth date, the e-mail and the password, twice.
4. The system checks the CPF, the passwords, and that nobody has this CPF or this e-mail.
5. The system keeps the client, with the hash of the password, and opens a session.
6. The system shows the home page.

Alternative flows, all from step 4. The system keeps nothing, shows the form with what was typed and a message at each
wrong field, and the visitor goes on from step 3:

- 4a. The CPF is not valid: "CPF inválido.".
- 4b. The CPF is taken: "O CPF já foi cadastrado.".
- 4c. The e-mail is taken: "Email já cadastrado.".
- 4d. The passwords are different: "As senhas não são iguais.".

### UC-02: Log in

- Requirements: FR-07, FR-08, FR-09, NFR-02, NFR-06, NFR-08, NFR-09, NFR-10.
- Actor: visitor, who is a client or an employee.
- Before: the person has a user.
- After: the person has a session, and is on the page for their role.

Main flow:

1. The visitor opens the login page and fills in the e-mail and the password.
2. The system finds the user by the e-mail and compares the password with the hash.
3. The system opens a session, with a new identifier *(not met, NFR-06)*.
4. The system shows the appointments to an employee.

Alternative flows:

- 2a. Nobody has this e-mail: the system shows the form with "Email não encontrado".
- 2b. The password is wrong: the system shows the form with "Senha errada".
- 4a. The person is a client: the system shows the page of the clients *(not met, FR-09)*.

### UC-06: Log out

- Requirements: FR-22, FR-23, FR-24.
- Actor: client or employee.
- Before: the person has a session.
- After: the session does not exist, and the pages of the employees ask for a login.

Main flow:

1. The person presses "Sair" in the menu *(not met, FR-22)*.
2. The system ends the session and shows the login page.

Alternative flow:

- 1a. The person opens `logout.php?logout`: the use case goes on from step 2.

## Appointments

### UC-03: See the appointments

- Requirements: FR-10, FR-11, FR-12, FR-20, FR-24, NFR-03, NFR-04.
- Actor: employee.
- Before: the employee is logged in.
- After: nothing changes in the system.

Main flow:

1. The employee opens the appointments.
2. The system counts the open and the closed ones of this employee.
3. The system shows the counts and the list, the latest first.

Alternative flows:

- 1a. There is no session: the system shows the login page.
- 1b. The session is of a client: the system does not show the page *(not met, NFR-04)*.
- 3a. The employee follows "Relatórios" or "Perfil" in the menu: the system shows that page *(not met, FR-20)*.

### UC-04: Schedule an appointment

- Requirements: FR-14, FR-15, FR-16.
- Actor: client; today, the keeper of the database.
- Before: the client, the animal and the employee are in the database.
- After: there is an open appointment, and the employee sees it.

Main flow, as it is meant:

1. The client opens the page of the clients *(not met, FR-14)*.
2. The client picks the animal, the employee, and the date and time.
3. The system keeps the appointment, with the status `Em Aberto`.
4. The employee sees it in the list and in the count (UC-03).

Main flow today:

1. The keeper of the database adds a row to `appointment`.
2. The database checks that the animal, the client and the employee exist.
3. The employee sees it in the list and in the count (UC-03).

Alternative flow:

- 2a. One of the three does not exist: the database refuses the row, and nothing changes.

The booking, as it works today:

```mermaid
sequenceDiagram
    actor C as Client
    actor K as Keeper of the database
    participant D as Database
    participant A as appointments.php
    actor E as Employee
    C->>K: asks for a time, outside the system
    K->>D: INSERT INTO appointment
    alt the animal, the client and the employee exist
        D-->>K: stored, with the next number
    else one of them does not
        D-->>K: refused by a foreign key
        K->>C: asks again
    end
    E->>A: GET, with the cookie of the session
    A->>D: how many are open, and how many are closed?
    D-->>A: one more is open
    A->>D: the list of this employee, the latest first
    D-->>A: the rows
    A-->>E: the counts and the list, with the new appointment
```

## Reports

### UC-05: Read a report

- Requirements: FR-13, FR-17, FR-18, FR-21, FR-24, NFR-03, NFR-04, NFR-05.
- Actor: employee.
- Before: the employee is logged in and sees the list (UC-03).
- After: nothing changes in the system.

Main flow:

1. The employee presses the number of an appointment *(not met, FR-13)*.
2. The system keeps the number in the session and leads to the page of the report.
3. The system shows the animal, the owner, the species, the breed and the text of the report.

Alternative flows:

- 2a. The appointment is of another employee: the system does not open it *(not met, NFR-05)*.
- 3a. The appointment has no report yet: the system shows the appointment, and no text *(not met, FR-18)*.

```mermaid
sequenceDiagram
    actor E as Employee
    participant A as appointments.php
    participant S as Session
    participant R as report.php
    participant D as Database
    Note over E,A: the button of the number sends nothing (FR-13),<br/>so the test cases post it
    E->>A: POST btn-report=13
    A->>S: register_selected = 13
    A-->>E: 302, go to report.php
    E->>R: GET
    R->>S: is there a user, and a number?
    S-->>R: 2 and 13
    R->>D: the report, the appointment, the animal and the owner of 13
    Note over R,D: the query does not ask<br/>whose appointment it is (NFR-05)
    alt there is a report
        D-->>R: Pipoca, Clotilde, hamster, sírio, the text
        R-->>E: 200, the report
    else there is none
        D-->>R: no row
        R-->>E: 200, the warnings of PHP (FR-18)
    end
```

### UC-07: Write a report

- Requirements: FR-19, FR-21.
- Actor: employee.
- Before: the employee reads the page of an appointment (UC-05).
- After: the appointment has a report, a value and the new status.

Main flow:

1. The employee fills in the value, the status and the description.
2. The employee presses "Enviar" *(not met, FR-19)*.
3. The system keeps the report and shows it.

Alternative flow:

- 2a. The appointment has a report already: the system does not make a second one *(not met, FR-21)*.

Today the keeper of the database puts the report there, with an `INSERT`.
