[English](maximum-flow.md) · **Português**

# Fluxo máximo

Dê a cada aresta de um grafo uma capacidade, como litros por minuto ou carroças por hora, e pergunte quanto consegue ir de um
vértice a outro pela rede inteira ao mesmo tempo. A resposta vem com o próprio certificado: um conjunto de arestas em que não
cabe mais nada. A mesma pergunta resolve problemas que não têm cano nenhum, como dar uma tarefa a cada pessoa.

**Antes de ler:** [Grafos](graphs.pt-BR.md), pela busca em largura.
**Neste repositório:** [fluxo máximo e coloração de grafos](../graphs/flow-and-colouring/README.pt-BR.md), cujos grafos de
exemplo são os exemplos daqui.

$V$ é o número de vértices e $E$ o de arestas. $c(e)$ é a capacidade da aresta $e$, zero ou mais.

## Fluxos e cortes

Um **fluxo** de uma fonte $s$ a um sorvedouro $t$ dá um número $f(e)$ a cada aresta, com duas regras.

- **Capacidade.** $0 \leq f(e) \leq c(e)$.
- **Conservação.** O que entra num vértice sai dele, em todos os vértices menos $s$ e $t$.

O **valor** do fluxo é o que sai da fonte, menos o que volta a ela. Pela conservação, o mesmo chega ao sorvedouro.

Um **corte** põe cada vértice num de dois lados, $s$ em $S$ e $t$ em $T$. A **capacidade** dele é a soma das capacidades das
arestas que vão de $S$ para $T$; as que voltam não contam. Tudo o que chega ao sorvedouro atravessa de $S$ para $T$ em algum
lugar, então, para qualquer fluxo e qualquer corte,

$$
\text{valor do fluxo} \leq \text{capacidade do corte}
$$

Isso faz do corte um certificado. Quando um fluxo e um corte têm o mesmo número, nenhum fluxo é maior e nenhum corte é menor.

## O grafo residual

A primeira ideia que vem à cabeça é procurar um caminho de $s$ a $t$ com folga em todas as arestas, enchê-lo, e repetir até
não haver nenhum. Ela pode parar cedo demais, porque um caminho do começo pode estar na frente de dois melhores. O conserto é
deixar um caminho posterior pegar de volta o que um anterior mandou. Dos vértices $u$ e $v$ de uma aresta $e$ de $u$ para $v$
há dois movimentos:

- de $u$ para $v$, com folga $c(e) - f(e)$: mandar mais;
- de $v$ para $u$, com folga $f(e)$: mandar menos, e o que chegava a $u$ vai por outro lado.

Os movimentos que têm folga são o **grafo residual** do fluxo, e um caminho de $s$ a $t$ nele é um **caminho aumentante**.
Encher um deles mantém as duas regras, e aumenta o valor pela menor folga do caminho.

Uma aresta não direcionada pode levar para qualquer um dos lados, até a sua capacidade. Se leva $f$ de $u$ para $v$, a folga
é $c - f$ nesse sentido e $c + f$ no outro: parar o que ela leva, e depois enchê-la ao contrário.

## O algoritmo de Edmonds-Karp

Ford e Fulkerson (1956) procuram um caminho aumentante qualquer. Com números inteiros cada caminho soma pelo menos 1, então a
busca termina, mas pode precisar de tantos caminhos quanto é o valor do fluxo. Neste grafo, uma busca que passa sempre pela
aresta do meio manda 1 para lá e para cá por ela, 2.000.000 de vezes:

```mermaid
graph LR
    s -->|1000000| a
    s -->|1000000| b
    a -->|1| b
    a -->|1000000| t
    b -->|1000000| t
```

Edmonds e Karp (1972) pegam um caminho com o **menor número de arestas**, que é o que uma busca em largura acha. Aqui são
dois caminhos, quaisquer que sejam as capacidades.

### Como funciona

```text
edmonds_karp(s, t):
    f[e] = 0 para toda aresta
    repita:
        busque em largura a partir de s, só por movimentos com folga
        se t não foi alcançado: pare
        quantidade = a menor folga do caminho até t
        para cada movimento do caminho:
            some a quantidade a f[e] se ele vai no sentido da aresta, e tire se vai contra
    S = os vértices que a última busca alcançou
```

### Exemplo resolvido

Os canos de sopa do castelo, em litros por minuto. Dois canos vão da torre (Tower) ao campanário (Belfry):

```mermaid
graph LR
    Kitchen -->|10| Dungeon
    Kitchen -->|8| Armoury
    Dungeon -->|10| Library
    Library -->|9| Banquet
    Armoury -->|6| Library
    Armoury -->|3| Dungeon
    Dungeon -->|2| Armoury
    Dungeon -->|5| Tower
    Tower -->|4| Belfry
    Tower -->|3| Belfry
    Belfry -->|6| Banquet
```

| Caminho | Menor folga | Valor |
|---|---|---|
| Kitchen, Dungeon, Library, Banquet | 9, de Library-Banquet | 9 |
| Kitchen, Dungeon, Tower, Belfry, Banquet | 1, que sobrou em Kitchen-Dungeon | 10 |
| Kitchen, Armoury, Dungeon, Tower, Belfry, Banquet | 3, de Armoury-Dungeon | 13 |
| Kitchen, Armoury, Library, **de volta a** Dungeon, Tower, Belfry, Banquet | 1, que sobrou em Dungeon-Tower | 14 |

O último caminho chega à biblioteca (Library), cujo cano para o banquete (Banquet) está cheio. A biblioteca já recebia 9
litros da masmorra (Dungeon). Ela pega 1 do arsenal (Armoury) no lugar, e a masmorra manda esse litro torre acima. O cano da
masmorra para a biblioteca passa de 9 para 8, e nenhum litro voltou pelos canos de verdade: o que conta é o fluxo no fim.

Mais uma busca chega ao arsenal, à biblioteca e à masmorra, e não passa daí: Library-Banquet e Dungeon-Tower estão cheios.
Esses dois canos são um corte, e $9 + 5 = 14$ é o valor do fluxo.

### Por que a última busca dá um corte mínimo

Seja $S$ o que a última busca alcançou. Uma aresta de $S$ para $T$ não tem folga, ou a outra ponta estaria em $S$ também. Uma
aresta de $T$ para $S$ não leva nada, ou a busca poderia ter ido contra ela. Então tudo o que atravessa de $S$ para $T$ enche
as arestas do corte, nada volta, e o valor é a capacidade do corte. Pela desigualdade de cima, o fluxo é máximo e o corte é
mínimo. É o **teorema do fluxo máximo e do corte mínimo**: o maior valor de um fluxo é a menor capacidade de um corte.

O corte diz o que fazer com a sopa. Um cano maior em qualquer outro lugar não muda nada. Pode haver mais de um corte mínimo,
e este é o mais perto da fonte.

### Custo

Uma busca em largura num grafo conexo leva $O(E)$. Falta o número de caminhos.

- A distância de $s$ a cada vértice, em arestas do grafo residual, nunca diminui. Encher um caminho mínimo tira movimentos e
  só cria os que voltam por ele, que levam de um vértice mais longe a um mais perto.
- Cada caminho enche por completo pelo menos um movimento. Para esse movimento, de $u$ para $v$, ter folga de novo, um
  caminho posterior tem de ir de $v$ para $u$. Nessa hora $u$ está pelo menos 2 mais longe da fonte do que estava. Como
  nenhuma distância passa de $V$, um movimento pode ser enchido $O(V)$ vezes.
- Há $2E$ movimentos, então há $O(V \cdot E)$ caminhos.

$$
T = O(V \cdot E^2)
$$

As capacidades não aparecem. O espaço é $O(V + E)$.

### No código

`edmonds_karp()`, em `maximum_flow.cpp`, não tem um segundo grafo. A função `room()` lê cada movimento da capacidade e do que
a aresta leva, e uma linha dela é o caso da aresta não direcionada. Cada caminho aumentante vai para um observador, e é assim
que `--steps` imprime a tabela de cima.

## Emparelhamento como fluxo

Um grafo é **bipartido** quando os vértices têm dois lados e toda aresta vai de um ao outro: monstros e missões, em que uma
aresta diz quem faria o quê. Um **emparelhamento** é um conjunto de arestas que não dividem vértice: cada monstro fica com
uma missão no máximo, e cada missão com um monstro no máximo. O maior emparelhamento é um fluxo máximo:

```mermaid
graph LR
    fonte -->|1| Troll
    fonte -->|1| Ghost
    Troll --> bridge[guard-the-bridge]
    Troll --> tourists[scare-tourists]
    Ghost --> tourists
    bridge -->|1| sorvedouro
    tourists -->|1| sorvedouro
```

A fonte dá 1 a cada monstro, então nenhum monstro tem duas missões; cada missão dá 1 ao sorvedouro, então nenhuma missão tem
dois monstros. O algoritmo só soma números inteiros, então cada aresta do meio leva 0 ou 1, e as que levam 1 são o
emparelhamento. Ir contra uma aresta é um monstro que cede a sua missão e pega outra. Cada caminho acrescenta um par e há no
máximo $V / 2$ deles, então o tempo é $O(V \cdot E)$ num grafo conexo.

### O certificado que vem junto

Dê às arestas do meio uma capacidade que nenhum fluxo alcança. Um corte mínimo então só tem arestas da fonte e do sorvedouro,
e cada uma delas é de um vértice. Esses vértices **cobrem** o grafo: uma aresta sem ponta entre eles seria um jeito de ir da
fonte ao sorvedouro que o corte não impede. São tantos quantos os pares. Em `quest-board.graph`, os seis vértices são duas
missões, guardar a ponte (guard-the-bridge) e assustar turistas (scare-tourists), e quatro monstros. Três trolls só querem
essas duas missões, então um deles fica sem nada em qualquer emparelhamento.

Que o maior emparelhamento de um grafo bipartido é do tamanho da menor cobertura é o **teorema de Kőnig**, e aqui ele é o
teorema do fluxo máximo e do corte mínimo com outra roupa. Num grafo que não é bipartido ele pode falhar: um triângulo tem um
par no máximo, e precisa de dois vértices para ser coberto.

### Como saber que um grafo é bipartido

Busque em largura, e ponha cada vértice do lado oposto ao de quem o achou. Se uma aresta junta dois vértices do mesmo lado,
os caminhos de volta dos dois até onde se encontram, mais essa aresta, são um ciclo com um número ímpar de arestas. Nenhum
grafo com um ciclo ímpar tem dois lados, porque eles teriam de se alternar em volta dele. O programa imprime esse ciclo.

## Erros comuns

- **Esquecer os movimentos contra as arestas.** O programa ainda imprime um fluxo, e ele pode ser pequeno demais. Compare o
  valor com a capacidade do corte.
- **Uma aresta só para duas opostas.** Uma aresta de $a$ para $b$ e outra de $b$ para $a$ têm cada uma a sua capacidade. Numa
  matriz em que a folga de uma é somada à da outra, o que cada uma leva se perde.
- **Uma aresta não direcionada como duas direcionadas que ficam as duas com o seu fluxo.** O valor está certo, mas as duas
  podem levar ao mesmo tempo. Subtraia uma da outra para dizer o que a aresta faz.
- **Ler o corte nas arestas cheias.** Uma aresta pode estar cheia e não estar no corte: Kitchen-Dungeon leva 10 de 10. O
  corte vem do que a última busca alcançou.
- **Capacidades que estouram.** A soma das arestas que saem da fonte tem de caber, e também o dobro da capacidade de uma
  aresta não direcionada.

## Confira o que entendeu

1. Qual cano do castelo você aumentaria primeiro, e quanta sopa chegaria se ele não tivesse limite? Tente numa cópia do
   arquivo.
2. Encha os caminhos do exemplo em outra ordem, primeiro o da torre. As arestas no fim são as mesmas? E o corte?
3. Qual é o fluxo máximo quando a fonte tem vários vértices, como duas cozinhas? Acrescente um vértice e desenhe as arestas.
4. Como você acharia quantas estradas podem ser fechadas antes que uma vila fique isolada do castelo?
5. Por que o maior emparelhamento de um grafo em que todo monstro faria exatamente três missões, e toda missão tem exatamente
   três monstros, dá uma missão a cada monstro? Use a cobertura.

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Redes de fluxo, os dois algoritmos com as demonstrações, e o emparelhamento bipartido.
- FORD, L. R.; FULKERSON, D. R. Maximal flow through a network. Canadian Journal of Mathematics, 8, 1956. O teorema do corte mínimo.
- EDMONDS, J.; KARP, R. M. Theoretical improvements in algorithmic efficiency for network flow problems. Journal of the ACM, 19(2), 1972. O caminho com o menor número de arestas, e o limite que não depende das capacidades.

O DOI ou o ISBN de cada um está nas [referências da área](../../docs/references/algorithms-and-data-structures.md).
