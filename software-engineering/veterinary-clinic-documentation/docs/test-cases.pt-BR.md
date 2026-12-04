[English](test-cases.md) · **Português**

# Casos de teste

Cada caso pode ser seguido à mão em um navegador, e
`./run software-engineering/veterinary-clinic-documentation test` segue as mesmas frases no Chromium. Os números são o
que fazer, e as linhas embaixo deles são o que conferir. O [plano de teste](test-plan.pt-BR.md) diz como preparar o
sistema, o que os passos mais curtos representam e como fazer os que nenhuma página oferece. Os
[resultados](results.pt-BR.md) são da última execução gravada.

Todo caso começa do banco com os dados de exemplo, em um navegador sem cookies do sistema.

## Cadastro

### TC-01: Um visitante se cadastra

- Requisitos: FR-01, NFR-01.

1. Abra `index.php`.
   - Abre a página `index.php`, com o título "Bem vindo".
2. Siga o link "Registrar-se".
   - Abre a página `register.php`, com o título "Registrar-se".
3. Preencha "Nome Completo" com `Gertrudes Ronrom`.
4. Preencha "CPF" com `31415926590`.
5. Preencha "Celular" com `12345`.
6. Preencha "Data de nascimento" com `2001-02-03`.
7. Preencha "Email" com `gertrudes`.
8. Preencha "Senha" com `novelos`.
9. Preencha "Confirmar senha" com `novelos`.
10. Aperte o botão "Confirmar cadastro".
    - Abre a página `index.php`, com o título "Bem vindo".
11. Rode no banco: `SELECT user_name, user_type, user_birth_date, user_phone, LEFT(user_password, 4) FROM user WHERE
    user_cpf = '31415926590'`
    - O banco responde `Gertrudes Ronrom | Cliente | 2001-02-03 | 12345 | $2y$`.

### TC-02: Um CPF que não é válido é recusado

- Requisitos: FR-02.

1. Cadastre `Severino Latido`, com o CPF `3141592659`, o e-mail `severino` e as senhas `ossinho` e `ossinho`.
   - A página mostra "CPF inválido.".
2. Cadastre `Severino Latido`, com o CPF `314159265900`, o e-mail `severino` e as senhas `ossinho` e `ossinho`.
   - A página mostra "CPF inválido.".
3. Cadastre `Severino Latido`, com o CPF `31415926581`, o e-mail `severino` e as senhas `ossinho` e `ossinho`.
   - A página mostra "CPF inválido.".
4. Cadastre `Severino Latido`, com o CPF `31415926591`, o e-mail `severino` e as senhas `ossinho` e `ossinho`.
   - A página mostra "CPF inválido.".
5. Cadastre `Severino Latido`, com o CPF `11111111111`, o e-mail `severino` e as senhas `ossinho` e `ossinho`.
   - A página mostra "CPF inválido.".
6. Rode no banco: `SELECT COUNT(*) FROM user WHERE user_email = 'severino'`
   - O banco responde `0`.

### TC-03: Um CPF com espaços e um sinal é guardado só com os dígitos

- Requisitos: FR-03.

1. Cadastre `Doutora Pulga`, com o CPF `271 828 182 - 05`, o e-mail `pulga` e as senhas `coceira` e `coceira`.
   - Abre a página `index.php`, com o título "Bem vindo".
2. Rode no banco: `SELECT user_cpf FROM user WHERE user_email = 'pulga'`
   - O banco responde `27182818205`.

### TC-04: Um CPF e um e-mail já usados são recusados

- Requisitos: FR-04.

1. Cadastre `Gertrudes Ronrom`, com o CPF `31415926590`, o e-mail `gertrudes` e as senhas `novelos` e `novelos`.
   - Abre a página `index.php`, com o título "Bem vindo".
2. Cadastre `Severino Latido`, com o CPF `31415926590`, o e-mail `severino` e as senhas `ossinho` e `ossinho`.
   - A página mostra "O CPF já foi cadastrado.".
   - A página não mostra "Email já cadastrado.".
3. Cadastre `Severino Latido`, com o CPF `27182818205`, o e-mail `gertrudes` e as senhas `ossinho` e `ossinho`.
   - A página mostra "Email já cadastrado.".
   - A página não mostra "O CPF já foi cadastrado.".
4. Rode no banco: `SELECT COUNT(*) FROM user WHERE user_name = 'Severino Latido'`
   - O banco responde `0`.

### TC-05: Duas senhas diferentes são recusadas

- Requisitos: FR-05.

1. Cadastre `Bartolomeu Bigodes`, com o CPF `31415926590`, o e-mail `bigodes` e as senhas `sardinha` e `atum`.
   - A página mostra "As senhas não são iguais.".
2. Rode no banco: `SELECT COUNT(*) FROM user WHERE user_email = 'bigodes'`
   - O banco responde `0`.

### TC-06: Um formulário recusado guarda o que foi digitado

- Requisitos: FR-06.

1. Cadastre `Bartolomeu Bigodes`, com o CPF `31415926590`, o e-mail `bigodes` e as senhas `sardinha` e `atum`.
   - O campo "Nome Completo" tem `Bartolomeu Bigodes`.
   - O campo "CPF" tem `31415926590`.
   - O campo "Celular" tem `12345`.
   - O campo "Data de nascimento" tem `2001-02-03`.
   - O campo "Email" tem `bigodes`.

### TC-07: Um formulário recusado volta sem as senhas

- Requisitos: NFR-07.

1. Cadastre `Bartolomeu Bigodes`, com o CPF `31415926590`, o e-mail `bigodes` e as senhas `sardinha` e `atum`.
   - A página mostra "As senhas não são iguais.".
   - O campo "Senha" está vazio.
   - O campo "Confirmar senha" está vazio.

## Login

### TC-08: Um funcionário entra

- Requisitos: FR-07.

1. Abra `index.php`.
2. Siga o link "Entrar".
   - Abre a página `login.php`, com o título "Entrar".
3. Preencha "Email" com `corujinha`.
4. Preencha "Senha" com `local-only`.
5. Aperte o botão "Entrar".
   - Abre a página `appointments.php`, com o título "Agendamentos".

### TC-09: Uma senha errada e um e-mail desconhecido são recusados

- Requisitos: FR-08.

1. Abra `login.php`.
2. Preencha "Email" com `corujinha`.
3. Preencha "Senha" com `uhu-uhu`.
4. Aperte o botão "Entrar".
   - Abre a página `login.php`, com o título "Entrar".
   - A página mostra "Senha errada".
5. Preencha "Email" com `curupira`.
6. Preencha "Senha" com `local-only`.
7. Aperte o botão "Entrar".
   - A página mostra "Email não encontrado".
8. Abra `appointments.php`.
   - Abre a página `login.php`, com o título "Entrar".

### TC-10: Um cliente entra

- Requisitos: FR-09.

1. Entre como `gumercinda`.
   - Abre a página `schedule.php`.

### TC-11: O que se digita nunca é um comando do banco

- Requisitos: NFR-02.

1. Abra `login.php`.
2. Preencha "Email" com `x' OR '1'='1`.
3. Preencha "Senha" com `x' OR '1'='1`.
4. Aperte o botão "Entrar".
   - A página mostra "Email não encontrado".
5. Cadastre `Zezinho'); DROP TABLE report; --`, com o CPF `31415926590`, o e-mail `zezinho` e as senhas `novelos` e
   `novelos`.
   - Abre a página `index.php`, com o título "Bem vindo".
6. Rode no banco: `SELECT user_name, (SELECT COUNT(*) FROM report) FROM user WHERE user_email = 'zezinho'`
   - O banco responde `Zezinho'); DROP TABLE report; -- | 3`.

### TC-12: A sessão ganha outro identificador no login

- Requisitos: NFR-06.

1. Abra `login.php`.
2. Copie o valor do cookie `PHPSESSID`.
3. Entre como `corujinha`.
   - Abre a página `appointments.php`, com o título "Agendamentos".
   - O valor do cookie `PHPSESSID` é outro.

## Agendamentos

### TC-13: As contagens de um funcionário

- Requisitos: FR-10.

1. Entre como `corujinha`.
   - A página mostra "Consultas em aberto: 2".
   - A página mostra "Consultas fechadas: 1".

### TC-14: A lista de um funcionário

- Requisitos: FR-11, FR-12.

1. Entre como `corujinha`.
   - A coluna "Id" da tabela mostra `14, 13, 12`.
   - A coluna "Data Horário" da tabela mostra `2019-07-05 14:00:00, 2019-07-04 02:00:00, 2019-07-03 23:30:00`.
   - A coluna "Status" da tabela mostra `Em Aberto, Concluída, Em Aberto`.
   - A coluna "Dono" da tabela mostra `Clotilde Pé-de-Moleque, Clotilde Pé-de-Moleque, Gumercinda Novelo`.
   - A coluna "Animal" da tabela mostra `Lentidão, Pipoca, Sir Ronronildo III`.
   - A coluna "Espécie" da tabela mostra `jabuti, hamster, gato`.
2. Abra `logout.php?logout`.
3. Entre como `teste`.
   - A coluna "Id" da tabela mostra `11, 10, 6, 4, 5`.

### TC-15: Um agendamento do banco está na lista

- Requisitos: FR-15.

1. Rode no banco: `INSERT INTO appointment (appointment_date, appointment_duration, appointment_type,
   appointment_status, fk_animal_id, fk_user_cpf, fk_employee_cpf, consultation_description) VALUES ('2019-07-08
   10:00:00', 30, 'Retorno', 'Em Aberto', 2, '8', '2', 'Comeu o par do chinelo.')`
2. Entre como `corujinha`.
   - A página mostra "Consultas em aberto: 3".
   - A coluna "Animal" da tabela mostra `Thor, Destruidor de Chinelos, Lentidão, Pipoca, Sir Ronronildo III`.

### TC-16: Um cliente agenda uma consulta

- Requisitos: FR-14.

1. Entre como `clotilde`.
2. Abra `schedule.php`.
   - Abre a página `schedule.php`.

### TC-17: Um agendamento precisa de um animal, um cliente e um funcionário que existem

- Requisitos: FR-16.

1. Rode no banco: `INSERT INTO appointment (appointment_date, appointment_duration, appointment_type,
   appointment_status, fk_animal_id, fk_user_cpf, fk_employee_cpf, consultation_description) VALUES ('2019-07-08
   10:00:00', 30, 'Consulta', 'Em Aberto', 99, '8', '2', 'Um unicórnio.')`
   - O banco recusa.
2. Rode no banco: `INSERT INTO appointment (appointment_date, appointment_duration, appointment_type,
   appointment_status, fk_animal_id, fk_user_cpf, fk_employee_cpf, consultation_description) VALUES ('2019-07-08
   10:00:00', 30, 'Consulta', 'Em Aberto', 2, '99', '2', 'Um dono invisível.')`
   - O banco recusa.
3. Rode no banco: `INSERT INTO appointment (appointment_date, appointment_duration, appointment_type,
   appointment_status, fk_animal_id, fk_user_cpf, fk_employee_cpf, consultation_description) VALUES ('2019-07-08
   10:00:00', 30, 'Consulta', 'Em Aberto', 2, '8', '7', 'Uma cliente de jaleco.')`
   - O banco recusa.

## Relatórios

### TC-18: O número de um agendamento abre o relatório dele

- Requisitos: FR-13.

1. Entre como `corujinha`.
2. Aperte o botão "13".
   - Abre a página `report.php`, com o título "Atendimento".

### TC-19: O relatório de um agendamento

- Requisitos: FR-17.

1. Entre como `corujinha`.
2. Envie `btn-report=13` para `appointments.php`.
   - Abre a página `report.php`, com o título "Atendimento".
   - A página mostra "Animal: Pipoca".
   - A página mostra "Dono: Clotilde Pé-de-Moleque".
   - A página mostra "Espécie: hamster".
   - A página mostra "Raça: sírio".
   - A página mostra "Hamster saudável e em ótima forma.".

### TC-20: Um agendamento sem relatório

- Requisitos: FR-18.

1. Entre como `corujinha`.
2. Envie `btn-report=14` para `appointments.php`.
   - Abre a página `report.php`, com o título "Atendimento".
   - A página não mostra "Warning".

### TC-21: Um funcionário escreve um relatório

- Requisitos: FR-19.

1. Entre como `corujinha`.
2. Envie `btn-report=13` para `appointments.php`.
3. Preencha "Descrição da Eleição" com `Aprendeu a frear.`.
4. Aperte o botão "Enviar".
5. Rode no banco: `SELECT COUNT(*) FROM report WHERE report_description LIKE '%Aprendeu a frear.%'`
   - O banco responde `1`.

### TC-22: Um agendamento tem um relatório

- Requisitos: FR-21.

1. Rode no banco: `INSERT INTO report VALUES (13, 'Outro hamster, outra história.')`
   - O banco recusa.

### TC-23: O menu leva aos relatórios e ao perfil

- Requisitos: FR-20.

1. Entre como `corujinha`.
2. Siga o link "Relatórios".
   - Abre a página `reports.php`.
3. Abra `appointments.php`.
4. Siga o link "Perfil".
   - Abre a página `profile.php`.

## Acesso e saída

### TC-24: O item "Sair" do menu encerra a sessão

- Requisitos: FR-22.

1. Entre como `corujinha`.
2. Siga o link "Sair".
3. Abra `appointments.php`.
   - Abre a página `login.php`, com o título "Entrar".

### TC-25: O endereço de saída encerra a sessão

- Requisitos: FR-23.

1. Entre como `corujinha`.
2. Abra `logout.php?logout`.
   - Abre a página `login.php`, com o título "Entrar".
3. Abra `appointments.php`.
   - Abre a página `login.php`, com o título "Entrar".

### TC-26: Sem login não há agendamentos nem relatórios

- Requisitos: FR-24.

1. Abra `appointments.php`.
   - Abre a página `login.php`, com o título "Entrar".
2. Abra `report.php`.
   - Abre a página `login.php`, com o título "Entrar".

### TC-27: Um cliente não abre as páginas dos funcionários

- Requisitos: NFR-04.

1. Cadastre `Gertrudes Ronrom`, com o CPF `31415926590`, o e-mail `gertrudes` e as senhas `novelos` e `novelos`.
2. Abra `appointments.php`.
   - A página não mostra "Consultas em aberto".

### TC-28: Um funcionário não abre o relatório de outro

- Requisitos: NFR-05.

1. Entre como `teste`.
   - A coluna "Id" da tabela mostra `11, 10, 6, 4, 5`.
2. Envie `btn-report=13` para `appointments.php`.
   - A página não mostra "Pipoca".

## Páginas

### TC-29: Um texto do banco é mostrado como texto

- Requisitos: NFR-03.

1. Cadastre `Gertrudes <i>Ronrom</i>`, com o CPF `31415926590`, o e-mail `gertrudes` e as senhas `novelos` e `novelos`.
2. Rode no banco: `UPDATE appointment SET fk_user_cpf = '31415926590' WHERE appointment_id = 14`
3. Abra `logout.php?logout`.
4. Entre como `corujinha`.
   - A coluna "Dono" da tabela mostra `Gertrudes <i>Ronrom</i>, Clotilde Pé-de-Moleque, Gumercinda Novelo`.

### TC-30: As páginas declaram o idioma do seu texto

- Requisitos: NFR-08.

1. Abra `index.php`.
   - A página declara o idioma `pt-BR`.
2. Abra `login.php`.
   - A página declara o idioma `pt-BR`.
3. Abra `register.php`.
   - A página declara o idioma `pt-BR`.

### TC-31: As imagens das páginas carregam

- Requisitos: NFR-09.

1. Abra `index.php`.
   - Abre a página `index.php`, com o título "Bem vindo".
   - Toda imagem da página carrega.
2. Abra `login.php`.
   - Abre a página `login.php`, com o título "Entrar".
   - Toda imagem da página carrega.

### TC-32: Os campos estão ligados aos seus rótulos

- Requisitos: NFR-10.

1. Abra `login.php`.
   - Abre a página `login.php`, com o título "Entrar".
   - Todo campo está ligado ao seu rótulo.
2. Abra `register.php`.
   - Abre a página `register.php`, com o título "Registrar-se".
   - Todo campo está ligado ao seu rótulo.
