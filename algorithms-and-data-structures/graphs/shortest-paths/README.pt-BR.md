[English](README.md) · **Português**

# Caminhos mínimos e ordenação topológica

Os algoritmos de Dijkstra, de Bellman-Ford e de Floyd-Warshall, e duas ordenações topológicas, sobre grafos com pesos, em C++.
O programa lê um grafo de um arquivo, imprime o caminho mais barato e o custo dele, e pode mostrar cada passo do algoritmo. Os
grafos de exemplo têm uma entrega de pão, um mago com um gato, um mercado de goblins, um chá com um dragão e uma repartição de
alvarás.

| | |
|---|---|
| Área | [Grafos](../README.pt-BR.md) |
| Linguagem e ferramentas | C++17, e o heap em C11; GCC, Make, clang-format, AddressSanitizer e UndefinedBehaviorSanitizer |
| Roda em | `c-cpp` |

## O que pede

Achar os caminhos mais baratos de um grafo com pesos e uma ordem para os vértices de um grafo direcionado sem ciclos, cada coisa
de mais de um jeito, sobre os grafos dos programas de [busca](../graph-search/README.pt-BR.md) e de
[árvore geradora](../minimum-spanning-tree/README.pt-BR.md), estendidos com pesos e direções.

- **Algoritmo de Dijkstra** com um heap binário, e o caminho até cada vértice.
- **Bellman-Ford**, com pesos negativos, que acha um ciclo negativo quando a partida alcança um.
- **Floyd-Warshall**, o custo entre todos os pares de vértices, e o caminho entre dois quaisquer.
- **Ordenação topológica** pelo algoritmo de Kahn e por busca em profundidade, que dão um ciclo quando não há ordem.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run algorithms-and-data-structures/graphs/shortest-paths test     # compila e roda os testes
./run algorithms-and-data-structures/graphs/shortest-paths demo     # toca uma sessão pronta, sem entrada
./run algorithms-and-data-structures/graphs/shortest-paths run      # a ajuda do programa
./run algorithms-and-data-structures/graphs/shortest-paths run path graphs/bread-round.graph Bakery --steps
./run algorithms-and-data-structures/graphs/shortest-paths shell    # um terminal na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. Os nomes dos arquivos partem da pasta do trabalho, que é onde o
programa roda.

### Nativo

Em `algorithms-and-data-structures/graphs/shortest-paths`:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc`, `g++` e `make` do gerenciador de pacotes | `make && build/shortest_paths help` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make && build/shortest_paths help` |
| Windows | WSL, com os requisitos do Linux | `make && build/shortest_paths help` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows. O `make` compila também o
[heap.c](../../data-structures/heap/heap.c), então precisa do repositório inteiro e não só desta pasta.

### Comandos

| Comando | O que faz |
|---|---|
| `path <arquivo> <de> [<para>]` | o caminho mais barato entre dois vértices, aresta por aresta, ou o custo e o caminho de um até cada um dos outros |
| `matrix <arquivo>` | o custo entre todos os pares de vértices, por Floyd-Warshall; `--tsv` imprime uma linha para cada par |
| `sort <arquivo>` | uma ordem topológica por cada algoritmo, ou um ciclo |
| `show <arquivo>` | os vértices e as arestas que saem de cada um |
| `convert <arquivo>` | o grafo como lista de arestas, também quando o arquivo tem uma matriz |
| `times [<vértices> ...]` | uma comparação de tempo dos três algoritmos de caminho mínimo |

`--steps` mostra o que o algoritmo faz em `path`, `matrix` e `sort`. `--algorithm` escolhe entre `dijkstra`, `bellman-ford` e
`floyd-warshall`, ou entre `kahn` e `dfs`; sem ele, o `path` usa o algoritmo de Dijkstra quando nenhum peso é negativo e o de
Bellman-Ford quando algum é. `--no-color` e a variável `NO_COLOR` desligam as cores. O programa termina com 0 quando há
resposta, com 1 quando não há, como sem caminho, com um ciclo negativo ou com um ciclo numa ordenação, e com 2 quando o comando
ou o arquivo está errado.

### Exemplo

```text
$ ./run algorithms-and-data-structures/graphs/shortest-paths run path graphs/bread-round.graph Bakery Dragon-Cave
Bakery -> Bridge -> Square -> Castle -> Swamp -> Dragon-Cave

  edge                  weight  so far
  Bakery -> Bridge           2       2
  Bridge -> Square           1       3
  Square -> Castle           5       8
  Castle -> Swamp            2      10
  Swamp -> Dragon-Cave       3      13

Cost 13, by Dijkstra's algorithm.
$ ./run algorithms-and-data-structures/graphs/shortest-paths run path graphs/goblin-market.graph Purse Crown
No path from Purse to Crown is the shortest. It can go around a negative cycle, and costs less each time.
Negative cycle: Cheese -> Candle -> Cat -> Cheese, -1 each time around
```

## Os arquivos de grafo

### A lista de arestas

Texto puro, uma coisa por linha. O que vem depois de um `#` é comentário, e linhas vazias não contam.

```text
# A primeira linha diz o tipo do grafo: directed (direcionado) ou undirected (não direcionado).
directed
vertex Lighthouse        # um vértice
edge Bakery Bridge 2     # uma aresta: de, para e peso
edge Bridge Bakery       # sem peso, ele é 1
```

| Parte | O que pode ser |
|---|---|
| nome | uma palavra sem espaços que não começa com `#` |
| peso | um número inteiro, também negativo |
| ordem | os vértices são numerados a partir de 0 na ordem em que aparecem, e as arestas na ordem das linhas |
| `vertex` | só é preciso para um vértice sem arestas, ou para escolher a ordem; uma segunda linha com o mesmo nome é um erro |
| laços e arestas paralelas | são aceitos, cada um na sua linha |

O `convert` escreve todo grafo nesse formato com uma linha `vertex` para cada vértice, e depois uma linha `edge` para cada aresta,
sempre com o peso. Um programa que lê a saída dele pode cortar cada linha nos espaços e olhar a primeira palavra.

### As matrizes dos outros dois programas

Um arquivo que começa com `1` ou `2` é lido como matriz de adjacência ou de incidência, como na entrada da
[busca](../graph-search/README.pt-BR.md) e da [árvore geradora](../minimum-spanning-tree/README.pt-BR.md): o grafo é não
direcionado e os vértices se chamam 0, 1, 2 e assim por diante. O que vem depois da matriz é a sessão que foi digitada naqueles
programas, e não é lido. Assim, os arquivos de teste deles funcionam aqui:

```sh
./run algorithms-and-data-structures/graphs/shortest-paths run convert ../graph-search/tests/graph_search/two-components.in
./run algorithms-and-data-structures/graphs/shortest-paths run path ../minimum-spanning-tree/tests/minimum_spanning_tree/case_0_adjacency.in 0 6
```

Este trabalho tem em comum com aqueles programas os arquivos, e não o código. O grafo deles é uma matriz estática dentro de cada
programa, em que um zero é nenhuma aresta; aqui ele é uma classe com as listas de vizinhos que o programa da árvore geradora monta
a partir da matriz, mais direções, nomes, pesos zero e arestas paralelas.

### Os grafos de exemplo

| Arquivo | Grafo | O que mostra |
|---|---|---|
| [bread-round.graph](graphs/bread-round.graph) | não direcionado, com um laço, duas estradas paralelas e um vértice aonde nada chega | o algoritmo de Dijkstra |
| [wizard-errands.graph](graphs/wizard-errands.graph) | direcionado, com um peso negativo e sem ciclo negativo | por que o algoritmo de Dijkstra o recusa, e como Bellman-Ford e Floyd-Warshall o resolvem |
| [goblin-market.graph](graphs/goblin-market.graph) | direcionado, com um ciclo negativo | quais custos um ciclo negativo estraga, e quais não |
| [dragon-tea.graph](graphs/dragon-tea.graph) | direcionado, sem ciclos | ordens topológicas |
| [permit-office.graph](graphs/permit-office.graph) | direcionado, com um ciclo | nenhuma ordem topológica |

## Conceitos

- **Dijkstra.** Tire o vértice mais próximo entre os que não estão prontos, cujo custo então é definitivo, e veja se as arestas
  dele dão um custo menor aos vizinhos. O mais próximo vem de um heap binário.
- **Bellman-Ford.** Percorra todas as arestas e diminua todo custo que possa diminuir, no máximo $V - 1$ vezes. Se mais uma vez
  ainda diminui um custo, há um ciclo negativo.
- **Floyd-Warshall.** Guarde o custo entre todos os pares, e deixe os caminhos passarem por mais um vértice de cada vez.
- **Kahn.** Tire um vértice em que nenhuma aresta chega, remova as arestas dele, e repita. Se não há mais nenhum para tirar e
  ainda há vértices, eles têm um ciclo.
- **Ordenação por busca em profundidade.** Ponha cada vértice na frente da ordem quando a busca sai dele. Uma aresta para um
  vértice em que a busca ainda está fecha um ciclo.

### Complexidade e condições

| Algoritmo | Função | Exige | Tempo | Espaço extra |
|---|---|---|---|---|
| Dijkstra | `dijkstra` | nenhum peso negativo no grafo | $O((V + E) \log V)$ | $O(V + E)$ |
| Bellman-Ford | `bellman_ford` | nada; um ciclo negativo que a partida alcança é informado | $O(V \cdot E)$ | $O(V)$ |
| Floyd-Warshall | `floyd_warshall` | nada; os pares que um ciclo negativo estraga são marcados | $\Theta(V^3)$ | $\Theta(V^2)$ |
| Kahn | `sort_by_kahn` | um grafo direcionado; um ciclo é informado | $\Theta(V + E)$ | $\Theta(V)$ |
| Busca em profundidade | `sort_by_depth_first_search` | um grafo direcionado; um ciclo é informado | $O(V + E)$ | $\Theta(V)$ |

$V$ é o número de vértices e $E$ o de arestas.

Os casos de borda:

- **Um peso negativo e Dijkstra.** O grafo inteiro é conferido antes da busca, e o erro diz qual é a aresta.
- **Um ciclo negativo.** Só os vértices que ele alcança perdem o custo, mostrado como `-inf`. Um que a partida não alcança não
  muda nada.
- **Um vértice que não é alcançado** tem o custo `-`, e é diferente de um custo de qualquer tamanho.
- **Um laço** nunca encurta um caminho, e é um ciclo negativo quando o peso dele é negativo. **Entre arestas paralelas**, o caminho
  tem a mais barata.
- **Uma aresta não direcionada de peso negativo** já é um ciclo negativo, pois dá para ir e voltar por ela.
- **Estouro.** A soma dos valores absolutos de todos os pesos de um grafo tem de ser menor que $2^{62}$, ou o arquivo é recusado.
  Assim nenhum caminho sem ciclo sai desse limite, e a soma de dois custos cabe em 64 bits. Com ciclos negativos, o Bellman-Ford
  para um custo assim que ele passa abaixo desse limite, e o Floyd-Warshall marca o vértice antes de somar qualquer coisa a ele.

A explicação completa está em [Caminhos mínimos e ordenação topológica](../../notes/shortest-paths.pt-BR.md), que segue cada
algoritmo passo a passo nos grafos de exemplo.

## Usar os algoritmos em outro programa

Tudo menos `main.cpp`, `console.*` e `timing.*` é uma pequena biblioteca, em que cada cabeçalho diz o que as funções dele fazem,
lançam e custam.

| Arquivos em `src/` | O que têm |
|---|---|
| `graph.*` | `Graph`: os vértices e os nomes deles, as arestas, e a lista das arestas que saem de cada vértice |
| `graph_file.*` | a leitura dos dois tipos de arquivo e a escrita da lista de arestas |
| `path.*` | `Path`: os vértices e as arestas de um caminho ou de um ciclo |
| `shortest_paths.*` | os três algoritmos de caminho mínimo |
| `topological_sort.*` | as duas ordenações |
| `random_graph.*` | grafos aleatórios para os testes e os tempos |

Um caminho tem os números das arestas e não só os vértices, então um desenho pode marcar a certa entre duas arestas paralelas. Cada
algoritmo aceita uma função opcional e a chama a cada passo, com o vértice, a aresta e os custos daquele momento. É assim que o
`--steps` funciona, e que o [graph-drawings](../graph-drawings/README.pt-BR.md) desenha cada passo. O `main.cpp` tem um exemplo
para cada um:

```cpp
#include "graph_file.h"
#include "shortest_paths.h"

Graph graph = read_graph_file("graphs/bread-round.graph");
ShortestPaths paths = dijkstra(graph, graph.find_vertex("Bakery"), [&](const SearchStep &step) {
    if (step.kind == SearchStep::Kind::relax)
        std::cout << graph.name(step.vertex) << " now costs " << step.costs[step.vertex] << '\n';
});
Path bread = paths.path_to(graph, graph.find_vertex("Dragon-Cave"));
```

Para um programa em outra linguagem, o `convert` dá o grafo e o `matrix --tsv` os custos, em linhas com os dois nomes e o custo
separados por tabulações. Um par sem caminho não tem linha, e um que um ciclo negativo estraga tem o custo `-inf`.

[flow-and-colouring](../flow-and-colouring/README.pt-BR.md) é feito assim: ele compila o grafo, os arquivos e os caminhos a partir
desta pasta. O [graph-database](../../../databases/graph-database/README.pt-BR.md) lê em Python a saída de `convert` e de
`matrix --tsv`.

O heap de `dijkstra()` é o de [data-structures/heap](../../data-structures/heap/README.pt-BR.md), em C. Ele não tem uma operação
para diminuir a prioridade de um item, então um vértice entra de novo quando o custo dele diminui, e a entrada antiga é pulada
quando sai.

## Testes

O `make test` compila tudo com avisos como erros e roda:

- **Os testes de unidade**, em [tests/](tests/), com AddressSanitizer e UndefinedBehaviorSanitizer, que param num estouro ou num
  erro de memória. Uma falha imprime o arquivo, a linha e a condição que era falsa.
  - Grafos pequenos com os custos calculados à mão, e todos os casos da lista acima, com pesos até o limite.
  - 1500 grafos aleatórios de até 6 vértices, comparados com os custos achados tentando todos os caminhos e todos os ciclos:
    direcionados ou não, com laços, arestas paralelas, pesos zero, pesos negativos e ciclos negativos.
  - 240 grafos aleatórios de 20 a 49 vértices, em que os algoritmos têm de concordar em todos os pares. Todo caminho tem de seguir
    as arestas do grafo, custar o que o algoritmo diz e não repetir vértice, e todo ciclo negativo tem de ser um.
  - As ordens topológicas de 800 grafos aleatórios são conferidas com a lista de arestas, e os ciclos também. Um caminho de 300.000
    vértices confere que a busca não usa a pilha do programa.
  - Os arquivos: os dois formatos, e uma mensagem com a linha para cada erro.
- **As sessões gravadas**, em [tests/sessions/](tests/sessions/), com o programa comum e com os sanitizadores. Cada arquivo diz na
  primeira linha o que demonstra, e depois tem os argumentos, o que o programa imprime e como termina. `make record` as grava de
  novo.
- **A demonstração**, em que cada passo confere como o programa termina e um pedaço do que ele imprime, e o `times` em grafos
  pequenos, que falha quando dois algoritmos não concordam.

```sh
./run algorithms-and-data-structures/graphs/shortest-paths test
```

## Limitações

- Os pesos são números inteiros, com o limite sobre a soma deles dado acima.
- Quando vários caminhos têm o menor custo, só um é mostrado, e de vários ciclos negativos também.
- Num grafo não direcionado com um peso negativo, o caminho mais barato que não repete vértices existe, mas estes algoritmos não o
  procuram; eles informam o ciclo negativo.
- O Floyd-Warshall guarda 12 bytes para cada par de vértices, 1,2 GB para 10.000 vértices, e o programa não recusa um grafo pelo
  tamanho.
- Numa lista de arestas, um erro de digitação no nome de uma aresta acrescenta um vértice. O `show` ajuda a achá-lo.
- Uma matriz é sempre de um grafo não direcionado, e não tem arestas paralelas nem arestas de peso zero.
- As colunas são alinhadas por bytes, então nomes com acentos deslocam as que vêm depois deles.

## Além do enunciado

- Uma ferramenta de linha de comando que lê um grafo e imprime o caminho, o custo dele e os passos do algoritmo:
  `./run algorithms-and-data-structures/graphs/shortest-paths run help`.
- Os arquivos dos outros dois programas de grafos como entrada: `run convert <arquivo>`.
- Um ciclo negativo é mostrado, com os vértices que ele estraga, e o resto da resposta continua certo.
- Uma comparação de tempo dos três algoritmos: `run times`.

### Os tempos

Uma execução do `times` no container, num Intel Core i7 de 13ª geração, deu a tabela abaixo. "one" são os caminhos a partir de um
vértice e "all" os caminhos entre todos os pares, que o algoritmo de Dijkstra acha a partir de um vértice de cada vez; "rounds" é
quantas vezes o Bellman-Ford percorreu as arestas. Os tempos estão em milissegundos, e são a mediana de 5 execuções.

```text
Sparse: four edges for each vertex

  vertices  edges  one: Dijkstra  one: Bellman-Ford  rounds  all: Dijkstra  all: Floyd-Warshall
        50    200          0.004              0.001       4          0.202                0.077
       100    400          0.007              0.003       6          0.955                0.588
       200    800          0.018              0.009       7          4.074                3.289
       400   1600          0.040              0.020       8         21.092               27.704

Dense: half of the pairs of vertices have an edge

  vertices  edges  one: Dijkstra  one: Bellman-Ford  rounds  all: Dijkstra  all: Floyd-Warshall
        50   1247          0.011              0.006       4          0.618                0.178
       100   4961          0.030              0.025       4          3.635                1.342
       200  19974          0.107              0.177       7         21.348                8.369
       400  79716          0.279              0.615       7        117.850               57.018

The worst case of Bellman-Ford: a single path, with its last edge first

  vertices  edges  one: Dijkstra  one: Bellman-Ford  rounds  all: Dijkstra  all: Floyd-Warshall
        50     49          0.001              0.003      50          0.018                0.025
       100     99          0.001              0.011     100          0.068                0.164
       200    199          0.002              0.038     200          0.272                1.155
       400    399          0.005              0.153     400          1.185                8.696

Milliseconds, median of 5 runs, for directed graphs; the weights of the random ones are from 1 to 1000.
one: the paths from one vertex. all: the paths between every pair, which Dijkstra's algorithm
finds from one vertex at a time. rounds: how many times Bellman-Ford went through the edges.
```

- **Todos os pares.** O dobro de vértices faz o Floyd-Warshall demorar perto de oito vezes mais, como diz o $V^3$, qualquer que seja
  o número de arestas. Nos grafos esparsos o algoritmo de Dijkstra a partir de cada vértice o ultrapassa entre 200 e 400 vértices;
  nos densos o Floyd-Warshall leva cerca da metade do tempo ou menos.
- **A partir de um vértice.** Em grafos aleatórios o Bellman-Ford precisa de menos de dez rodadas, e o laço simples dele ganha do
  heap enquanto o grafo é esparso. No pior caso ele precisa de tantas rodadas quantos são os vértices, e demora quatro vezes mais
  para o dobro de vértices.
- Os tempos abaixo de um centésimo de milissegundo são curtos demais para comparar, e outros programas na máquina mudam todos eles.

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- DIJKSTRA, E. W. A note on two problems in connexion with graphs. Numerische Mathematik, 1(1), 1959. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- BELLMAN, R. On a routing problem. Quarterly of Applied Mathematics, 16(1), 1958. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- FLOYD, R. W. Algorithm 97: Shortest path. Communications of the ACM, 5(6), 1962. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- WARSHALL, S. A theorem on Boolean matrices. Journal of the ACM, 9(1), 1962. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- KAHN, A. B. Topological sorting of large networks. Communications of the ACM, 5(11), 1962. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- HOUGARDY, S. The Floyd-Warshall algorithm on graphs with negative cycles. Information Processing Letters, 110(8-9), 2010. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
