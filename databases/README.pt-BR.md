[English](README.md) · **Português**

# Bancos de dados

SQL e PL/pgSQL de 2017 e 2018: o esquema de uma loja virtual, e funções e triggers que auditam as mudanças
numa tabela, aumentam salários e descontam os assentos de uma reserva de voo. O modelo
entidade-relacionamento desse esquema, com as formas normais conferidas por um programa. Um simulador de SGBD em C, que
guarda as tabelas em páginas, acha as linhas com uma árvore B+ e conta as páginas que cada consulta lê; um
armazenamento chave-valor sobre uma árvore LSM, também em C, comparado com essa árvore B+ página a página; e um
motor de transações em Python, com um log que conserta o banco depois de uma queda e o bloqueio em duas fases.
Grafos no Neo4j, um banco de grafos, cujas respostas são comparadas com as de programas em C++.
Os nomes de tabelas, colunas, funções e triggers estão em inglês; as linhas de exemplo estão como foram
escritas, em português. Cada pasta abaixo é um trabalho, com o seu README, os seus testes e um comando que o
carrega.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [store-schema](store-schema/README.pt-BR.md) | as tabelas de uma loja virtual, com chaves primárias e estrangeiras | `c-cpp`, com o serviço `postgres` |
| [store-model](store-model/README.pt-BR.md) | o modelo entidade-relacionamento desse esquema, as suas dependências funcionais e formas normais, e as tabelas decompostas, tudo comparado com o PostgreSQL | `python`, com o serviço `postgres` |
| [triggers](triggers/README.pt-BR.md) | funções e triggers em PL/pgSQL: um registro de auditoria, aumentos de salário e reservas de voo | `c-cpp`, com o serviço `postgres` |
| [dbms-simulator](dbms-simulator/README.pt-BR.md) | um motor de armazenamento em C: tabelas em arquivos de páginas com slots, valores longos em páginas próprias, um índice em árvore B+, um SQL pequeno e as páginas lidas por cada consulta | `c-cpp` |
| [lsm-store](lsm-store/README.pt-BR.md) | um armazenamento chave-valor em C: um write-ahead log, uma tabela ordenada na memória, arquivos ordenados que nunca mudam, com filtros de Bloom, intercalações com duas políticas, quedas em cada ponto, e as páginas escritas e lidas ao lado das da árvore B+ | `c-cpp` |
| [transactions](transactions/README.pt-BR.md) | um log de undo/redo com checkpoints, derrubado e consertado em cada ponto, e o bloqueio em duas fases estrito com escalas e deadlocks | `python` |
| [graph-database](graph-database/README.pt-BR.md) | caminhos mínimos, componentes conexos e centralidade em Cypher, nos grafos dos programas em C++ e comparados com eles | `c-cpp`, com o serviço `neo4j` |

Na raiz do repositório:

```sh
./run databases/triggers test     # sobe o PostgreSQL e confere os scripts de um trabalho
./run databases/triggers run      # carrega-os no banco triggers e dispara as triggers
./run --stop-services             # para o serviço no fim
```

Enquanto o serviço roda, o banco que o `run` carrega continua lá, e o psql o abre:

```sh
docker compose --profile postgres exec postgres psql -U study triggers
```

O simulador, o armazenamento chave-valor e o motor de transações não precisam de serviço:
`./run databases/dbms-simulator demo`, `./run databases/lsm-store demo` e `./run databases/transactions demo` mostram o que
eles fazem. Os grafos precisam do Neo4j, que `./run databases/graph-database demo` sobe.

O serviço `postgres` tem a extensão TimescaleDB. O trabalho
[séries temporais guardadas num banco de dados](../self-study/machine-learning/time-series/README.pt-BR.md), da área de estudo
por conta própria, usa a extensão: uma hypertable, uma carga que pode ser repetida, consultas com janela, preenchimento de
lacunas e um agregado contínuo.

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

A explicação completa está em seis textos:

- [DDL, triggers e PL/pgSQL](notes/ddl-triggers-and-plpgsql.pt-BR.md): tabelas e chaves, funções, e o que uma
  trigger pode fazer com a linha que recebe;
- [entidades, relacionamentos e formas normais](notes/entities-and-normal-forms.pt-BR.md): cardinalidades, o caminho de um
  modelo às tabelas, dependências funcionais, da 1FN à FNBC, e a divisão de uma tabela;
- [páginas e índices](notes/pages-and-indexes.pt-BR.md): o que há dentro de uma página, valores longos, a árvore
  B+, e quando um índice custa menos que ler a tabela inteira;
- [árvores LSM](notes/log-structured-merge-trees.pt-BR.md): a memtable e os arquivos ordenados, o log, as lápides, as
  intercalações, o que elas custam em escritas, leituras e espaço, e quando são melhores que uma árvore B+;
- [transações, recuperação e travas](notes/transactions-and-recovery.pt-BR.md): o log de undo/redo, a recuperação, os
  checkpoints, as escalas serializáveis por conflito, o bloqueio em duas fases e os deadlocks;
- [bancos de grafos](notes/graph-databases.pt-BR.md): o grafo de propriedades, consultas como padrões, caminhos com menos
  arestas e de menor custo, componentes e centralidade.

Os livros, artigos e manuais estão nas [referências de bancos de dados](../docs/references/databases.md).

## Testes compartilhados

O `store-schema` e o `triggers` compartilham os scripts em [tests](tests/), que recebem a pasta de um trabalho; o
`work.toml` de cada trabalho os chama.

| Script | O que faz |
|---|---|
| [tests/cases.sh](tests/cases.sh) | lista os casos de cada trabalho: um nome e os scripts a carregar em ordem, o último dos quais roda as consultas que o teste compara |
| [tests/run-tests.sh](tests/run-tests.sh) | carrega cada caso num banco novo e vazio com `ON_ERROR_STOP`, compara o que as suas consultas imprimem com `tests/<caso>.expected` e remove o banco; com as triggers, roda também o `flights-concurrent`, duas sessões que reservam os mesmos assentos ao mesmo tempo; sem um trabalho, roda todos os casos, e `--record` grava os arquivos esperados |
| [tests/load.sh](tests/load.sh) | carrega os casos de um trabalho num banco com o nome dele, imprime o que as suas consultas imprimem e deixa o banco para o psql |

Uma falha mostra qual script não carregou, com o erro do PostgreSQL, ou a diferença em relação à saída
esperada. O segundo exercício de triggers só existe nas anotações, cujos exercícios começam com uma linha
`//`, então os scripts o carregam do seu título em diante, sem essas linhas.

### Nativo

Os scripts precisam de um servidor PostgreSQL (o 17 foi testado), do seu cliente `psql` e de um usuário
que possa criar bancos. Nesta pasta, com o endereço e o usuário desse servidor:

| Sistema | Requisitos | Rodar os testes |
|---|---|---|
| Linux | `postgresql` e `postgresql-client` do gerenciador de pacotes | `PGHOST=localhost PGUSER=<usuário> PGPASSWORD=<senha> PGDATABASE=postgres sh tests/run-tests.sh` |
| macOS | PostgreSQL do Homebrew (`brew install postgresql@17`) | o mesmo |
| Windows | WSL, com os requisitos do Linux | o mesmo |

O `sh tests/load.sh <trabalho>` usa as mesmas variáveis. Esses comandos foram conferidos dentro do
container, com o `psql` e o PostgreSQL 17.12, e não numa instalação na máquina.
