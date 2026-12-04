**English** · [Português](traceability.pt-BR.md)

# Traceability

From each requirement to the use cases that need it, to the test cases that check it, and to what the last run says. It is
written from the other documents by `node scripts/check.js --write`; do not edit it. A requirement is met when all its
cases pass.

| Requirement | Use cases | Test cases | State |
|---|---|---|---|
| [FR-01](requirements.md#fr-01-a-visitor-registers-as-a-client) A visitor registers as a client | [UC-01](use-cases.md#uc-01-register) | [TC-01](test-cases.md#tc-01-a-visitor-registers) | met |
| [FR-02](requirements.md#fr-02-a-cpf-that-is-not-valid-is-refused) A CPF that is not valid is refused | [UC-01](use-cases.md#uc-01-register) | [TC-02](test-cases.md#tc-02-a-cpf-that-is-not-valid-is-refused) | met |
| [FR-03](requirements.md#fr-03-a-cpf-can-be-typed-with-spaces-and-marks) A CPF can be typed with spaces and marks | [UC-01](use-cases.md#uc-01-register) | [TC-03](test-cases.md#tc-03-a-cpf-with-spaces-and-a-mark-is-kept-as-its-digits) | met |
| [FR-04](requirements.md#fr-04-a-cpf-or-an-e-mail-that-is-taken-is-refused) A CPF or an e-mail that is taken is refused | [UC-01](use-cases.md#uc-01-register) | [TC-04](test-cases.md#tc-04-a-cpf-and-an-e-mail-that-are-taken-are-refused) | met |
| [FR-05](requirements.md#fr-05-the-password-has-to-be-typed-the-same-twice) The password has to be typed the same twice | [UC-01](use-cases.md#uc-01-register) | [TC-05](test-cases.md#tc-05-two-different-passwords-are-refused) | met |
| [FR-06](requirements.md#fr-06-a-refused-registration-keeps-what-was-typed) A refused registration keeps what was typed | [UC-01](use-cases.md#uc-01-register) | [TC-06](test-cases.md#tc-06-a-refused-form-keeps-what-was-typed) | met |
| [FR-07](requirements.md#fr-07-an-employee-logs-in) An employee logs in | [UC-02](use-cases.md#uc-02-log-in) | [TC-08](test-cases.md#tc-08-an-employee-logs-in) | met |
| [FR-08](requirements.md#fr-08-a-login-with-wrong-data-is-refused) A login with wrong data is refused | [UC-02](use-cases.md#uc-02-log-in) | [TC-09](test-cases.md#tc-09-a-wrong-password-and-an-unknown-e-mail-are-refused) | met |
| [FR-09](requirements.md#fr-09-a-client-logs-in) A client logs in | [UC-02](use-cases.md#uc-02-log-in) | [TC-10](test-cases.md#tc-10-a-client-logs-in) | **not met** |
| [FR-10](requirements.md#fr-10-an-employee-sees-how-many-appointments-are-open-and-closed) An employee sees how many appointments are open and closed | [UC-03](use-cases.md#uc-03-see-the-appointments) | [TC-13](test-cases.md#tc-13-the-counts-of-an-employee) | met |
| [FR-11](requirements.md#fr-11-an-employee-sees-the-list-of-appointments) An employee sees the list of appointments | [UC-03](use-cases.md#uc-03-see-the-appointments) | [TC-14](test-cases.md#tc-14-the-list-of-an-employee) | met |
| [FR-12](requirements.md#fr-12-the-list-has-only-the-appointments-of-the-employee-who-logged-in) The list has only the appointments of the employee who logged in | [UC-03](use-cases.md#uc-03-see-the-appointments) | [TC-14](test-cases.md#tc-14-the-list-of-an-employee) | met |
| [FR-13](requirements.md#fr-13-the-number-of-an-appointment-opens-its-report) The number of an appointment opens its report | [UC-05](use-cases.md#uc-05-read-a-report) | [TC-18](test-cases.md#tc-18-the-number-of-an-appointment-opens-its-report) | **not met** |
| [FR-14](requirements.md#fr-14-a-client-schedules-an-appointment) A client schedules an appointment | [UC-04](use-cases.md#uc-04-schedule-an-appointment) | [TC-16](test-cases.md#tc-16-a-client-schedules-an-appointment) | **not met** |
| [FR-15](requirements.md#fr-15-an-appointment-that-is-stored-is-seen-by-its-employee) An appointment that is stored is seen by its employee | [UC-04](use-cases.md#uc-04-schedule-an-appointment) | [TC-15](test-cases.md#tc-15-an-appointment-of-the-database-is-on-the-list) | met |
| [FR-16](requirements.md#fr-16-an-appointment-names-an-animal-a-client-and-an-employee-that-exist) An appointment names an animal, a client and an employee that exist | [UC-04](use-cases.md#uc-04-schedule-an-appointment) | [TC-17](test-cases.md#tc-17-an-appointment-needs-an-animal-a-client-and-an-employee-that-exist) | met |
| [FR-17](requirements.md#fr-17-an-employee-reads-the-report-of-an-appointment) An employee reads the report of an appointment | [UC-05](use-cases.md#uc-05-read-a-report) | [TC-19](test-cases.md#tc-19-the-report-of-an-appointment) | met |
| [FR-18](requirements.md#fr-18-an-appointment-without-a-report-opens-a-page-without-errors) An appointment without a report opens a page without errors | [UC-05](use-cases.md#uc-05-read-a-report) | [TC-20](test-cases.md#tc-20-an-appointment-without-a-report) | **not met** |
| [FR-19](requirements.md#fr-19-an-employee-writes-the-report-of-an-appointment) An employee writes the report of an appointment | [UC-07](use-cases.md#uc-07-write-a-report) | [TC-21](test-cases.md#tc-21-an-employee-writes-a-report) | **not met** |
| [FR-20](requirements.md#fr-20-the-menu-leads-to-the-reports-and-to-the-profile) The menu leads to the reports and to the profile | [UC-03](use-cases.md#uc-03-see-the-appointments) | [TC-23](test-cases.md#tc-23-the-menu-leads-to-the-reports-and-to-the-profile) | **not met** |
| [FR-21](requirements.md#fr-21-an-appointment-has-one-report-at-most) An appointment has one report at most | [UC-05](use-cases.md#uc-05-read-a-report), [UC-07](use-cases.md#uc-07-write-a-report) | [TC-22](test-cases.md#tc-22-an-appointment-has-one-report) | **not met** |
| [FR-22](requirements.md#fr-22-sair-ends-the-session) "Sair" ends the session | [UC-06](use-cases.md#uc-06-log-out) | [TC-24](test-cases.md#tc-24-the-menu-item-sair-ends-the-session) | **not met** |
| [FR-23](requirements.md#fr-23-the-logout-address-ends-the-session) The logout address ends the session | [UC-06](use-cases.md#uc-06-log-out) | [TC-25](test-cases.md#tc-25-the-logout-address-ends-the-session) | met |
| [FR-24](requirements.md#fr-24-the-pages-of-the-employees-ask-for-a-login) The pages of the employees ask for a login | [UC-06](use-cases.md#uc-06-log-out), [UC-03](use-cases.md#uc-03-see-the-appointments), [UC-05](use-cases.md#uc-05-read-a-report) | [TC-26](test-cases.md#tc-26-without-a-login-there-are-no-appointments-and-no-reports) | met |
| [NFR-01](requirements.md#nfr-01-the-database-does-not-keep-the-passwords) The database does not keep the passwords | [UC-01](use-cases.md#uc-01-register) | [TC-01](test-cases.md#tc-01-a-visitor-registers) | met |
| [NFR-02](requirements.md#nfr-02-what-is-typed-never-changes-a-query) What is typed never changes a query | [UC-01](use-cases.md#uc-01-register), [UC-02](use-cases.md#uc-02-log-in) | [TC-11](test-cases.md#tc-11-what-is-typed-is-never-a-command-of-the-database) | met |
| [NFR-03](requirements.md#nfr-03-what-is-stored-is-shown-as-text) What is stored is shown as text | [UC-03](use-cases.md#uc-03-see-the-appointments), [UC-05](use-cases.md#uc-05-read-a-report) | [TC-29](test-cases.md#tc-29-a-text-of-the-database-is-shown-as-text) | **not met** |
| [NFR-04](requirements.md#nfr-04-only-employees-open-the-pages-of-the-employees) Only employees open the pages of the employees | [UC-03](use-cases.md#uc-03-see-the-appointments), [UC-05](use-cases.md#uc-05-read-a-report) | [TC-27](test-cases.md#tc-27-a-client-does-not-open-the-pages-of-the-employees) | **not met** |
| [NFR-05](requirements.md#nfr-05-an-employee-reads-only-the-reports-of-their-own-appointments) An employee reads only the reports of their own appointments | [UC-05](use-cases.md#uc-05-read-a-report) | [TC-28](test-cases.md#tc-28-an-employee-does-not-open-the-report-of-another-one) | **not met** |
| [NFR-06](requirements.md#nfr-06-the-login-changes-the-identifier-of-the-session) The login changes the identifier of the session | [UC-02](use-cases.md#uc-02-log-in) | [TC-12](test-cases.md#tc-12-the-session-gets-a-new-identifier-at-the-login) | **not met** |
| [NFR-07](requirements.md#nfr-07-a-password-never-comes-back-to-the-page) A password never comes back to the page | [UC-01](use-cases.md#uc-01-register) | [TC-07](test-cases.md#tc-07-a-refused-form-comes-back-without-the-passwords) | **not met** |
| [NFR-08](requirements.md#nfr-08-the-pages-declare-the-language-of-their-text) The pages declare the language of their text | [UC-01](use-cases.md#uc-01-register), [UC-02](use-cases.md#uc-02-log-in) | [TC-30](test-cases.md#tc-30-the-pages-declare-the-language-of-their-text) | **not met** |
| [NFR-09](requirements.md#nfr-09-every-image-of-a-page-loads) Every image of a page loads | [UC-01](use-cases.md#uc-01-register), [UC-02](use-cases.md#uc-02-log-in) | [TC-31](test-cases.md#tc-31-the-images-of-the-pages-load) | **not met** |
| [NFR-10](requirements.md#nfr-10-every-field-is-tied-to-its-label) Every field is tied to its label | [UC-01](use-cases.md#uc-01-register), [UC-02](use-cases.md#uc-02-log-in) | [TC-32](test-cases.md#tc-32-the-fields-are-tied-to-their-labels) | **not met** |

## From the use cases

| Use case | Requirements | Met |
|---|---|---|
| [UC-01](use-cases.md#uc-01-register) Register | FR-01, FR-02, FR-03, FR-04, FR-05, FR-06, NFR-01, NFR-02, NFR-07, NFR-08, NFR-09, NFR-10 | 8 / 12 |
| [UC-02](use-cases.md#uc-02-log-in) Log in | FR-07, FR-08, FR-09, NFR-02, NFR-06, NFR-08, NFR-09, NFR-10 | 3 / 8 |
| [UC-06](use-cases.md#uc-06-log-out) Log out | FR-22, FR-23, FR-24 | 2 / 3 |
| [UC-03](use-cases.md#uc-03-see-the-appointments) See the appointments | FR-10, FR-11, FR-12, FR-20, FR-24, NFR-03, NFR-04 | 4 / 7 |
| [UC-04](use-cases.md#uc-04-schedule-an-appointment) Schedule an appointment | FR-14, FR-15, FR-16 | 2 / 3 |
| [UC-05](use-cases.md#uc-05-read-a-report) Read a report | FR-13, FR-17, FR-18, FR-21, FR-24, NFR-03, NFR-04, NFR-05 | 2 / 8 |
| [UC-07](use-cases.md#uc-07-write-a-report) Write a report | FR-19, FR-21 | 0 / 2 |
