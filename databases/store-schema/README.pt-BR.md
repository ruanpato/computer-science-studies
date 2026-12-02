[English](README.md) · **Português**

# Esquema de uma loja virtual

O DDL do banco de uma loja virtual: clientes, produtos, endereços de entrega e pedidos, cada um numa tabela
com a sua chave primária, e um pedido que aponta para o cliente, o produto e o endereço a que pertence.
Mostra como tabelas, chaves e chaves estrangeiras são declaradas no PostgreSQL.

| | |
|---|---|
| Área | [Bancos de dados](../README.pt-BR.md) |
| Linguagem e ferramentas | SQL no PostgreSQL 17, carregado com o `psql` |
| Roda em | `c-cpp`, com o serviço `postgres` |

## O que pede

- Criar as tabelas de que uma loja virtual precisa para vender produtos: os seus clientes, os seus
  produtos, os endereços para onde entrega e os pedidos.
- Dar a cada tabela uma chave primária, e ligar cada pedido ao seu cliente, ao seu produto e ao seu
  endereço.

## Conteúdo

| Arquivo | O que contém |
|---|---|
| [create_schema.sql](create_schema.sql) | cria o banco `iMarket2017` e as tabelas `customer`, `product`, `address` e `purchase_order`, com três chaves estrangeiras saindo de `purchase_order` |

```mermaid
erDiagram
    customer ||--o{ purchase_order : "faz"
    product ||--o{ purchase_order : "está em"
    address ||--o{ purchase_order : "recebe"
    customer {
        SERIAL customer_code PK
        VARCHAR name
        VARCHAR email
        VARCHAR password
        BIGINT cpf
    }
    product {
        INTEGER product_code PK
        VARCHAR name
        REAL price
        INTEGER stock
        CHAR promotion
    }
    address {
        SERIAL address_id PK
        INTEGER postal_code
        VARCHAR street
        VARCHAR city
    }
    purchase_order {
        SERIAL order_id PK
        DATE purchase_date
        DATE delivery_date
        REAL final_value
        INTEGER customer_code FK
        INTEGER product_code FK
        INTEGER address_id FK
    }
```

O diagrama deixa de fora algumas colunas: `product` também tem uma descrição, uma cor, um peso, uma
categoria, uma marca e dois nomes de imagem, e `address` tem um número e um estado.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run databases/store-schema test     # sobe o PostgreSQL, carrega o esquema e confere tabelas e chaves
./run databases/store-schema run      # carrega-o no banco store_schema e as lista
./run --stop-services                 # para o serviço no fim
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. Enquanto o serviço roda, abra o banco com
`docker compose --profile postgres exec postgres psql -U study store_schema`.

### Nativo

Com um servidor PostgreSQL e um usuário que possa criar bancos, nesta pasta:

| Sistema | Requisitos | Carregar o esquema |
|---|---|---|
| Linux | `postgresql` e `postgresql-client` do gerenciador de pacotes | `createdb store && psql -v ON_ERROR_STOP=1 -d store -f create_schema.sql` |
| macOS | PostgreSQL do Homebrew (`brew install postgresql@17`) | o mesmo |
| Windows | WSL, com os requisitos do Linux | o mesmo |

Para rodar o teste de forma nativa, veja [o README da área](../README.pt-BR.md#nativo). Esses comandos foram
conferidos dentro do container, com o `psql` e o PostgreSQL 17.12, e não numa instalação na máquina.

### Exemplo

```text
$ ./run databases/store-schema run
-- schema
   table_name
----------------
 address
 customer
 product
 purchase_order
(4 rows)

          conname           |   from_table   | to_table
----------------------------+----------------+----------
 fk_address                 | purchase_order | address
 fk_purchase_order_customer | purchase_order | customer
 fk_purchase_order_product  | purchase_order | product
(3 rows)

Loaded store-schema into the database store_schema. From the root of the repository, while the service runs:
  docker compose --profile postgres exec postgres psql -U study store_schema
./run --stop-services stops PostgreSQL.
```

## Conceitos

- **Tabelas e tipos.** Cada coluna tem um tipo e, quando não pode ficar vazia, `NOT NULL`: `VARCHAR(n)`
  para texto de até `n` caracteres, `INTEGER` e `BIGINT` para números inteiros, `REAL` para preços e
  `DATE` para dias.
- **Chaves primárias.** `CONSTRAINT pk_customer PRIMARY KEY` dá nome à chave de cada tabela. `SERIAL` cria
  uma coluna que numera as linhas novas sozinha; `product_code` é um `INTEGER` simples, então cada produto
  precisa de um código.
- **Chaves estrangeiras.** `FOREIGN KEY (customer_code) REFERENCES customer (customer_code)` faz o
  PostgreSQL recusar um pedido cujo cliente não existe.

A explicação completa está em [DDL, triggers e PL/pgSQL](../notes/ddl-triggers-and-plpgsql.pt-BR.md), com
este esquema como exemplo resolvido de chaves. O modelo completo, com todas as colunas, a forma normal de
cada tabela e linhas de exemplo, está em [o modelo da loja virtual](../store-model/README.pt-BR.md).

## Testes

```sh
./run databases/store-schema test
```

O teste cria um banco vazio, carrega o `create_schema.sql` com `ON_ERROR_STOP` e compara as tabelas e as
chaves estrangeiras que o PostgreSQL lista em seguida com
[../tests/schema.expected](../tests/schema.expected). Os
[testes compartilhados](../README.pt-BR.md#testes-compartilhados) explicam os scripts.

## Limitações

- O `CREATE DATABASE iMarket2017` cria o banco, mas o `psql` continua conectado ao banco atual, então as
  tabelas são criadas nele.
- Um pedido guarda um produto e nenhuma quantidade.
- Preços e valores de pedido são `REAL`, um tipo de ponto flutuante, então um valor como 10,10 é guardado
  como a fração binária mais próxima; `postal_code` é um `INTEGER`, que perde os zeros à esquerda de um CEP.
- `password` guarda a senha como texto.
- O esquema não tem linhas de exemplo.
