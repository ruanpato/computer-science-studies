[English](README.md) · **Português**

# Árvore rubro-negra

Um conjunto de números inteiros numa árvore binária de busca cujos nós são vermelhos ou pretos, com regras que a
mantêm balanceada. Um programa de comandos desenha a árvore depois de cada operação, e uma comparação põe as mesmas
chaves nela, na [árvore AVL](../avl-tree/README.pt-BR.md) e na [árvore B](../b-tree/README.pt-BR.md).

| | |
|---|---|
| Área | [Estruturas de dados](../README.pt-BR.md) |
| Linguagem e ferramentas | C11; GCC, Make e Valgrind |
| Roda em | `c-cpp` |

## O que pede

| Arquivo | O que faz |
|---|---|
| `red_black_tree.h`, `red_black_tree.c` | A árvore: inserção, remoção e busca, o percurso em ordem, uma visita nível por nível, a altura e uma conferência das regras. |
| `red_black_set.c` | Um conjunto mudado por comandos. Ele desenha a árvore, com os nós vermelhos entre parênteses, e diz quantas rotações e mudanças de cor cada chave custou. |
| `tree_comparison.c` | As alturas e as rotações da árvore AVL, da rubro-negra e de duas árvores B para as mesmas chaves. |

O `red_black_tree.h` diz o que cada função faz, o que devolve e quanto custa.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run algorithms-and-data-structures/data-structures test     # compila e testa a área
./run algorithms-and-data-structures/data-structures demo     # toca as sessões roteirizadas, sem entrada
./run algorithms-and-data-structures/data-structures shell    # um terminal na imagem
```

Nesse terminal:

```sh
make build/red-black-tree/red_black_set && build/red-black-tree/red_black_set        # help lista os comandos
make build/red-black-tree/tree_comparison && build/red-black-tree/tree_comparison    # as tabelas abaixo
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativo

Em `algorithms-and-data-structures/data-structures`:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` e `make` do gerenciador de pacotes | `make build/red-black-tree/red_black_set && build/red-black-tree/red_black_set` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/red-black-tree/red_black_set && build/red-black-tree/red_black_set` |
| Windows | WSL, com os requisitos do Linux | `make build/red-black-tree/red_black_set && build/red-black-tree/red_black_set` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplo

Parte da sessão gravada no teste `insertions`, depois que 1, 2, 3, 4 e 5 entraram:

```text
$ make -s build/red-black-tree/red_black_set && build/red-black-tree/red_black_set < tests/red-black-tree/red_black_set/insertions.in
> insert 6 7 8
Inserted 6: 0 rotations, 3 changes of colour.
Inserted 7: 1 rotation, 2 changes of colour.
Inserted 8: 1 rotation, 5 changes of colour.

           4
       +---+---+
      (2)     (6)
     +-+-+   +-+-+
     1   3   5   7
                 +-+
                  (8)

> order
1 2 3 4 5 6 7 8
> levels
  level 0: 4
  level 1: (2) (6)
  level 2: 1 3 5 7
  level 3: (8)
```

`--no-color` e a variável `NO_COLOR` desligam as cores; os parênteses ficam.

## Conceitos

A árvore é uma árvore binária de busca com mais um bit em cada nó, a cor dele, e estes **invariantes**:

1. a raiz é preta, e as subárvores vazias também;
2. um nó vermelho não tem filho vermelho;
3. todo caminho de um nó até uma subárvore vazia passa pelo mesmo número de nós pretos, a **altura preta** do nó.

Pela terceira regra, os caminhos teriam todos o mesmo comprimento se só houvesse nós pretos; pela segunda, os
vermelhos podem no máximo dobrar um caminho. Então nenhum caminho é mais de duas vezes mais longo que outro, e a
altura, em arestas, é no máximo

$$
h \leq 2 \log_2 (n + 1) - 1.
$$

Um nó novo entra vermelho, o que só pode quebrar a segunda regra. O conserto muda cores e sobe dois níveis enquanto o
tio do nó é vermelho, e termina com uma ou duas rotações quando ele é preto. Remover um nó preto tira um preto dos
caminhos dele, e o conserto procura outro no irmão, em quatro casos.

```mermaid
flowchart LR
    subgraph before ["1, 2, 3: dois vermelhos seguidos"]
        a1["1 preto"] --> a2["2 vermelho"]
        a2 --> a3["3 vermelho"]
    end
    subgraph after ["depois de uma rotação e duas mudanças de cor"]
        b2["2 preto"] --> b1["1 vermelho"] & b3["3 vermelho"]
    end
    before --> after
```

### Complexidade

| Operação | Melhor | Médio | Pior | Espaço extra |
|---|---|---|---|---|
| `red_black_contains` | $\Theta(1)$ | $\Theta(\log n)$ | $\Theta(\log n)$ | $\Theta(1)$ |
| `red_black_insert` | $\Theta(\log n)$ | $\Theta(\log n)$ | $\Theta(\log n)$ | $\Theta(1)$, o nó novo |
| `red_black_remove` | $\Theta(\log n)$ | $\Theta(\log n)$ | $\Theta(\log n)$ | $\Theta(1)$ |
| Rotações de uma inserção | 0 | $\Theta(1)$ | 2 | $\Theta(1)$ |
| Rotações de uma remoção | 0 | $\Theta(1)$ | 3 | $\Theta(1)$ |
| `red_black_in_order`, `red_black_height`, `red_black_check` | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(\log n)$ |
| `red_black_level_order` | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$, a fila |

$n$ é o número de chaves, e as linhas da inserção e da remoção são as de uma chave que de fato entra ou sai. Os
percursos são recursivos, e o espaço deles é a altura; a visita nível por nível guarda os próximos nós na
[fila](../queue-and-deque/README.pt-BR.md) desta pasta.

A explicação completa está em [Árvores balanceadas](../../notes/balanced-trees.pt-BR.md), com cada caso dos dois
consertos.

## Testes

[tests/red_black_tree_test.c](tests/red_black_tree_test.c) tem os testes de unidade, que o `make test` também roda no
Valgrind. Uma falha mostra o arquivo, a linha e a condição que era falsa, e a árvore quando o formato dela está errado.

- O formato da árvore depois de cada caso da inserção e da remoção, e depois do espelho de cada um, com o número de
  rotações.
- 10.000 operações aleatórias para cada uma de quatro sementes fixas. Depois de cada uma, a conferência das regras
  roda, as chaves são comparadas com um vetor ordenado, e as rotações estão dentro do limite.
- A própria conferência: o teste quebra cada regra de propósito e vê a conferência perceber.
- 4095 chaves em ordem crescente e em ordem decrescente, com a altura dentro do limite.
- Uma árvore vazia, o menor e o maior `int`, e uma alocação que falha.

As sessões gravadas em `tests/red-black-tree/` rodam os programas e comparam o que eles imprimem, como descreve o
[README da área](../README.pt-BR.md#testes):

- `red_black_set/insertions`: de 1 a 8 em ordem crescente, o que faria uma lista numa árvore de busca simples.
- `red_black_set/removals`: uma remoção com irmão vermelho, e duas em que a chave seguinte fica no lugar da que sai; o
  grafo; e depois todas as chaves fora.
- `red_black_set/wrong-commands`: o que não é número nem comando recebe uma explicação, e uma árvore de 32 chaves é
  grande demais para desenhar.
- `tree_comparison/table`: as tabelas abaixo, sempre iguais porque as chaves vêm de uma semente fixa. O programa também
  confere as regras das quatro árvores.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitações

- A árvore guarda números inteiros do tipo `int`, sem um valor para cada um.
- Uma chave que já está lá não é posta de novo.
- A remoção de um nó com dois filhos copia nele a chave seguinte e libera o nó dela, então nada fora da árvore pode
  apontar para um nó.
- O programa desenha até 31 chaves.
- A comparação conta níveis e rotações, e não tempo.

## Além do enunciado

- A árvore como desenho depois de cada operação, e como grafo do Graphviz: `show` e `dot` em
  `build/red-black-tree/red_black_set`. `dot -Tsvg` transforma o grafo em figura; o Graphviz não está na imagem.
- A comparação de altura e rotações com a árvore AVL e a árvore B: `build/red-black-tree/tree_comparison`.

### A comparação

As mesmas chaves entram em quatro árvores, e depois metade delas sai. A árvore AVL é o programa de
[avl-tree](../avl-tree/README.pt-BR.md), sem mudanças. As rotações dela são contadas com a ajuda do compilador: com
`-finstrument-functions`, cada chamada de `rotate_left()` e `rotate_right()` passa por uma função que a conta. Uma
rotação dupla conta como 2. A ordem `zigzag` pega uma chave de cada ponta do intervalo por vez: 1, $n$, 2, $n - 1$ e
assim por diante. Na ordem `random`, as chaves que saem também são aleatórias; nas outras, são as primeiras que
entraram.

```text
After inserting n keys

                           height, in edges                      rotations per insertion
order            n  log2 n     AVL red-black  B, t = 2 B, t = 64       AVL red-black
ascending     1000    10.0       9        16         8         1     0.990     0.983
ascending     8000    13.0      12        22        11         1     0.998     0.997
ascending    64000    16.0      15        28        14         2     1.000     1.000
zigzag        1000    10.0      11        16         8         1     1.605     1.477
zigzag        8000    13.0      15        22        11         1     1.621     1.496
zigzag       64000    16.0      19        28        14         2     1.624     1.499
random        1000    10.0      11        11         7         1     0.677     0.588
random        8000    13.0      14        15         9         1     0.696     0.577
random       64000    16.0      18        19        12         2     0.698     0.587

After removing half of the keys

                           height, in edges                      rotations per removal
order            n  log2 n     AVL red-black  B, t = 2 B, t = 64       AVL red-black
ascending      500     9.0       9        14         7         1     0.496     0.498
ascending     4000    12.0      12        20        10         1     0.499     0.500
ascending    32000    15.0      15        26        13         2     0.500     0.500
zigzag         500     9.0      10        14         7         1     0.828     0.500
zigzag        4000    12.0      14        20        10         1     0.845     0.500
zigzag       32000    15.0      18        26        13         2     0.847     0.500
random         500     9.0      10        11         5         1     0.304     0.312
random        4000    12.0      13        14         7         1     0.376     0.368
random       32000    15.0      17        18         9         2     0.373     0.362
```

- Em ordem crescente, a rubro-negra fica com quase o dobro da altura da AVL, com o mesmo número de rotações.
- Em ordem aleatória, as duas alturas diferem em no máximo um, e a rubro-negra faz de 13% a 17% menos rotações nas
  inserções.
- A regra mais rígida da AVL custa mais rotações na ordem `zigzag`, sobretudo nas remoções.
- A árvore B com $t = 64$ tem três níveis de nós para 64.000 chaves.

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- GUIBAS, L. J.; SEDGEWICK, R. A dichromatic framework for balanced trees. 19th Annual Symposium on Foundations of Computer Science, 1978. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
