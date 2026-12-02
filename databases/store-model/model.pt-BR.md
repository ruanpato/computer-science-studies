[English](model.md) · **Português**

# O modelo da loja virtual

O que as quatro tabelas de [create_schema.sql](../store-schema/create_schema.sql) dizem, desenhado como um modelo
entidade-relacionamento, e a que distância cada uma está das formas normais. O que é uma forma normal, e como conferir uma à
mão, está em [entidades, relacionamentos e formas normais](../notes/entities-and-normal-forms.pt-BR.md). O programa
desta pasta confere os diagramas, as dependências e as tabelas abaixo com o PostgreSQL: veja o [README](README.pt-BR.md).

## 1. Entidades, atributos e identificadores

| Entidade | Uma delas é | Identificador | Outros atributos que identificam uma |
|---|---|---|---|
| `customer` | uma pessoa com uma conta na loja | `customer_code`, um número que o banco dá | `cpf` e `email`, como se supõe na seção 4 |
| `product` | algo que a loja vende numa cor | `product_code`, escolhido pela loja | `name`, `brand` e `color` juntos |
| `address` | um lugar onde um pedido pode ser entregue | `address_id`, um número que o banco dá | `postal_code`, `street` e `number` juntos; `street`, `number`, `city` e `state` juntos |
| `purchase_order` | uma compra de um produto | `order_id`, um número que o banco dá | nenhum: o mesmo cliente pode comprar a mesma coisa duas vezes no mesmo dia |

`name` não é um identificador do cliente, e também não é um do produto: duas pessoas, ou duas marcas, podem usar o
mesmo.

## 2. Relacionamentos e o diagrama

Um pedido amarra os outros três. Cada relacionamento é lido nos dois sentidos:

| Relacionamento | De um para os pedidos | Do pedido para o um |
|---|---|---|
| um cliente faz pedidos | nenhum ou muitos: uma conta pode ainda não ter pedido nada | exatamente um |
| um produto está em pedidos | nenhum ou muitos: ninguém o comprou ainda | exatamente um |
| um endereço recebe pedidos | nenhum ou muitos | exatamente um |

```mermaid
erDiagram
    customer ||--o{ purchase_order : "faz"
    product ||--o{ purchase_order : "está em"
    address ||--o{ purchase_order : "recebe"
    customer {
        SERIAL customer_code PK
        VARCHAR(50) name
        VARCHAR(30) email UK
        VARCHAR(30) password
        BIGINT cpf UK
    }
    product {
        INTEGER product_code PK
        VARCHAR(100) name
        VARCHAR(400) description
        VARCHAR(15) color
        INTEGER stock
        VARCHAR(10) weight
        VARCHAR(15) category
        REAL price
        VARCHAR(20) brand
        CHAR(1) promotion
        VARCHAR(40) img_list
        VARCHAR(40) img_promo
    }
    address {
        SERIAL address_id PK
        INTEGER postal_code
        VARCHAR(50) street
        VARCHAR(5) number
        VARCHAR(20) city
        VARCHAR(20) state
    }
    purchase_order {
        SERIAL order_id PK
        DATE purchase_date
        DATE delivery_date
        REAL final_value
    }
```

Nessa notação, o símbolo ao lado de uma entidade diz quantas dela há: `||` é exatamente uma, e `o{` é nenhuma ou muitas.
`PK` marca o identificador, e `UK` outro atributo que sozinho identifica uma linha. O diagrama é conceitual: não tem chaves
estrangeiras, porque as linhas já dizem o que pertence a quê.

## 3. Do modelo às tabelas

Duas regras bastam aqui:

1. **Uma entidade vira uma tabela.** Os atributos são as colunas, e o identificador é a chave primária.
2. **Um relacionamento entre um e muitos vira uma chave estrangeira na tabela dos muitos.** O identificador do um é copiado
   para lá, e não pode ficar vazio, porque cada pedido tem exatamente um cliente, um produto e um endereço.

A segunda regra dá a `purchase_order` as colunas `customer_code`, `product_code` e `address_id`, e as suas chaves
estrangeiras. O comando `diagram` aplica as regras ao diagrama e compara o resultado com o que o PostgreSQL tem depois de
carregar o esquema:

| | O modelo, mapeado | O esquema |
|---|---|---|
| Tabelas, colunas e tipos | 4 tabelas, 30 colunas | o mesmo |
| Chaves primárias | `customer_code`, `product_code`, `address_id`, `order_id` | o mesmo |
| Chaves estrangeiras | 3, e nenhuma pode ficar vazia | o mesmo |
| `cpf` e `email` de um cliente são únicos | sim | não declarado: duas contas podem ter o mesmo CPF |

Duas coisas não podem ser lidas nas tabelas, e o modelo também não as tem:

- **Um endereço não tem dono.** Um cliente só está ligado a um endereço por um pedido que foi enviado para lá.
- **Um pedido tem um produto e nenhuma quantidade.** Um pedido com vários produtos seria um relacionamento entre muitos e
  muitos, que uma terceira regra mapeia para uma tabela própria, com os identificadores dos dois lados como chave. O
  `anomalies` mostra essa tabela, `order_item`.

## 4. Dependências funcionais

`{postal_code}` determina `{city, state}` quando duas linhas com o mesmo CEP têm sempre a mesma cidade e o mesmo estado. É uma
afirmação sobre o que os dados significam, para todas as linhas que a tabela possa ter um dia. Dois tipos dela são
usados aqui:

- uma **chave** está declarada no esquema. O PostgreSQL recusa linhas contra ela;
- uma **suposição** é como este documento lê os nomes das colunas. O esquema não a diz, e nada recusa linhas contra ela. Quem
  conhece a loja poderia dizer que uma delas está errada, e as formas normais mudariam junto.

| Tabela | Dependência | De onde vem |
|---|---|---|
| `customer` | `{customer_code} -> {name, email, password, cpf}` | chave |
| | `{cpf} -> {customer_code}` | suposição: um CPF é de uma pessoa, e uma pessoa tem uma conta |
| | `{email} -> {customer_code}` | suposição: uma pessoa entra na loja com o e-mail |
| `product` | `{product_code} -> {name, description, color, stock, weight, category, price, brand, promotion, img_list, img_promo}` | chave |
| | `{name, brand} -> {description, weight, category}` | suposição: um modelo é o seu nome dentro da marca, e as suas cores só diferem na cor |
| | `{name, color, brand} -> {product_code}` | suposição: cada cor de um modelo tem um código |
| `address` | `{address_id} -> {postal_code, street, number, city, state}` | chave |
| | `{postal_code} -> {city, state}` | suposição: um CEP é de uma cidade |
| | `{street, number, city, state} -> {postal_code}` | suposição: uma cidade não tem duas ruas com o mesmo nome, e um prédio tem um CEP |
| | `{postal_code, street, number} -> {address_id}` | suposição: um endereço é cadastrado uma vez, e os seus pedidos o dividem |
| `purchase_order` | `{order_id} -> {delivery_date, purchase_date, final_value, customer_code, product_code, address_id}` | chave |

Estas podem parecer verdade, e não são. As razões também são uma leitura dos dados:

| Tabela | Não é uma dependência | Porque |
|---|---|---|
| `customer` | `{name} -> {cpf}` | duas pessoas podem ter o mesmo nome |
| | `{password} -> {customer_code}` | duas pessoas podem escolher a mesma senha |
| `product` | `{name} -> {brand}` | outra marca pode usar o mesmo nome |
| | `{brand} -> {category}` | uma marca pode vender meias e cachorros-robô |
| | `{name, brand} -> {price}` | uma cor pode custar mais que outra |
| | `{img_list} -> {product_code}` | dois produtos podem dividir uma imagem |
| `address` | `{city} -> {state}` | dois estados podem ter uma cidade com o mesmo nome |
| | `{postal_code} -> {street}` | uma cidade pequena tem um CEP para todas as ruas |
| | `{street, city, state} -> {postal_code}` | uma avenida comprida tem vários CEPs |
| `purchase_order` | `{product_code} -> {final_value}` | o preço muda, e o pedido guarda o que foi pago |
| | `{customer_code} -> {address_id}` | um cliente pode mandar um presente |
| | `{purchase_date} -> {delivery_date}` | a entrega depende de para onde vai |
| | `{delivery_date, purchase_date, final_value, customer_code, product_code, address_id} -> {order_id}` | um cliente pode pedir a mesma coisa duas vezes no mesmo dia |

### O que as linhas podem dizer

Uma consulta acha os grupos de linhas que são iguais à esquerda e não à direita:

```sql
SELECT postal_code
FROM address
GROUP BY postal_code
HAVING COUNT(DISTINCT (city, state)) > 1;
```

Um grupo basta para **refutar** uma dependência. Uma resposta vazia **não demonstra nada**: diz que estas linhas não a contradizem, e
a próxima pode contradizer. As [linhas de exemplo](sql/sample_data.sql) não contradizem nenhuma dependência da primeira tabela, e
têm duas linhas contra cada uma da segunda. Elas também têm dependências por acaso. Nelas o nome de um produto determina a
categoria, como outros 41 pares de colunas de `product`, porque seis produtos são poucos. Nenhum desses foi tomado como
dependência.

## 5. As formas normais, tabela por tabela

Sob as dependências da seção 4:

| Tabela | 1FN | 2FN | 3FN | FNBC |
|---|---|---|---|---|
| `customer` | sim | sim | sim | sim |
| `product` | sim | não | não | não |
| `address` | sim | sim | sim | não |
| `purchase_order` | sim | sim | sim | sim |

Sem as suposições, com a chave primária como única dependência de cada tabela, as quatro estão na FNBC (a forma normal de
Boyce-Codd, que o programa chama de BCNF). Uma forma normal não é uma propriedade do `CREATE TABLE`: depende do que as colunas
significam.

### Primeira forma normal

Toda coluna tem um tipo simples e guarda um valor, e toda tabela tem uma chave, então as quatro estão na 1FN. Três colunas chegam
perto da linha: `weight` é um texto como `450 g`, que guarda um número e uma unidade, e `img_list` e `img_promo` são duas imagens.
Cada um desses textos é usado inteiro, e as duas imagens têm usos diferentes e um número fixo de colunas, então nenhuma é uma
lista.

### `customer` e `purchase_order`: FNBC

`customer_code`, `cpf` e `email` são três chaves candidatas, e cada dependência tem uma delas à esquerda. `purchase_order` tem
uma dependência, e o lado esquerdo dela é a chave. Não há nada a dividir.

`final_value` parece uma cópia do preço do produto. É o preço no dia da compra, e o de `product` muda, então o pedido precisa do
seu.

### `product`: não está na 2FN

As chaves candidatas são `product_code` e `name`, `color` e `brand` juntos. Dois desses três bastam para saber a descrição, o peso e
a categoria, que não estão em nenhuma chave: uma dependência de uma parte de uma chave, que a 2FN não permite. O guarda-chuva que
vem em preto e em amarelo tem a descrição escrita duas vezes, e uma mudança numa linha deixa a outra para trás.

Quem olha só para a chave primária, `product_code`, vê outro caminho para o mesmo lugar: o código determina o nome e a marca, que
determinam a descrição. É uma dependência transitiva, e a tabela pararia na 2FN. As definições usadas aqui olham para todas as
chaves candidatas. A divisão é a mesma.

```text
product (product_code, name, description, color, stock, weight, category, price, brand, promotion, img_list, img_promo)
    dividida em name, brand
product_model (name, brand, description, weight, category)
product       (product_code, name, brand, color, stock, price, promotion, img_list, img_promo)
```

Agora cada parte só tem chaves à esquerda das suas dependências: as duas estão na FNBC. `name` e `brand` continuam em `product`,
como uma chave estrangeira para o modelo.

### `address`: na 3FN, e não na FNBC

Esta tem três chaves candidatas: `address_id`; `postal_code`, `street` e `number`; e `street`, `number`, `city` e `state`. Toda coluna
está numa delas. `postal_code` determina a cidade e o estado, e não é uma chave. A 3FN permite isso, porque a cidade e o estado são
parte de uma chave. A FNBC não permite, e a repetição está lá: o estado de Mudville é escrito uma vez para cada endereço da
cidade.

```text
address (address_id, postal_code, street, number, city, state)
    dividida em postal_code
place   (postal_code, city, state)
address (address_id, postal_code, street, number)
```

A divisão tem um preço. `{street, number, city, state} -> {postal_code}` tem agora o lado esquerdo em duas tabelas, e nenhuma chave
consegue impô-la. O mesmo prédio pode ser cadastrado com dois CEPs, e só uma consulta com uma junção vê isso.

Como a tabela tem um `address_id`, outra divisão mantém cada dependência dentro de uma tabela, com as três na FNBC:

```text
place    (postal_code, city, state)
address  (address_id, street, number, city, state)
coded_as (address_id, postal_code)
```

Ela escreve a cidade e o estado de novo em cada endereço, e nenhuma chave os mantém iguais aos do CEP. A repetição passou de uma
tabela para duas, onde a FNBC, que olha para uma tabela de cada vez, não a vê.

Então a escolha é entre problemas. O esquema como era, com `UNIQUE` em cada chave candidata, recusa um prédio com dois CEPs e aceita
um CEP em duas cidades. O decomposto é o contrário. Uma loja que compra uma tabela de CEPs quer o segundo, e uma em que os endereços
são digitados à mão pode querer o primeiro.

## 6. As tabelas decompostas

[normalised_schema.sql](sql/normalised_schema.sql) tem o resultado, com os mesmos nomes e tipos, e cada chave candidata declarada
como `PRIMARY KEY` ou `UNIQUE`:

```mermaid
erDiagram
    product_model ||--o{ product : "vem em"
    place ||--o{ address : "tem"
    customer ||--o{ purchase_order : "faz"
    product ||--o{ purchase_order : "está em"
    address ||--o{ purchase_order : "recebe"
    customer {
        SERIAL customer_code PK
        VARCHAR(50) name
        VARCHAR(30) email UK
        VARCHAR(30) password
        BIGINT cpf UK
    }
    product_model {
        VARCHAR(100) name PK
        VARCHAR(20) brand PK
        VARCHAR(400) description
        VARCHAR(10) weight
        VARCHAR(15) category
    }
    product {
        INTEGER product_code PK
        VARCHAR(100) name FK
        VARCHAR(20) brand FK
        VARCHAR(15) color
        INTEGER stock
        REAL price
        CHAR(1) promotion
        VARCHAR(40) img_list
        VARCHAR(40) img_promo
    }
    place {
        INTEGER postal_code PK
        VARCHAR(20) city
        VARCHAR(20) state
    }
    address {
        SERIAL address_id PK
        INTEGER postal_code FK
        VARCHAR(50) street
        VARCHAR(5) number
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

Duas chaves de várias colunas não estão no diagrama, porque o Mermaid não tem uma marca para elas: `name`, `brand` e `color` de
`product`, e `postal_code`, `street` e `number` de `address`.

O comando `decompose` confere duas coisas em cada divisão:

- **Nenhuma linha se perde e nenhuma é inventada.** Em cada divisão as colunas em comum são uma chave de uma das partes, e isso basta
  para quaisquer linhas. As linhas de exemplo também são copiadas por [migrate.sql](sql/migrate.sql), juntadas de volta com SQL e
  comparadas com as originais.
- **Quais dependências ainda podem ser conferidas dentro de uma tabela.** Todas, menos aquela de `address`.
