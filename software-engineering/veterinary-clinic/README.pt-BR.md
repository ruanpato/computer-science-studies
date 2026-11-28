[English](README.md) · **Português**

# Sistema de agendamento de uma clínica veterinária

Uma pequena aplicação web em PHP e MySQL para uma clínica veterinária: clientes se cadastram e entram, e um
funcionário vê as contagens e a lista dos seus agendamentos e o relatório de cada um. Mostra sessões,
prepared statements, hash de senhas e um esquema relacional com chaves estrangeiras. O texto das páginas
está em português.

| | |
|---|---|
| Área | Engenharia de software e gestão de projetos |
| Linguagem e ferramentas | PHP 8 com mysqli, MariaDB (dialeto do MySQL), HTML com Bootstrap 4, CSS; php-cs-fixer e prettier |
| Roda em | `node`, com o serviço `web` (Apache com PHP, e MariaDB) |

## O que pede

Um sistema web para uma clínica veterinária, feito a partir de um modelo relacional dos seus dados:

- clientes se cadastram com nome, CPF, telefone, data de nascimento, e-mail e senha, e entram;
- funcionários entram e veem as suas consultas em aberto e fechadas e a lista dos seus agendamentos;
- cada agendamento liga um animal, o seu dono e um funcionário, e pode ter um relatório.

## Conteúdo

| Arquivo | O que contém |
|---|---|
| [database.sql](database.sql) | o esquema (`user`, `employee`, `animal`, `appointment`, `report`, `address`) e as linhas de exemplo |
| [dbconnect.php](dbconnect.php) | a conexão, a partir das variáveis `DB_HOST`, `DB_NAME`, `DB_USER` e `DB_PASSWORD` |
| [index.php](index.php) | a página inicial, com links para o login e o cadastro |
| [login.php](login.php) | o formulário de login; um funcionário vai para os agendamentos |
| [register.php](register.php) | o formulário de cadastro, que confere os dígitos do CPF, as senhas e um e-mail ou CPF já usado |
| [appointments.php](appointments.php) | as contagens de consultas em aberto e fechadas e a lista de agendamentos do funcionário |
| [report.php](report.php) | o animal, o dono e o texto do relatório do agendamento escolhido |
| [consultation.php](consultation.php) | o layout da página de atendimento, com textos provisórios |
| [logout.php](logout.php) | encerra a sessão com `?logout`; sem ele, manda um cliente para `schedule.php` e um funcionário para os agendamentos |
| [style.css](style.css), [datetime-picker.js](datetime-picker.js) | o estilo dos formulários, e um seletor de data em português do Brasil |
| [tests/](tests/) | o carregador do banco, os casos gravados, a conferência de estilo e o teste de ponta a ponta |

## Como rodar

### Em contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run software-engineering/veterinary-clinic test     # sobe o serviço web, confere o estilo e roda os casos
./run software-engineering/veterinary-clinic run      # carrega o banco e mostra o endereço da página de login
./run --stop-services                                  # para o serviço ao terminar
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. Os dois comandos criam de novo o banco
do serviço, com os dados de exemplo. O funcionário entra com o e-mail `teste` e o cliente com `cliente`,
os dois com a senha `local-only`, que o `tests/test-passwords.sql` define.

### Nativamente

As páginas precisam de PHP com a extensão `mysqli` e de um servidor MariaDB ou MySQL. Crie um banco,
carregue nele o esquema e as senhas de teste, e sirva o repositório com o servidor embutido do PHP, a partir
da raiz:

```sh
mariadb -u <usuário> -p -e "CREATE DATABASE veterinary_clinic"
mariadb -u <usuário> -p veterinary_clinic < software-engineering/veterinary-clinic/database.sql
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

O servidor embutido foi conferido dentro da imagem `web`, contra o banco do serviço, e não no Linux, no
macOS nem no Windows.

### Exemplo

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

## Conceitos

- **Sessões.** O `login.php` guarda o CPF do funcionário em `$_SESSION['user']`; as outras páginas o leem
  para saber quem entrou, e mandam para o login quem chega sem ele.
- **Hash de senhas.** O `password_hash` guarda um hash com sal e com o custo dentro dele, e o
  `password_verify` compara com ele uma senha digitada; a senha em si nunca é guardada.
- **Prepared statements.** Toda consulta envia os seus valores separados do seu texto (`bind_param`), então
  um valor digitado num formulário não muda a consulta.
- **Esquema relacional.** `appointment` aponta para um `animal`, para o `user` que é dono dele e para um
  `employee` por chaves estrangeiras; `report` acrescenta o texto de um agendamento.
- **Dígitos verificadores do CPF.** O `validateCpf` calcula os dois últimos dígitos a partir dos nove
  primeiros, cada um como uma soma ponderada módulo 11, e recusa um CPF de um só dígito repetido.

## Testes

```sh
./run software-engineering/veterinary-clinic test
```

- O `tests/check_pages.py` roda 18 casos, cada um a partir de um banco novo: as páginas inicial, de login e
  de cadastro, logins com senha errada, com e-mail desconhecido, de um cliente e de um funcionário, as
  páginas de agendamentos e de relatório com e sem sessão, quatro cadastros e o logout. Para cada pedido,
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
- Os usuários de exemplo do `database.sql` não têm um hash de senha que funcione; o
  `tests/test-passwords.sql` define um.
- O `datetime-picker.js` não é incluído por nenhuma página, e nenhuma página usa um seletor de data.
- As páginas declaram `lang="br"`, que não é um código de idioma, e três delas fecham `</html>` duas vezes.
- A mensagem do `die` do `dbconnect.php` lê `$conn->conn_error`, que não existe; desde o PHP 8.1, o
  `mysqli` lança uma exceção numa conexão que falha, antes dessa linha.
