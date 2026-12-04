**English** · [Português](results.pt-BR.md)

# Results

The test cases of [test-cases.md](test-cases.md) as they ran against the system, in its container, by the steps that
are written there. The runner writes this file; do not edit it.

- Date of the run: 2026-12-04.
- Version of the code: commit `0e84da08`, digest `113f93491a793e5f`.
- Result: 16 of 32 cases pass, and 16 fail.

A case that fails shows a requirement that the system does not meet. The run stops at the first check of a case that is
not true, and the last column says which one it was and what was there in its place.

| Case | Result | What happened |
|---|---|---|
| [TC-01](test-cases.md#tc-01-a-visitor-registers) A visitor registers | pass | |
| [TC-02](test-cases.md#tc-02-a-cpf-that-is-not-valid-is-refused) A CPF that is not valid is refused | pass | |
| [TC-03](test-cases.md#tc-03-a-cpf-with-spaces-and-a-mark-is-kept-as-its-digits) A CPF with spaces and a mark is kept as its digits | pass | |
| [TC-04](test-cases.md#tc-04-a-cpf-and-an-e-mail-that-are-taken-are-refused) A CPF and an e-mail that are taken are refused | pass | |
| [TC-05](test-cases.md#tc-05-two-different-passwords-are-refused) Two different passwords are refused | pass | |
| [TC-06](test-cases.md#tc-06-a-refused-form-keeps-what-was-typed) A refused form keeps what was typed | pass | |
| [TC-07](test-cases.md#tc-07-a-refused-form-comes-back-without-the-passwords) A refused form comes back without the passwords | **fail** | expected: The field "Senha" is empty. Seen: `sardinha`. |
| [TC-08](test-cases.md#tc-08-an-employee-logs-in) An employee logs in | pass | |
| [TC-09](test-cases.md#tc-09-a-wrong-password-and-an-unknown-e-mail-are-refused) A wrong password and an unknown e-mail are refused | pass | |
| [TC-10](test-cases.md#tc-10-a-client-logs-in) A client logs in | **fail** | expected: The page `schedule.php` opens. Seen: `login.php`, "Entrar". |
| [TC-11](test-cases.md#tc-11-what-is-typed-is-never-a-command-of-the-database) What is typed is never a command of the database | pass | |
| [TC-12](test-cases.md#tc-12-the-session-gets-a-new-identifier-at-the-login) The session gets a new identifier at the login | **fail** | expected: The value of the cookie `PHPSESSID` is another one. |
| [TC-13](test-cases.md#tc-13-the-counts-of-an-employee) The counts of an employee | pass | |
| [TC-14](test-cases.md#tc-14-the-list-of-an-employee) The list of an employee | pass | |
| [TC-15](test-cases.md#tc-15-an-appointment-of-the-database-is-on-the-list) An appointment of the database is on the list | pass | |
| [TC-16](test-cases.md#tc-16-a-client-schedules-an-appointment) A client schedules an appointment | **fail** | expected: The page `schedule.php` opens. Seen: `schedule.php`, "404 Not Found", HTTP 404. |
| [TC-17](test-cases.md#tc-17-an-appointment-needs-an-animal-a-client-and-an-employee-that-exist) An appointment needs an animal, a client and an employee that exist | pass | |
| [TC-18](test-cases.md#tc-18-the-number-of-an-appointment-opens-its-report) The number of an appointment opens its report | **fail** | expected: The page `report.php` opens, with the title "Atendimento". Seen: `appointments.php`, "Agendamentos". |
| [TC-19](test-cases.md#tc-19-the-report-of-an-appointment) The report of an appointment | pass | |
| [TC-20](test-cases.md#tc-20-an-appointment-without-a-report) An appointment without a report | **fail** | expected: The page does not show "Warning". Seen: "...Warning: Trying to access array offset on null in /var/www/h...". |
| [TC-21](test-cases.md#tc-21-an-employee-writes-a-report) An employee writes a report | **fail** | expected: The database answers `1`. Seen: `0`. |
| [TC-22](test-cases.md#tc-22-an-appointment-has-one-report) An appointment has one report | **fail** | expected: The database refuses it. |
| [TC-23](test-cases.md#tc-23-the-menu-leads-to-the-reports-and-to-the-profile) The menu leads to the reports and to the profile | **fail** | expected: The page `reports.php` opens. Seen: `reports.php`, "404 Not Found", HTTP 404. |
| [TC-24](test-cases.md#tc-24-the-menu-item-sair-ends-the-session) The menu item "Sair" ends the session | **fail** | expected: The page `login.php` opens, with the title "Entrar". Seen: `appointments.php`, "Agendamentos". |
| [TC-25](test-cases.md#tc-25-the-logout-address-ends-the-session) The logout address ends the session | pass | |
| [TC-26](test-cases.md#tc-26-without-a-login-there-are-no-appointments-and-no-reports) Without a login there are no appointments and no reports | pass | |
| [TC-27](test-cases.md#tc-27-a-client-does-not-open-the-pages-of-the-employees) A client does not open the pages of the employees | **fail** | expected: The page does not show "Consultas em aberto". Seen: "...Consultas em aberto: 0 Consultas fechadas: 0 Id Data Horário...". |
| [TC-28](test-cases.md#tc-28-an-employee-does-not-open-the-report-of-another-one) An employee does not open the report of another one | **fail** | expected: The page does not show "Pipoca". Seen: "...Pipoca Dono: Clotilde Pé-de-Moleque Espécie: hamster Raça: s...". |
| [TC-29](test-cases.md#tc-29-a-text-of-the-database-is-shown-as-text) A text of the database is shown as text | **fail** | expected: The column "Dono" of the table shows `Gertrudes <i>Ronrom</i>, Clotilde Pé-de-Moleque, Gumercinda Novelo`. Seen: `Gertrudes Ronrom, Clotilde Pé-de-Moleque, Gumercinda Novelo`. |
| [TC-30](test-cases.md#tc-30-the-pages-declare-the-language-of-their-text) The pages declare the language of their text | **fail** | expected: The page declares the language `pt-BR`. Seen: `br`. |
| [TC-31](test-cases.md#tc-31-the-images-of-the-pages-load) The images of the pages load | **fail** | expected: Every image of the page loads. Seen: `cat_logo.png`. |
| [TC-32](test-cases.md#tc-32-the-fields-are-tied-to-their-labels) The fields are tied to their labels | **fail** | expected: Every field is tied to its label. Seen: `input-email`, `input-password`. |
