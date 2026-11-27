[English](README.md) · **Português**

# Funções e triggers

Dois exercícios de triggers e um conjunto de funções de salário em PL/pgSQL: uma trigger que grava cada
inserção, alteração e remoção numa tabela de empregados numa tabela de auditoria, funções e uma trigger que
aumentam salários, e uma trigger que desconta os assentos de uma reserva de voo ou a recusa. Mostra o que
uma trigger recebe, o que ela pode mudar e o que o seu valor de retorno significa.

| | |
|---|---|
| Área | [Bancos de dados](../README.pt-BR.md) |
| Linguagem e ferramentas | SQL e PL/pgSQL no PostgreSQL 17, carregados com o `psql` |
| Roda em | `c-cpp`, com o serviço `postgres` |

## O que pede

- **Auditoria (exercício 1).** Manter um registro das mudanças numa tabela de empregados: para cada
  inserção, alteração ou remoção, gravar a linha, um código para o evento e a data numa tabela de
  auditoria.
- **Aumentos de salário.** Uma função que aumenta todos os salários em 10%, outra que aumenta o salário de
  uma linha num percentual dado, e uma trigger que soma 10% ao salário de cada linha nova.
- **Reservas de voo (exercício 2).** Antes de uma reserva ser gravada, descontar os seus passageiros dos
  assentos livres do seu voo e aumentar o preço do voo em 50; quando não houver assentos suficientes,
  recusar a reserva.

## Conteúdo

| Arquivo | O que contém |
|---|---|
| [functions/audit-trigger/employee.sql](functions/audit-trigger/employee.sql) | a tabela `employee` com oito empregados de exemplo, e a tabela `audit` |
| [functions/audit-trigger/trigger_func.sql](functions/audit-trigger/trigger_func.sql) | a `audit_trig()` e a trigger `audit_trigger`, que rodam antes de cada inserção, alteração ou remoção em `employee` e gravam uma linha em `audit` com o evento (1, 2 ou 3) e a data |
| [functions/salary-raise/update_salary.sql](functions/salary-raise/update_salary.sql) | a `update_10()`, que aumenta todos os salários de `data` em 10% |
| [functions/salary-raise/update_n.sql](functions/salary-raise/update_n.sql) | a `update_n(id, percentual)`, que aumenta o salário de uma linha de `data` por um percentual |
| [functions/salary-raise/function_trigger.sql](functions/salary-raise/function_trigger.sql) | a `update_n_10()`, uma função de trigger que soma 10% ao salário da linha nova |
| [functions/salary-raise/trigger_func.sql](functions/salary-raise/trigger_func.sql) | a trigger `salary_tax`, que roda a `update_n_10()` antes de cada inserção em `data` |
| [trigger_exercises.txt](trigger_exercises.txt) | anotações com os dois exercícios: o primeiro como em `audit-trigger`, e o segundo, com as tabelas `available_flights` e `bookings`, a função `transaction()` e a trigger `purchase` |
| [functions/audit-trigger/trigger_exercises.txt](functions/audit-trigger/trigger_exercises.txt) | uma cópia das anotações |

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run databases/triggers test     # sobe o PostgreSQL, dispara cada trigger e confere as linhas que ela deixa
./run databases/triggers run      # carrega os exercícios no banco triggers e dispara as triggers
./run --stop-services             # para o serviço no fim
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. Enquanto o serviço roda, abra o banco com
`docker compose --profile postgres exec postgres psql -U study triggers` e experimente uma mudança sua, por
exemplo `UPDATE employee SET salary = 1600 WHERE id = 1;` seguido de `SELECT * FROM audit;`.

### Nativo

Com um servidor PostgreSQL e um usuário que possa criar bancos, nesta pasta:

| Sistema | Requisitos | Carregar o exercício de auditoria |
|---|---|---|
| Linux | `postgresql` e `postgresql-client` do gerenciador de pacotes | `createdb triggers && psql -v ON_ERROR_STOP=1 -d triggers -f functions/audit-trigger/employee.sql -f functions/audit-trigger/trigger_func.sql` |
| macOS | PostgreSQL do Homebrew (`brew install postgresql@17`) | o mesmo |
| Windows | WSL, com os requisitos do Linux | o mesmo |

As funções de salário carregam do mesmo jeito, depois de uma tabela `data` como a de
[../tests/data_table.sql](../tests/data_table.sql). Para rodar os testes de forma nativa, veja
[o README da área](../README.pt-BR.md#nativo). Esses comandos foram conferidos dentro do container, com o
`psql` e o PostgreSQL 17.12, e não numa instalação na máquina.

### Exemplo

```text
$ ./run databases/triggers run
-- audit
 employee_id | salary  | event | user_name | today
-------------+---------+-------+-----------+-------
           9 | 4000.00 |     1 | Iara      | t
           9 | 4400.00 |     2 | Iara      | t
           9 | 4400.00 |     3 | Iara      | t
(3 rows)

-- data
 update_10
-----------

(1 row)

 update_n
----------

(1 row)

 id | salary
----+--------
  1 |   1100
  2 |   3300
  3 |   3300
  4 |   4400
(4 rows)

-- flights
 num_flight | number_of_free_seats | price
------------+----------------------+-------
          0 |                  100 |    10
          1 |                    5 |  1140
          2 |                    3 | 10090
(3 rows)

 num_flight | passenger
------------+-----------
          1 |         5
(1 row)

Loaded triggers into the database triggers. From the root of the repository, while the service runs:
  docker compose --profile postgres exec postgres psql -U study triggers
./run --stop-services stops PostgreSQL.
```

`audit` guarda uma linha por mudança na Iara, a empregada que o teste insere, altera e remove. Em `data`, a
`update_10()` aumentou 1000, 2000 e 3000 em 10%, a `update_n(2, 50)` aumentou a segunda linha em mais
metade, e a trigger transformou os 4000 da linha nova em 4400. A reserva de cinco assentos no voo 1 entrou;
a do voo 2, que tem três assentos, foi recusada.

## Conceitos

- **Funções em PL/pgSQL.** `CREATE FUNCTION ... AS $$ ... $$ LANGUAGE plpgsql` guarda um bloco de código no
  banco; a `update_n(integer, real)` lê os seus argumentos como `$1` e `$2`.
- **Triggers de linha.** `BEFORE INSERT ... FOR EACH ROW` roda uma função uma vez por linha, antes de a
  linha ser gravada. A função vê a linha nova como `NEW` e a antiga como `OLD`, e `TG_OP` diz qual operação
  a disparou.
- **O que o valor de retorno faz.** Devolver `NEW` grava a linha, alterada ou não, como a `update_n_10()`
  faz com o salário; devolver `NULL` descarta a linha, como a `transaction()` faz com uma reserva que recusa.

A explicação completa está em [DDL, triggers e PL/pgSQL](../notes/ddl-triggers-and-plpgsql.pt-BR.md), que
segue essas três triggers passo a passo.

## Testes

```sh
./run databases/triggers test
```

Três casos, cada um num banco novo e vazio, comparados com os seus arquivos esperados em
[../tests](../tests/):

- `audit`: insere, altera e remove um empregado e lê as três linhas que a trigger gravou;
- `data`: roda `update_10()` e `update_n(2, 50)` em três linhas, insere uma quarta pela trigger e lê os
  salários;
- `flights`: carrega o segundo exercício das anotações, reserva cinco assentos no voo 1, que tem dez
  livres, e cinco no voo 2, que tem três, e lê os assentos, os preços e as reservas.

Os [testes compartilhados](../README.pt-BR.md#testes-compartilhados) explicam os scripts.

## Limitações

- A trigger de auditoria grava o nome do empregado na coluna `user_name`, e não o usuário do banco.
- As funções de salário usam uma tabela chamada `data` que não está no repositório. Os testes criam a menor
  tabela com que elas funcionam, com um `id` e um `salary`, em
  [../tests/data_table.sql](../tests/data_table.sql).
- As anotações marcam cada exercício com uma linha `//`, que não é SQL, então elas só carregam sem essas
  linhas, e `functions/audit-trigger` guarda uma segunda cópia delas.
- Duas reservas do mesmo voo ao mesmo tempo podem passar as duas pela conferência da `transaction()`: cada
  uma lê os assentos livres antes de a outra descontá-los, e o voo termina com menos de zero. Ler a linha com
  `SELECT ... FOR UPDATE` faria a segunda reserva esperar pela primeira.
