[English](graph-databases.md) · **Português**

# Bancos de grafos

Um banco de grafos guarda nós e relacionamentos onde um relacional guarda linhas, e as consultas dele descrevem um pedaço do
grafo a procurar. Este texto mostra como uma consulta dessas se lê e roda, quais perguntas sobre caminhos o banco responde
sozinho, e o que fazer com as que ele não responde.

**Antes de ler:** [Grafos](../../algorithms-and-data-structures/notes/graphs.pt-BR.md), pelas representações e pela busca em
largura, e o que são uma tabela e uma junção.
**Neste repositório:** os [algoritmos de grafos no Neo4j](../graph-database/README.pt-BR.md), cujas consultas são os exemplos
daqui. Os grafos são os de exemplo de
[shortest-paths](../../algorithms-and-data-structures/graphs/shortest-paths/README.pt-BR.md#os-grafos-de-exemplo).

$V$ é o número de vértices e $E$ o de arestas.

## O grafo de propriedades

Um **grafo de propriedades** tem **nós** e **relacionamentos**. Um nó tem quantos **rótulos** se quiser, que dizem o que ele
é. Um relacionamento tem um **tipo**, vai de um nó a outro, e pode ser um laço ou paralelo a outro. Os dois têm
**propriedades**, que são nomes com valores.

A volta do pão de uma vila, ou três das estradas dela, entre a padaria (Bakery), a praça (Square) e a ponte (Bridge):

```mermaid
graph LR
    Bakery((Bakery)) -- "EDGE, weight: 4" --> Square((Square))
    Bakery -- "EDGE, weight: 2" --> Bridge((Bridge))
    Bridge -- "EDGE, weight: 1" --> Square
```

Num banco relacional são duas tabelas:

| place | |
|---|---|
| name | chave primária |

| road | |
|---|---|
| u, v | chaves estrangeiras para `place` |
| minutes | |

Lá, seguir uma estrada é uma junção de `road` com ela mesma, e o banco acha as linhas seguintes pelos valores, com um índice
ou lendo a tabela. Num banco de grafos um relacionamento é guardado com as duas pontas, e um nó leva aos seus
relacionamentos, então seguir um deles não procura nada. O primeiro nó de um caminho ainda precisa ser achado, e isso pede um
índice ou um passeio pelos nós de um rótulo, como em qualquer banco.

O relacionamento sempre tem uma direção, e a consulta decide se ela importa. Estradas vão nos dois sentidos, então cada uma é
guardada uma vez e as consultas ignoram a seta.

## Uma consulta é um padrão

Em **Cypher**, a linguagem do Neo4j, uma consulta desenha em texto o que quer. Nós vão entre parênteses e relacionamentos
entre colchetes.

```cypher
MATCH (a:BreadRound {name: 'Bakery'})-[e:EDGE]-(b:BreadRound)
RETURN b.name, e.weight
```

`MATCH` acha todo jeito de pôr nós e relacionamentos do grafo no lugar de `a`, `e` e `b`, e cada jeito é uma linha. Com `-->`
no lugar de `--` só contam os relacionamentos que saem de `a`. As cláusulas vêm uma depois da outra: cada uma recebe as
linhas da anterior e entrega linhas à seguinte, e o `WITH` entre elas escolhe, ordena ou agrupa.

### Como funciona

O banco transforma a consulta num **plano**, uma árvore de operadores. Este acha a padaria com um índice no nome, e depois um
operador chamado `Expand` segue cada relacionamento da linha que recebe. `EXPLAIN` na frente de uma consulta mostra o plano
sem rodá-la.

### Um padrão de qualquer comprimento

Uma estrela depois de um relacionamento o repete: `-[:EDGE]-*` é um caminho de zero ou mais. Quantos caminhos existem depende
do que pode se repetir:

| Tipo de caminho | O que não se repete | Em Cypher |
|---|---|---|
| passeio (walk) | nada | `REPEATABLE ELEMENTS`, e só com um comprimento máximo |
| trilha (trail) | um relacionamento | o que o `MATCH` faz sem outras palavras |
| caminho acíclico | um nó | `ACYCLIC` |

Sem regra nenhuma, um grafo com um ciclo tem infinitos passeios, e uma consulta não terminaria nunca. A regra do Cypher é a
segunda. Ela torna toda resposta finita, e não a torna pequena: a volta do pão tem 8 vértices e 12 arestas, e da padaria à
caverna do dragão há 20 caminhos acíclicos e 138 trilhas.

## Caminhos com menos arestas

Pedir o mais curto desses caminhos não quer dizer listá-los. `ANY SHORTEST` na frente do padrão manda o banco buscar em
largura: primeiro o que está a um relacionamento, depois a dois, e assim por diante, e cada nó é alcançado pela primeira vez
por um caminho com o menor número de arestas.

```cypher
MATCH path = ANY SHORTEST (:BreadRound {name: 'Bakery'})-[:EDGE]-*(b:BreadRound)
RETURN b.name, length(path)
```

Quando as duas pontas são conhecidas, o Neo4j busca a partir das duas e para quando elas se encontram. Cada uma das buscas
vai até a metade da distância, o que poupa muito num grafo em que cada passo alcança muito mais nós que o anterior.

"Shortest" fala do número de relacionamentos e de mais nada. `ANY` diz que um caminho basta quando há vários, e qual deles
vem não é definido; `ALL SHORTEST` traz todos.

### O mesmo em SQL

Uma consulta recursiva no PostgreSQL também faz isso, quando se diz a ela como seguir e quando parar:

```sql
WITH RECURSIVE
  both_ways AS (
    SELECT u, v FROM road
    UNION SELECT v, u FROM road
  ),
  reached (place, roads) AS (
    SELECT 'Bakery', 0
    UNION
    SELECT both_ways.v, reached.roads + 1
    FROM reached JOIN both_ways ON both_ways.u = reached.place
    WHERE reached.roads < 7
  )
SELECT place, min(roads) AS roads
FROM reached
GROUP BY place
ORDER BY roads, place;
```

Nas doze estradas da volta do pão ela dá os mesmos números. Mas continua a dar voltas nos ciclos até o limite de 7, porque um
lugar alcançado de novo com outro número de estradas é uma linha nova. A busca em largura vai a cada lugar uma vez.

## Caminhos de menor custo

Da padaria à praça o menor número de arestas é 1, uma estrada de 4 minutos, e pela ponte são 2 arestas e 3 minutos. Uma busca
em largura não acha isso, porque fixa um nó na primeira vez que o vê. O Cypher não tem busca pela soma de uma propriedade, e
há dois jeitos de escrever uma.

**Tentar todos os caminhos.** Liste os caminhos acíclicos, some os pesos de cada um e fique com a menor soma. É uma consulta
curta, e o número de caminhos cresce tão depressa que ela não serve além de grafos pequenos.

**Trabalhar em rodadas**, como o
[algoritmo de Bellman-Ford](../../algorithms-and-data-structures/notes/shortest-paths.pt-BR.md#algoritmo-de-bellman-ford).
Cada vértice tem um custo, que começa em 0 no primeiro e falta nos outros.

### Como funciona

```text
custo[início] = 0, e o início mudou
para rodada = 1 até V:
    para cada aresta u -> v em que u mudou na rodada anterior:
        ofereça custo[u] + peso a v
    cada v aceita a menor oferta, se ela for menor que o custo que ele tem, e mudou
o que mudou na rodada V está depois de um ciclo negativo, com tudo o que alcança
```

Numa rodada, todas as ofertas são reunidas antes de algum custo ser escrito. Então depois da rodada $r$ cada custo é no
máximo o do passeio mais barato com até $r$ arestas. Um caminho mais barato sem ciclo negativo tem no máximo $V - 1$ arestas,
e nada mais muda na rodada $V$.

### Exemplo resolvido

As tarefas de um mago (Wizard), a partir da fazenda (Farm). Os números são moedas, e o mercado (Market) devolve 4 a um mago.
Há ainda o palácio (Palace) e a estalagem (Inn).

```mermaid
graph LR
    Farm -- 2 --> Market
    Farm -- 5 --> Wizard
    Wizard -- "-4" --> Market
    Market -- 3 --> Palace
    Market -- 6 --> Inn
    Palace -- 1 --> Inn
    Palace -- 1 --> Farm
```

| Rodada | Quem mudou antes | Menores ofertas | O que baixa |
|---|---|---|---|
| 1 | Farm | Market 2, Wizard 5 | os dois |
| 2 | Market, Wizard | Market 1, Palace 5, Inn 8 | os três |
| 3 | Market, Palace, Inn | Palace 4, Inn 6, Farm 6 | Palace, Inn |
| 4 | Palace, Inn | Inn 5, Farm 5 | Inn |
| 5 | Inn | nenhuma | nada |

São 5 vértices e a rodada 5 não muda nada, então não há ciclo negativo. A estalagem custa 5, por Farm, Wizard, Market, Palace
e Inn. O caminho com menos arestas passa só pelo mercado e custa 8.

### No código

[cheapest-by-rounds.cypher](../graph-database/queries/cheapest-by-rounds.cypher) é isso num só comando.
`UNWIND range(1, vertices)` faz uma linha para cada rodada, e uma subconsulta com `CALL` roda uma vez para cada linha e vê o
que as anteriores escreveram. Uma consulta em Cypher não tem variável que um laço possa mudar, então os custos são escritos
nos nós e removidos no fim.

## Componentes

Dois vértices estão no mesmo **componente conexo** quando um caminho os liga, sem olhar as direções. Num programa, uma busca
a partir de qualquer vértice marca um componente inteiro, e a busca seguinte começa num vértice sem marca.

Uma consulta descreve uma resposta para cada vértice, e não tem marcas. O que ela consegue dizer é: *o componente de um
vértice é o primeiro vértice, em alguma ordem, que ele alcança*. Todos os vértices de um componente alcançam os mesmos, então
escolhem o mesmo.

```cypher
MATCH (v:BreadRound)
CALL (v) {
  MATCH ANY (v)-[:EDGE]-*(w:BreadRound)
  RETURN min(w.number) AS first
}
WITH first, collect(v.name) AS vertices
ORDER BY first
RETURN vertices
```

Ela está certa e é fácil de ler, e busca a partir de todo vértice. Num componente com $n$ vértices e $m$ arestas são $n$
buscas de $O(n + m)$ cada, no lugar de uma.

## Centralidade

Uma **centralidade** é um número que diz quão importante é o lugar de um vértice no grafo. Contar as arestas dele é a mais
simples, e só olha os vizinhos. A **proximidade** olha a que distância estão todos. A harmônica soma, para cada outro
vértice, 1 dividido pelo número de arestas do caminho mínimo:

$$
H(v) = \sum_{w \neq v} \frac{1}{d(w, v)}
$$

Um vértice que não alcança $v$ está infinitamente longe e não soma nada. É o que faz essa soma funcionar num grafo com vários
componentes, onde a proximidade clássica, o inverso da soma das distâncias, tem um infinito na soma.

### Exemplo resolvido

Na volta do pão inteira, a praça tem 4 lugares a uma estrada (a padaria, a ponte, o moinho e o castelo) e 2 lugares a duas (o
pântano e a caverna do dragão). O farol não tem estrada:

$$
H(\text{Square}) = 4 \cdot 1 + 2 \cdot \frac{1}{2} = 5
$$

O moinho tem 3 lugares a uma estrada (a praça, a ponte e o pântano) e 3 a duas (a padaria, o castelo e a caverna), que é
$3 + 1{,}5 = 4{,}5$. O castelo tem 4 arestas e o moinho 3, mas duas estradas do castelo vão à praça, então ele está tão perto
de todos quanto o moinho.

## Achar e conferir

Algumas perguntas são difíceis de responder numa consulta e fáceis de conferir numa. Uma coloração está certa quando o padrão
"uma aresta com a mesma cor nas duas pontas" não casa com nada. Um fluxo é o máximo quando nenhum caminho vai da origem ao
destino por arestas com espaço sobrando, ou contra arestas cujo fluxo pode ser devolvido
([Fluxo máximo](../../algorithms-and-data-structures/notes/maximum-flow.pt-BR.md#o-grafo-residual)). Isso é um padrão com uma
condição em cada passo, e a busca em largura do banco o procura.

Assim um programa e um banco podem dividir o trabalho: o programa acha uma resposta, e o banco, que tem os dados, diz se ela
é uma.

## Quanto custa cada uma

| Pergunta | Consulta | Custo da consulta | Um algoritmo para ela |
|---|---|---|---|
| menos arestas a partir de um vértice | `ANY SHORTEST` | $O(V + E)$, uma busca em largura | o mesmo |
| menor custo a partir de um vértice | rodadas | $O(V^2 + V E)$ | Dijkstra, $O((V + E) \log V)$, ou Bellman-Ford, $O(V E)$ |
| menor custo a partir de um vértice | todos os caminhos | exponencial ou pior | |
| componentes | uma busca a partir de cada vértice | $O(V (V + E))$ | uma busca, $O(V + E)$ |
| proximidade de todos os vértices | uma busca a partir de cada vértice | $O(V (V + E))$ | o mesmo |

O Neo4j tem uma biblioteca para o que está na última coluna, a Graph Data Science, que copia o grafo para a memória e roda os
algoritmos lá. Ela é instalada à parte do banco.

Um banco de grafos é uma boa escolha quando as perguntas seguem relacionamentos, sem comprimento conhecido, a partir de
poucos nós conhecidos: quem recomendou quem, o que depende desta peça, como estes dois estão ligados. Para somas sobre
tabelas inteiras um banco relacional vai bem, e para um algoritmo sobre o grafo inteiro, um programa ou uma biblioteca.

## Erros comuns

- **Ler `SHORTEST` como mais barato.** Ele conta relacionamentos. Uma propriedade nunca muda a resposta.
- **Confiar no caminho e não no comprimento.** De vários caminhos mínimos, qualquer um pode vir, e outro na execução
  seguinte.
- **Filtrar depois da busca.** Um `WHERE` depois do padrão de um caminho mínimo joga fora o caminho achado, e não procura
  outro que passe. Uma condição sobre cada passo tem de estar dentro do padrão.
- **Um caminho de qualquer comprimento sem `SHORTEST`.** `-[:EDGE]-*` lista todas as trilhas. Num grafo com muitos ciclos, a
  consulta não volta.
- **Guardar duas vezes uma aresta não direcionada.** Com um relacionamento em cada direção e um padrão sem setas, cada aresta
  é achada duas vezes, e uma consulta que conta dá errado.
- **Esquecer o rótulo.** `MATCH (v)` passa por todos os nós do banco, de todos os grafos que estão nele.

## Confira o que entendeu

1. Calcule à mão a proximidade harmônica da padaria, e compare com `run closeness`.
2. Que custos do exemplo resolvido mudam numa rodada em que ainda não são os finais? Por que isso não atrapalha?
3. Mude a consulta dos componentes para que um vértice escolha o último que alcança. Os componentes são os mesmos? E se as
   arestas mantivessem as direções?
4. Escreva um padrão para as estradas da volta do pão que levam menos de 5 minutos cada, e ache que lugares a padaria ainda
   alcança.
5. Carregue o mercado dos goblins e peça o caminho de Purse a Crown. Que rodada da consulta descobre que não há menor custo,
   e quantos vértices tem o grafo?

## Referências

- NEO4J. Cypher Manual. Padrões, caminhos mínimos, os operadores dos planos e as subconsultas `CALL`.
- FRANCIS, N. et al. Cypher: an evolving query language for property graphs. Proceedings of the 2018 International Conference on Management of Data, 1433-1445, 2018. O grafo de propriedades e o significado formal de uma consulta.
- ANGLES, R. et al. Foundations of modern query languages for graph databases. ACM Computing Surveys, 50(5), 2017. Padrões e caminhos em várias linguagens para grafos.
- BOLDI, P.; VIGNA, S. Axioms for centrality. Internet Mathematics, 10(3-4), 222-262, 2014. Várias centralidades comparadas, e as razões para a harmônica.

O DOI de cada um está nas [referências da área](../../docs/references/databases.md).
