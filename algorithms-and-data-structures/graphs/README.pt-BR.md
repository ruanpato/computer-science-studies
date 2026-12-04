[English](README.md) · **Português**

# Grafos

Cinco programas em C++. Dois trabalham com grafos não direcionados lidos como matrizes de adjacência ou de incidência: um
faz buscas em profundidade e em largura, e o outro acha uma árvore geradora mínima com os algoritmos de Prim e de
Kruskal. O terceiro lê as mesmas matrizes e listas de arestas com nomes, pesos e direções, e acha caminhos mínimos e
ordens topológicas. O quarto lê os mesmos arquivos, e acha fluxos máximos, emparelhamentos e colorações. O quinto desenha os
passos das buscas, das árvores geradoras e dos caminhos mínimos. Cada pasta é um trabalho próprio, com o seu README, os
seus testes e os seus comandos.

| Trabalho | O que faz | Roda em |
|---|---|---|
| [graph-search](graph-search/README.pt-BR.md) | busca em profundidade e em largura entre dois vértices | `c-cpp` |
| [minimum-spanning-tree](minimum-spanning-tree/README.pt-BR.md) | árvores geradoras mínimas de Prim e de Kruskal de um grafo com pesos | `c-cpp` |
| [shortest-paths](shortest-paths/README.pt-BR.md) | os caminhos mínimos de Dijkstra, de Bellman-Ford e de Floyd-Warshall, e duas ordenações topológicas, passo a passo | `c-cpp` |
| [flow-and-colouring](flow-and-colouring/README.pt-BR.md) | o fluxo máximo de Edmonds-Karp com um corte mínimo, emparelhamento bipartido, e coloração de grafos gulosa, pelo DSATUR e exata | `c-cpp` |
| [graph-drawings](graph-drawings/README.pt-BR.md) | um desenho de cada passo das buscas, das árvores geradoras e dos caminhos mínimos, em DOT e SVG, e uma página que passa por eles | `c-cpp` |

Na raiz do repositório:

```sh
./run algorithms-and-data-structures/graphs/graph-search test
./run algorithms-and-data-structures/graphs/minimum-spanning-tree test
./run algorithms-and-data-structures/graphs/shortest-paths test
./run algorithms-and-data-structures/graphs/shortest-paths demo
./run algorithms-and-data-structures/graphs/flow-and-colouring test
./run algorithms-and-data-structures/graphs/flow-and-colouring demo
./run algorithms-and-data-structures/graphs/graph-drawings test
./run algorithms-and-data-structures/graphs/graph-drawings demo
```

A explicação completa está em [Grafos](../notes/graphs.pt-BR.md): as duas matrizes, as duas buscas e os dois
algoritmos de árvore geradora, com exemplos resolvidos nos grafos de teste desses trabalhos. Pesos, direções e ordens
topológicas estão em [Caminhos mínimos e ordenação topológica](../notes/shortest-paths.pt-BR.md), os
problemas do quarto programa em [Fluxo máximo](../notes/maximum-flow.pt-BR.md) e
[Coloração de grafos](../notes/graph-colouring.pt-BR.md), e os desenhos em
[Desenhar um algoritmo passo a passo](../notes/drawing-algorithms.pt-BR.md).

[Os arquivos de grafo](shortest-paths/README.pt-BR.md#os-arquivos-de-grafo) descreve o formato das listas de arestas e
converte as matrizes para ele, para um programa que precise ler os grafos desses trabalhos.

## Trabalho relacionado

- No [protocolo de roteamento](../../computer-networks/routing-protocol/README.pt-BR.md) da área de redes de computadores,
  cada roteador acha os seus caminhos mínimos a partir dos custos que os vizinhos lhe contam.
- [Algoritmos de grafos num banco de grafos](../../databases/graph-database/README.pt-BR.md), na área de bancos de dados,
  carrega os grafos destes trabalhos no Neo4j e compara as respostas das consultas com as dos programas daqui.
