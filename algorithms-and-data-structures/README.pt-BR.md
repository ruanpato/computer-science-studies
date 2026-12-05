[English](README.md) · **Português**

# Algoritmos e estruturas de dados

Programas em C, C++ e Python dos primeiros laços e vetores até os grafos: listas de exercícios sobre o básico
da linguagem, pilhas, filas, listas encadeadas, ordenação, busca, hashing, heaps e árvores, buscas em grafos,
árvores geradoras mínimas, caminhos mínimos, fluxos e colorações, a análise de algoritmos ao lado de medidas,
e problemas de juízes online, de algoritmos gulosos e programação dinâmica a fluxos, contagem e cadeias de
caracteres. Cada pasta abaixo é um trabalho, com o seu README e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [programming-fundamentals](programming-fundamentals/README.pt-BR.md) | os primeiros programas em C: código sequencial, condicionais, laços e vetores em cinco listas de exercícios, duas listas sobre funções e structs, uma lista que refaz alguns deles com tabelas formatadas, e um inventário com menu | `c-cpp` |
| [programming-fundamentals/lunchtime](programming-fundamentals/lunchtime/README.pt-BR.md) | um jogo para o terminal com ncurses, cujas regras são funções sem tela nem relógio, com uma máquina que joga e uma demonstração | `c-cpp` |
| [data-structures](data-structures/README.pt-BR.md) | ponteiros e alocação dinâmica, pilhas, filas, listas encadeadas, ordenação, busca, hashing, heaps, árvores de busca, árvores balanceadas e árvores B, a maior parte com um menu ou comandos no terminal, e uma [bancada](data-structures/sorting-bench/README.pt-BR.md) que mede nove ordenações | `c-cpp` |
| [algorithm-analysis](algorithm-analysis/README.pt-BR.md) | as recorrências do merge sort, do quick sort e da busca binária, o teorema mestre e o custo amortizado de um vetor dinâmico, calculados e postos ao lado das medidas da bancada de ordenação | `python` |
| [graphs/graph-search](graphs/graph-search/README.pt-BR.md) | buscas em profundidade e em largura entre dois vértices de um grafo lido como matriz | `c-cpp` |
| [graphs/minimum-spanning-tree](graphs/minimum-spanning-tree/README.pt-BR.md) | as árvores geradoras mínimas de Prim e de Kruskal de um grafo com pesos | `c-cpp` |
| [graphs/shortest-paths](graphs/shortest-paths/README.pt-BR.md) | os caminhos mínimos de Dijkstra, de Bellman-Ford e de Floyd-Warshall e duas ordenações topológicas, com os passos de cada algoritmo | `c-cpp` |
| [graphs/flow-and-colouring](graphs/flow-and-colouring/README.pt-BR.md) | o fluxo máximo de Edmonds-Karp com um corte mínimo, o emparelhamento bipartido como fluxo, e a coloração de grafos por um algoritmo guloso, pelo DSATUR e por uma busca exata | `c-cpp` |
| [graphs/graph-drawings](graphs/graph-drawings/README.pt-BR.md) | um desenho de cada passo das buscas em grafos, das árvores geradoras e dos caminhos mínimos, feito com o Graphviz, e uma página que passa por eles | `c-cpp` |
| [advanced-programming-techniques](advanced-programming-techniques/README.pt-BR.md) | soluções para problemas dos juízes online URI e UVa em doze listas, com uma comparação com força bruta, e anotações de nove aulas | `c-cpp` |

Da raiz do repositório:

```sh
./run algorithms-and-data-structures/data-structures test           # compila, confere e roda os programas de um trabalho
./run algorithms-and-data-structures/data-structures demo           # toca as sessões da fila, do heap, das ordenações e das árvores
./run algorithms-and-data-structures/data-structures run            # mede nove ordenações e desenha os gráficos
./run algorithms-and-data-structures/algorithm-analysis run         # põe as previsões ao lado das medidas
./run algorithms-and-data-structures/graphs/graph-search run        # roda um programa, lendo o teclado
./run --all test                                                    # testa todos os trabalhos do repositório
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O README de cada trabalho dá os comandos
nativos.

## Conceitos

| Texto | O que explica |
|---|---|
| [Funções e registros](notes/functions-and-records.pt-BR.md) | dividir um programa em funções, parâmetros por valor e por ponteiro, recursão, e structs em vetores e umas dentro das outras |
| [Laços de jogo](notes/game-loops.pt-BR.md) | uma partida como registro, o passo fixo, um teclado sem o soltar, as telas como estados, linhas retas com números inteiros, e quando dois retângulos se encostam |
| [Estruturas lineares](notes/linear-structures.pt-BR.md) | vetores, pilhas e listas encadeadas: como cada uma guarda os seus elementos na memória, e quais operações isso deixa baratas |
| [Filas e heaps](notes/queues-and-heaps.pt-BR.md) | filas e deques num vetor circular, heaps binários como filas de prioridades, a construção de um em tempo linear, e o heapsort |
| [Ordenação e busca](notes/sorting-and-searching.pt-BR.md) | a ordenação por inserção e por seleção, o merge sort e o quick sort, a busca binária e uma tabela hash com encadeamento, do jeito que os programas desta área as fazem |
| [Análise de algoritmos](notes/algorithm-analysis.pt-BR.md) | O, Ômega e Theta, recorrências por substituição, pela árvore de recursão e pelo teorema mestre, e análise amortizada, com cada previsão ao lado de uma medida |
| [Programação dinâmica, escolhas gulosas e divisão e conquista](notes/dynamic-programming-and-greedy.pt-BR.md) | os estados e a ordem de uma tabela, com a distância de edição e duas formas de encolhê-la, o argumento da troca de uma regra gulosa e as regras que ele derruba, e uma divisão em quartos |
| [Árvores de busca](notes/search-trees.pt-BR.md) | árvores binárias de busca e árvores AVL, a altura delas e as rotações que a mantêm perto de $\log_2 n$ |
| [Árvores balanceadas](notes/balanced-trees.pt-BR.md) | árvores rubro-negras e árvores B: as regras delas, cada caso das inserções e remoções, e como elas se comparam com as árvores AVL |
| [Grafos](notes/graphs.pt-BR.md) | buscas em profundidade e em largura, e as árvores geradoras mínimas de Prim e de Kruskal |
| [Caminhos mínimos e ordenação topológica](notes/shortest-paths.pt-BR.md) | os algoritmos de Dijkstra, de Bellman-Ford e de Floyd-Warshall, o que um ciclo negativo faz com cada um, e as ordens de um grafo sem ciclos |
| [Fluxo máximo](notes/maximum-flow.pt-BR.md) | o grafo residual, o algoritmo de Edmonds-Karp, por que a última busca dele dá um corte mínimo, e um emparelhamento resolvido como fluxo |
| [Coloração de grafos](notes/graph-colouring.pt-BR.md) | o número cromático, o que a ordem faz com uma coloração gulosa, o DSATUR, onde ele erra, e a busca exata |
| [Desenhar um algoritmo passo a passo](notes/drawing-algorithms.pt-BR.md) | a linguagem DOT, um observador que é chamado em cada passo, por que um desenho tem o estado inteiro, como os vértices ficam no lugar, e como o `dot` acha os lugares |

Os livros e artigos estão nas [referências de algoritmos e estruturas de dados](../docs/references/algorithms-and-data-structures.md).
