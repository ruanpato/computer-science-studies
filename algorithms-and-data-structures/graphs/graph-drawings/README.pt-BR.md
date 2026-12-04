[English](README.md) · **Português**

# Desenhos de algoritmos de grafos

Que cara tem um algoritmo de grafos enquanto roda? O programa roda as buscas, as árvores geradoras e os caminhos mínimos desta
área e grava um desenho para cada passo, em DOT, a linguagem do Graphviz. Um script transforma os desenhos em imagens SVG e numa
página que passa por eles um a um. O grafo de exemplo tem as salas de um museu que um gato visita à noite.

| | |
|---|---|
| Área | [Grafos](../README.pt-BR.md) |
| Linguagem e ferramentas | C++17 e um script de shell; Graphviz, GCC, Make, clang-format, AddressSanitizer e UndefinedBehaviorSanitizer; Python para os testes |
| Roda em | `c-cpp` |

## O que pede

Uma saída que possa ser desenhada, para os algoritmos dos outros trabalhos de grafos.

- **Um gravador de arquivos DOT** para o grafo dos [caminhos mínimos](../shortest-paths/README.pt-BR.md), com um estilo para cada
  coisa que um algoritmo pode fazer com um vértice ou uma aresta.
- **Um arquivo por passo** da busca em largura e da busca em profundidade, com a árvore da busca, e dos dois algoritmos de árvore
  geradora mínima.
- **O caminho mínimo** encontrado e, quando pedido, cada passo que levou a ele.
- **Uma opção** que liga a saída e escolhe a pasta, e um script que desenha os arquivos com o Graphviz.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run algorithms-and-data-structures/graphs/graph-drawings test     # compila e roda os testes
./run algorithms-and-data-structures/graphs/graph-drawings demo     # toca uma sessão pronta, sem entrada
./run algorithms-and-data-structures/graphs/graph-drawings run      # a ajuda do programa
./run algorithms-and-data-structures/graphs/graph-drawings shell    # um terminal na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. Os nomes dos arquivos e das pastas partem da pasta do trabalho,
que é onde o programa roda.

### Desenhar uma sequência

Dois comandos: um grava os desenhos, e o outro faz as imagens.

```sh
./run algorithms-and-data-structures/graphs/graph-drawings run bfs graphs/night-museum.graph Door --dot build/museum
./run algorithms-and-data-structures/graphs/graph-drawings run render build/museum
```

A pasta fica com o desenho `frame-000.dot` e a imagem `frame-000.svg` de cada passo, com o mesmo número, e com a página
`frames.html`. Abra a página num navegador: os botões, o controle deslizante e as setas para a esquerda e para a direita passam
pelos passos, e "Play" faz isso sozinho. As imagens estão dentro da página, então ela pode ser movida ou enviada sozinha, e não
precisa de rede.

Gravar de novo na mesma pasta tira os desenhos, as imagens e a página da execução anterior, e não mexe em nenhum outro arquivo. O
Git ignora `build/`. A demonstração deixa seis sequências em `build/demo`.

### Nativo

Em `algorithms-and-data-structures/graphs/graph-drawings`:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `g++`, `make` e `graphviz` do gerenciador de pacotes | `make && build/graph_drawings help` |
| macOS | Xcode Command Line Tools (`xcode-select --install`), e `graphviz` do Homebrew | `make && build/graph_drawings help` |
| Windows | WSL, com os requisitos do Linux | `make && build/graph_drawings help` |

Ali o segundo comando é `sh render.sh build/museum`. Só esse script e os testes usam o Graphviz; o programa grava os arquivos DOT
sem ele. Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows. O `make` compila também
arquivos de [shortest-paths](../shortest-paths/README.pt-BR.md) e do [heap](../../data-structures/heap/README.pt-BR.md), então
precisa do repositório inteiro e não só desta pasta.

### Comandos

| Comando | O que desenha |
|---|---|
| `bfs <arquivo> <início>` | uma busca em largura, com um passo quando um vértice entra na fila e quando sai dela |
| `dfs <arquivo> <início>` | uma busca em profundidade, com um passo cada vez que ela vai a um vértice novo e cada vez que volta |
| `prim <arquivo> <início>` | uma árvore geradora mínima pelo algoritmo de Prim, com um passo para cada aresta que entra na árvore |
| `kruskal <arquivo>` | uma árvore geradora mínima pelo algoritmo de Kruskal, com um passo para cada aresta, escolhida ou não |
| `path <arquivo> <de> <para>` | o caminho mínimo |

- `--dot <pasta>` grava os desenhos. Sem ela, o programa imprime os passos e a resposta, e não grava arquivo nenhum.
- `--steps`, em `path`, desenha também cada passo do algoritmo, e não só o caminho.
- `--algorithm`, em `path`, escolhe `dijkstra` ou `bellman-ford`. Sem ela, o programa usa o algoritmo de Dijkstra quando nenhum
  peso é negativo.
- `--no-color` e a variável `NO_COLOR` desligam as cores do terminal. Elas não mudam nada nos desenhos.

O programa termina com 0, com 1 quando não há caminho mínimo, e com 2 quando o comando, o arquivo, o grafo ou a pasta está errado.

### Exemplo

```text
$ ./run algorithms-and-data-structures/graphs/graph-drawings run prim ../shortest-paths/graphs/bread-round.graph Bakery --dot build/roads
Minimum spanning tree by Prim's algorithm, from Bakery

  step  what happens
     1  The tree starts with Bakery
     2  The lightest edge that leaves the tree is Bakery -- Bridge (2), and brings Bridge in
     3  The lightest edge that leaves the tree is Bridge -- Square (1), and brings Square in
     4  The lightest edge that leaves the tree is Square -- Castle (5), and brings Castle in
     5  The lightest edge that leaves the tree is Castle -- Swamp (2), and brings Swamp in
     6  The lightest edge that leaves the tree is Mill -- Swamp (2), and brings Mill in
     7  The lightest edge that leaves the tree is Swamp -- Dragon-Cave (3), and brings Dragon-Cave in
     8  No edge leaves the tree any more: it has 6 edges that cost 15

  edge                  weight
  Bakery -- Bridge           2
  Bridge -- Square           1
  Square -- Castle           5
  Castle -- Swamp            2
  Mill -- Swamp              2
  Swamp -- Dragon-Cave       3
  in all                    15

Wrote 8 drawings to build/roads. To see them: sh render.sh build/roads
```

## O que os estilos querem dizer

Embaixo do grafo, cada imagem tem o título, o número e a legenda do passo, e uma lista dos estilos daquele algoritmo. Um estilo é
uma cor e uma linha ao mesmo tempo, então também dá para reconhecê-lo sem as cores. O nome dele é a classe do vértice ou da aresta,
no arquivo DOT e na imagem SVG.

| Vértice | Aparência | Buscas | Árvores geradoras | Caminhos mínimos |
|---|---|---|---|---|
| `unseen` | branco | não alcançado | fora da árvore; no de Kruskal, sozinho | ainda sem caminho |
| `waiting` | amarelo, linha tracejada | na fila, ou na pilha | | tem um custo que pode diminuir |
| `current` | laranja, linha preta grossa | saiu da fila agora, ou está no topo da pilha | entrou neste passo, ou é uma ponta da aresta deste passo | retirado neste passo, ou o custo dele diminuiu |
| `visited` | azul-claro | pronto | na árvore | o custo é definitivo, no algoritmo de Dijkstra |
| `selected` | verde-escuro, texto branco | | | no caminho mínimo, ou no ciclo negativo |

| Aresta | Aparência | Buscas | Árvores geradoras | Caminhos mínimos |
|---|---|---|---|---|
| `plain` | fina, cinza | não olhada | nada aconteceu com ela ainda | não usada |
| `waiting` | amarelo-escura, tracejada | | no de Prim, sai da árvore e pode ser a próxima | |
| `current` | laranja, muito grossa | | no de Kruskal, escolhida neste passo | dá um custo menor neste passo |
| `tree` | azul, grossa | na árvore da busca | na árvore geradora | última aresta do melhor caminho até agora |
| `rejected` | fina, cinza-clara, tracejada | leva a um vértice já alcançado | fecharia um ciclo | |
| `selected` | verde-escura, muito grossa | | | no caminho mínimo, ou no ciclo negativo |

A segunda linha de um vértice é um número do algoritmo: a quantas arestas do início ele está, numa busca em largura; quando a busca
chegou e quando saiu de vez, numa busca em profundidade, como `2/7`; e o custo, nos caminhos mínimos, em que ∞ quer dizer que não
há caminho. Uma aresta que foi seguida tem uma seta nesse sentido, também quando o grafo é não direcionado.

## Os grafos de exemplo

O programa lê os arquivos dos [caminhos mínimos](../shortest-paths/README.pt-BR.md#os-arquivos-de-grafo): listas de arestas com
nomes, e as matrizes de [graph-search](../graph-search/README.pt-BR.md) e de
[minimum-spanning-tree](../minimum-spanning-tree/README.pt-BR.md), cujas entradas gravadas podem ser desenhadas como estão.

| Arquivo | O que desenhar com ele |
|---|---|
| [night-museum.graph](graphs/night-museum.graph), não direcionado, com um laço e duas salas aonde nenhuma porta leva | `bfs` e `dfs` a partir de `Door`, para comparar a ordem das salas |
| [bread-round.graph](../shortest-paths/graphs/bread-round.graph), dos caminhos mínimos, não direcionado, com arestas paralelas | `prim`, `kruskal` e `path` |
| [wizard-errands.graph](../shortest-paths/graphs/wizard-errands.graph), dos caminhos mínimos, com um peso negativo | `path` de `Farm` a `Inn`, com `--steps` |
| [goblin-market.graph](../shortest-paths/graphs/goblin-market.graph), dos caminhos mínimos, com um ciclo negativo | `path` de `Purse` a `Crown`, que desenha o ciclo |

## Conceitos

- **O algoritmo não sabe que é desenhado.** Cada um recebe uma função opcional, um observador, e a chama em cada passo. Quem faz os
  desenhos é o observador.
- **Um passo é um estado.** Um desenho tem o estilo de todos os vértices e de todas as arestas naquele momento, e não o que mudou,
  então cada arquivo pode ser desenhado sozinho e em qualquer ordem.
- **Nada se mexe.** O Graphviz escolhe as posições a partir dos vértices, das arestas e dos tamanhos. O programa dá um tamanho só a
  todos os vértices, com espaço para o texto mais longo da execução inteira, então as posições são as mesmas em todos os passos.

A explicação completa está em [Desenhar um algoritmo passo a passo](../../notes/drawing-algorithms.pt-BR.md), e os algoritmos estão
em [Grafos](../../notes/graphs.pt-BR.md) e em
[Caminhos mínimos e ordenação topológica](../../notes/shortest-paths.pt-BR.md).

## Usar os desenhos em outro programa

O grafo, os arquivos dele e os caminhos mínimos são os de
[shortest-paths](../shortest-paths/README.pt-BR.md#usar-os-algoritmos-em-outro-programa), compilados daquela pasta. Os dois
programas das matrizes não têm um grafo que outro programa possa usar, então as buscas e as árvores geradoras estão aqui de novo,
sobre esse grafo, e escolhem as mesmas arestas na mesma ordem.

| Arquivos em `src/` | O que têm |
|---|---|
| `search.*` | as duas buscas, com um observador |
| `spanning_tree.*` | os algoritmos de Prim e de Kruskal, com um observador |
| `drawing.*` | os estilos, e um grafo com eles como arquivo DOT; não sabe nada dos algoritmos |
| `runs.*` | uma função para cada algoritmo, que o roda e guarda um desenho de cada passo |

Outro algoritmo sobre o mesmo grafo pode ser desenhado só com `drawing.h`: preencha uma `Sequence` com um `Drawing` para cada passo
e chame `write_frames`.

## Testes

`make test` compila tudo com os avisos como erros e roda:

- **Os testes de unidade**, em [tests/](tests/), com AddressSanitizer e UndefinedBehaviorSanitizer.
  - As buscas em 300 grafos aleatórios: as duas alcançam os mesmos vértices, as profundidades da busca em largura são as distâncias
    que o algoritmo de Dijkstra dá, e num grafo não direcionado cada aresta fora da árvore da busca em profundidade vai a um
    ancestral.
  - As árvores geradoras em 300 grafos aleatórios com pesos negativos, laços e arestas paralelas, contra todos os conjuntos de
    arestas.
  - Os desenhos de 200 grafos aleatórios por todos os algoritmos: as arestas destacadas no último são as que o algoritmo devolve,
    uma árvore só cresce de um desenho para o próximo, e todo estilo que aparece está na legenda.
  - O texto dos arquivos DOT, com nomes que têm aspas, barras invertidas e outros caracteres da linguagem.
- **As sessões gravadas**, em [tests/sessions/](tests/sessions/), com o programa comum e com os sanitizers. Cada arquivo diz na
  primeira linha o que demonstra. `make record` as grava de novo.
- **As execuções desenhadas**, em [drawings_test.py](tests/drawings_test.py), que desenha execuções inteiras com o Graphviz e lê as
  imagens SVG. O Graphviz não tem nada a dizer de nenhum arquivo, nem um aviso; as arestas destacadas são a árvore ou o caminho que
  o programa imprime; e nenhum vértice se mexe. Ele também compara as ordens e as árvores com as saídas gravadas de graph-search e
  de minimum-spanning-tree, e procura todas as imagens dentro da página.
- **A demonstração**, em que cada passo confere como o comando termina e um pedaço do que ele imprime.

```sh
./run algorithms-and-data-structures/graphs/graph-drawings test
```

## Limitações

- Os desenhos são para grafos pequenos: até 100 vértices, 300 arestas e 999 passos. Acima disso o programa avisa e não desenha nada.
- O Graphviz põe os vértices em fileiras de cima para baixo, também quando o grafo é não direcionado, então um mapa sai como
  fileiras de cidades.
- O algoritmo de Floyd-Warshall, as ordenações topológicas, os fluxos e as colorações não têm desenhos. O primeiro preenche uma
  matriz, e não tem árvore nem caminho para mostrar em cada passo.
- Num grafo lido como matriz de incidência, a busca em profundidade de graph-search guarda os vizinhos de todos os níveis numa só
  fila de prioridade, e a ordem dela pode ser diferente da daqui.
- O algoritmo de Kruskal passa por todas as arestas, também quando a árvore já está completa, como em minimum-spanning-tree.
- O tamanho dos vértices é uma estimativa, porque depende da fonte que o navegador ou o Graphviz encontra. Um nome em letras muito
  largas pode encostar na borda.
- Um caractere de controle num nome é desenhado como um ponto de interrogação.

## Além do enunciado

- A página que passa pelos passos, num arquivo só: `run render <pasta>`, e depois `frames.html`.
- A lista de estilos e a legenda do passo dentro de cada imagem.
- Desenhos do algoritmo de Bellman-Ford, com as rodadas dele, e do ciclo negativo que deixa um vértice sem caminho mínimo:
  `run path ../shortest-paths/graphs/goblin-market.graph Purse Crown --steps --dot build/market`.
- As mesmas árvores dos outros dois programas da área, comparadas aresta por aresta nos testes.

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- GANSNER, E. R.; NORTH, S. C. An open graph visualization system and its applications to software engineering. Software: Practice and Experience, 30(11), 2000. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- GANSNER, E. R.; KOUTSOFIOS, E.; NORTH, S. C.; VO, K.-P. A technique for drawing directed graphs. IEEE Transactions on Software Engineering, 19(3), 1993. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- GRAPHVIZ. DOT Language; Attributes. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
