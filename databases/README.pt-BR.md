[English](README.md) · **Português**

# Bancos de dados

SQL e PL/pgSQL de 2017 e 2018: o esquema de uma loja virtual, e funções e triggers que auditam as mudanças
numa tabela e aumentam salários. Um arquivo em C de 2019 começa um simulador de SGBD. Os nomes de tabelas,
colunas, funções e triggers estão em inglês; as linhas de exemplo estão como foram escritas, em português.

| | |
|---|---|
| Área | Bancos de dados |
| Linguagem e ferramentas | SQL e PL/pgSQL no PostgreSQL 17; C11 e GCC para o simulador |
| Roda em | `c-cpp`, mais o serviço `postgres` |

## Conteúdo

| Pasta | Assunto | Arquivos |
|---|---|---|
| [store-schema](store-schema/) | DDL: tabelas, chaves primárias e chaves estrangeiras | 1 script |
| [triggers/functions/audit-trigger](triggers/functions/audit-trigger/) | uma trigger de auditoria em PL/pgSQL | 2 scripts, 1 arquivo de texto |
| [triggers/functions/salary-raise](triggers/functions/salary-raise/) | funções em PL/pgSQL e uma trigger que altera a linha nova | 4 scripts |
| [triggers](triggers/) | anotações com os dois exercícios de triggers | 1 arquivo de texto |
| [dbms-simulator](dbms-simulator/) | o começo de um simulador de SGBD | 1 arquivo em C |

| Arquivo | O que faz |
|---|---|
| `store-schema/create_schema.sql` | cria o banco `iMarket2017` e as tabelas `customer`, `product`, `address` e `purchase_order`; cada pedido aponta para um cliente, um produto e um endereço |
| `audit-trigger/employee.sql` | cria a tabela `employee` com oito empregados de exemplo, e a tabela `audit` |
| `audit-trigger/trigger_func.sql` | cria a `audit_trig()` e a trigger `audit_trigger` que, antes de cada inserção, alteração ou remoção em `employee`, grava uma linha em `audit` com o evento (1, 2 ou 3) e a data |
| `salary-raise/update_n.sql` | `update_n(id, percentual)` aumenta o salário de uma linha de `data` por um percentual |
| `salary-raise/update_salary.sql` | `update_10()` aumenta todos os salários de `data` em 10% |
| `salary-raise/function_trigger.sql` | `update_n_10()`, uma função de trigger que soma 10% ao salário da linha nova |
| `salary-raise/trigger_func.sql` | a trigger `salary_tax`, que roda a `update_n_10()` antes de cada inserção em `data` |
| `triggers/trigger_exercises.txt` | o primeiro exercício de novo, e o segundo: as tabelas `available_flights` e `bookings`, uma função `transaction()` que desconta os assentos de uma reserva do seu voo ou a recusa, e a trigger `purchase` que a roda antes de cada reserva |
| `audit-trigger/trigger_exercises.txt` | uma cópia de `triggers/trigger_exercises.txt` |
| `dbms-simulator/dbms.c` | um `main` vazio; o simulador é feito num trabalho posterior |

## Como rodar

### Em um container

Na raiz do repositório:

```sh
./run databases test       # carrega cada script num banco novo e confere os resultados
./run --stop-services      # para o PostgreSQL no fim
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. Para experimentar os scripts à mão, com o
serviço no ar:

```sh
docker compose --profile postgres exec postgres psql -U study study
```

### Na máquina

Os scripts precisam de um servidor PostgreSQL (o 17 foi testado) e de um usuário que possa criar bancos; o
simulador precisa de um compilador de C. Nesta pasta:

| Sistema | Requisitos | Carregar e rodar |
|---|---|---|
| Linux | `postgresql`, `postgresql-client` e `gcc` do gerenciador de pacotes | veja abaixo |
| macOS | PostgreSQL do Homebrew (`brew install postgresql@17`) e as Xcode Command Line Tools | veja abaixo |
| Windows | WSL, com os requisitos do Linux | veja abaixo |

```sh
createdb store
psql -v ON_ERROR_STOP=1 -d store -f store-schema/create_schema.sql
mkdir -p build && gcc -std=c11 -Wall -Wextra -Wpedantic -o build/dbms dbms-simulator/dbms.c && build/dbms
PGHOST=localhost PGUSER=<usuário> PGPASSWORD=<senha> PGDATABASE=postgres sh tests/run-tests.sh
```

Esses comandos foram conferidos dentro do container, com o `psql` e o PostgreSQL 17.12, e não numa instalação
na máquina.

## Testes

O [tests/run-tests.sh](tests/run-tests.sh) cria um banco vazio para cada caso, carrega os scripts em ordem
com `ON_ERROR_STOP`, roda algumas consultas e compara o que elas imprimem com `tests/<caso>.expected`:

- `schema`: as quatro tabelas e as três chaves estrangeiras de `purchase_order`;
- `audit`: insere, altera e remove um empregado e lê as três linhas que a trigger gravou;
- `data`: roda `update_10()` e `update_n(2, 50)` em três linhas, insere uma quarta pela trigger e lê os
  salários;
- `flights`: carrega o segundo exercício das anotações, sem as linhas que começam com `//`, reserva cinco
  assentos no voo 1, que tem dez livres, e cinco no voo 2, que tem três, e lê os assentos, os preços e as
  reservas: a primeira entra e a segunda é recusada.

Depois ele confere que o `dbms.c` segue o [.clang-format](../.clang-format) e roda o simulador. Uma falha
mostra qual script não carregou, com o erro do PostgreSQL, ou a diferença em relação à saída esperada.

## Limitações

- As funções em `salary-raise` usam uma tabela chamada `data` que não está no repositório. O teste cria a
  menor tabela com que elas funcionam, com um `id` e um `salary`, em
  [tests/data_table.sql](tests/data_table.sql).
- A trigger de auditoria grava o nome do empregado na coluna `user_name`, e não o usuário do banco.
- O `CREATE DATABASE iMarket2017` cria o banco, mas o `psql` continua conectado ao banco atual, então as
  tabelas são criadas nele.
- As anotações em `trigger_exercises.txt` marcam cada exercício com uma linha `//`, que não é SQL, então elas
  só carregam sem essas linhas.
- O `dbms.c` ainda não faz nada.
