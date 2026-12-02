[English](README.md) · **Português**

# Árvore B

Uma árvore de busca cujos nós guardam muitas chaves, feita para dados que são lidos uma página por vez. Ela associa
números inteiros a valores de 64 bits, como um índice associa uma chave ao lugar do seu registro, e um programa de
comandos mostra os nós e conta quantos cada operação lê ou muda.

| | |
|---|---|
| Área | [Estruturas de dados](../README.pt-BR.md) |
| Linguagem e ferramentas | C11; GCC, Make e Valgrind |
| Roda em | `c-cpp` |

## O que pede

| Arquivo | O que faz |
|---|---|
| `b_tree.h` | A interface: inserção, busca, remoção, intervalos em ordem, uma visita nível por nível, contagens do que aconteceu com os nós e uma conferência das regras. |
| `b_tree.c` | A árvore, com um grau mínimo escolhido quando ela começa. Os nós só são conhecidos aqui. |
| `b_tree_index.c` | O índice de uma tabela imaginária, mudado por comandos: ele acha a linha de uma chave e mostra os nós nível por nível. |

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run algorithms-and-data-structures/data-structures test     # compila e testa a área
./run algorithms-and-data-structures/data-structures demo     # toca as sessões roteirizadas, sem entrada
./run algorithms-and-data-structures/data-structures shell    # um terminal na imagem
```

Nesse terminal, `make build/b-tree/b_tree_index && build/b-tree/b_tree_index` abre o programa, e `help` lista os
comandos dele. No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativo

Em `algorithms-and-data-structures/data-structures`:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` e `make` do gerenciador de pacotes | `make build/b-tree/b_tree_index && build/b-tree/b_tree_index` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/b-tree/b_tree_index && build/b-tree/b_tree_index` |
| Windows | WSL, com os requisitos do Linux | `make build/b-tree/b_tree_index && build/b-tree/b_tree_index` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplo

Parte da sessão gravada no teste `insertions`, com até 3 chaves num nó. Cada par de colchetes é um nó, e uma barra separa
os filhos de nós diferentes:

```text
$ make -s build/b-tree/b_tree_index && build/b-tree/b_tree_index < tests/b-tree/b_tree_index/insertions.in
> insert 50 60 70 80
Inserted 50.
Inserted 60, 1 split.
Inserted 70.
Inserted 80, 1 split.
  level 0: [20 40 60]
  level 1: [10] [30] [50] [70 80]
> insert 90 100
Inserted 90, 1 split, now with 3 levels.
Inserted 100, 1 split.
  level 0: [40]
  level 1: [20] [60 80]
  level 2: [10] [30]  /  [50] [70] [90 100]
> find 70
70 is in row 7: 3 nodes read.
> find 75
75 is not there: 3 nodes read.
> range 35 75
           40  row 4
           50  row 5
           60  row 6
           70  row 7
4 keys: 6 nodes read.
```

`--no-color` e a variável `NO_COLOR` desligam as cores.

### Em outro programa

O `b_tree.h` é tudo o que um programa precisa conhecer, além de compilar `b_tree.c` com os arquivos `queue.c` e
`circular_array.c` da [fila](../queue-and-deque/README.pt-BR.md), que a visita nível por nível usa. O tipo `b_tree_t` é
opaco: os nós são declarados em `b_tree.c`, e quem está de fora vê chaves, valores e contagens de nós.

```c
#include "b_tree.h"

b_tree_t *index = b_tree_create(64); // de 63 a 127 chaves num nó
uint64_t row;
int nodes_read;

b_tree_insert(index, 1897, 5);
if (b_tree_search(index, 1897, &row, &nodes_read))
    printf("row %" PRIu64 ", after %d nodes\n", row, nodes_read);
b_tree_range(index, 1890, 1915, visit, context); // chama visit com cada entrada, em ordem
b_tree_destroy(index);
```

Num índice guardado em arquivo, um nó seria uma página, e os ponteiros para os filhos seriam números de página. As
funções de `b_tree.c` que criam, leem e liberam um nó mudariam; a divisão, o empréstimo e a junção ficariam iguais. Uma
árvore B+, a forma mais comum de um índice de banco de dados, guarda todos os valores nas folhas e só cópias das chaves
acima delas. O [simulador de SGBD](../../../databases/dbms-simulator/README.pt-BR.md) tem uma, nas páginas de um arquivo, e os
testes dele a comparam com esta árvore.

## Conceitos

Com um **grau mínimo** $t \geq 2$, os **invariantes** de uma árvore B são:

1. todo nó tem no máximo $2t - 1$ chaves, em ordem crescente, e todo nó, menos a raiz, tem pelo menos $t - 1$;
2. um nó com $k$ chaves é uma folha ou tem $k + 1$ filhos, e as chaves de cada filho estão entre as duas chaves em volta
   dele;
3. todas as folhas estão no mesmo nível.

Uma árvore de altura $h$, em arestas, tem pelo menos $2t^h - 1$ chaves, então

$$
h \leq \log_t \frac{n + 1}{2}.
$$

Com $t = 64$, uma árvore de 64.000 chaves tem no máximo três níveis, e uma busca lê no máximo três nós.

Uma inserção desce uma vez só, e **divide** cada nó cheio antes de entrar nele: a chave do meio sobe para o pai, que não
está cheio. Uma remoção também desce uma vez só, e dá a cada nó uma chave a mais que o mínimo antes de entrar nele: ela
**pega emprestada** uma, por meio do pai, de um irmão que pode ceder, ou **junta** o nó com um irmão.

```mermaid
flowchart TB
    subgraph before ["inserir 40 com t = 2: a raiz está cheia"]
        a["10 20 30"]
    end
    subgraph after ["o 20 sobe, e o 40 entra na folha da direita"]
        b["20"] --> c["10"] & d["30 40"]
    end
    before --> after
```

### Complexidade

| Operação | Nós visitados | Tempo, pior caso | Espaço extra |
|---|---|---|---|
| `b_tree_search` | $O(\log_t n)$ | $O(\log n)$, com busca binária em cada nó | $\Theta(1)$ |
| `b_tree_insert` | $O(\log_t n)$ | $O(t \log_t n)$ | um nó novo por divisão, e uma raiz nova quando a raiz se divide |
| `b_tree_remove` | $O(\log_t n)$ | $O(t \log_t n)$ | $\Theta(1)$ |
| Uma divisão, um empréstimo ou uma junção | 3 | $\Theta(t)$ | um nó, numa divisão |
| `b_tree_range`, com $k$ chaves no intervalo | $O(\log_t n + k / t)$ | $O(\log n + k)$ | $O(\log_t n)$ |
| `b_tree_level_order` | todos | $\Theta(n)$ | $\Theta(n / t)$, a fila |
| `b_tree_check` | todos | $\Theta(n)$ | $O(\log_t n)$ |
| `b_tree_stats` | nenhum | $\Theta(1)$ | $\Theta(1)$ |

$n$ é o número de chaves. No melhor caso, uma busca acha a chave na raiz, em um nó. Mover as chaves de um nó custa
$\Theta(t)$ passos na memória, que são baratos perto de ler uma página de um disco.

A explicação completa está em [Árvores balanceadas](../../notes/balanced-trees.pt-BR.md), com cada caso da inserção e da
remoção.

## Testes

[tests/b_tree_test.c](tests/b_tree_test.c) tem os testes de unidade, que o `make test` também roda no Valgrind. Uma falha
mostra o arquivo, a linha e a condição que era falsa, e a árvore quando o formato dela está errado.

- O formato da árvore depois de uma divisão, de um empréstimo e de uma junção, com o número de cada um, e os nós que um
  intervalo lê.
- 10.000 operações aleatórias para cada um dos graus mínimos 2, 3, 4, 5 e 16, com sementes fixas. Depois de cada uma, a
  conferência das regras roda, e todas as entradas, com os valores, e as de um intervalo aleatório são comparadas com um
  vetor ordenado.
- A própria conferência: o teste quebra cada regra de propósito e vê a conferência perceber.
- Uma alocação que falha, para o nó de uma divisão ou para a raiz nova: as chaves ficam como estavam.
- 5000 chaves com grau mínimo 50, todas removidas depois, até a árvore ser uma folha vazia.

As sessões gravadas em `tests/b-tree/` rodam o programa e comparam o que ele imprime, como descreve o
[README da área](../README.pt-BR.md#testes):

- `b_tree_index/insertions`: dez chaves, com divisões até três níveis, uma busca, um intervalo e os números da árvore.
- `b_tree_index/removals`: as mesmas dez chaves saindo, com as chaves que os nós recebem de irmãos e as junções, e o
  grafo.
- `b_tree_index/degrees-and-wrong-commands`: uma árvore com até 5 chaves num nó, e uma explicação para o que não é
  número, grau nem comando.

[tree_comparison](../red-black-tree/README.pt-BR.md#a-comparação) também confere as regras de duas árvores B com até
64.000 chaves.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitações

- A árvore fica na memória. Um nó representa uma página, e contar nós representa contar leituras; nada é escrito em
  arquivo.
- As chaves são do tipo `int` e os valores são números de 64 bits. Há um valor para cada chave, e inserir uma chave de
  novo não o muda.
- Uma inserção prepara a descida antes de saber se a chave já está lá, então inserir uma chave de novo pode dividir nós, e
  remover uma chave que falta pode juntá-los. As chaves e as regras continuam certas.
- Um nó ocupa a memória de $2t - 1$ entradas mesmo quando tem menos.
- O programa mostra árvores com até 100 chaves.

## Além do enunciado

- Valores ao lado das chaves, e intervalos: a árvore funciona como um índice. Tente `find` e `range` em
  `build/b-tree/b_tree_index`.
- O número de nós que uma busca ou um intervalo leu, e o de divisões, empréstimos e junções.
- A árvore como grafo do Graphviz, com o comando `dot`. `dot -Tsvg` o transforma em figura; o Graphviz não está na
  imagem.
- A [comparação](../red-black-tree/README.pt-BR.md#a-comparação) da altura dela com a da árvore AVL e a da rubro-negra.

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- BAYER, R.; MCCREIGHT, E. M. Organization and maintenance of large ordered indexes. Acta Informatica, 1(3), 1972. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
