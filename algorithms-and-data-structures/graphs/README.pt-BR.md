[English](README.md) · **Português**

# Grafos

Dois programas em C++ que leem um grafo como matriz de adjacência ou de incidência: um faz buscas em
profundidade e em largura entre dois vértices, e o outro acha uma árvore geradora mínima com os algoritmos
de Prim e de Kruskal.

| | |
|---|---|
| Área | Algoritmos e estruturas de dados |
| Linguagem e ferramentas | C++17; GCC, Make, clang-format e Valgrind |
| Roda em | `c-cpp` |

## O que pede

| Pasta | Arquivo | O que faz |
|---|---|---|
| [graph-search](graph-search/) | `graph_search.cpp` | lê um grafo sem pesos como matriz de adjacência ou de incidência e, para cada par de vértices digitado, imprime os vértices que uma busca em profundidade e uma busca em largura visitam a partir do primeiro, com o segundo entre parênteses |
| [minimum-spanning-tree](minimum-spanning-tree/) | `minimum_spanning_tree.cpp` | lê um grafo com pesos como matriz de adjacência ou de incidência, transforma-o em listas de adjacência e, por um menu, imprime o grafo, as arestas, os vizinhos de um vértice e a árvore geradora mínima achada pelo algoritmo de Prim a partir de um vértice ou pelo de Kruskal |

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run algorithms-and-data-structures/graphs test     # compila os dois programas e roda os testes
./run algorithms-and-data-structures/graphs shell    # um terminal na imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. No terminal, `build/graph-search/graph_search`
e `build/minimum-spanning-tree/minimum_spanning_tree` rodam os programas, depois do `make`.

### Nativo

Em `algorithms-and-data-structures/graphs`:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `g++`, `make` e `valgrind` do gerenciador de pacotes | `make test` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) e GNU coreutils, para o `timeout`; o Valgrind não roda nos macOS recentes, e o teste o pula quando ele falta | `make test` |
| Windows | WSL, com os requisitos do Linux | `make test` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplo

O primeiro caso de teste da busca lê um grafo de cinco vértices, com as arestas 0-1, 0-2, 1-3, 2-3 e 3-4, e
busca de 0 a 4:

```text
$ make -s && build/graph-search/graph_search < tests/graph-search/graph_search/adjacency-paths.in | grep -A1 -E 'first search:|Current node' | head -n 5
Type the start vertex: Type the destination vertex: Depth-first search:
0, 1, 3, 2, (4),
Breadth-first search:
Current node: 0
Frontier: {1, 2, 3, (4), }.
```

A árvore de Kruskal para o primeiro grafo do programa da árvore geradora, com sete vértices e onze arestas:

```text
$ make -s && build/minimum-spanning-tree/minimum_spanning_tree < tests/minimum-spanning-tree/minimum_spanning_tree/case_0_adjacency.in | sed -n '/Edge     Weight/,/Cost = /p' | head -n 8
->  Edge     Weight
0 - 3    5
2 - 4    5
3 - 5    6
0 - 1    7
1 - 4    7
4 - 6    9
Cost = 39
```

## Conceitos

- **Matrizes de adjacência e de incidência.** Numa matriz de adjacência, a linha $i$ e a coluna $j$ guardam
  a aresta entre os vértices $i$ e $j$; numa matriz de incidência, as linhas são os vértices, as colunas são
  as arestas, e cada coluna marca os dois vértices da sua aresta.
- **Busca em profundidade e em largura.** A busca em profundidade segue um vizinho até onde puder antes de
  voltar, por recursão; a busca em largura visita todos os vizinhos de um vértice antes dos vizinhos deles,
  com uma fila. As duas levam $O(V^2)$ numa matriz de adjacência com $V$ vértices.
- **Árvore geradora mínima.** O algoritmo de Prim cresce a árvore a partir de um vértice, sempre
  acrescentando a aresta mais leve que sai dela, de uma fila de prioridade; o de Kruskal ordena as arestas e
  acrescenta cada uma que liga duas árvores diferentes, com uma estrutura de união e busca. Os dois dão o
  mesmo custo, em $O(E \log E)$ para $E$ arestas.

## Testes

O [run-tests.sh](run-tests.sh) roda cada programa com cada entrada de `tests/<programa>/` e compara o que
ele imprime com a saída gravada ao lado. Quando o Valgrind está instalado, cada caso também roda nele e falha
em qualquer erro de memória ou vazamento. O `make` para em qualquer aviso.

- `graph_search/adjacency-paths`: busca de 0 a 4 e de 4 a 0 numa matriz de adjacência.
- `graph_search/incidence-path`: o mesmo grafo como matriz de incidência.
- `graph_search/incidence-edges-out-of-order`: uma matriz de incidência cujas colunas de arestas não seguem
  os vértices; as duas buscas alcançam todos os vértices.
- `graph_search/two-components`: duas buscas num grafo de dois componentes; cada uma fica no seu.
- `graph_search/invalid-then-exit`: uma opção inválida e depois a saída.
- `minimum_spanning_tree/case_0_adjacency` e `case_0_incidence`: um grafo de sete vértices e onze arestas,
  nas duas matrizes; a árvore de Prim a partir de cada vértice e a de Kruskal custam 39.
- `minimum_spanning_tree/case_1_adjacency` e `case_1_incidence`: um grafo de dez vértices e dezessete
  arestas, nas duas matrizes; as árvores custam 57.
- `minimum_spanning_tree/vertex-and-invalid-option`: os vizinhos de um vértice e uma opção inválida.

## Limitações

- Cada programa guarda o grafo numa matriz estática de 11234 por 11234 inteiros, cerca de 500 MB de espaço
  de endereçamento, dos quais só a parte que o grafo usa é tocada.
- Os vértices são numerados a partir de 0, enquanto a busca rotula a partir de 1 as linhas da matriz que lê.
- A busca só conta uma aresta onde a matriz tem 1, então lê grafos sem pesos; a busca em largura imprime
  todos os vértices que alcança como uma fronteira só.
- No programa da árvore geradora, uma aresta só existe onde a matriz tem um valor diferente de zero, e o
  algoritmo de Kruskal ordena a lista de arestas que a opção 4 imprime. Num grafo desconexo, o algoritmo de Prim dá a árvore do componente
  do primeiro vértice, e o de Kruskal uma floresta.
- Os programas leem com `cin` e não conferem os valores: um vértice fora do grafo é lido fora dos limites da
  matriz.
