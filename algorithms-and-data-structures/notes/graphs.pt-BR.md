[English](graphs.md) · **Português**

# Grafos

Um grafo é um conjunto de vértices e um conjunto de arestas, cada aresta ligando dois vértices. Estradas
entre cidades, links entre páginas e cabos entre máquinas são grafos, e muitas perguntas sobre eles se
resumem a duas tarefas: percorrer um grafo a partir de um vértice, e escolher um conjunto de arestas de
menor custo que o mantenha conexo.

**Antes de ler:** vetores e matrizes, recursão, e a fila e a pilha da área de
[estruturas de dados](../data-structures/README.pt-BR.md).
**Neste repositório:** [busca em grafos](../graphs/graph-search/README.pt-BR.md) e
[árvore geradora mínima](../graphs/minimum-spanning-tree/README.pt-BR.md).
**Depois de ler:** [Caminhos mínimos e ordenação topológica](shortest-paths.pt-BR.md), sobre grafos com pesos e
direções, [Fluxo máximo](maximum-flow.pt-BR.md), [Coloração de grafos](graph-colouring.pt-BR.md) e
[Desenhar um algoritmo passo a passo](drawing-algorithms.pt-BR.md), com uma figura de cada passo das buscas e das
árvores.

Todos os grafos daqui são não direcionados: uma aresta entre $u$ e $v$ pode ser percorrida nos dois
sentidos. $V$ é o número de vértices e $E$ o número de arestas.

## Representar um grafo

Um programa precisa responder "quais vértices estão ao lado deste?". Os dois trabalhos leem o grafo como
uma de duas matrizes.

- Numa **matriz de adjacência** $A$, de tamanho $V \times V$, a célula $A[u][v]$ guarda a aresta entre $u$
  e $v$: 1, ou o peso dela, quando ela existe, e 0 quando não existe. Num grafo não direcionado a matriz é
  simétrica.
- Numa **matriz de incidência** $B$, de tamanho $V \times E$, cada coluna é uma aresta e cada linha um
  vértice: a coluna de uma aresta tem um valor diferente de zero nas linhas dos dois vértices dela e 0 nas
  outras.

### Exemplo resolvido

O grafo do primeiro teste da busca tem cinco vértices e as arestas a = 0-1, b = 0-2, c = 1-3, d = 2-3 e
e = 3-4.

```mermaid
graph LR
    0 ---|a| 1
    0 ---|b| 2
    1 ---|c| 3
    2 ---|d| 3
    3 ---|e| 4
```

```text
adjacência           incidência
    0 1 2 3 4            a b c d e
0 [ 0 1 1 0 0 ]      0 [ 1 1 0 0 0 ]
1 [ 1 0 0 1 0 ]      1 [ 1 0 1 0 0 ]
2 [ 1 0 0 1 0 ]      2 [ 0 1 0 1 0 ]
3 [ 0 1 1 0 1 ]      3 [ 0 0 1 1 1 ]
4 [ 0 0 0 1 0 ]      4 [ 0 0 0 0 1 ]
```

Os vértices 0 e 3 não são vizinhos: $A[0][3] = 0$, e nenhuma coluna tem 1 na linha 0 e na linha 3. Os
vértices 2 e 3 são: $A[2][3] = 1$, e a coluna d tem 1 nas duas linhas.

### Custo

A matriz de adjacência ocupa espaço $\Theta(V^2)$ e diz se dois vértices são vizinhos em $O(1)$; a matriz
de incidência ocupa $\Theta(V \cdot E)$ e precisa de $O(E)$ para a mesma pergunta. O programa da árvore
geradora transforma qualquer uma das duas em listas de adjacência, uma lista de vizinhos por vértice, que
ocupam espaço $\Theta(V + E)$.

### No código

`graph_search.cpp` responde a pergunta em `adjacent()`, que lê uma célula da matriz de adjacência ou
procura uma aresta cuja coluna tenha os dois vértices:

```cpp
for (int k = 0; k < e; k++)
    if (i != j && G[i][k] && G[j][k])
        return true;
```

## Busca em profundidade

Vá o mais fundo possível antes de voltar: de um vértice, passe para um vizinho ainda não visitado, dali para
um vizinho dele, e assim por diante; quando um vértice não tem mais vizinho não visitado, volte ao vértice de
onde veio e tente o próximo vizinho dele.

### Como funciona

```text
dfs(u):
    marque u como visitado e imprima-o
    para cada vizinho w de u, em ordem crescente:
        se w não foi visitado:
            dfs(w)
```

A recursão guarda o caminho de volta; uma pilha explícita faria o mesmo.

### Exemplo resolvido

A partir do vértice 0 no grafo acima:

| Passo | Visita | Vizinhos não visitados, em ordem | Próximo |
|---|---|---|---|
| 1 | 0 | 1, 2 | 1 |
| 2 | 1 | 3 | 3 |
| 3 | 3 | 2, 4 | 2 |
| 4 | 2 | nenhum (0 e 3 já foram visitados) | volta ao 3 |
| 5 | 4 | nenhum | volta ao 3, ao 1 e ao 0: fim |

A ordem é 0, 1, 3, 2, 4, a linha `0, 1, 3, 2, (4),` que o programa imprime no primeiro teste.

### Custo

Cada vértice é visitado uma vez, e uma visita lê a linha inteira do vértice na matriz de adjacência: tempo
$O(V^2)$. Com listas de adjacência cada aresta é olhada duas vezes, uma por ponta, em $O(V + E)$. A
recursão pode descer $V$ níveis.

### No código

`depth_first_search()` em `graph_search.cpp` segue o pseudocódigo. Para a matriz de incidência, ele põe a
outra ponta de cada aresta do vértice numa fila de prioridade e tira a menor. Todos os níveis da recursão usam a
mesma fila, então o próximo vértice pode ser vizinho de um anterior, e a ordem pode ser diferente da que sai com a
matriz de adjacência.

## Busca em largura

Visite os vértices em anéis em volta da partida: primeiro todos os vizinhos dela, depois todos os vizinhos
novos desses, e assim por diante. A primeira vez que a busca chega a um vértice, é por um caminho com o menor
número de arestas.

### Como funciona

```text
bfs(s):
    marque s como visitado; fila = [s]
    enquanto a fila não estiver vazia:
        u = tire o primeiro vértice da fila
        para cada vizinho w de u, em ordem crescente:
            se w não foi visitado:
                marque w como visitado e imprima-o
                ponha w no fim da fila
```

### Exemplo resolvido

A partir do vértice 0 no mesmo grafo:

| Tirado da fila | Vizinhos novos, impressos | Fila depois |
|---|---|---|
| (início) | | 0 |
| 0 | 1, 2 | 1, 2 |
| 1 | 3 | 2, 3 |
| 2 | nenhum (o 3 já foi visitado) | 3 |
| 3 | 4 | 4 |
| 4 | nenhum | vazia |

O programa imprime `Frontier: {1, 2, 3, (4), }.`, e os anéis são:

```mermaid
graph LR
    subgraph ring0 ["0 arestas"]
        n0["0"]
    end
    subgraph ring1 ["1 aresta"]
        n1["1"]
        n2["2"]
    end
    subgraph ring2 ["2 arestas"]
        n3["3"]
    end
    subgraph ring3 ["3 arestas"]
        n4["4"]
    end
    ring0 --> ring1 --> ring2 --> ring3
```

### Custo

Como na busca em profundidade: $O(V^2)$ com matriz de adjacência e $O(V + E)$ com listas, e uma fila de no
máximo $V$ vértices.

### No código

`breadth_first_search()` guarda a fila num vetor, entre `queue_begin` e `queue_end`, e continua
`while (queue_begin < queue_end)`: quando os dois são iguais, a fila está vazia.

## Árvore geradora mínima

Uma árvore geradora de um grafo conexo é um conjunto de $V - 1$ arestas dele que liga todos os vértices sem
formar ciclo. Quando as arestas têm pesos, uma árvore geradora mínima é uma cuja soma dos pesos é a menor.
Os dois algoritmos abaixo se apoiam no mesmo fato: para qualquer divisão dos vértices em dois grupos, a
aresta mais leve entre os grupos pertence a alguma árvore geradora mínima.

### Algoritmo de Prim

Cresça uma árvore a partir de um vértice inicial, acrescentando sempre a aresta mais leve que sai dela.

```text
prim(s):
    árvore = {s}; fila = as arestas de s, pelo peso
    enquanto a fila não estiver vazia:
        tire a aresta mais leve (u, w) da fila
        se w não está na árvore:
            acrescente w e a aresta à árvore
            ponha as arestas de w na fila
```

### Exemplo resolvido

O primeiro grafo de teste do programa da árvore geradora, a partir do vértice 0:

```mermaid
graph LR
    0 ---|7| 1
    0 ---|5| 3
    1 ---|8| 2
    1 ---|9| 3
    1 ---|7| 4
    2 ---|5| 4
    3 ---|15| 4
    3 ---|6| 5
    4 ---|8| 5
    4 ---|9| 6
    5 ---|11| 6
```

| Passo | Árvore antes | Aresta mais leve que sai dela | Entra |
|---|---|---|---|
| 1 | {0} | 0-3 (5) | 3 |
| 2 | {0, 3} | 3-5 (6) | 5 |
| 3 | {0, 3, 5} | 0-1 (7) | 1 |
| 4 | {0, 1, 3, 5} | 1-4 (7) | 4 |
| 5 | {0, 1, 3, 4, 5} | 4-2 (5) | 2 |
| 6 | {0, 1, 2, 3, 4, 5} | 4-6 (9) | 6 |

O custo é $5 + 6 + 7 + 7 + 5 + 9 = 39$, e o programa imprime as mesmas seis arestas nessa ordem.

### Algoritmo de Kruskal

Percorra todas as arestas a partir da mais leve, mantendo cada uma que liga dois vértices que as arestas
mantidas até ali ainda não conectam.

```text
kruskal():
    cada vértice começa como uma árvore própria
    para cada aresta (u, w), a partir da mais leve:
        se u e w estão em árvores diferentes:
            mantenha a aresta e junte as duas árvores
```

Uma estrutura de **união e busca** guarda as árvores: cada vértice aponta para um pai, a raiz de uma árvore
aponta para si mesma, a `find` segue os pais até a raiz, e a `union` faz uma raiz apontar para a outra.

### Exemplo resolvido

O mesmo grafo, com as arestas ordenadas pelo peso:

| Aresta | Peso | Mesma árvore? | Mantida |
|---|---|---|---|
| 0-3 | 5 | não | sim |
| 2-4 | 5 | não | sim |
| 3-5 | 6 | não | sim |
| 0-1 | 7 | não | sim |
| 1-4 | 7 | não: junta {0, 1, 3, 5} e {2, 4} | sim |
| 1-2 | 8 | sim | não |
| 4-5 | 8 | sim | não |
| 1-3 | 9 | sim | não |
| 4-6 | 9 | não | sim |
| 5-6 | 11 | sim | não |
| 3-4 | 15 | sim | não |

Seis arestas ficam, com o mesmo custo de 39. A árvore tem a aresta 4-6, a nona da lista ordenada.

### Custo

O algoritmo de Prim, com um heap binário, põe cada aresta na fila no máximo duas vezes: $O(E \log E)$. O
de Kruskal ordena as arestas em $O(E \log E)$; com união por posto, cada `find` leva $O(\log V)$, então o
laço leva $O(E \log V)$, e a ordenação domina.

### No código

`prim()` em `minimum_spanning_tree.cpp` usa uma `priority_queue` de pesos negativos, para que o maior
elemento seja a aresta mais leve. `kruskal()` ordena a `edge_list` e a percorre inteira com a `UnionFind`.

## Erros comuns

- **Parar o algoritmo de Kruskal cedo demais.** Percorrer só as $V$ primeiras arestas da lista ordenada
  perde uma aresta de que a árvore precisa sempre que ela está mais abaixo: no exemplo, a 4-6 é a nona.
  Percorra todas as arestas, ou pare quando $V - 1$ forem mantidas.
- **Ler uma matriz de incidência como matriz de adjacência.** Numa matriz de incidência as colunas são
  arestas, então `B[u][w]` diz se $u$ toca a aresta $w$, e não se $u$ e $w$ são vizinhos.
- **Um a mais numa fila guardada num vetor.** Com a próxima posição livre em `end`, a fila está vazia quando
  `begin == end`; continuar enquanto `begin <= end` tira um valor que nunca entrou na fila.
- **Marcar um vértice quando ele sai da fila, e não quando entra.** Numa busca em largura, marque o vértice
  assim que ele entra na fila, ou ele pode entrar mais de uma vez.

## Teste-se

1. No grafo das buscas, por que a busca em largura a partir do 0 chega ao 3 antes do 4, e a busca em
   profundidade chega ao 3 antes do 2?
2. Qual aresta o algoritmo de Prim acrescenta primeiro quando parte do vértice 6 do exemplo da árvore
   geradora? Confira com
   `./run algorithms-and-data-structures/graphs/minimum-spanning-tree run < algorithms-and-data-structures/graphs/minimum-spanning-tree/tests/minimum_spanning_tree/case_0_adjacency.in`.
3. Siga o algoritmo de Kruskal à mão no segundo grafo de teste do programa da árvore geradora, desenhado no
   README dele, e compare as arestas que você mantém com as que o programa imprime.
4. Um grafo tem 1000 vértices e 1500 arestas. Quantas células ocupa cada matriz, e quantas entradas as
   listas de adjacência guardam?

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Busca em largura e em profundidade, e árvores geradoras mínimas.
- DASGUPTA, S.; PAPADIMITRIOU, C.; VAZIRANI, U. Algoritmos. 1. ed. McGraw-Hill Brasil, 2009. Busca em grafos e árvores geradoras mínimas, num texto mais curto.

O ISBN de cada livro está nas [referências da área](../../docs/references/algorithms-and-data-structures.md).
