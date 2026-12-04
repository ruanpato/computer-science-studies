[English](README.md) · **Português**

# Busca em grafos

Um programa em C++ que lê um grafo não direcionado como matriz de adjacência ou de incidência e, para cada
par de vértices digitado, mostra a ordem em que uma busca em profundidade e uma busca em largura visitam o
grafo a partir do primeiro vértice, com o segundo marcado. É um jeito de ver as duas buscas lado a lado no
mesmo grafo.

| | |
|---|---|
| Área | [Grafos](../README.pt-BR.md) |
| Linguagem e ferramentas | C++17; GCC, Make, clang-format e Valgrind |
| Roda em | `c-cpp` |

## O que pede

Ler um grafo sem pesos e rodar as duas buscas entre dois vértices dele.

- O grafo vem como matriz de adjacência ($V \times V$) ou como matriz de incidência ($V \times E$),
  escolhida num menu.
- Os vértices são numerados a partir de 0. Cada par de vértices digitado começa as duas buscas; o par
  `-1 -1` encerra o programa.
- A busca em profundidade entra nos vizinhos em ordem crescente, por recursão.
- A busca em largura avança nível por nível, com uma fila.
- Cada busca imprime os vértices na ordem em que os alcança, com o destino entre parênteses.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run algorithms-and-data-structures/graphs/graph-search test     # compila e roda os testes
./run algorithms-and-data-structures/graphs/graph-search run      # roda o programa
./run algorithms-and-data-structures/graphs/graph-search shell    # um terminal na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. O `run` passa para o programa o teclado,
ou um arquivo redirecionado para ele.

### Nativo

Em `algorithms-and-data-structures/graphs/graph-search`:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `g++` e `make` do gerenciador de pacotes | `make && build/graph_search` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make && build/graph_search` |
| Windows | WSL, com os requisitos do Linux | `make && build/graph_search` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Entrada

Na ordem: `1` para matriz de adjacência ou `2` para matriz de incidência; o número de vértices; para a
matriz de incidência, o número de arestas; as linhas da matriz; e depois pares de vértice de partida e de
destino, terminando com `-1 -1`. Os arquivos em [tests/graph_search](tests/graph_search/) seguem esse
formato.

### Exemplo

O grafo do primeiro teste, desenhado abaixo, com busca de 0 a 4:

```text
$ ./run algorithms-and-data-structures/graphs/graph-search run < algorithms-and-data-structures/graphs/graph-search/tests/graph_search/adjacency-paths.in | grep -A1 -E 'first search:|Current node' | head -n 5
Type the start vertex: Type the destination vertex: Depth-first search:
0, 1, 3, 2, (4),
Breadth-first search:
Current node: 0
Frontier: {1, 2, 3, (4), }.
```

## Os grafos dos testes

`adjacency-paths` e `incidence-path` leem o mesmo grafo, uma vez em cada tipo de matriz:

```mermaid
graph LR
    0 --- 1
    0 --- 2
    1 --- 3
    2 --- 3
    3 --- 4
```

`incidence-edges-out-of-order` tem três arestas cujas colunas não seguem os vértices: a = 0-3, b = 1-2 e
c = 2-3.

```mermaid
graph LR
    0 ---|a| 3
    1 ---|b| 2
    2 ---|c| 3
```

`two-components` tem duas partes que nenhuma aresta liga; uma busca a partir de uma nunca chega à outra.

```mermaid
graph LR
    0 --- 1
    2 --- 3
    2 --- 4
    3 --- 4
```

## Conceitos

- **Busca em profundidade.** A partir de um vértice, vá para o primeiro vizinho ainda não visitado, dali
  para o primeiro dele, e assim por diante; quando não sobra nenhum, volte. Aqui a recursão guarda o caminho
  de volta.
- **Busca em largura.** Visite todos os vizinhos da partida, depois todos os vizinhos novos deles, e assim
  por diante, guardando numa fila os vértices cujos vizinhos ainda não foram olhados.
- **Custo.** Com matriz de adjacência, cada busca olha todas as células da linha de cada vértice que visita:
  tempo $O(V^2)$. Com a matriz de incidência, achar os vizinhos de um vértice passa pelas arestas dele e
  pelos vértices de cada uma, $O(V \cdot E)$ por vértice.

A explicação completa está em [Grafos](../../notes/graphs.pt-BR.md), com um exemplo resolvido de cada
busca. O [graph-drawings](../graph-drawings/README.pt-BR.md) desenha as duas buscas passo a passo, também nos
arquivos de entrada deste trabalho.

## Testes

O [run-tests.sh](run-tests.sh) roda o programa com cada entrada de `tests/graph_search/` e compara o que
ele imprime com a saída gravada ao lado. Quando o Valgrind está instalado, cada caso também roda nele e
falha em qualquer erro de memória ou vazamento; o `make` para em qualquer aviso.

- `adjacency-paths`: busca de 0 a 4 e de 4 a 0 no primeiro grafo, como matriz de adjacência.
- `incidence-path`: o mesmo grafo e a mesma busca, como matriz de incidência.
- `incidence-edges-out-of-order`: as duas buscas a partir do 0 chegam a 3, 2 e 1 pelas arestas a, c e b.
- `two-components`: uma busca a partir do 2 fica em {2, 3, 4} e uma a partir do 0 em {0, 1}.
- `invalid-then-exit`: uma opção inválida do menu e depois a saída.

```sh
./run algorithms-and-data-structures/graphs/graph-search test
```

## Limitações

- O grafo fica numa matriz estática de 11234 por 11234 inteiros, cerca de 500 MB de espaço de
  endereçamento, dos quais só a parte que o grafo usa é tocada.
- Os vértices são numerados a partir de 0, enquanto o programa rotula a partir de 1 as linhas da matriz que
  lê.
- Uma aresta só conta onde a matriz tem 1, então o grafo não tem pesos.
- A busca em largura imprime todos os vértices que alcança como uma fronteira só, e não uma por nível.
- O programa lê com `cin` e não confere os valores: um vértice fora do grafo é lido fora dos limites da
  matriz.
