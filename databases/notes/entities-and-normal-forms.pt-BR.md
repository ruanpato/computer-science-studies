[English](entities-and-normal-forms.md) · **Português**

# Entidades, relacionamentos e formas normais

Um modelo entidade-relacionamento diz do que trata um banco de dados: as coisas, o que se sabe de cada uma, e como elas se
ligam. As dependências funcionais dizem quais desses fatos determinam outros, e as formas normais as usam para achar um fato que
está escrito em mais de um lugar. Este texto vai do modelo às tabelas, e das tabelas a tabelas melhores.

**Antes de ler:** tabelas, chaves primárias e chaves estrangeiras, em
[DDL, triggers e PL/pgSQL](ddl-triggers-and-plpgsql.pt-BR.md).
**Neste repositório:** [o modelo da loja virtual](../store-model/model.pt-BR.md), onde tudo daqui é aplicado às quatro tabelas do
[esquema da loja](../store-schema/README.pt-BR.md), e o seu [programa](../store-model/README.pt-BR.md), que calcula os fechos, as
chaves, as formas e as divisões deste texto.

## Entidades e relacionamentos

Uma **entidade** é um tipo de coisa que o banco guarda: um cliente, um produto. Ela tem **atributos**, como um nome, e um
**identificador**: um ou mais atributos que são diferentes para cada uma. Um **relacionamento** liga entidades, como em *um cliente
faz um pedido*.

A **cardinalidade** de um relacionamento diz quantos de um lado vão com um do outro, com um mínimo e um máximo. Ela é
perguntada duas vezes, uma de cada lado:

- Quantos pedidos um cliente pode ter? Nenhum, ou qualquer número.
- Quantos clientes um pedido tem? Exatamente um.

```mermaid
erDiagram
    customer ||--o{ purchase_order : "faz"
```

O símbolo ao lado de uma entidade responde por ela. A marca que encosta na entidade é o máximo, e a outra é o mínimo: `||` é um e
pelo menos um, `o|` é um ou nenhum, `o{` é muitos ou nenhum, e `|{` é muitos e pelo menos um.

### Como funciona: do modelo às tabelas

| No modelo | Nas tabelas |
|---|---|
| uma entidade | uma tabela, com o identificador como chave primária |
| um relacionamento entre um e muitos | uma chave estrangeira na tabela dos muitos. É `NOT NULL` quando o um está sempre lá |
| um relacionamento entre um e um | uma chave estrangeira com `UNIQUE`, em qualquer das tabelas, ou uma tabela só para os dois |
| um relacionamento entre muitos e muitos | uma tabela própria, com uma chave estrangeira para cada lado. As duas juntas são a sua chave primária |
| um atributo com muitos valores | uma tabela própria, com o identificador e um valor em cada linha |

A chave estrangeira vai para o lado dos muitos porque uma coluna guarda um valor. Um pedido tem um cliente, então a linha dele tem
lugar para isso. Um cliente tem muitos pedidos, e nenhum número de colunas basta para eles.

### Exemplo resolvido

Cada pedido da loja tem um produto. Se um pedido pudesse ter vários, e um produto estar em vários pedidos, o relacionamento
seria entre muitos e muitos. Cada par vira uma linha:

```text
order_item (order_id, product_code)        o pedido 1 com os produtos 11 e 31:  (1, 11)  (1, 31)
```

Agora também há um lugar para o que pertence ao par e a nenhum dos lados, como a quantidade.

### No código

[`map_to_tables`](../store-model/store_model/catalog.py) aplica as duas primeiras regras ao diagrama de um arquivo Markdown, e
[`relationships_of`](../store-model/store_model/catalog.py) faz o caminho contrário: do `NOT NULL`, do `UNIQUE` e das chaves
estrangeiras do PostgreSQL às cardinalidades.

## Dependências funcionais

$X \to Y$ diz que duas linhas que são iguais nas colunas $X$ também são iguais nas colunas $Y$:

$$
t_1[X] = t_2[X] \implies t_1[Y] = t_2[Y]
$$

Isso é dito de toda linha que a tabela possa ter. Então vem do que os dados significam, e não das linhas que estão lá. As linhas
podem **refutar** uma dependência: duas cidades com o mesmo nome em estados diferentes bastam contra `city` $\to$ `state`. Elas não
podem **provar** uma. Numa tabela com uma linha só, toda dependência é verdade.

### Como funciona: o fecho

Algumas dependências seguem de outras. Se o CEP determina a cidade, e a cidade determinasse quem é o prefeito, o CEP determinaria quem é o
prefeito. O **fecho** $X^+$ é tudo o que $X$ determina:

```text
fecho(X, dependências)
    conhecido = X
    enquanto alguma dependência L -> R tem L dentro do conhecido, e R não
        conhecido = conhecido + R
    devolve conhecido
```

$X \to Y$ segue das dependências quando $Y$ está dentro de $X^+$. Uma **superchave** é um conjunto cujo fecho é a tabela inteira. Uma
**chave candidata** é uma superchave de que nenhuma coluna pode ser tirada. Uma das chaves candidatas é escolhida como chave
primária, e as outras são tão boas quanto ela. Uma coluna que está em alguma chave candidata é **prima**.

### Exemplo resolvido

As dependências de um endereço, que o [modelo](../store-model/model.pt-BR.md#4-dependências-funcionais) explica:

1. `address_id` $\to$ tudo;
2. `postal_code` $\to$ `city`, `state`;
3. `street`, `number`, `city`, `state` $\to$ `postal_code`;
4. `postal_code`, `street`, `number` $\to$ `address_id`.

{`street`, `number`, `city`, `state`} é uma chave?

| Passo | Dependência usada | Conhecido |
|---|---|---|
| início | | `street`, `number`, `city`, `state` |
| 1 | 3 | e `postal_code` |
| 2 | 4 | e `address_id`: a tabela inteira |

É uma superchave, e sem qualquer uma das quatro colunas não se sabe mais nada, então é uma chave candidata. E {`postal_code`,
`street`}? A dependência 2 acrescenta `city` e `state`, e depois nenhuma outra se aplica. Sem o número, não é chave.

### Custo

Cada volta do laço usa pelo menos uma dependência pela primeira vez, então com $n$ dependências o fecho leva no máximo $n$ voltas por
elas, $O(n^2)$ testes de "está dentro"; Beeri e Bernstein dão um algoritmo de tempo linear. Achar todas as chaves candidatas
experimenta os subconjuntos das colunas, e uma tabela de $m$ colunas tem $2^m$. `product` tem 12 colunas, e 4.096 fechos não tomam tempo
nenhum. Há tabelas com um número exponencial de chaves candidatas, então nenhum algoritmo lista todas depressa em todos os casos.

### No código

[`closure` e `candidate_keys`](../store-model/store_model/dependencies.py). Os testes comparam o fecho com a definição: um par de linhas é
descrito pelo conjunto de colunas em que ele é igual, então todo par que respeita as dependências pode ser experimentado.

## As formas normais

Um fato que está escrito em duas linhas pode ser mudado numa delas. As formas normais proíbem, um passo depois do outro, as
dependências que escrevem um fato mais de uma vez. Cada forma inclui as anteriores.

| Forma | A tabela não pode ter | Caso pequeno da loja |
|---|---|---|
| 1FN | uma coluna com uma lista ou uma tabela dentro | um pedido com o texto `'11, 31'` em `product_codes` |
| 2FN | uma coluna fora das chaves que depende de uma parte de uma chave candidata | a descrição de um produto, que depende do nome e da marca, e não da cor |
| 3FN | uma coluna fora das chaves que depende de algo que não é uma superchave | um pedido com o nome do cliente, que depende do código do cliente |
| FNBC | qualquer coisa que dependa de algo que não é uma superchave | a cidade de um endereço, que depende do CEP |

FNBC é a forma normal de Boyce-Codd, que o programa chama de BCNF. "Depende de" não conta os casos óbvios: uma coluna sempre determina
ela mesma.

### Primeira forma normal

Um pedido guarda os seus produtos num texto:

| `order_id` | `product_codes` |
|---|---|
| 1 | `11, 31` |
| 3 | `12, 112` |

Quem comprou o produto 11? `LIKE '%11%'` também acha o pedido 3, por causa do produto 112. Uma chave estrangeira não consegue olhar dentro
do texto, e pode nem haver um produto 112. Com uma linha para cada produto, a pergunta é `product_code = 11`, e a chave estrangeira
funciona.

### Segunda forma normal

Um produto da loja é um modelo numa cor. O nome e a marca dizem o modelo:

| `brand` | `name` | `color` | `description` | `price` |
|---|---|---|---|---|
| Nimbus & Sons | Drizzle Denier | black | Keeps the rain out and the in-laws in | 39.5 |
| Nimbus & Sons | Drizzle Denier | yellow | Keeps the rain out and the in-laws in | 44.5 |

A chave é `brand`, `name` e `color`. O preço precisa dos três. A descrição precisa de dois, e é escrita uma vez para cada cor. Em duas
tabelas, (`brand`, `name`, `description`) e (`brand`, `name`, `color`, `price`), ela é escrita uma vez.

Uma tabela em que toda chave candidata é uma coluna só está sempre na 2FN, porque uma chave assim não tem uma parte menor que determine
alguma coisa.

### Terceira forma normal

Um pedido que também guarda o e-mail do cliente:

| `order_id` | `customer_code` | `email` |
|---|---|---|
| 2 | 5 | saci@whirlwind |
| 3 | 5 | saci@whirlwind |

A chave tem uma coluna, então isso está na 2FN. O pedido determina o cliente, e o cliente determina o e-mail: o e-mail depende da chave
**através** de algo que não é uma chave. Três coisas dão errado, e se chamam **anomalias**:

- **de atualização**: Saci muda de e-mail, uma linha é mudada, e agora há dois;
- **de inserção**: um cliente que ainda não pediu nada não tem uma linha onde estar;
- **de remoção**: o último pedido de um cliente vai embora, e leva o e-mail junto.

### Forma normal de Boyce-Codd

A 3FN tem uma exceção: a coluna da direita pode ser prima. Num endereço, `postal_code` $\to$ `city` a usa. O CEP não é uma superchave, e
a cidade está na chave candidata {`street`, `number`, `city`, `state`}, então a tabela está na 3FN:

| `postal_code` | `street` | `number` | `city` | `state` |
|---|---|---|---|---|
| 2000 | Only Street | 7 | Mudville | Upper Nowhere |
| 2000 | The Other Street | 7 | Mudville | Upper Nowhere |

A repetição é a mesma de antes. A FNBC não tem exceção: o lado esquerdo de toda dependência é uma superchave.

### No código

[`violations`](../store-model/store_model/dependencies.py) acha a forma mais baixa que cada dependência quebra. Os testes a comparam com as
definições acima, escritas com todos os subconjuntos das colunas, em 400 conjuntos de dependências sorteados.

## Dividir uma tabela

### Como funciona

Pegue uma dependência $X \to Y$ que quebra uma forma, numa tabela $R$:

1. a primeira parte é $X^+$ dentro de $R$: $X$ e tudo o que ele determina;
2. a segunda parte é $R$ sem o que $X$ determina, e **com** $X$;
3. repita em cada parte, com as dependências que valem dentro dela.

Duas perguntas são feitas sobre uma divisão.

**A junção devolve as mesmas linhas?** Devolve, para quaisquer linhas, quando as colunas em comum são uma superchave de uma das partes:

$$
R_1 \cap R_2 \to R_1 \quad \text{ou} \quad R_1 \cap R_2 \to R_2
$$

Aqui as colunas em comum são $X$, e $X$ determina a primeira parte inteira. Então essa maneira de dividir é sempre **sem perda**.

**Toda dependência ainda pode ser conferida dentro de uma tabela?** Nem sempre. Uma tabela sempre pode ser dividida em partes na 3FN sem
perder nenhuma dependência. Com a FNBC, há tabelas em que isso é impossível.

### Exemplo resolvido

Uma divisão dos endereços na coluna errada, o estado:

| `postal_code` | `state` | | `state` | `city` |
|---|---|---|---|---|
| 1000 | Upper Nowhere | | Upper Nowhere | Port Yesterday |
| 2000 | Upper Nowhere | | Upper Nowhere | Mudville |

Havia dois fatos: 1000 é de Port Yesterday, e 2000 é de Mudville. A junção tem quatro linhas, e em duas delas cada CEP está na cidade do
outro. O estado não determina nem o CEP nem a cidade, então nada fazia essa divisão dar certo. Uma divisão errada não perde linhas. Ela
inventa algumas, e ninguém consegue distingui-las das verdadeiras.

Agora a certa, em `postal_code`, como no [modelo](../store-model/model.pt-BR.md#5-as-formas-normais-tabela-por-tabela): `place`
(`postal_code`, `city`, `state`) e `address` (`address_id`, `postal_code`, `street`, `number`). A coluna em comum é a chave de `place`,
então nenhuma linha é inventada. Mas a dependência 3, {`street`, `number`, `city`, `state`} $\to$ `postal_code`, tem o lado esquerdo em
duas tabelas. Nenhuma chave delas recusa um prédio com dois CEPs. A FNBC tirou uma repetição, e com ela uma regra que o banco
conseguia impor.

### Quando parar

Entre a 3FN e a FNBC há uma escolha entre o que o banco impõe e o que ele repete. Uma cópia também pode ser mantida de propósito, para
que uma consulta não precise de uma junção: isso é uma tabela **desnormalizada**, e alguém tem de manter as cópias iguais. O que parece
uma cópia pode não ser uma. O valor de um pedido é o que foi pago naquele dia, e o preço do produto é o que ele custa agora.

### No código

[`decompose`](../store-model/store_model/dependencies.py) divide, `lossless` é o *chase*, um teste geral para qualquer número de partes, e
`is_kept` diz se uma dependência ainda pode ser conferida. O comando `decompose` também copia linhas e as junta de volta no PostgreSQL.

## Erros comuns

- **Ler dependências nas linhas.** Com poucas linhas, muitas são verdade por acaso. Nos seis produtos de exemplo, o nome determina a
  categoria.
- **Olhar só para a chave primária.** Uma tabela com um número como chave primária não tem uma parte dela de que depender, e as outras chaves
  candidatas ainda têm.
- **Um número como chave primária, e mais nada.** `address_id` é diferente em cada linha, então o mesmo endereço pode estar lá dez vezes. A
  chave que significa alguma coisa precisa de `UNIQUE`.
- **Dividir sem manter o lado esquerdo nas duas partes.** A junção não tem em que se apoiar.
- **Tomar a FNBC como sempre melhor.** Confira qual dependência se perde.

## Confira

1. Na notação dos diagramas, o que `customer |o--o{ purchase_order` mudaria em `create_schema.sql`?
2. Calcule o fecho de {`postal_code`, `number`} num endereço. Quais colunas faltam?
3. Alguém decide que as cores de um produto custam sempre o mesmo. Qual dependência muda, e para onde vai o preço? Mude o
   [`dependencies.toml`](../store-model/dependencies.toml), e rode `decompose product`. Por que o `dependencies product` reclama?
4. `A, B → C` e `C → B`: quais são as chaves candidatas, e qual é a forma normal mais alta?
5. Uma tabela com duas colunas está sempre na FNBC. Por quê?

## Referências

Os ISBNs e os DOIs, e onde cada entrada foi conferida, estão nas
[referências de bancos de dados](../../docs/references/databases.md).

- HEUSER, C. A. Projeto de banco de dados. 6. ed. Bookman, 2009. Para o modelo entidade-relacionamento e as suas regras de mapeamento.
- ELMASRI, R.; NAVATHE, S. B. Sistemas de banco de dados. 4. ed. Pearson Addison Wesley, 2005. Para o mapeamento, e para as formas normais com
  todas as chaves candidatas.
- RAMAKRISHNAN, R.; GEHRKE, J. Sistemas de gerenciamento de banco de dados. 3. ed. McGraw-Hill, 2008. Para fechos, a FNBC, a 3FN e as
  propriedades de uma decomposição.
- CHEN, P. P. The entity-relationship model: toward a unified view of data. ACM Transactions on Database Systems, 1(1), 1976. Para o modelo como
  ele foi proposto.
- CODD, E. F. A relational model of data for large shared data banks. Communications of the ACM, 13(6), 1970. Para as relações, e para a primeira
  forma normal, que o artigo chama de forma normal.
- BEERI, C.; BERNSTEIN, P. A. Computational problems related to the design of normal form relational schemas. ACM Transactions on Database
  Systems, 4(1), 1979. Para o custo das perguntas sobre chaves e a FNBC.
- AHO, A. V.; BEERI, C.; ULLMAN, J. D. The theory of joins in relational databases. ACM Transactions on Database Systems, 4(3), 1979. Para o teste
  de que uma junção devolve as linhas.
