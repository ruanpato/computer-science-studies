[English](README.md) · **Português**

# Árvore geradora mínima

Um programa em C++ que lê um grafo não direcionado e com pesos como matriz de adjacência ou de incidência,
transforma-o em listas de adjacência e acha uma árvore geradora mínima com o algoritmo de Prim e com o de
Kruskal, por um menu que também imprime o grafo, as arestas e os vizinhos de um vértice.

| | |
|---|---|
| Área | [Grafos](../README.pt-BR.md) |
| Linguagem e ferramentas | C++17; GCC, Make, clang-format e Valgrind |
| Roda em | `c-cpp` |

## O que pede

Ler um grafo conexo com pesos nas arestas e achar, de dois jeitos, um conjunto de arestas que ligue todos os
vértices com a menor soma de pesos.

- O grafo vem como matriz de adjacência ($V \times V$), cuja célula guarda o peso da aresta entre dois
  vértices, ou como matriz de incidência ($V \times E$), cuja coluna guarda o peso de uma aresta nos dois
  vértices dela. Uma célula vazia, com zero, quer dizer que não há aresta.
- O algoritmo de Prim parte de um vértice digitado no menu e imprime cada aresta quando ela entra na árvore,
  e depois o custo.
- O algoritmo de Kruskal percorre as arestas a partir da mais leve e imprime cada uma que mantém, e depois o
  custo.
- O menu também imprime a lista de adjacência de cada vértice, a lista de arestas e os vizinhos de um
  vértice.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run algorithms-and-data-structures/graphs/minimum-spanning-tree test     # compila e roda os testes
./run algorithms-and-data-structures/graphs/minimum-spanning-tree run      # roda o programa
./run algorithms-and-data-structures/graphs/minimum-spanning-tree shell    # um terminal na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. O `run` passa para o programa o teclado,
ou um arquivo redirecionado para ele.

### Nativo

Em `algorithms-and-data-structures/graphs/minimum-spanning-tree`:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `g++` e `make` do gerenciador de pacotes | `make && build/minimum_spanning_tree` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make && build/minimum_spanning_tree` |
| Windows | WSL, com os requisitos do Linux | `make && build/minimum_spanning_tree` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Entrada

Na ordem: `1` para matriz de adjacência ou `2` para matriz de incidência; o número de vértices; para a
matriz de incidência, o número de arestas; as células da matriz, linha por linha; e depois as opções do
menu: `1` imprime o grafo, `2` e um vértice rodam o algoritmo de Prim a partir dele, `3` roda o de Kruskal,
`4` imprime as arestas, `5` e um vértice imprimem os vizinhos dele, e `0` encerra. Os arquivos em
[tests/minimum_spanning_tree](tests/minimum_spanning_tree/) seguem esse formato.

### Exemplo

A árvore de Kruskal do segundo grafo de teste, desenhado abaixo:

```text
$ ./run algorithms-and-data-structures/graphs/minimum-spanning-tree run < algorithms-and-data-structures/graphs/minimum-spanning-tree/tests/minimum_spanning_tree/case_1_adjacency.in | sed -n '/Edge     Weight/,/Cost = /p' | head -n 11
->  Edge     Weight
3 - 6    3
4 - 5    4
0 - 1    6
3 - 5    6
4 - 8    6
6 - 9    6
2 - 6    8
7 - 9    8
0 - 2    10
Cost = 57
```

## Os grafos dos testes

Em cada grafo, as arestas grossas são a árvore geradora mínima que os dois algoritmos acham.

`case_0_adjacency` e `case_0_incidence`: sete vértices e onze arestas, com uma árvore de custo 39.

```mermaid
graph LR
    0 ===|5| 3
    2 ===|5| 4
    3 ===|6| 5
    0 ===|7| 1
    1 ===|7| 4
    4 ===|9| 6
    1 ---|8| 2
    4 ---|8| 5
    1 ---|9| 3
    5 ---|11| 6
    3 ---|15| 4
```

`case_1_adjacency` e `case_1_incidence`: dez vértices e dezessete arestas, com uma árvore de custo 57.

```mermaid
graph LR
    3 ===|3| 6
    4 ===|4| 5
    0 ===|6| 1
    3 ===|6| 5
    4 ===|6| 8
    6 ===|6| 9
    2 ===|8| 6
    7 ===|8| 9
    0 ===|10| 2
    1 ---|11| 3
    1 ---|12| 2
    2 ---|12| 3
    5 ---|12| 8
    8 ---|13| 9
    1 ---|14| 4
    2 ---|16| 7
    6 ---|16| 8
```

`vertex-and-invalid-option`: um caminho de quatro vértices.

```mermaid
graph LR
    0 ---|3| 1
    1 ---|2| 2
    2 ---|4| 3
```

## Conceitos

- **Algoritmo de Prim.** Cresça uma árvore a partir do vértice inicial: guarde numa fila de prioridade as
  arestas que saem da árvore, pegue a mais leve e, se a outra ponta ainda não estiver na árvore, acrescente a
  aresta e ponha na fila as arestas desse vértice. Tempo $O(E \log E)$ com um heap binário.
- **Algoritmo de Kruskal.** Ordene as arestas pelo peso e percorra-as, mantendo cada aresta cujas duas
  pontas estão em árvores diferentes; uma estrutura de união e busca responde isso e junta as duas árvores.
  Tempo $O(E \log E)$, pela ordenação.
- **Representações.** Os dois algoritmos rodam sobre listas de adjacência montadas a partir da matriz,
  então a matriz é lida uma vez, em tempo $O(V^2)$ ou $O(V \cdot E)$.

A explicação completa está em [Grafos](../../notes/graphs.pt-BR.md), que segue os dois algoritmos passo a
passo no primeiro grafo de teste. O [graph-drawings](../graph-drawings/README.pt-BR.md) desenha cada passo dos dois,
também nos arquivos de entrada deste trabalho.

## Testes

O [run-tests.sh](run-tests.sh) roda o programa com cada entrada de `tests/minimum_spanning_tree/` e compara
o que ele imprime com a saída gravada ao lado. Quando o Valgrind está instalado, cada caso também roda nele e
falha em qualquer erro de memória ou vazamento; o `make` para em qualquer aviso.

- `case_0_adjacency` e `case_0_incidence`: o primeiro grafo em cada tipo de matriz; imprime o grafo, as
  arestas, a árvore de Kruskal e a de Prim a partir de cada vértice, todas de custo 39.
- `case_1_adjacency` e `case_1_incidence`: o mesmo para o segundo grafo, de custo 57.
- `vertex-and-invalid-option`: os vizinhos do vértice 2 do caminho e uma opção inválida.

```sh
./run algorithms-and-data-structures/graphs/minimum-spanning-tree test
```

## Limitações

- O grafo fica numa matriz estática de 11234 por 11234 inteiros, cerca de 500 MB de espaço de
  endereçamento, dos quais só a parte que o grafo usa é tocada.
- Uma aresta só existe onde a matriz tem um valor diferente de zero, e uma matriz de incidência precisa ter
  o valor de cada aresta em exatamente duas linhas da coluna dela.
- O algoritmo de Kruskal ordena a lista de arestas que a opção 4 imprime.
- Num grafo desconexo, o algoritmo de Prim dá a árvore do componente do primeiro vértice, e o de Kruskal uma
  floresta.
- O programa lê com `cin` e não confere os valores: uma célula ou um vértice fora do grafo é lido fora dos
  limites da matriz.
