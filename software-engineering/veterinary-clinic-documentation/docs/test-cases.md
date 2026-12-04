**English** · [Português](test-cases.pt-BR.md)

# Test cases

Each case can be followed by hand in a browser, and `./run software-engineering/veterinary-clinic-documentation test`
follows the same sentences in Chromium. The numbers are what to do, and the lines under them are what to check. The
[test plan](test-plan.md) says how to prepare the system, what the shorter steps stand for and how to do those that no
page offers. The [results](results.md) are of the last recorded run.

Every case starts from the database with the sample data, in a browser without cookies of the system.

## Registration

### TC-01: A visitor registers

- Requirements: FR-01, NFR-01.

1. Open `index.php`.
   - The page `index.php` opens, with the title "Bem vindo".
2. Follow the link "Registrar-se".
   - The page `register.php` opens, with the title "Registrar-se".
3. Fill in "Nome Completo" with `Gertrudes Ronrom`.
4. Fill in "CPF" with `31415926590`.
5. Fill in "Celular" with `12345`.
6. Fill in "Data de nascimento" with `2001-02-03`.
7. Fill in "Email" with `gertrudes`.
8. Fill in "Senha" with `novelos`.
9. Fill in "Confirmar senha" with `novelos`.
10. Press the button "Confirmar cadastro".
    - The page `index.php` opens, with the title "Bem vindo".
11. Run in the database: `SELECT user_name, user_type, user_birth_date, user_phone, LEFT(user_password, 4)
    FROM user WHERE user_cpf = '31415926590'`
    - The database answers `Gertrudes Ronrom | Cliente | 2001-02-03 | 12345 | $2y$`.

### TC-02: A CPF that is not valid is refused

- Requirements: FR-02.

1. Register `Severino Latido`, with the CPF `3141592659`, the e-mail `severino` and the passwords `ossinho` and
   `ossinho`.
   - The page shows "CPF inválido.".
2. Register `Severino Latido`, with the CPF `314159265900`, the e-mail `severino` and the passwords `ossinho` and
   `ossinho`.
   - The page shows "CPF inválido.".
3. Register `Severino Latido`, with the CPF `31415926581`, the e-mail `severino` and the passwords `ossinho` and
   `ossinho`.
   - The page shows "CPF inválido.".
4. Register `Severino Latido`, with the CPF `31415926591`, the e-mail `severino` and the passwords `ossinho` and
   `ossinho`.
   - The page shows "CPF inválido.".
5. Register `Severino Latido`, with the CPF `11111111111`, the e-mail `severino` and the passwords `ossinho` and
   `ossinho`.
   - The page shows "CPF inválido.".
6. Run in the database: `SELECT COUNT(*) FROM user WHERE user_email = 'severino'`
   - The database answers `0`.

### TC-03: A CPF with spaces and a mark is kept as its digits

- Requirements: FR-03.

1. Register `Doutora Pulga`, with the CPF `271 828 182 - 05`, the e-mail `pulga` and the passwords `coceira` and
   `coceira`.
   - The page `index.php` opens, with the title "Bem vindo".
2. Run in the database: `SELECT user_cpf FROM user WHERE user_email = 'pulga'`
   - The database answers `27182818205`.

### TC-04: A CPF and an e-mail that are taken are refused

- Requirements: FR-04.

1. Register `Gertrudes Ronrom`, with the CPF `31415926590`, the e-mail `gertrudes` and the passwords `novelos` and
   `novelos`.
   - The page `index.php` opens, with the title "Bem vindo".
2. Register `Severino Latido`, with the CPF `31415926590`, the e-mail `severino` and the passwords `ossinho` and
   `ossinho`.
   - The page shows "O CPF já foi cadastrado.".
   - The page does not show "Email já cadastrado.".
3. Register `Severino Latido`, with the CPF `27182818205`, the e-mail `gertrudes` and the passwords `ossinho` and
   `ossinho`.
   - The page shows "Email já cadastrado.".
   - The page does not show "O CPF já foi cadastrado.".
4. Run in the database: `SELECT COUNT(*) FROM user WHERE user_name = 'Severino Latido'`
   - The database answers `0`.

### TC-05: Two different passwords are refused

- Requirements: FR-05.

1. Register `Bartolomeu Bigodes`, with the CPF `31415926590`, the e-mail `bigodes` and the passwords `sardinha` and
   `atum`.
   - The page shows "As senhas não são iguais.".
2. Run in the database: `SELECT COUNT(*) FROM user WHERE user_email = 'bigodes'`
   - The database answers `0`.

### TC-06: A refused form keeps what was typed

- Requirements: FR-06.

1. Register `Bartolomeu Bigodes`, with the CPF `31415926590`, the e-mail `bigodes` and the passwords `sardinha` and
   `atum`.
   - The field "Nome Completo" has `Bartolomeu Bigodes`.
   - The field "CPF" has `31415926590`.
   - The field "Celular" has `12345`.
   - The field "Data de nascimento" has `2001-02-03`.
   - The field "Email" has `bigodes`.

### TC-07: A refused form comes back without the passwords

- Requirements: NFR-07.

1. Register `Bartolomeu Bigodes`, with the CPF `31415926590`, the e-mail `bigodes` and the passwords `sardinha` and
   `atum`.
   - The page shows "As senhas não são iguais.".
   - The field "Senha" is empty.
   - The field "Confirmar senha" is empty.

## Login

### TC-08: An employee logs in

- Requirements: FR-07.

1. Open `index.php`.
2. Follow the link "Entrar".
   - The page `login.php` opens, with the title "Entrar".
3. Fill in "Email" with `corujinha`.
4. Fill in "Senha" with `local-only`.
5. Press the button "Entrar".
   - The page `appointments.php` opens, with the title "Agendamentos".

### TC-09: A wrong password and an unknown e-mail are refused

- Requirements: FR-08.

1. Open `login.php`.
2. Fill in "Email" with `corujinha`.
3. Fill in "Senha" with `uhu-uhu`.
4. Press the button "Entrar".
   - The page `login.php` opens, with the title "Entrar".
   - The page shows "Senha errada".
5. Fill in "Email" with `curupira`.
6. Fill in "Senha" with `local-only`.
7. Press the button "Entrar".
   - The page shows "Email não encontrado".
8. Open `appointments.php`.
   - The page `login.php` opens, with the title "Entrar".

### TC-10: A client logs in

- Requirements: FR-09.

1. Log in as `gumercinda`.
   - The page `schedule.php` opens.

### TC-11: What is typed is never a command of the database

- Requirements: NFR-02.

1. Open `login.php`.
2. Fill in "Email" with `x' OR '1'='1`.
3. Fill in "Senha" with `x' OR '1'='1`.
4. Press the button "Entrar".
   - The page shows "Email não encontrado".
5. Register `Zezinho'); DROP TABLE report; --`, with the CPF `31415926590`, the e-mail `zezinho` and the passwords
   `novelos` and `novelos`.
   - The page `index.php` opens, with the title "Bem vindo".
6. Run in the database: `SELECT user_name, (SELECT COUNT(*) FROM report) FROM user WHERE user_email = 'zezinho'`
   - The database answers `Zezinho'); DROP TABLE report; -- | 3`.

### TC-12: The session gets a new identifier at the login

- Requirements: NFR-06.

1. Open `login.php`.
2. Copy the value of the cookie `PHPSESSID`.
3. Log in as `corujinha`.
   - The page `appointments.php` opens, with the title "Agendamentos".
   - The value of the cookie `PHPSESSID` is another one.

## Appointments

### TC-13: The counts of an employee

- Requirements: FR-10.

1. Log in as `corujinha`.
   - The page shows "Consultas em aberto: 2".
   - The page shows "Consultas fechadas: 1".

### TC-14: The list of an employee

- Requirements: FR-11, FR-12.

1. Log in as `corujinha`.
   - The column "Id" of the table shows `14, 13, 12`.
   - The column "Data Horário" of the table shows `2019-07-05 14:00:00, 2019-07-04 02:00:00, 2019-07-03 23:30:00`.
   - The column "Status" of the table shows `Em Aberto, Concluída, Em Aberto`.
   - The column "Dono" of the table shows `Clotilde Pé-de-Moleque, Clotilde Pé-de-Moleque, Gumercinda Novelo`.
   - The column "Animal" of the table shows `Lentidão, Pipoca, Sir Ronronildo III`.
   - The column "Espécie" of the table shows `jabuti, hamster, gato`.
2. Open `logout.php?logout`.
3. Log in as `teste`.
   - The column "Id" of the table shows `11, 10, 6, 4, 5`.

### TC-15: An appointment of the database is on the list

- Requirements: FR-15.

1. Run in the database: `INSERT INTO appointment (appointment_date, appointment_duration, appointment_type,
   appointment_status, fk_animal_id, fk_user_cpf, fk_employee_cpf, consultation_description)
   VALUES ('2019-07-08 10:00:00', 30, 'Retorno', 'Em Aberto', 2, '8', '2', 'Comeu o par do chinelo.')`
2. Log in as `corujinha`.
   - The page shows "Consultas em aberto: 3".
   - The column "Animal" of the table shows `Thor, Destruidor de Chinelos, Lentidão, Pipoca, Sir Ronronildo III`.

### TC-16: A client schedules an appointment

- Requirements: FR-14.

1. Log in as `clotilde`.
2. Open `schedule.php`.
   - The page `schedule.php` opens.

### TC-17: An appointment needs an animal, a client and an employee that exist

- Requirements: FR-16.

1. Run in the database: `INSERT INTO appointment (appointment_date, appointment_duration, appointment_type,
   appointment_status, fk_animal_id, fk_user_cpf, fk_employee_cpf, consultation_description)
   VALUES ('2019-07-08 10:00:00', 30, 'Consulta', 'Em Aberto', 99, '8', '2', 'Um unicórnio.')`
   - The database refuses it.
2. Run in the database: `INSERT INTO appointment (appointment_date, appointment_duration, appointment_type,
   appointment_status, fk_animal_id, fk_user_cpf, fk_employee_cpf, consultation_description)
   VALUES ('2019-07-08 10:00:00', 30, 'Consulta', 'Em Aberto', 2, '99', '2', 'Um dono invisível.')`
   - The database refuses it.
3. Run in the database: `INSERT INTO appointment (appointment_date, appointment_duration, appointment_type,
   appointment_status, fk_animal_id, fk_user_cpf, fk_employee_cpf, consultation_description)
   VALUES ('2019-07-08 10:00:00', 30, 'Consulta', 'Em Aberto', 2, '8', '7', 'Uma cliente de jaleco.')`
   - The database refuses it.

## Reports

### TC-18: The number of an appointment opens its report

- Requirements: FR-13.

1. Log in as `corujinha`.
2. Press the button "13".
   - The page `report.php` opens, with the title "Atendimento".

### TC-19: The report of an appointment

- Requirements: FR-17.

1. Log in as `corujinha`.
2. Post `btn-report=13` to `appointments.php`.
   - The page `report.php` opens, with the title "Atendimento".
   - The page shows "Animal: Pipoca".
   - The page shows "Dono: Clotilde Pé-de-Moleque".
   - The page shows "Espécie: hamster".
   - The page shows "Raça: sírio".
   - The page shows "Hamster saudável e em ótima forma.".

### TC-20: An appointment without a report

- Requirements: FR-18.

1. Log in as `corujinha`.
2. Post `btn-report=14` to `appointments.php`.
   - The page `report.php` opens, with the title "Atendimento".
   - The page does not show "Warning".

### TC-21: An employee writes a report

- Requirements: FR-19.

1. Log in as `corujinha`.
2. Post `btn-report=13` to `appointments.php`.
3. Fill in "Descrição da Eleição" with `Aprendeu a frear.`.
4. Press the button "Enviar".
5. Run in the database: `SELECT COUNT(*) FROM report WHERE report_description LIKE '%Aprendeu a frear.%'`
   - The database answers `1`.

### TC-22: An appointment has one report

- Requirements: FR-21.

1. Run in the database: `INSERT INTO report VALUES (13, 'Outro hamster, outra história.')`
   - The database refuses it.

### TC-23: The menu leads to the reports and to the profile

- Requirements: FR-20.

1. Log in as `corujinha`.
2. Follow the link "Relatórios".
   - The page `reports.php` opens.
3. Open `appointments.php`.
4. Follow the link "Perfil".
   - The page `profile.php` opens.

## Access and logout

### TC-24: The menu item "Sair" ends the session

- Requirements: FR-22.

1. Log in as `corujinha`.
2. Follow the link "Sair".
3. Open `appointments.php`.
   - The page `login.php` opens, with the title "Entrar".

### TC-25: The logout address ends the session

- Requirements: FR-23.

1. Log in as `corujinha`.
2. Open `logout.php?logout`.
   - The page `login.php` opens, with the title "Entrar".
3. Open `appointments.php`.
   - The page `login.php` opens, with the title "Entrar".

### TC-26: Without a login there are no appointments and no reports

- Requirements: FR-24.

1. Open `appointments.php`.
   - The page `login.php` opens, with the title "Entrar".
2. Open `report.php`.
   - The page `login.php` opens, with the title "Entrar".

### TC-27: A client does not open the pages of the employees

- Requirements: NFR-04.

1. Register `Gertrudes Ronrom`, with the CPF `31415926590`, the e-mail `gertrudes` and the passwords `novelos` and
   `novelos`.
2. Open `appointments.php`.
   - The page does not show "Consultas em aberto".

### TC-28: An employee does not open the report of another one

- Requirements: NFR-05.

1. Log in as `teste`.
   - The column "Id" of the table shows `11, 10, 6, 4, 5`.
2. Post `btn-report=13` to `appointments.php`.
   - The page does not show "Pipoca".

## Pages

### TC-29: A text of the database is shown as text

- Requirements: NFR-03.

1. Register `Gertrudes <i>Ronrom</i>`, with the CPF `31415926590`, the e-mail `gertrudes` and the passwords `novelos`
   and `novelos`.
2. Run in the database: `UPDATE appointment SET fk_user_cpf = '31415926590' WHERE appointment_id = 14`
3. Open `logout.php?logout`.
4. Log in as `corujinha`.
   - The column "Dono" of the table shows `Gertrudes <i>Ronrom</i>, Clotilde Pé-de-Moleque, Gumercinda Novelo`.

### TC-30: The pages declare the language of their text

- Requirements: NFR-08.

1. Open `index.php`.
   - The page declares the language `pt-BR`.
2. Open `login.php`.
   - The page declares the language `pt-BR`.
3. Open `register.php`.
   - The page declares the language `pt-BR`.

### TC-31: The images of the pages load

- Requirements: NFR-09.

1. Open `index.php`.
   - The page `index.php` opens, with the title "Bem vindo".
   - Every image of the page loads.
2. Open `login.php`.
   - The page `login.php` opens, with the title "Entrar".
   - Every image of the page loads.

### TC-32: The fields are tied to their labels

- Requirements: NFR-10.

1. Open `login.php`.
   - The page `login.php` opens, with the title "Entrar".
   - Every field is tied to its label.
2. Open `register.php`.
   - The page `register.php` opens, with the title "Registrar-se".
   - Every field is tied to its label.
