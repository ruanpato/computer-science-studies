[English](README.md) · **Português**

# Fluxo máximo e coloração de grafos

Quanto consegue passar por uma rede, e quão poucas cores bastam para um mapa? O programa acha um fluxo máximo com um corte
mínimo que o garante, pelo algoritmo de Edmonds-Karp, e colore grafos com um algoritmo guloso e com o DSATUR, em C++. Ele
pode mostrar cada passo, e os grafos de exemplo têm os canos de sopa de um castelo, um quadro de missões para monstros,
reinos em volta de um lago, um baile de máscaras e um acampamento de magos.

| | |
|---|---|
| Área | [Grafos](../README.pt-BR.md) |
| Linguagem e ferramentas | C++17; GCC, Make, clang-format, AddressSanitizer e UndefinedBehaviorSanitizer |
| Roda em | `c-cpp` |

## O que pede

Dois problemas sobre os grafos, e sobre os arquivos, dos [caminhos mínimos](../shortest-paths/README.pt-BR.md).

- **Fluxo máximo** pelo algoritmo de Edmonds-Karp, num grafo residual, com caminhos aumentantes mínimos achados por busca em
  largura.
- **O que ele leva:** o valor do fluxo, o fluxo em cada aresta e um corte mínimo.
- **Coloração gulosa** dos vértices numa ordem dada.
- **DSATUR**, que pega a cada passo o vértice com o maior grau de saturação, o número de cores diferentes em volta dele.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run algorithms-and-data-structures/graphs/flow-and-colouring test     # compila e roda os testes
./run algorithms-and-data-structures/graphs/flow-and-colouring demo     # toca uma sessão pronta, sem entrada
./run algorithms-and-data-structures/graphs/flow-and-colouring run      # a ajuda do programa
./run algorithms-and-data-structures/graphs/flow-and-colouring run flow graphs/soup-pipes.graph Kitchen Banquet --steps
./run algorithms-and-data-structures/graphs/flow-and-colouring shell    # um terminal na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. Os nomes dos arquivos partem da pasta do trabalho, que é
onde o programa roda.

### Nativo

Em `algorithms-and-data-structures/graphs/flow-and-colouring`:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `g++` e `make` do gerenciador de pacotes | `make && build/flow_and_colouring help` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make && build/flow_and_colouring help` |
| Windows | WSL, com os requisitos do Linux | `make && build/flow_and_colouring help` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows. O `make` compila também
arquivos de [shortest-paths](../shortest-paths/README.pt-BR.md), então precisa do repositório inteiro e não só desta pasta.

### Comandos

| Comando | O que faz |
|---|---|
| `flow <arquivo> <fonte> <sorvedouro>` | o fluxo máximo entre dois vértices, o que cada aresta leva, e um corte mínimo |
| `match <arquivo>` | o maior conjunto de arestas que não dividem vértice, num grafo bipartido, e os vértices que o provam |
| `colour <arquivo> [<vértice> ...]` | uma coloração pelo algoritmo guloso e uma pelo DSATUR |
| `compare [<vértices> ...]` | quantas cores cada algoritmo usa em grafos aleatórios |

- `--steps` mostra o que o algoritmo faz, em `flow` e `colour`. `--tsv` imprime a resposta desses dois comandos como linhas
  para outro programa, separadas por tabulações: as duas pontas, a capacidade e o fluxo de cada aresta, ou cada vértice e a
  sua cor.
- `--algorithm` escolhe entre `greedy` (guloso), `dsatur` e `exact`, que acha o menor número de cores num grafo de até 60
  vértices.
- O algoritmo guloso vai na ordem do arquivo. Os vértices ditos no comando vão primeiro, na ordem deles, e `--order degree`
  pega o resto do que tem mais vizinhos ao que tem menos.
- `--no-color` e a variável `NO_COLOR` desligam as cores do terminal.

O programa termina com 0 quando há resposta, com 1 quando não há, porque o grafo de um emparelhamento não é bipartido, e com
2 quando o comando, o arquivo ou o grafo está errado.

### Exemplo

```text
$ ./run algorithms-and-data-structures/graphs/flow-and-colouring run flow graphs/soup-pipes.graph Kitchen Banquet --steps
  step  path                                                                    sends  in all
     1  Kitchen -> Dungeon -> Library -> Banquet                                    9       9
     2  Kitchen -> Dungeon -> Tower -> Belfry -> Banquet                            1      10
     3  Kitchen -> Armoury -> Dungeon -> Tower -> Belfry -> Banquet                 3      13
     4  Kitchen -> Armoury -> Library <- Dungeon -> Tower -> Belfry -> Banquet      1      14

<- goes against an edge, and takes back what it carried.

The flow from Kitchen to Banquet is 14, with 4 paths.

  edge                carries  of
  Kitchen -> Dungeon       10  10
  Kitchen -> Armoury        4   8
  Dungeon -> Library        8  10
  Library -> Banquet        9   9  cut
  Armoury -> Library        1   6
  Armoury -> Dungeon        3   3
  Dungeon -> Armoury        0   2
  Dungeon -> Tower          5   5  cut
  Tower -> Belfry           4   4
  Tower -> Belfry           1   3
  Belfry -> Banquet         5   6
  Library -> Tower          0   0  cut
  Belfry -> Belfry          0  12

A minimum cut has 3 edges and capacity 14, the same as the flow.
  the side of Kitchen: Kitchen, Dungeon, Armoury, Library
  the side of Banquet: Banquet, Tower, Belfry
$ ./run algorithms-and-data-structures/graphs/flow-and-colouring run colour graphs/kingdoms.graph
Greedy, in the order of the file: 5 colours

  colour  vertices
       1  Moon, Gravel, Far-Marmalade
       2  Teapot, Pyjama
       3  Marmalade
       4  Turnip
       5  Lake

DSATUR: 4 colours

  colour  vertices
       1  Moon, Far-Marmalade, Lake
       2  Gravel, Marmalade
       3  Teapot, Turnip
       4  Pyjama
```

## Os grafos de exemplo

Os arquivos são listas de arestas no [formato dos caminhos mínimos](../shortest-paths/README.pt-BR.md#os-arquivos-de-grafo),
em que o peso de uma aresta é a capacidade dela. As matrizes dos outros dois programas de grafos também funcionam.

| Arquivo | Grafo | O que mostra |
|---|---|---|
| [soup-pipes.graph](graphs/soup-pipes.graph) | direcionado, com canos paralelos, dois que vão em sentidos opostos, um laço e um sem capacidade | um fluxo cujo último caminho pega de volta o que o primeiro mandou |
| [quest-board.graph](graphs/quest-board.graph) | não direcionado e bipartido | um emparelhamento, e por que um troll fica sem missão |
| [kingdoms.graph](graphs/kingdoms.graph) | não direcionado, um anel de cinco em volta de um lago | 4 cores, e uma ordem que custa uma quinta |
| [masked-ball.graph](graphs/masked-ball.graph) | não direcionado e bipartido | uma ordem em que o algoritmo guloso usa uma cor para cada casal, quando duas bastam |
| [wizard-camp.graph](graphs/wizard-camp.graph) | não direcionado, com 7 vértices | o DSATUR usa 4 cores, e 3 bastam |

## Conceitos

- **Grafo residual.** Das duas pontas de uma aresta há dois movimentos: mandar o que ainda cabe, ou pegar de volta o que ela
  leva. Um caminho desses movimentos da fonte ao sorvedouro aumenta o fluxo.
- **Edmonds-Karp.** Pegue um caminho aumentante com o menor número de arestas, por uma busca em largura, encha-o, e repita
  até não haver nenhum.
- **Corte mínimo.** Os vértices que a última busca alcançou são um lado de um corte cuja capacidade é o valor do fluxo.
  Nenhum fluxo pode ser maior que um corte, então os dois estão provados.
- **Coloração gulosa.** Dê a cada vértice a primeira cor que nenhum vizinho tem. O número de cores depende da ordem.
- **DSATUR.** Escolha o próximo vértice enquanto pinta: o que vê mais cores diferentes; entre iguais, o que tem mais vizinhos
  sem cor; e depois o primeiro do grafo.

### Complexidade e condições

| Algoritmo | Função | Exige | Tempo | Espaço extra |
|---|---|---|---|---|
| Edmonds-Karp | `edmonds_karp` | dois vértices diferentes, e nenhuma capacidade negativa | $O(V \cdot E^2)$ num grafo conexo | $O(V + E)$ |
| Emparelhamento, como fluxo | `largest_matching` | um grafo bipartido | $O(V \cdot E)$ num grafo conexo | $O(V + E)$ |
| Coloração gulosa | `greedy_colouring` | nenhum laço, e cada vértice uma vez na ordem | $O(V + E)$ | $O(V + E)$ |
| DSATUR | `dsatur` | nenhum laço | $O(V^2 + E)$ | $O(V \cdot k + E)$ |
| O menor número de cores | `fewest_colours` | nenhum laço, e no máximo 60 vértices | exponencial no pior caso | $O(V \cdot k + E)$ |

$V$ é o número de vértices, $E$ o de arestas e $k$ o de cores usadas.

Os casos de borda:

| No grafo | Fluxo | Coloração |
|---|---|---|
| arestas paralelas | cada uma tem a sua capacidade e o seu fluxo | contam uma vez |
| arestas em sentidos opostos | duas arestas, cada uma com a sua capacidade | contam uma vez |
| uma aresta não direcionada | leva para qualquer um dos lados, até a capacidade no total; `--tsv` mostra um fluxo negativo quando ele vai do segundo vértice para o primeiro | |
| uma aresta direcionada | leva num sentido só | a direção não conta |
| um laço | não leva nada | um erro que diz o vértice: ele seria vizinho de si mesmo |
| capacidade 0 | é como não ter aresta, mas ela pode estar no corte, onde não soma nada | uma aresta como as outras |
| um peso negativo | um erro que diz a aresta | não conta |
| nenhum caminho da fonte ao sorvedouro | o fluxo é 0, e o corte não tem capacidade | |
| a fonte é o sorvedouro | um erro | |
| capacidades que poderiam estourar | o arquivo é recusado: a soma de todos os pesos tem de ser menor que $2^{62}$, para que o valor e o dobro de qualquer capacidade caibam em 64 bits | igual |

A explicação completa está em dois textos, que seguem os grafos de exemplo passo a passo:
[Fluxo máximo](../../notes/maximum-flow.pt-BR.md) e [Coloração de grafos](../../notes/graph-colouring.pt-BR.md).

## Usar os algoritmos em outro programa

O grafo, os arquivos e os caminhos são os de
[shortest-paths](../shortest-paths/README.pt-BR.md#usar-os-algoritmos-em-outro-programa), compilados a partir daquela pasta.
Cada cabeçalho daqui diz o que as funções fazem, lançam e custam.

| Arquivos em `src/` | O que têm |
|---|---|
| `maximum_flow.*` | Edmonds-Karp, com o fluxo de cada aresta e um corte mínimo |
| `matching.*` | os dois lados de um grafo bipartido ou um ciclo ímpar, e o maior emparelhamento |
| `colouring.*` | o algoritmo guloso e duas ordens para ele, o DSATUR e a busca exata |
| `comparison.*` | a tabela de `compare` |

Edmonds-Karp, o algoritmo guloso e o DSATUR aceitam uma função opcional e a chamam a cada passo, com o caminho e o fluxo de
cada aresta, ou com o vértice e as cores naquele momento. É assim que `--steps` funciona:

```cpp
#include "graph_file.h"
#include "maximum_flow.h"

Graph graph = read_graph_file("graphs/soup-pipes.graph");
MaximumFlow soup = edmonds_karp(graph, graph.find_vertex("Kitchen"), graph.find_vertex("Banquet"),
                                [&](const Augmentation &step) { std::cout << step.value << " so far\n"; });
```

## Testes

`make test` compila tudo com avisos tratados como erros e roda:

- **Os testes de unidade**, em [tests/](tests/), com AddressSanitizer e UndefinedBehaviorSanitizer, que param num estouro ou
  num erro de memória. Uma falha imprime o arquivo, a linha e a condição que era falsa.
  - Grafos pequenos resolvidos à mão, com cada linha da tabela de cima, e capacidades no limite.
  - 3200 grafos aleatórios, direcionados e não, com laços e arestas paralelas. Em cada um nenhuma aresta leva mais do que
    pode, o que entra num vértice sai dele, e o valor é a capacidade do corte. Em 2000 deles o valor também é o menor de
    todos os cortes, tentados um a um, e em 1000 é o maior de todos os fluxos, tentando cada número inteiro em cada aresta.
  - 2000 grafos aleatórios para o emparelhamento, contra uma busca que pega ou deixa cada aresta. Toda aresta tem uma ponta
    nos vértices do certificado, e um grafo sem dois lados recebe um ciclo seu com um número ímpar de arestas.
  - Colorações em que nenhuma aresta junta dois vértices da mesma cor. A busca exata dá os números conhecidos de anéis,
    grafos completos, o grafo de Petersen e grafos sem triângulos que precisam de 4 e 5 cores, e concorda em 1100 grafos
    aleatórios com um segundo método, que calcula o menor número de cores de cada conjunto de vértices. O DSATUR usa no
    máximo duas cores em cada um dos grafos bipartidos.
- **As sessões gravadas**, em [tests/sessions/](tests/sessions/), com o programa comum e com o de sanitizadores. Cada arquivo
  diz na primeira linha o que demonstra, e depois tem os argumentos, o que o programa imprime e como termina. `make record`
  as escreve de novo.
- **A demonstração**, em que cada passo confere como o programa termina e um pedaço do que ele imprime.

```sh
./run algorithms-and-data-structures/graphs/flow-and-colouring test
```

## Limitações

- Edmonds-Karp é o algoritmo mais simples cujo tempo não depende das capacidades, e não o mais rápido: para redes grandes há
  outros, como o de Dinic e o push-relabel, que não estão aqui.
- As capacidades são números inteiros, com o limite da soma dado acima.
- De vários fluxos máximos, cortes mínimos, emparelhamentos ou colorações, só um é mostrado.
- Um fluxo tem uma fonte e um sorvedouro. Vários pedem um vértice a mais no arquivo, com arestas para cada um deles.
- O emparelhamento é só para grafos bipartidos, e não usa pesos.
- O algoritmo guloso e o DSATUR não dizem se o número de cores deles é o menor, e a busca exata para em 60 vértices.
- `compare` sorteia cada aresta dos grafos aleatórios por conta própria. Mapas e horários não são assim, e as diferenças
  neles podem ser outras.
- As colunas são alinhadas por bytes, então nomes com acentos deslocam as que vêm depois deles.

## Além do enunciado

- Emparelhamento bipartido pelo código de fluxo máximo, com a garantia de que nenhum par falta:
  `run match graphs/quest-board.graph`.
- O menor número de cores de um grafo pequeno, para ver onde as duas regras erram:
  `run colour graphs/wizard-camp.graph --algorithm exact`.
- Uma ferramenta de linha de comando que mostra cada caminho aumentante e cada escolha do DSATUR: `--steps`.
- Uma comparação das colorações em grafos aleatórios: `run compare`.

### A comparação

`run compare 10 20 50 100` sorteia 100 grafos para cada linha e imprime o número médio de cores. A tabela dos grafos com
metade de todas as arestas possíveis:

```text
  vertices  greedy  greedy by degree  DSATUR  fewest  DSATUR beats greedy  ties  loses
        10    4.37              4.06    3.98    3.97                   36    64      0
        20    6.91              6.32    5.99    5.71                   74    22      4
        50   12.98             11.87   10.95    9.42                   94     5      1
       100   21.30             19.81   18.15                          100     0      0
```

- **DSATUR contra o guloso.** Quanto maior o grafo, mais vezes ele ganha, e por mais. De vez em quando o guloso tem sorte com
  a ordem do arquivo: 4 vezes em 100 com 20 vértices.
- **Contra o menor número.** Com 10 vértices o DSATUR é quase sempre exato. Com 50 ele usa cerca de uma cor e meia a mais, o
  que é 16%.
- **O guloso por grau** fica entre os dois, e não custa mais que uma ordenação.
- Com 10% e com 90% das arestas a ordem é a mesma: DSATUR, guloso por grau, guloso.

Os números vêm da semente e não mudam de uma execução para a outra. `--seed` sorteia outros grafos.

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- FORD, L. R.; FULKERSON, D. R. Maximal flow through a network. Canadian Journal of Mathematics, 8, 1956. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- EDMONDS, J.; KARP, R. M. Theoretical improvements in algorithmic efficiency for network flow problems. Journal of the ACM, 19(2), 1972. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- BRÉLAZ, D. New methods to color the vertices of a graph. Communications of the ACM, 22(4), 1979. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- WELSH, D. J. A.; POWELL, M. B. An upper bound for the chromatic number of a graph and its application to timetabling problems. The Computer Journal, 10(1), 1967. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- MYCIELSKI, J. Sur le coloriage des graphs. Colloquium Mathematicum, 3(2), 1955. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
