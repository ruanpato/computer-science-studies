[English](README.md) · **Português**

# Sistema de agendamento de uma clínica veterinária

Uma pequena aplicação web em PHP e MySQL para uma clínica veterinária: clientes se cadastram e entram, e um
funcionário vê as contagens e a lista dos seus agendamentos e o relatório de cada um. Mostra sessões,
prepared statements, hash de senhas e um esquema relacional com chaves estrangeiras. O texto das páginas
está em português.

| | |
|---|---|
| Área | [Engenharia de software e gestão de projetos](../README.pt-BR.md) |
| Linguagem e ferramentas | PHP 8 com mysqli, MariaDB (dialeto do MySQL), HTML com Bootstrap 4, CSS; php-cs-fixer e prettier |
| Roda em | `node`, com o serviço `web` (Apache com PHP, e MariaDB) |

## O que pede

Um sistema web para uma clínica veterinária, feito a partir de um modelo relacional dos seus dados:

- clientes se cadastram com nome, CPF, telefone, data de nascimento, e-mail e senha, e entram;
- funcionários entram e veem as suas consultas em aberto e fechadas e a lista dos seus agendamentos;
- cada agendamento liga um animal, o seu dono e um funcionário, e pode ter um relatório.

A lista inteira de requisitos, com os casos de uso e os casos de teste que os conferem neste sistema, está em
[veterinary-clinic-documentation](../veterinary-clinic-documentation/README.pt-BR.md).

## Conteúdo

| Arquivo | O que contém |
|---|---|
| [database.sql](database.sql) | o esquema (`user`, `employee`, `animal`, `appointment`, `report`, `address`) e as linhas de exemplo |
| [sample-data.sql](sample-data.sql) | dados fictícios que o `run` carrega depois do esquema: uma segunda veterinária, três clientes, cinco animais, cinco agendamentos e dois relatórios |
| [dbconnect.php](dbconnect.php) | a conexão, a partir das variáveis `DB_HOST`, `DB_NAME`, `DB_USER` e `DB_PASSWORD` |
| [index.php](index.php) | a página inicial, com links para o login e o cadastro |
| [login.php](login.php) | o formulário de login; um funcionário vai para os agendamentos |
| [register.php](register.php) | o formulário de cadastro, que confere os dígitos do CPF, as senhas e um e-mail ou CPF já usado |
| [appointments.php](appointments.php) | as contagens de consultas em aberto e fechadas e a lista de agendamentos do funcionário |
| [report.php](report.php) | o animal, o dono e o texto do relatório do agendamento escolhido |
| [consultation.php](consultation.php) | o layout da página de atendimento, com textos provisórios |
| [logout.php](logout.php) | encerra a sessão com `?logout`; sem ele, manda um cliente para `schedule.php` e um funcionário para os agendamentos |
| [style.css](style.css), [datetime-picker.js](datetime-picker.js) | o estilo dos formulários, e um seletor de data em português do Brasil |
| [tests/](tests/) | o carregador do banco, as senhas de teste, os casos gravados, a conferência de estilo e o teste de ponta a ponta |

## Telas

As páginas mostram texto em português. Um visitante começa na página inicial. O login abre uma sessão só
para um funcionário; um cadastro válido abre uma para o novo cliente.

| Página | Título | O que mostra | Quem chega nela |
|---|---|---|---|
| `index.php` | Bem vindo | dois botões, para entrar e para se cadastrar | qualquer um |
| `login.php` | Entrar | o e-mail e a senha, e o erro "Senha errada" ou "Email não encontrado" | qualquer um |
| `register.php` | Registrar-se | nome completo, CPF, telefone, data de nascimento, e-mail, senha e a sua confirmação, com o erro de cada campo recusado | qualquer um |
| `appointments.php` | Agendamentos | as contagens de consultas em aberto e fechadas, e uma tabela com os agendamentos do funcionário (número, data e horário, status, dono, animal, espécie), do mais recente ao mais antigo | um funcionário com sessão |
| `report.php` | Atendimento | o animal, o dono, a espécie e a raça, o texto do relatório, e um formulário para o valor, o status e uma descrição | um funcionário com sessão que escolheu um agendamento |
| `consultation.php` | Document | o layout de um atendimento, com textos provisórios | qualquer um; nenhum link leva a ela |
| `logout.php` | nenhum | só redireciona: `?logout` encerra a sessão | qualquer um |

```mermaid
flowchart LR
    index["index.php<br/>Bem vindo"] --> login["login.php<br/>Entrar"]
    index --> register["register.php<br/>Registrar-se"]
    register -- "cadastro válido" --> index
    login -- "funcionário" --> appointments["appointments.php<br/>Agendamentos"]
    login -- "cliente ou erro" --> login
    appointments -- "post de btn-report" --> report["report.php<br/>Atendimento"]
    appointments -- "Sair" --> index
    report -- "Agendamentos" --> appointments
    logout["logout.php?logout"] --> login
```

## Modelo de dados

O `database.sql` cria seis tabelas InnoDB. Um usuário é cliente ou funcionário, pelo texto de `user_type`;
um funcionário também tem uma linha em `employee`, com o mesmo CPF como chave. Um agendamento junta um
animal, um usuário e um funcionário; um relatório guarda o texto de um agendamento; um endereço pertence a
um usuário e cita um agendamento.

```mermaid
erDiagram
    user ||--o| employee : "também é"
    user ||--o{ animal : "é dono de"
    user ||--o{ appointment : "leva um animal a"
    employee ||--o{ appointment : atende
    animal ||--o{ appointment : "é visto em"
    appointment ||--o{ report : "é descrito por"
    user ||--o| address : "mora em"
    appointment ||--o{ address : "é citado por"
    user {
        varchar user_cpf PK
        date user_birth_date
        varchar user_email
        varchar user_name
        varchar user_password "password_hash"
        varchar user_type "Cliente, ou uma lista com Veterinario"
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
        int appointment_duration "minutos"
        varchar appointment_type
        varchar appointment_status "Em Aberto conta como aberta"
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

O `appointments.php` conta como abertos os agendamentos do funcionário com status `Em Aberto` e como
fechados os de qualquer outro status, e os lista com o nome do usuário de `fk_user_cpf`; o `report.php`
mostra, no lugar dele, o dono do animal. Nenhuma página lê nem escreve em `address`.

### Dados de exemplo

O `database.sql` mantém as linhas com que foi escrito: o funcionário `Veterinario` (e-mail `teste`), o
cliente `cliente0` (e-mail `cliente`), o animal `animal0` e três agendamentos desse funcionário, o primeiro
com relatório. O [sample-data.sql](sample-data.sql) acrescenta pessoas e bichos inventados: a veterinária
Dra. Corujinha Noturna (`corujinha`), do plantão da madrugada; Gumercinda Novelo (`gumercinda`), com os
gatos Duquesa Bolota e Sir Ronronildo III; Astrogildo Bolacha Recheada (`astrogildo`), com Thor, Destruidor
de Chinelos; e Clotilde Pé-de-Moleque (`clotilde`), com o hamster Pipoca e o jabuti Lentidão. Dois dos seus
agendamentos vão para o primeiro funcionário e três para a Dra. Corujinha, então cada um vê uma lista
diferente. Os CPFs têm um dígito e os telefones são ramais, então nenhum é de alguém.

## Como rodar

### Em container

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run software-engineering/veterinary-clinic test     # sobe o serviço web, confere o estilo e roda os casos
./run software-engineering/veterinary-clinic run      # carrega o banco e os dados de exemplo, e mostra o endereço da página de login
./run --stop-services                                  # para o serviço ao terminar
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. Os dois comandos criam de novo o banco
do serviço a partir do `database.sql`; o `run` também carrega o `sample-data.sql`. Os funcionários entram
com os e-mails `teste` e `corujinha` e a senha `local-only`, que o `tests/test-passwords.sql` dá a todos os
usuários. O banco é o serviço `web-db`, com as credenciais locais e descartáveis do
[containers/README.md](../../containers/README.md).

### Nativo

As páginas precisam de PHP com a extensão `mysqli` e de um servidor MariaDB ou MySQL. Crie um banco,
carregue nele o esquema, os dados de exemplo e as senhas de teste, nessa ordem, e sirva o repositório com o
servidor embutido do PHP, a partir da raiz:

```sh
mariadb -u <usuário> -p -e "CREATE DATABASE veterinary_clinic"
mariadb -u <usuário> -p veterinary_clinic < software-engineering/veterinary-clinic/database.sql
mariadb -u <usuário> -p veterinary_clinic < software-engineering/veterinary-clinic/sample-data.sql
mariadb -u <usuário> -p veterinary_clinic < software-engineering/veterinary-clinic/tests/test-passwords.sql
DB_USER=<usuário> DB_PASSWORD=<senha> php -S 127.0.0.1:8000
```

Depois abra <http://127.0.0.1:8000/software-engineering/veterinary-clinic/login.php>. Sem as variáveis, as
páginas se conectam a `veterinary_clinic` em `localhost` como `root`, com senha vazia.

| Sistema | Requisitos |
|---|---|
| Linux | `php-cli`, `php-mysql` e `mariadb-server`, do gerenciador de pacotes |
| macOS | PHP e MariaDB do Homebrew (`brew install php mariadb`) |
| Windows | PHP de [windows.php.net](https://windows.php.net/download/), com `extension=mysqli` no `php.ini`, e MariaDB de [mariadb.org](https://mariadb.org/download/); defina as variáveis com `$env:DB_USER = "<usuário>"` no PowerShell |

Esses passos foram conferidos contra o banco do serviço, que ali se chama `study`, com o cliente `mariadb`
da imagem `node` e o servidor embutido da imagem `web`, e não no Linux, no macOS nem no Windows.

### Exemplo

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

## Conceitos

- **Sessões.** O `login.php` guarda o CPF do funcionário em `$_SESSION['user']`; as outras páginas o leem
  para saber quem entrou, e mandam para o login quem chega sem ele.
- **Hash de senhas.** O `password_hash` guarda um hash com sal e com o custo dentro dele, e o
  `password_verify` compara com ele uma senha digitada; a senha em si nunca é guardada.
- **Prepared statements.** Toda consulta envia os seus valores separados do seu texto (`bind_param`), então
  um valor digitado num formulário não muda a consulta.
- **Esquema relacional.** `appointment` aponta para um `animal`, para o `user` que é dono dele e para um
  `employee` por chaves estrangeiras; `report` acrescenta o texto de um agendamento.
- **Requisitos e testes.** Os requisitos de "O que pede" viram casos de uso de dois atores, e cada caso
  de uso é conferido por um caso gravado ou por um passo do teste de ponta a ponta.
- **Dígitos verificadores do CPF.** O `validateCpf` calcula os dois últimos dígitos a partir dos nove
  primeiros, cada um como uma soma ponderada módulo 11, e recusa um CPF de um só dígito repetido.

A explicação completa está em [Requisitos, modelo de dados e testes de um sistema web](../notes/requirements-data-model-and-tests.pt-BR.md).

## Testes

```sh
./run software-engineering/veterinary-clinic test
```

- O `tests/check_pages.py` roda 19 casos, cada um a partir de um banco novo: as páginas inicial, de login e
  de cadastro, logins com senha errada, com e-mail desconhecido, de um cliente e de um funcionário, as
  páginas de agendamentos e de relatório com e sem sessão, quatro cadastros, o logout, e a lista e um
  relatório da segunda veterinária do `sample-data.sql`, que um passo `LOAD` do caso carrega. Para cada pedido,
  ele grava o status, o redirecionamento, o texto e os campos de formulário da página e o status de cada
  arquivo local que ela cita, e a tabela de usuários quando o caso pede; o `tests/expected/<caso>.txt`
  guarda o que cada caso gravou. Uma falha mostra a diferença; `python3 tests/check_pages.py --record`
  grava os arquivos de novo depois de uma mudança intencional.
- O `tests/check_style.sh` confere que cada página passa no `php -l` e segue a PSR-12, e que a folha de
  estilo e o script estão formatados pelo prettier.
- O `tests/end_to_end.py` cadastra um cliente, entra como o funcionário, agenda no banco uma consulta para o
  animal do cliente e confere que ela aparece na lista, abre um relatório e sai. Cada verificação mostra a
  frase que demonstra.

## Limitações

- Páginas que os links citam não existem: `reports.php`, `profile.php`, `schedule.php` (para onde vai um
  cliente) e `test.php` (a ação dos formulários do relatório e do atendimento). Os logos `cat_logo.png` e
  `cat_logo_100.png` não estão no repositório. Todos respondem 404.
- Nenhuma página cria um agendamento; os agendamentos são linhas do banco.
- Um cliente que entra continua na página de login, sem sessão; só funcionários entram.
- Os botões com o número de cada agendamento estão fora de um formulário, então não abrem o relatório; o
  `report.php` abre depois de um post de `btn-report` para o `appointments.php`.
- O relatório de um agendamento sem linha em `report` mostra avisos do PHP no lugar dos seus campos.
- O botão "Sair" leva ao `index.php`, que não encerra a sessão; o `logout.php?logout` encerra.
- O `consultation.php` mostra textos provisórios, e o formulário dele e o do relatório enviam para o
  `test.php`.
- Depois de um cadastro válido, o `register.php` imprime a sessão com `print_r` antes de redirecionar;
  depois de um recusado, preenche os dois campos de senha com a primeira senha digitada.
- Os usuários de exemplo do `database.sql` não têm um hash de senha que funcione, e os do `sample-data.sql`
  têm um vazio; o `tests/test-passwords.sql` define um para todos os usuários.
- No esquema, `report` não tem chave primária, então um agendamento pode ter dois relatórios; `appointment`
  guarda o CPF de um usuário separado do dono do seu animal, e os dois podem ser diferentes; `user_type`
  guarda uma lista como texto; um funcionário pode ter dois agendamentos no mesmo horário; as tabelas usam
  `latin1`.
- O login mantém o identificador de sessão que o navegador tinha antes dele; nenhuma página chama
  `session_regenerate_id`.
- O agendamento, no teste de ponta a ponta, é um `INSERT` em `appointment`, já que nenhuma página o faz.
- O `datetime-picker.js` não é incluído por nenhuma página, e nenhuma página usa um seletor de data.
- As páginas declaram `lang="br"`, que não é um código de idioma, e três delas fecham `</html>` duas vezes.
- A mensagem do `die` do `dbconnect.php` lê `$conn->conn_error`, que não existe; desde o PHP 8.1, o
  `mysqli` lança uma exceção numa conexão que falha, antes dessa linha.

## Além do enunciado

- A execução em contêiner com dados de exemplo fictícios: `./run software-engineering/veterinary-clinic run`,
  e depois entre como `corujinha`.
- Os casos gravados e o teste de ponta a ponta: `./run software-engineering/veterinary-clinic test`.

## Referências

- PRESSMAN, R. S. Engenharia de software: uma abordagem profissional. 7. ed. AMGH, 2011. Veja as
  [referências de engenharia de software](../../docs/references/software-engineering.md).
- SOMMERVILLE, I. Engenharia de software. 8. ed. Pearson Prentice Hall, 2007. Veja as
  [referências de engenharia de software](../../docs/references/software-engineering.md).
- WAZLAWICK, R. S. Engenharia de software: conceitos e práticas. Elsevier, 2013. Veja as
  [referências de engenharia de software](../../docs/references/software-engineering.md).
- Manual do PHP: password_hash, password_verify, prepared statements e sessões. Veja as
  [referências de engenharia de software](../../docs/references/software-engineering.md).
