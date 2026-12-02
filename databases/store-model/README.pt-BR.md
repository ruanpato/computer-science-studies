[English](README.md) · **Português**

# O modelo da loja virtual

O modelo entidade-relacionamento do [esquema da loja](../store-schema/README.pt-BR.md), e as formas normais aplicadas a cada uma das
suas quatro tabelas, num documento só: [model.pt-BR.md](model.pt-BR.md). Um programa compara os diagramas com as tabelas que o
PostgreSQL tem, procura linhas contra cada dependência funcional, calcula as chaves e as formas normais, divide as tabelas e as junta
de volta.

| | |
|---|---|
| Área | [Bancos de dados](../README.pt-BR.md) |
| Linguagem e ferramentas | Markdown com Mermaid; SQL no PostgreSQL 17; Python 3 com psycopg2; `unittest` e ruff |
| Roda em | `python`, com o serviço `postgres` |

Python serve porque os conjuntos de atributos da teoria são o `frozenset` dele, e o código se lê como as definições.

## O que pede

- Achar as entidades, os atributos, as chaves e os relacionamentos do esquema, e desenhá-los com as suas cardinalidades.
- Mapear o modelo para tabelas, e compará-las com o esquema.
- Listar as dependências funcionais de cada tabela, e procurar linhas de exemplo contra elas.
- Conferir cada tabela com a 1FN, a 2FN, a 3FN e a FNBC, e decompô-la onde ela quebra uma.
- Explicar cada forma normal com um caso pequeno do esquema.

## Conteúdo

| Arquivo | O que tem |
|---|---|
| [model.pt-BR.md](model.pt-BR.md) | **o documento**: entidades, diagramas, mapeamento, dependências, formas normais e as tabelas decompostas |
| [dependencies.toml](dependencies.toml) | as dependências, com quais o esquema declara e quais são suposições |
| [sql/sample_data.sql](sql/sample_data.sql) | linhas inventadas para as tabelas originais |
| [sql/normalised_schema.sql](sql/normalised_schema.sql), [sql/migrate.sql](sql/migrate.sql) | as tabelas decompostas, e a cópia das linhas |
| [sql/anomalies.sql](sql/anomalies.sql) | o que dá errado em tabelas que quebram as formas |
| [store_model/dependencies.py](store_model/dependencies.py) | fechos, chaves candidatas, formas normais, decomposição e a junção sem perda |
| [store_model/mermaid.py](store_model/mermaid.py), [catalog.py](store_model/catalog.py) | os diagramas de um arquivo Markdown, as tabelas do PostgreSQL, e a comparação entre eles |
| [store_model/database.py](store_model/database.py), [view.py](store_model/view.py), [cli.py](store_model/cli.py) | as consultas, a saída e os comandos |

O esquema original é lido de [create_schema.sql](../store-schema/create_schema.sql), que fica como está.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run databases/store-model test                     # sobe o PostgreSQL, os testes de unidade e as execuções da linha de comando
./run databases/store-model demo                     # toca uma sessão roteirizada, sem entrada
./run databases/store-model run                      # lista os comandos
./run databases/store-model run forms                # a forma normal de cada tabela
./run databases/store-model run decompose address    # divide uma tabela, e a junta de volta
./run databases/store-model shell                    # abre um shell na mesma imagem
./run --stop-services                                # para o serviço no fim
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

| Comando | O que faz |
|---|---|
| `diagram [arquivos]` | mapeia o primeiro diagrama de um documento para tabelas, e o compara com o esquema original; compara o segundo com o esquema decomposto |
| `dependencies [tabela]` | procura linhas contra cada dependência, e mostra duas contra cada uma que foi rejeitada; `--sql` mostra as consultas |
| `forms [tabela]` | as chaves candidatas, a forma normal mais alta, e o que quebra a próxima |
| `decompose [tabela]` | as divisões, as chaves de cada parte, as dependências que já não estão em nenhuma tabela, e as linhas juntadas de volta |
| `anomalies` | roda `sql/anomalies.sql` e mostra cada comando com a sua resposta |

`--no-color`, antes do comando, e a variável `NO_COLOR` desligam as cores. `diagram`, `dependencies` e `decompose` terminam com um erro
quando algo não bate.

Cada comando recomeça o banco `store_model` e o deixa lá, com os esquemas `original`, `normalised` e `variants`. Enquanto o serviço roda, o
psql o abre:

```sh
docker compose --profile postgres exec postgres psql -U study store_model
```

### Nativamente

Com um servidor PostgreSQL e um usuário que possa criar bancos, nesta pasta:

| Sistema | Requisitos | Rodar |
|---|---|---|
| Linux | Python 3.13 ou mais novo; `psycopg2` (`python3-psycopg2`); `ruff` para os testes | `PGHOST=localhost PGUSER=<usuário> PGPASSWORD=<senha> PGDATABASE=postgres python3 -m store_model forms`; `sh tests/run-tests.sh` com as mesmas variáveis |
| macOS | o mesmo, com o `psycopg2-binary` do PyPI e o PostgreSQL do Homebrew (`brew install postgresql@17`) | o mesmo |
| Windows | o mesmo do Linux, no WSL | o mesmo |

Os scripts chamam `python`, que tem de ser o Python 3. Estes comandos foram conferidos dentro do container, com Python 3.14 e PostgreSQL
17.12, e não numa instalação nativa.

### Exemplo

```text
$ ./run databases/store-model run forms address
table    1NF  2NF  3NF  BCNF  with the primary key as the only dependency
address  yes  yes  yes  no    BCNF

address
  candidate keys:
    {address_id}
    {postal_code, street, number}
    {street, number, city, state}
  breaks BCNF: {postal_code} -> {city, state}
    the left side contains no key, and the right side is part of one
```

## O que sai

| Tabela | Forma normal mais alta | O que acontece com ela |
|---|---|---|
| `customer` | FNBC | fica |
| `product` | 1FN: a descrição, o peso e a categoria dependem do nome e da marca, e não da cor | dividida em `product_model` e `product` |
| `address` | 3FN: a cidade e o estado dependem do CEP | dividida em `place` e `address`; uma dependência já não está dentro de uma tabela |
| `purchase_order` | FNBC | fica |

Essas formas seguem de **suposições** sobre o que as colunas significam, que o esquema não declara. Só com as chaves primárias, as quatro
tabelas estão na FNBC. O [model.pt-BR.md](model.pt-BR.md#4-dependências-funcionais) lista as suposições, uma por uma.

## Conceitos

- **O modelo entidade-relacionamento.** Entidades com atributos e um identificador, e relacionamentos com um mínimo e um máximo de cada
  lado. Um relacionamento entre um e muitos vira uma chave estrangeira na tabela dos muitos.
- **Dependências funcionais.** $X \to Y$ quando duas linhas iguais em $X$ são sempre iguais em $Y$. As linhas podem refutar uma, e nunca
  prová-la.
- **Fecho e chaves.** $X^+$ é tudo o que $X$ determina. Uma chave candidata determina a tabela inteira, e nenhuma parte dela faz isso.
- **Formas normais.** 1FN: nenhuma lista numa coluna. 2FN: nenhuma dependência de uma parte de uma chave. 3FN: nenhuma de algo que não é uma
  chave. FNBC: o mesmo, sem a exceção para as colunas que estão numa chave.
- **Decomposição.** Dividir no lado esquerdo do que quebra a forma devolve as mesmas linhas na junção. Pode deixar uma dependência com as suas
  colunas em duas tabelas.

A explicação completa está em [entidades, relacionamentos e formas normais](../notes/entities-and-normal-forms.pt-BR.md).

## Testes

```sh
./run databases/store-model test
```

- **A teoria.** Em 400 relações sorteadas, com até cinco atributos, o fecho é comparado com todos os pares de linhas que respeitam as
  dependências, e a forma normal com as definições. As partes de cada decomposição estão na FNBC, e linhas sorteadas voltam da junção.
- **Os diagramas.** Os dois documentos batem com o PostgreSQL, e cada tipo de erro, como uma coluna, um tipo, uma chave ou uma
  cardinalidade, é achado quando é posto num diagrama. O `tests/wrong-model.md` tem vários.
- **As afirmações.** A consulta por trás de cada resposta é comparada com uma comparação de todas as linhas duas a duas. Os documentos têm
  exatamente as dependências do `dependencies.toml`, e as formas normais que o programa acha.
- **A linha de comando.** A saída de cada comando é comparada com [tests/expected](tests/expected/), e a demonstração toca até o fim.

Uma falha imprime a diferença. Os testes usam os bancos `test_store_model` e `test_store_model_unit`, e os removem.

## Limitações

- As suposições são uma leitura dos nomes das colunas. Ninguém de uma loja as confirmou.
- O programa lê a parte da notação do Mermaid que estes diagramas usam, e recusa outras linhas. O Mermaid não tem uma marca para uma chave de
  várias colunas, então essas são comparadas com as chaves candidatas, e não com o diagrama.
- O mapeamento cobre entidades e relacionamentos entre um e muitos, que é o que este esquema tem.
- Para a 1FN o programa vê que uma coluna tem um tipo simples. Um texto com uma lista dentro parece qualquer outro texto.
- Todos os subconjuntos das colunas são experimentados, então a parte da teoria é para tabelas de uma dúzia de colunas, mais ou menos.
- As tabelas decompostas mantêm os tipos das originais, com preços em `REAL` e a senha como texto.

## Além do enunciado

- **A teoria como programa**, e não só um documento: `forms` e `decompose` calculam o que o documento diz, e mudam com o
  `dependencies.toml`. Mude uma linha lá e veja o que se mexe.
- **Variantes desnormalizadas em SQL**: `anomalies` mostra as anomalias de atualização, de inserção e de remoção ao lado das tabelas
  decompostas, uma lista dentro de uma coluna, e o que a FNBC não impõe.
- **O que é verdade por acaso**: `dependencies` conta os pares de colunas que parecem uma dependência nas linhas de exemplo, e não são
  afirmados.
- **Os diagramas não se afastam das tabelas**: uma mudança no esquema ou num diagrama quebra o teste.

## Referências

- HEUSER, C. A. Projeto de banco de dados. 6. ed. Bookman, 2009.
- ELMASRI, R.; NAVATHE, S. B. Sistemas de banco de dados. 4. ed. Pearson Addison Wesley, 2005.
- RAMAKRISHNAN, R.; GEHRKE, J. Sistemas de gerenciamento de banco de dados. 3. ed. McGraw-Hill, 2008.
- CHEN, P. P. The entity-relationship model: toward a unified view of data. ACM Transactions on Database Systems, 1(1), 1976.
- AHO, A. V.; BEERI, C.; ULLMAN, J. D. The theory of joins in relational databases. ACM Transactions on Database Systems, 4(3), 1979.

Onde e quando cada entrada foi conferida está nas [referências de bancos de dados](../../docs/references/databases.md).
