[English](ddl-triggers-and-plpgsql.md) · **Português**

# DDL, triggers e PL/pgSQL

Um banco de dados relacional guarda os seus dados em tabelas que o SQL declara (DDL, a linguagem de
definição de dados), e pode rodar código próprio, escrito em PL/pgSQL no PostgreSQL, quando uma linha muda.
Este texto segue as tabelas de uma loja virtual e três triggers: uma que audita mudanças, uma que aumenta um
salário e uma que desconta os assentos de uma reserva de voo.

**Antes de ler:** o que são uma tabela, uma linha e uma coluna, e os comandos `SELECT`, `INSERT`, `UPDATE`
e `DELETE`.
**Neste repositório:** os trabalhos de [bancos de dados](../README.pt-BR.md): o
[esquema da loja virtual](../store-schema/README.pt-BR.md) e as
[funções e triggers](../triggers/README.pt-BR.md).

## Tabelas e chaves

O `CREATE TABLE` dá nome a uma tabela e às suas colunas, e dá a cada coluna um tipo: `INTEGER` para números
inteiros, `VARCHAR(50)` para texto de até 50 caracteres, `DATE` para um dia, `REAL` para um número com
parte fracionária. `NOT NULL` proíbe um valor vazio. Dois tipos de restrição amarram as linhas:

- uma **chave primária** é uma coluna, ou um conjunto de colunas, cujo valor é diferente em cada linha e
  nunca vazio, então identifica uma linha;
- uma **chave estrangeira** é uma coluna cujo valor tem de ser a chave primária de uma linha de outra
  tabela, então aponta para essa linha.

`SERIAL` é um `INTEGER` cujo valor padrão vem de uma sequência, então cada linha nova recebe o próximo
número sem que ele seja informado.

### Exemplo resolvido: um pedido sem o seu cliente

O [store-schema/create_schema.sql](../store-schema/create_schema.sql) declara os clientes e os pedidos:

```sql
CREATE TABLE customer (
    customer_code SERIAL CONSTRAINT pk_customer PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    ...
);

CREATE TABLE purchase_order (
    order_id SERIAL CONSTRAINT pk_purchase_order PRIMARY KEY,
    ...
    customer_code INTEGER NOT NULL,
    CONSTRAINT fk_purchase_order_customer FOREIGN KEY (customer_code) REFERENCES customer (customer_code),
    ...
);
```

```mermaid
erDiagram
    customer ||--o{ purchase_order : "faz"
    customer {
        SERIAL customer_code PK
        VARCHAR name
    }
    purchase_order {
        SERIAL order_id PK
        INTEGER customer_code FK
    }
```

Com as tabelas vazias, um pedido do cliente 42 é recusado, porque nenhuma linha de `customer` tem essa
chave:

```text
=> INSERT INTO purchase_order (delivery_date, purchase_date, final_value, customer_code, product_code, address_id)
   VALUES ('2017-12-01', '2017-11-20', 99.9, 42, 1, 1);
ERROR:  insert or update on table "purchase_order" violates foreign key constraint "fk_purchase_order_customer"
DETAIL:  Key (customer_code)=(42) is not present in table "customer".
```

O erro cita a restrição pelo nome, e por isso o esquema dá nome a cada uma com `CONSTRAINT`; sem um nome, o
PostgreSQL inventa um. Um pedido precisa que o seu cliente, o seu produto e o seu endereço existam antes,
então eles são inseridos nessa ordem, e um cliente com pedidos não pode ser removido enquanto eles apontam
para ele.

### No código

`purchase_order` tem três chaves estrangeiras, uma para cada uma das outras tabelas. `product_code` é uma
chave primária `INTEGER` simples, sem `SERIAL`, então cada produto é inserido com o seu código.

## Funções em PL/pgSQL

Uma função guarda um bloco de código no banco sob um nome. O seu corpo é uma string, escrita entre `$$` e
`$$` para que as aspas de dentro não precisem de escape, numa linguagem indicada no fim:

```sql
CREATE FUNCTION update_n(INTEGER, REAL)
RETURNS VOID AS $$
BEGIN
    UPDATE data
    SET salary = salary + salary * (($2) / 100)
    WHERE id = $1;
END;
$$ LANGUAGE plpgsql;
```

Os argumentos não têm nome aqui, então o corpo os lê pela posição, `$1` e `$2`. `RETURNS VOID` quer dizer
que a função não devolve nada, e `SELECT update_n(2, 50);` a chama: o psql imprime uma coluna com um valor
vazio. Um aumento de $p$ por cento transforma um salário $s$ em

$$
s' = s + s \cdot \frac{p}{100}
$$

### Exemplo resolvido: dois aumentos

[triggers/functions/salary-raise](../triggers/functions/salary-raise/) tem a `update_10()`, que multiplica
todos os salários por 1,1, e a `update_n(id, percentual)`. O teste roda as duas numa tabela de três linhas:

| `id` | salário no começo | depois de `SELECT update_10();` | depois de `SELECT update_n(2, 50);` |
|---|---|---|---|
| 1 | 1000 | 1100 | 1100 |
| 2 | 2000 | 2200 | 3300 |
| 3 | 3000 | 3300 | 3300 |

Para a linha 2, $2200 + 2200 \cdot 50/100 = 3300$. A coluna é `REAL`, um tipo de ponto flutuante que guarda
cerca de seis algarismos significativos, então esses valores aparecem como números inteiros.

## Triggers

Uma trigger liga uma função a uma tabela e aos eventos que a disparam:

```sql
CREATE TRIGGER salary_tax
BEFORE INSERT ON data
FOR EACH ROW EXECUTE PROCEDURE update_n_10();
```

- `BEFORE` roda a função antes de a linha ser gravada; `AFTER`, depois que ela foi gravada.
- `INSERT`, `UPDATE` e `DELETE`, unidos por `OR`, são os eventos.
- `FOR EACH ROW` roda a função uma vez por linha que o comando toca; `FOR EACH STATEMENT` a roda uma vez
  por comando.
- `EXECUTE PROCEDURE` é a grafia antiga de `EXECUTE FUNCTION`, que o PostgreSQL 11 introduziu; as duas são
  aceitas.

Uma função de trigger não recebe argumentos e é declarada `RETURNS TRIGGER`. Dentro dela, `NEW` é a linha
sendo inserida ou a versão nova de uma linha alterada, `OLD` é a linha sendo removida ou a versão antiga de
uma linha alterada, e `TG_OP` guarda o nome do evento: `'INSERT'`, `'UPDATE'` ou `'DELETE'`.

### Como funciona

Para cada linha de um `INSERT` numa tabela com uma trigger `BEFORE ... FOR EACH ROW`:

1. O PostgreSQL monta a linha nova com os valores do comando.
2. Chama a função da trigger com essa linha como `NEW`.
3. Se a função devolver `NULL`, a linha é descartada: nada é gravado e o comando segue adiante.
4. Senão, grava a linha que a função devolveu, com qualquer mudança que a função fez nela, e confere as
   restrições da tabela.
5. Depois roda as triggers `AFTER`, cujo valor de retorno é ignorado.

Num `DELETE`, a função tem de devolver uma linha que não seja `NULL`, por convenção `OLD`, para a remoção
seguir.

### Exemplo resolvido: uma trigger que altera a linha nova

A `update_n_10()` altera o salário de `NEW` e o devolve:

```sql
CREATE FUNCTION update_n_10()
RETURNS TRIGGER AS $$
BEGIN
    NEW.salary = NEW.salary * 1.1;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
```

`INSERT INTO data VALUES (4, 4000);` monta a linha (4, 4000), a trigger a transforma em (4, 4400), e
(4, 4400) é a linha guardada. O comando nunca disse 4400.

### Exemplo resolvido: uma trigger que audita

A [audit_trig()](../triggers/functions/audit-trigger/trigger_func.sql) roda antes de cada inserção,
alteração e remoção em `employee` e grava uma linha em `audit`, com um código para o evento e a data:

| `TG_OP` | linha gravada em `audit` | evento | a função devolve |
|---|---|---|---|
| `'INSERT'` | `NEW` | 1 | `NEW` |
| `'UPDATE'` | `NEW` | 2 | `NEW` |
| `'DELETE'` | `OLD` | 3 | `OLD` |

O teste insere a Iara com um salário de 4000, aumenta-o para 4400 e a remove. `audit` fica então com três
linhas para o empregado 9: (4000, evento 1), (4400, evento 2) e (4400, evento 3). A remoção grava `OLD`, já
que uma linha removida não tem versão nova.

### Exemplo resolvido: uma trigger que recusa uma linha

A `transaction()`, no segundo exercício das [anotações](../triggers/trigger_exercises.txt), roda antes de
cada reserva:

```mermaid
flowchart TD
    A[INSERT INTO bookings] --> B[lê e trava a linha do voo de NEW]
    B --> C{assentos livres >= passageiros?}
    C -- sim --> D[desconta os assentos e soma 50 ao preço]
    D --> E[RETURN NEW: a reserva é gravada]
    C -- não --> F[RETURN NULL: a reserva é descartada]
```

O voo 1 tem 10 assentos livres e um preço de 1090; o voo 2 tem 3 assentos e um preço de 10090. Uma reserva
de 5 passageiros no voo 1 passa pela conferência, deixa 5 assentos e um preço de 1140, e é gravada. Uma
reserva de 5 no voo 2 não passa: a função devolve `NULL`, o psql informa `INSERT 0 0`, e nem o voo nem
`bookings` mudam.

### Duas reservas ao mesmo tempo

A `transaction()` lê os assentos livres e depois os altera. Sem uma trava, duas sessões que reservam os
três últimos assentos do voo 2 ao mesmo tempo podem ler 3 antes de qualquer uma descontá-los, e o voo
termina com -3:

```mermaid
sequenceDiagram
    participant A as sessão A
    participant DB as available_flights
    participant B as sessão B
    A->>DB: lê o voo 2: 3 assentos
    B->>DB: lê o voo 2: 3 assentos
    A->>DB: desconta 3 assentos (linha travada até A confirmar)
    B->>DB: desconta 3 assentos: espera por A
    A->>DB: confirma, 0 assentos
    B->>DB: desconta 3 assentos: -3
```

A `transaction()` lê com `SELECT * INTO r FROM available_flights WHERE num_flight = NEW.num_flight FOR
UPDATE;`, que trava a linha ao lê-la, então a segunda sessão espera na sua leitura, depois vê 0 assentos e
a sua reserva é recusada. O teste `flights-concurrent` reserva os três últimos assentos a partir de duas
sessões ao mesmo tempo, e o voo 2 termina com 0 assentos e uma reserva.

## Erros comuns

- **Uma função de trigger sem `RETURN`.** O PostgreSQL interrompe o comando com "control reached end of
  trigger procedure without RETURN".
- **Alterar `NEW` numa trigger `AFTER`.** A linha já está gravada, então a mudança se perde: uma versão
  `AFTER INSERT` da `update_n_10()` deixa 4000 na tabela.
- **`SELECT ... INTO` sem `WHERE`.** Lê a primeira linha que a tabela devolver, e não aquela de que a
  trigger trata.
- **Uma palavra reservada como nome.** `CREATE TABLE order (...)` é um erro de sintaxe; o esquema chama a
  tabela de `purchase_order`.
- **Dinheiro em `REAL`.** Um tipo de ponto flutuante guarda a fração binária mais próxima; `NUMERIC(10, 2)`
  mantém os centavos exatos, como o `DECIMAL(10, 2)` faz com os salários de `employee`.
- **Ler e depois alterar sem uma trava.** Duas sessões podem ler o mesmo valor. `FOR UPDATE` na leitura
  impede isso, e também um único `UPDATE` cujo `WHERE` confere os assentos, seguido de
  `IF NOT FOUND THEN RETURN NULL;`.

## Confira

1. O que o PostgreSQL responde a um pedido cujo `address_id` não está em `address`, e qual restrição o erro
   cita?
2. Por que o teste espera 4400 para a linha de `data` inserida com 4000?
3. Num `DELETE`, `NEW` é `NULL`. O que acontece com uma remoção em `employee` se a `audit_trig()` devolver
   `NEW` no seu ramo de `'DELETE'`?
4. Depois de `./run databases/triggers run`, reserve 10 assentos no voo 1 no psql. O que `available_flights`
   e `bookings` mostram, e por quê?
5. Recrie a `salary_tax` como `AFTER INSERT`, insira uma linha com salário de 1000 e leia-a de volta. Qual
   salário fica guardado?

## Referências

Os ISBNs e onde cada entrada foi conferida estão nas
[referências de bancos de dados](../../docs/references/databases.md).

- ELMASRI, R.; NAVATHE, S. B. Sistemas de banco de dados. 4. ed. Pearson Addison Wesley, 2005. Para o
  modelo relacional, as chaves, o SQL e as triggers.
- HEUSER, C. A. Projeto de banco de dados. 6. ed. Bookman, 2009. Para o projeto de um esquema, num livro
  escrito em português.
- SILBERSCHATZ, A.; KORTH, H. F.; SUDARSHAN, S. Sistema de banco de dados. 5. ed. Elsevier, 2006. Para o
  SQL, as restrições de integridade, as triggers e o controle de concorrência.
- RAMAKRISHNAN, R.; GEHRKE, J. Sistemas de gerenciamento de banco de dados. 3. ed. McGraw-Hill, 2008. Para
  as transações e os bloqueios.
- THE POSTGRESQL GLOBAL DEVELOPMENT GROUP. PostgreSQL 17 Documentation. As páginas de restrições, PL/pgSQL,
  funções de trigger, `CREATE TRIGGER` e a cláusula de bloqueio do `SELECT`, do PostgreSQL 17.12.
