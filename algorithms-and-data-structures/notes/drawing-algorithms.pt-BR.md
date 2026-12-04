[English](drawing-algorithms.md) · **Português**

# Desenhar um algoritmo passo a passo

Um algoritmo de grafos muda poucas coisas em cada passo: um vértice sai de uma fila, uma aresta entra numa árvore, um custo
diminui. Uma lista dessas mudanças é difícil de acompanhar, e um desenho do grafo depois de cada uma é fácil. Este texto é sobre
fazer esses desenhos: como um programa descreve um grafo em texto, como ele consegue um desenho de cada passo sem misturar os
dois trabalhos, e por que os desenhos têm de deixar tudo no mesmo lugar.

**Antes de ler:** [Grafos](graphs.pt-BR.md), para as buscas e as árvores geradoras, e
[Caminhos mínimos e ordenação topológica](shortest-paths.pt-BR.md).
**Neste repositório:** [desenhos de algoritmos de grafos](../graphs/graph-drawings/README.pt-BR.md).

## Um grafo em texto: a linguagem DOT

O Graphviz é um conjunto de programas que desenham grafos. Um deles, o `dot`, lê um texto com os vértices e as arestas, decide
onde fica cada um e grava uma imagem. O texto diz o que existe e que aparência tem, e nada sobre posições.

```dot
graph {
  node [shape=box];
  bakery [label="Bakery", style=filled, fillcolor="lightblue"];
  mill   [label="Mill"];
  bakery -- mill [label="8", penwidth=3];
}
```

- `graph` é um grafo não direcionado, com as arestas escritas com `--`. Um direcionado é um `digraph`, com `->`.
- `bakery` é um nome que só vale no texto, e `label` é o que aparece no desenho.
- Os atributos ficam entre colchetes: a cor, a espessura de uma linha, a forma. `node [...]` vale para todos os vértices que vêm
  depois.
- Um `id` e uma `class` não mudam nada na aparência. Eles vão para a imagem SVG, onde outro programa pode encontrá-los.

### Nomes que não são simples

Um vértice pode se chamar `"The Cat & Fiddle"`. Dentro de um rótulo entre aspas, três caracteres querem dizer outra coisa, e têm
de ser escritos de outro jeito:

| Para ter | Escreva | Porque |
|---|---|---|
| `"` | `\"` | uma aspa termina o texto |
| `\` | `\\` | uma barra invertida começa um comando: `\n` é uma linha nova |
| `&` | `&amp;` | `&` começa o nome de um caractere, como em HTML |

O jeito seguro é numerar os vértices, `v0`, `v1` e assim por diante, e usar o nome de verdade só no rótulo, com essas trocas.

### Como o dot escolhe as posições

O método do `dot` foi feito para grafos direcionados, e tem quatro etapas (Gansner, Koutsofios, North e Vo, 1993):

1. Pôr cada vértice numa fileira, um *rank*, de modo que as arestas desçam e sejam curtas.
2. Escolher a ordem dentro de cada fileira, tentando e melhorando, para que poucas arestas se cruzem.
3. Escolher a posição exata de cada vértice.
4. Desenhar as arestas como curvas.

O que importa aqui é para o que o método olha: os vértices e as arestas, na ordem do arquivo, e o tamanho de cada vértice e de
cada rótulo. As cores não contam.

## Um desenho por passo

### O lugar errado para o desenho

A primeira ideia é gravar um arquivo no meio do algoritmo:

```text
bfs(grafo, início):
    ...
    enquanto a fila não estiver vazia:
        u = tira da fila
        grava_desenho(...)              # agora a busca entende de arquivos e de cores
        ...
```

Funciona uma vez. Depois, a busca não pode ser usada sem os desenhos, os testes dela têm de gravar arquivos, e o próximo algoritmo
repete as mesmas linhas.

### Um observador

O outro jeito é deixar o algoritmo dizer o que faz, a quem quiser saber. Ele recebe mais um argumento, uma função, e a chama em
cada passo com uma descrição do que aconteceu. Essa função se chama *observador*.

```text
bfs(grafo, início, avisa):
    avisa(reach, início)
    põe o início na fila
    enquanto a fila não estiver vazia:
        u = tira da fila
        avisa(visit, u)
        para cada aresta e de u até w:
            se w não foi alcançado:
                avisa(reach, w, e)
                põe w na fila
            senão, se e não foi olhada a partir da outra ponta:
                avisa(skip, u, e)
        avisa(leave, u)
```

Um teste passa um observador que guarda os eventos numa lista, e olha a lista. O programa que desenha passa outro, que mantém a
aparência atual do grafo, muda essa aparência em cada evento e guarda uma cópia. Um programa que só quer a árvore não passa
nenhum.

### De eventos a estados

Um evento diz o que mudou, e um desenho precisa de tudo. Então o observador guarda um estilo para cada vértice e para cada aresta,
e um evento muda um ou dois deles. Numa busca em largura, um vértice passa por estes:

```mermaid
stateDiagram-v2
    [*] --> unseen
    unseen --> waiting: reach, entra na fila
    waiting --> current: visit, sai da fila
    current --> visited: leave, todas as arestas foram olhadas
    visited --> [*]
```

e uma aresta vai de `plain` para `tree`, quando leva a um vértice novo, ou para `rejected`, quando não leva.

### Exemplo resolvido

O grafo do primeiro teste da busca em grafos tem as arestas 0-1, 0-2, 1-3, 2-3 e 3-4. A busca em largura a partir do 0, com um
desenho em cada `reach` e em cada `visit`, dá estes estados. Uma célula vazia é igual à de cima.

| Passo | Evento | 0 | 1 | 2 | 3 | 4 | Arestas |
|---|---|---|---|---|---|---|---|
| 1 | reach 0 | waiting | unseen | unseen | unseen | unseen | todas plain |
| 2 | visit 0 | current | | | | | |
| 3 | reach 1 | | waiting | | | | 0-1 tree |
| 4 | reach 2 | | | waiting | | | 0-2 tree |
| 5 | visit 1 | visited | current | | | | |
| 6 | reach 3 | | | | waiting | | 1-3 tree |
| 7 | visit 2 | | visited | current | | | |
| 8 | visit 3 | | | visited | current | | 2-3 rejected |
| 9 | reach 4 | | | | | waiting | 3-4 tree |
| 10 | visit 4 | | | | visited | current | |
| 11 | a fila está vazia | | | | | visited | |

No passo 8 a aresta 2-3 já está tracejada: a busca olhou para ela a partir do 2, depois do desenho do passo 7, e encontrou o 3 na
fila. Ela não tem um desenho só seu, porque nada mais mudou.

Uma busca em largura que alcança $n$ vértices tem $2n + 1$ desenhos: um quando cada vértice entra na fila, um quando ele sai, e o
último. Aqui, $2 \cdot 5 + 1 = 11$.

Para vê-los:

```sh
./run algorithms-and-data-structures/graphs/graph-drawings run bfs ../graph-search/tests/graph_search/adjacency-paths.in 0 --dot build/five
./run algorithms-and-data-structures/graphs/graph-drawings run render build/five
```

### Nada pode se mexer

Cada passo é um arquivo, então o `dot` escolhe as posições de novo em cada um. Quando elas mudam, o olho segue os vértices que se
mexeram e perde o que mudou de cor. As posições ficam iguais quando tudo para o que o `dot` olha fica igual:

- os mesmos vértices e arestas, na mesma ordem, em todos os arquivos;
- o mesmo tamanho para cada vértice. Um custo que vai de ∞ a 1400 muda o texto, e uma caixa que se ajusta ao texto pode crescer.
  Então a caixa tem um tamanho fixo, com espaço para o texto mais longo da execução inteira. O programa precisa conhecer o último
  passo antes de gravar o primeiro;
- a mesma largura para o texto embaixo do grafo, porque o grafo fica centralizado sobre ele.

Cores, espessuras e tracejados podem mudar à vontade.

## O que cada algoritmo mostra

| Algoritmo | Um desenho para | O que observar |
|---|---|---|
| busca em largura | cada vértice que entra na fila ou sai dela | a busca cresce em anéis: o número de um vértice novo nunca é menor que o do último |
| busca em profundidade | cada vértice aonde ela chega, ou de onde volta | os vértices amarelos tracejados e o laranja são sempre um caminho a partir do início, que é a pilha |
| Prim | cada aresta que entra na árvore | uma árvore que cresce, e em volta dela as arestas tracejadas que saem dela, das quais a mais leve é a próxima |
| Kruskal | cada aresta, da mais leve à mais pesada | muitas árvores pequenas que se encontram, e as arestas cujas duas pontas já estão na mesma árvore |
| Dijkstra | cada vértice retirado e cada custo que diminui | um vértice que ficou azul nunca mais muda de custo |
| Bellman-Ford | cada custo que diminui, e o fim de cada rodada | custos que diminuem várias vezes, e param quando nada mais está errado |

As duas buscas no mesmo grafo mostram a diferença melhor que o pseudocódigo:

```sh
./run algorithms-and-data-structures/graphs/graph-drawings run bfs graphs/night-museum.graph Door --dot build/wide
./run algorithms-and-data-structures/graphs/graph-drawings run dfs graphs/night-museum.graph Door --dot build/deep
```

A partir da porta, as duas alcançam as mesmas oito salas com sete arestas. Na árvore da busca em largura, `Gloves` está a uma porta
do início, que é onde ela fica, e a busca em profundidade chega lá por `Umbrellas`, `Mummy`, `Cafeteria` e `Cloakroom`, com cinco
portas.

### No código

Em [graph-drawings](../graphs/graph-drawings/README.pt-BR.md), `breadth_first()`, `depth_first()`, `prim()` e `kruskal()` recebem o
observador como último argumento, como `dijkstra()` e `bellman_ford()` do shortest-paths já recebiam. `runs.cpp` tem os
observadores. Cada um muda os estilos num `Recorder`, cujo `step()` guarda uma cópia do desenho. `write_dot()`, em `drawing.cpp`,
grava uma cópia em DOT, depois de medir os textos de todas.

## Erros comuns

- **Desenhar a mudança, e não o estado.** Um arquivo só com a aresta do passo não pode ser lido sozinho. Guarde o estado, mude-o e
  desenhe tudo.
- **Guardar uma referência ao estado.** Se o observador guarda um ponteiro para os estilos atuais, todos os desenhos acabam iguais
  ao último. Copie os estilos em cada passo.
- **Dizer tudo com vermelho e verde.** Muita gente não distingue os dois, e uma impressora pode não ter nenhum. Mude também a
  linha: tracejada, grossa, fina.
- **Escrever nomes sem trocar os caracteres especiais.** Funciona até um vértice ter uma aspa no nome, e aí o arquivo tem um erro
  de sintaxe, ou um rótulo que diz outra coisa.
- **Comparar os desenhos com eles mesmos nos testes.** Uma imagem gravada só diz que nada mudou. Leia de volta as arestas
  destacadas da imagem, e compare-as com a árvore que o algoritmo devolve.

## Teste-se

1. No exemplo resolvido, por quais estados passa a aresta 1-3, e em quais passos?
2. Quantos desenhos tem uma busca em profundidade que alcança $n$ vértices, com um para cada chegada, um para cada volta ao vértice
   anterior e um no fim? Confira com o museu, onde $n = 8$.
3. Por que o algoritmo de Kruskal tem o mesmo número de desenhos em qualquer grafo com o mesmo número de arestas, e o de Prim não?
4. Um vértice chamado `A` custa ∞ no primeiro desenho de uma execução e 1000000 no último. Que largura a caixa dele precisa ter no
   primeiro desenho, e quando o programa pode saber disso?

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Os algoritmos, e as cores dos vértices nas duas buscas.
- GANSNER, E. R.; KOUTSOFIOS, E.; NORTH, S. C.; VO, K.-P. A technique for drawing directed graphs. IEEE Transactions on Software Engineering, 19(3), 1993. Como o `dot` escolhe as posições.
- GANSNER, E. R.; NORTH, S. C. An open graph visualization system and its applications to software engineering. Software: Practice and Experience, 30(11), 2000. O Graphviz.
- GRAPHVIZ. DOT Language; Attributes. A sintaxe e os atributos usados aqui.

O ISBN, o DOI ou o endereço de cada uma está nas
[referências da área](../../docs/references/algorithms-and-data-structures.md).
