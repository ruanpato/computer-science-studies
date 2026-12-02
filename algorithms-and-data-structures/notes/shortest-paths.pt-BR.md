[English](shortest-paths.md) · **Português**

# Caminhos mínimos e ordenação topológica

Quando as arestas de um grafo têm pesos, como minutos, moedas ou quilômetros, a pergunta "como chego lá?" vira "qual é o
jeito mais barato de chegar lá?". Três algoritmos respondem, cada um com a sua condição sobre os pesos. A última parte
deste texto é sobre grafos sem ciclos, em que a pergunta é outra: em que ordem as coisas podem ser feitas?

**Antes de ler:** [Grafos](graphs.pt-BR.md), pelas representações e pelas duas buscas, e o heap binário de
[Filas e heaps](queues-and-heaps.pt-BR.md).
**Neste repositório:** [caminhos mínimos](../graphs/shortest-paths/README.pt-BR.md), cujos grafos de exemplo são os exemplos
daqui, e o [protocolo de roteamento](../../computer-networks/routing-protocol/README.pt-BR.md), em que os roteadores acham
caminhos mínimos conversando com os vizinhos.

$V$ é o número de vértices e $E$ o de arestas. $w(u, v)$ é o peso da aresta de $u$ para $v$.

## O caminho mínimo e o relaxamento

O **custo** de um caminho é a soma dos pesos das arestas dele, e $\delta(s, v)$ é o menor custo de um caminho de $s$ a $v$.
De um vértice a ele mesmo é 0, pelo caminho sem arestas, e não existe quando não há caminho. Um caminho com mais arestas
pode ser o mais barato.

Dois fatos sustentam tudo o que vem depois.

- **Um pedaço de um caminho mínimo é um caminho mínimo.** Se o jeito mais barato de ir de $s$ a $v$ passa por $u$, a primeira
  parte dele é um jeito mais barato de ir de $s$ a $u$; com um mais barato ainda, o todo também ficaria mais barato.
- **Sem ciclo negativo, $V - 1$ arestas bastam.** Um caminho com $V$ arestas ou mais passa duas vezes por um vértice. O ciclo
  no meio custa zero ou mais, e o caminho sem ele custa o mesmo ou menos.

Os algoritmos que partem de um vértice $s$ guardam um custo $d[v]$ para cada vértice, o do melhor caminho achado até ali, e a
aresta por onde esse caminho chega. No começo $d[s] = 0$ e os outros são infinitos. **Relaxar** uma aresta é perguntar se ela
ajuda:

```text
relaxa(u, v):
    se d[u] + w(u, v) < d[v]:
        d[v] = d[u] + w(u, v)
        anterior[v] = a aresta de u para v
```

$d[v]$ é sempre o custo de um caminho de verdade, então nunca fica abaixo de $\delta(s, v)$. O algoritmo de Dijkstra e o de
Bellman-Ford relaxam as mesmas arestas, e a diferença é a ordem. Para ler um caminho, siga `anterior` do fim dele até $s$, e
inverta o que leu.

## Algoritmo de Dijkstra

Se nenhum peso é negativo, o vértice com o menor $d$ entre os que não estão prontos também está pronto. Qualquer outro
caminho até ele teria de sair dos vértices prontos por um que já custa o mesmo ou mais, e dali em diante o custo não
diminui.

### Como funciona

```text
dijkstra(s):
    d[s] = 0; heap = {(0, s)}
    enquanto o heap não estiver vazio:
        (custo, u) = tire o menor do heap
        se u está pronto: siga para o próximo
        marque u como pronto
        para cada aresta de u para v:
            relaxa(u, v); se d[v] diminuiu, ponha (d[v], v) no heap
```

Um vértice cujo custo diminui duas vezes está duas vezes no heap. A entrada com o menor custo sai primeiro, e a outra é
pulada. Os livros costumam diminuir a entrada no lugar, o que pede um heap que saiba onde está cada vértice.

### Exemplo resolvido

A entrega de pão de `bread-round.graph`, a partir da padaria (Bakery). Todas as estradas têm mão dupla; uma segunda estrada
da praça (Square) ao castelo (Castle), de 9 minutos, e uma em volta da fonte não estão desenhadas, e nenhuma chega ao farol
(Lighthouse).

```mermaid
graph LR
    Bakery ---|4| Square
    Bakery ---|2| Bridge
    Bridge ---|1| Square
    Bridge ---|8| Mill
    Square ---|6| Mill
    Square ---|5| Castle
    Mill ---|2| Swamp
    Castle ---|2| Swamp
    Castle ---|6| Dragon-Cave
    Swamp ---|3| Dragon-Cave
```

| Passo | Sai do heap | Custo | Custos que diminuem |
|---|---|---|---|
| 1 | Bakery | 0 | Square para 4, Bridge para 2 |
| 2 | Bridge | 2 | Square para 3, Mill para 10 |
| 3 | Square | 3 | Mill para 9, Castle para 8 |
| 4 | Castle | 8 | Swamp para 10, Dragon-Cave para 14 |
| 5 | Mill | 9 | nenhum: 9 + 2 não é menor que 10 |
| 6 | Swamp | 10 | Dragon-Cave para 13 |
| 7 | Dragon-Cave | 13 | nenhum |

Os custos saem em ordem: 0, 2, 3, 8, 9, 10, 13. O dragão é o último, alcançado pelo pântano, que foi alcançado pelo castelo,
pela praça, pela ponte: Bakery, Bridge, Square, Castle, Swamp, Dragon-Cave. A estrada da padaria direto para a praça não
está nele, porque ir pela ponte economiza um minuto.

### Onde um peso negativo o quebra

Em `wizard-errands.graph` a fazenda (Farm) chega ao mercado (Market) por 2 moedas e ao mago (Wizard) por 5, e o mago paga 4 a
quem segue dali para o mercado:

```mermaid
graph LR
    Farm -->|2| Market
    Farm -->|5| Wizard
    Wizard -->|-4| Market
    Market -->|3| Palace
    Market -->|6| Inn
    Palace -->|1| Inn
    Palace -->|1| Farm
```

O mercado sai primeiro do heap, com 2, e fica pronto; mas pelo mago ele custa $5 - 4 = 1$. O argumento de cima falha no "dali
em diante o custo não diminui". O programa olha todos os pesos antes de começar, e recusa o grafo quando um é negativo. Somar
o mesmo número a todos os pesos, para que nenhum seja negativo, não resolve: isso cobra mais dos caminhos com mais arestas, e
outro caminho pode virar o mais barato.

### Custo

Cada vértice fica pronto uma vez e cada aresta é relaxada uma vez, de cada lado se não for direcionada. Uma aresta põe no
máximo uma entrada no heap, e cada entrada entra e sai em $O(\log E)$, que é $O(\log V)$ quando não há arestas paralelas:

$$
T = O((V + E) \log V)
$$

O espaço é $O(V + E)$, contando as entradas do heap.

### No código

`dijkstra()`, em `shortest_paths.cpp`, usa o heap em C das [estruturas de dados](../data-structures/heap/README.pt-BR.md). Os
vértices que saem de novo são a linha `if (taken[vertex]) continue;`.

## Algoritmo de Bellman-Ford

Relaxe todas as arestas, em qualquer ordem, e repita. Depois de uma rodada, $d$ está certo para todo vértice com um caminho
mínimo de uma aresta; depois de duas, para os de duas arestas; e, como $V - 1$ arestas bastam, depois de $V - 1$ rodadas está
certo para todos. Não há condição sobre os pesos, só a de que nenhum ciclo negativo esteja ao alcance.

### Como funciona

```text
bellman_ford(s):
    d[s] = 0
    repita V - 1 vezes, ou até uma rodada não mudar nada:
        para cada aresta de u para v: relaxa(u, v)
    para cada aresta de u para v:
        se relaxa(u, v) ainda mudaria d[v]: há um ciclo negativo
```

### Exemplo resolvido

A partir da fazenda, no grafo do mago, com as arestas na ordem do arquivo: Palace-Inn, Market-Palace, Market-Inn,
Wizard-Market, Farm-Market, Farm-Wizard, Palace-Farm.

| Rodada | Custos que diminuem | Farm | Market | Wizard | Palace | Inn |
|---|---|---|---|---|---|---|
| 1 | Market para 2, Wizard para 5 | 0 | 2 | 5 | | |
| 2 | Palace para 5, Inn para 8, Market para 1 | 0 | 1 | 5 | 5 | 8 |
| 3 | Inn para 6, Palace para 4 | 0 | 1 | 5 | 4 | 6 |
| 4 | Inn para 5 | 0 | 1 | 5 | 4 | 5 |
| 5 | nenhum | 0 | 1 | 5 | 4 | 5 |

O caminho mais barato até a estalagem (Inn) tem quatro arestas, Farm, Wizard, Market, Palace, Inn, e com essa ordem das
arestas são precisas todas as $V - 1 = 4$ rodadas. Com as arestas na ordem do caminho, uma bastaria.

### Ciclos negativos

Quando as arestas de um ciclo somam menos que zero, dar mais uma volta nele barateia qualquer caminho que passe por ali. Não
existe caminho mais barato até os vértices que o ciclo alcança. Em `goblin-market.graph`, queijo (Cheese), vela (Candle), gato
(Cat) e de volta ao queijo custa $2 + 1 - 4 = -1$:

```mermaid
graph LR
    Purse -->|5| Cheese
    Purse -->|3| Umbrella
    Cheese -->|2| Candle
    Candle -->|1| Cat
    Cat -->|-4| Cheese
    Cat -->|7| Crown
    Umbrella -->|2| Soup
```

A partir da bolsa (Purse), o custo do queijo diminui 1 em cada rodada: 4, 3, 2, 1, 0, -1. Um custo que ainda diminui na rodada
$V$ é de um caminho com pelo menos $V$ arestas, então ele dá a volta num ciclo negativo. Daí vêm três coisas.

- **Qual ciclo.** Ande $V$ passos para trás por `anterior` a partir desse vértice, para estar com certeza dentro do ciclo e não
  no caminho que sai dele, e depois siga `anterior` até o mesmo vértice aparecer de novo.
- **Quais custos se perdem.** Os dos vértices que o ciclo alcança: o queijo, a vela, o gato e a coroa (Crown). O guarda-chuva
  (Umbrella) e a sopa (Soup) continuam certos, com 3 e 5.
- **O que não importa.** Um ciclo negativo que a partida não alcança. Para quem sai do guarda-chuva, os goblins não existem.

Num grafo não direcionado uma única aresta de peso negativo já é um ciclo negativo: é só ir e voltar.

### Custo

No máximo $V$ rodadas sobre $E$ arestas, tempo $O(V \cdot E)$, e espaço $O(V)$. Em grafos aleatórios poucas rodadas bastam. O
README do trabalho tem os tempos dos dois casos.

### No código

`bellman_ford()` percorre a lista de arestas, e não as listas de cada vértice. A rodada $V$ é o mesmo laço com `last_round`
verdadeiro, em que um custo que diminui vira `UNBOUNDED`. Depois, `spread_unbounded()` dá essa marca a tudo o que esses
vértices alcançam.

## Algoritmo de Floyd-Warshall

Para saber o custo entre todos os pares de vértices, numere-os de 0 a $V - 1$ e pergunte primeiro pelos caminhos cujos vértices
do meio estão todos entre os $k$ primeiros. Com $k = 0$ não há vértices no meio, só as arestas. Quando os caminhos passam a
poder usar também o vértice $k$, o melhor de $i$ a $j$ ou não o usa, ou vai de $i$ a $k$ e de $k$ a $j$:

$$
d_{k+1}[i][j] = \min\left(d_k[i][j], d_k[i][k] + d_k[k][j]\right)
$$

### Como funciona

```text
floyd_warshall():
    d[i][j] = 0 se i = j, o peso da aresta se ela existe, e infinito se não
    para k de 0 a V - 1:
        para cada i, para cada j:
            se d[i][k] + d[k][j] < d[i][j]:
                d[i][j] = d[i][k] + d[k][j]
                primeira[i][j] = primeira[i][k]
```

Uma matriz basta: enquanto os caminhos passam a usar $k$, a linha e a coluna de $k$ não mudam, porque $d[k][k] = 0$.
`primeira[i][j]` é a primeira aresta do caminho, e o resto dele se lê seguindo do vértice onde essa aresta termina.

### Exemplo resolvido

O grafo do mago. Antes de tudo, e depois que os caminhos podem passar pela fazenda e pelo mercado:

```text
só as arestas                            por Farm e Market
        Farm  Market  Wizard Palace Inn          Farm  Market  Wizard Palace Inn
Farm       0       2       5      -   -  Farm       0       2       5      5   8
Market     -       0       -      3   6  Market     -       0       -      3   6
Wizard     -      -4       0      -   -  Wizard     -      -4       0     -1   2
Palace     1       -       -      0   1  Palace     1       3       6      0   1
Inn        -       -       -      -   0  Inn        -       -       -      -   0
```

Da fazenda ao palácio, 5 é $2 + 3$, pelo mercado. Quando os caminhos podem passar também pelo mago, o mercado custa à fazenda
$5 - 4 = 1$ e o palácio $5 + (-1) = 4$: a parte do mago ao palácio já estava lá, com a parada no mercado. `matrix --steps`
imprime todas as matrizes.

### Ciclos negativos aqui

O custo de um vértice de um ciclo negativo até ele mesmo fica abaixo de 0. O texto usual do algoritmo vai até o fim e só então
olha a diagonal, mas a essa altura os números podem ter crescido exponencialmente com o número de vértices e ter estourado
(Hougardy, 2010). O programa olha $d[k][k]$ antes de usar $k$: quando ele é negativo, todo par $i, j$ com um caminho de $i$ a $k$
e um de $k$ a $j$ é marcado como sem menor custo, e não entra em mais nenhuma soma. Os pares sem a marca estão certos.

### Custo

Três laços, um dentro do outro: tempo $\Theta(V^3)$, qualquer que seja o número de arestas, e espaço $\Theta(V^2)$.

## Qual usar

| | Dijkstra | Bellman-Ford | Floyd-Warshall |
|---|---|---|---|
| Responde | a partir de um vértice | a partir de um vértice | entre todos os pares |
| Pesos negativos | não | sim | sim |
| Ciclos negativos | não podem existir | acha um | acha os pares que eles estragam |
| Tempo | $O((V + E) \log V)$ | $O(V \cdot E)$ | $\Theta(V^3)$ |
| Espaço | $O(V + E)$ | $O(V)$ | $\Theta(V^2)$ |

Para todos os pares num grafo sem pesos negativos, o algoritmo de Dijkstra a partir de cada vértice leva
$O(V (V + E) \log V)$: menos que $V^3$ quando o grafo é esparso, e mais quando é denso. Quando todos os pesos são iguais, basta
uma busca em largura, em $O(V + E)$.

## Ordenação topológica

Agora uma aresta de $a$ para $b$ diz que $a$ vem antes de $b$: vista a armadura antes de acordar o dragão. Uma **ordem
topológica** é uma lista de todos os vértices em que toda aresta vai para a frente. Se o grafo tem um ciclo não existe nenhuma,
pois cada vértice do ciclo teria de vir antes de si mesmo. Se não tem, ele é um **grafo acíclico direcionado**, ou DAG, e
sempre existe uma ordem, muitas vezes mais de uma.

### Algoritmo de Kahn

Num DAG algum vértice não tem aresta chegando: andar para trás a partir de qualquer vértice tem de parar em algum lugar, porque
nunca repete nenhum. Esse vértice pode ser o primeiro. Tire-o com as arestas dele, e o que sobra é de novo um DAG.

```text
kahn():
    chegando[v] = o número de arestas que chegam a v
    fila = os vértices com chegando[v] = 0
    enquanto a fila não estiver vazia:
        tire u da fila e ponha-o no fim da ordem
        para cada aresta de u para v:
            chegando[v] = chegando[v] - 1
            se chegando[v] = 0: ponha v na fila
    se a ordem não tem todos os vértices: há um ciclo
```

### Por busca em profundidade

Quando uma [busca em profundidade](graphs.pt-BR.md#busca-em-profundidade) termina com um vértice, ela já passou por tudo o que
ele alcança. Ponha cada vértice **na frente** da ordem quando a busca sai dele, e tudo o que vem depois dele já está lá. Uma
aresta para um vértice em que a busca entrou e de onde ainda não saiu fecha um ciclo: o caminho daquele vértice até aqui, e a
aresta de volta.

### Exemplo resolvido

```mermaid
graph LR
    a --> b
    a --> c
    b --> d
    c --> d
```

| Kahn: sai da fila | Arestas que ainda chegam (a, b, c, d) | Fila depois |
|---|---|---|
| (início) | 0, 1, 1, 2 | a |
| a | 0, 0, 0, 2 | b, c |
| b | 0, 0, 0, 1 | c |
| c | 0, 0, 0, 0 | d |
| d | 0, 0, 0, 0 | vazia |

| Busca em profundidade | Ordem até ali |
|---|---|
| entra em a, b e d; sai de d | d |
| sai de b | b, d |
| volta ao a, entra em c; o d já foi visitado; sai de c | c, b, d |
| sai de a | a, c, b, d |

As ordens a, b, c, d e a, c, b, d são diferentes, e as duas estão certas: nenhuma aresta diz qual de b e c vem primeiro.

### Quando há um ciclo

Em `permit-office.graph` o formulário (form) precisa de uma assinatura (signature), a assinatura de um carimbo (stamp) e o
carimbo do formulário. O algoritmo de Kahn tira a senha (ticket) e para, com três papéis que esperam uns pelos outros e um que
espera por eles. Todo vértice que sobra tem uma aresta vindo de outro que sobra, então andar para trás entre eles nunca
termina, e acaba entrando no ciclo.

### Custo

Os dois olham cada vértice e cada aresta um número fixo de vezes: tempo e espaço $\Theta(V + E)$.

### No código

`topological_sort.cpp` tem os dois. Em `sort_by_kahn()` a fila e a ordem são o mesmo vetor, pois um vértice que sai da fila vai
para o fim da ordem. `sort_by_depth_first_search()` guarda o caminho da busca num vetor próprio e não nas chamadas de uma
função recursiva, então um caminho de 300.000 vértices não estoura a pilha do programa.

## Erros comuns

- **Dar um peso negativo ao algoritmo de Dijkstra.** Ele termina, e dá uma resposta errada sem avisar. Confira os pesos antes.
- **Somar ao infinito.** Com o maior inteiro como "sem caminho", relaxar uma aresta que sai de um vértice não alcançado estoura,
  e aparece um custo negativo enorme. Teste isso antes de somar.
- **Pôr o $k$ no laço de dentro do Floyd-Warshall.** O vértice que os caminhos passam a usar é o laço de fora. Em outra ordem o
  programa também termina, e alguns custos ficam altos demais.
- **Começar o ciclo onde ele foi detectado.** O vértice que ainda diminui na rodada $V$ pode estar fora do ciclo, depois dele.
  Ande $V$ passos para trás primeiro.
- **Ler uma ordem topológica como a única.** Dois programas podem imprimir ordens diferentes e estar certos os dois. Confira cada
  aresta em vez de comparar as listas.

## Teste-se

1. Na entrega de pão, o pântano (Swamp) abre um atalho de 5 minutos a partir da padaria. Quais custos mudam? Acrescente a linha
   `edge Bakery Swamp 5` a uma cópia do arquivo dentro da pasta do trabalho, e rode o `path` nela.
2. Some 4 a todos os pesos do grafo do mago, para que nenhum seja negativo, e ache de novo o caminho mais barato da fazenda ao
   palácio. Por que ele é outro?
3. De quantas rodadas o algoritmo de Bellman-Ford precisa no exemplo acima se as arestas são lidas na ordem Farm-Wizard,
   Wizard-Market, Market-Palace, Palace-Inn, e depois o resto?
4. Qual peso da aresta do gato para o queijo faz o ciclo dos goblins custar exatamente 0? Nesse caso os custos a partir da bolsa
   são bem definidos?
5. Quantas ordens topológicas tem o grafo de a, b, c e d? E com mais um vértice, sem arestas?

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. A ordenação topológica e os três algoritmos de caminho mínimo, com as demonstrações.
- DASGUPTA, S.; PAPADIMITRIOU, C.; VAZIRANI, U. Algoritmos. 1. ed. McGraw-Hill Brasil, 2009. Os mesmos algoritmos, num texto mais curto.
- BOAVENTURA NETTO, P. O. Grafos: teoria, modelos, algoritmos. 4. ed. E. Blücher, 2006. A teoria dos grafos e os algoritmos dela, em português.
- DIJKSTRA, E. W. A note on two problems in connexion with graphs. Numerische Mathematik, 1(1), 1959. O primeiro texto do algoritmo, em três páginas.
- BELLMAN, R. On a routing problem. Quarterly of Applied Mathematics, 16(1), 1958. Os custos calculados rodada após rodada.
- FLOYD, R. W. Algorithm 97: Shortest path. Communications of the ACM, 5(6), 1962. Os três laços, em uma página.
- WARSHALL, S. A theorem on Boolean matrices. Journal of the ACM, 9(1), 1962. Os mesmos laços, para achar quais vértices alcançam quais.
- KAHN, A. B. Topological sorting of large networks. Communications of the ACM, 5(11), 1962. O algoritmo que tira os vértices sem nada antes deles.
- HOUGARDY, S. The Floyd-Warshall algorithm on graphs with negative cycles. Information Processing Letters, 110(8-9), 2010. Por que a diagonal tem de ser olhada durante os laços.

O ISBN ou o DOI de cada um está nas [referências da área](../../docs/references/algorithms-and-data-structures.md).
