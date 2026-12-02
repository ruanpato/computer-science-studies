[English](README.md) · **Português**

# Heap binário, fila de prioridades e heapsort

Um heap binário de mínimo num vetor, usado como fila de prioridades, e um heapsort sobre o mesmo heap. Uma lista de
tarefas desenha o heap como árvore depois de cada operação, um programa conta as comparações de cada operação e outro
mede o tempo da ordenação.

| | |
|---|---|
| Área | [Estruturas de dados](../README.pt-BR.md) |
| Linguagem e ferramentas | C11; GCC, Make e Valgrind |
| Roda em | `c-cpp` |

## O que pede

| Arquivo | O que faz |
|---|---|
| `heap.h`, `heap.c` | O heap de mínimo de itens de qualquer tamanho: inserir, extrair o mínimo, espiar, construir a partir de um vetor em tempo linear e conferir a ordem do heap; e `heap_sort()`, sobre o mesmo heap. |
| `priority_queue.c` | Uma lista de tarefas em que a menor prioridade sai primeiro, com comandos para pôr, tirar, construir, ordenar e desenhar. |
| `heap_costs.c` | Conta as comparações de cada operação para até 100.000 chaves. |
| `sorting_times.c` | Mede o heapsort ao lado do `qsort()` e das duas ordenações de [product_sorting.c](../sorting/README.pt-BR.md). |

O `heap.h` diz o que cada função faz, o que devolve e quanto custa.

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
make build/heap/priority_queue && build/heap/priority_queue    # a lista de tarefas; help lista os comandos
make build/heap/heap_costs && build/heap/heap_costs            # as comparações de cada operação
make times                                                     # os tempos, em menos de um minuto
build/heap/sorting_times 500 5000                              # os tempos para os tamanhos dados
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativo

Em `algorithms-and-data-structures/data-structures`:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` e `make` do gerenciador de pacotes | `make build/heap/priority_queue && build/heap/priority_queue` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/heap/priority_queue && build/heap/priority_queue` |
| Windows | WSL, com os requisitos do Linux | `make build/heap/priority_queue && build/heap/priority_queue` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplo

A última das quatro primeiras inserções do teste `tasks`, e a próxima tarefa tirada de uma lista de cinco:

```text
$ make -s build/heap/priority_queue && build/heap/priority_queue < tests/heap/priority_queue/tasks.in
> insert 1 put out the dragon's fire
Added with 2 comparisons.
  array  1 3 8 5

        1
      +-+-+
      3   8
    +-+
    5

> next
Next: put out the dragon's fire (priority 1), taken out with 3 comparisons.
  array  3 3 8 5

        3
      +-+-+
      3   8
    +-+
    5
```

`--no-color` e a variável `NO_COLOR` desligam as cores.

### Em outro programa

`heap_sort()` recebe os mesmos argumentos do `qsort()`, então um programa que ordena com um ordena com o outro, e uma
função de comparação que conta as suas chamadas conta as comparações dos dois. Inclua `heap.h` e compile `heap.c` com
o programa:

```c
#include "heap.h"

static unsigned long comparisons;

static int compare_ints(const void *a, const void *b) {
    int first = *(const int *)a, second = *(const int *)b;
    comparisons++;
    return (first > second) - (first < second);
}

heap_sort(numbers, count, sizeof numbers[0], compare_ints);
```

Os [caminhos mínimos](../../graphs/shortest-paths/README.pt-BR.md), em C++, usam a fila de prioridades no algoritmo de
Dijkstra.

## Conceitos

Um heap é uma árvore binária com todos os níveis cheios, menos o último, que é preenchido da esquerda, e sem nenhum
item menor que o seu pai. Esse formato dispensa ponteiros: os itens ficam num vetor, nível por nível, e o item da
posição $i$ tem o pai em $\lfloor (i - 1) / 2 \rfloor$ e os filhos em $2i + 1$ e $2i + 2$.

- **Inserir** põe o item no fim e o sobe enquanto ele for menor que o pai.
- **Extrair o mínimo** tira a raiz, põe o último item no lugar dela e o desce, trocando-o a cada passo com o menor
  dos filhos, enquanto esse filho for menor que ele.
- **Construir** pega os itens em qualquer ordem e desce cada um, do último item com filho de volta até a raiz.
- **Heapsort** põe o vetor a ordenar em ordem de heap com o maior item na raiz, e depois troca a raiz com o último
  item do heap e encolhe o heap em um, até o vetor ficar ordenado do fim para o começo.

```mermaid
flowchart TB
    subgraph tree ["a árvore"]
        a0["1 (posição 0)"] --> a1["3 (posição 1)"] & a2["8 (posição 2)"]
        a1 --> a3["5 (posição 3)"]
    end
    subgraph array ["o vetor"]
        direction LR
        b0["1"] --- b1["3"] --- b2["8"] --- b3["5"]
    end
    tree --> array
```

### Complexidade

| Operação | Melhor | Médio | Pior | Espaço extra |
|---|---|---|---|---|
| `heap_peek` | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ |
| `heap_insert` | $\Theta(1)$ | $\Theta(1)$, com chaves em ordem aleatória | $\Theta(\log n)$ | $\Theta(1)$ |
| `heap_extract_min` | $\Theta(1)$ | $\Theta(\log n)$ | $\Theta(\log n)$ | $\Theta(1)$ |
| `heap_build` | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |
| `heap_is_valid` | $\Theta(1)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |
| `heap_sort` | $\Theta(n)$ | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $\Theta(1)$ |

$n$ é o número de itens. Os melhores casos da remoção e da ordenação são os de itens todos iguais. Uma inserção num
vetor cheio também o copia, em $\Theta(n)$, para um com o dobro do tamanho; ao longo de muitas inserções, isso é
$\Theta(1)$ para cada uma.

As comparações que `heap_costs` conta, divididas pelo número de chaves:

```text
Comparisons per key, for n keys in random order

                     insert             extract-min         build  heap sort
       n  log2 n   average  largest   average  largest   average   average
      10     3.3      1.20        3      2.50        5      1.00      3.90
     100     6.6      1.92        6      8.76       12      1.67     10.11
    1000    10.0      2.24        9     14.95       18      1.86     16.87
   10000    13.3      2.25       12     21.65       26      1.87     23.55
  100000    16.6      2.29       16     28.31       32      1.88     30.19
```

Uma inserção em ordem aleatória custa pouco mais de 2 comparações qualquer que seja o tamanho, e uma remoção, perto de
$2 \log_2 n$. Em ordem decrescente, em que cada chave nova sobe até a raiz, uma inserção custa em média 14,69
comparações para 100.000 chaves, e construir a partir do vetor continua custando 2,00.

A explicação completa está em [Filas e heaps](../../notes/queues-and-heaps.pt-BR.md).

## Testes

[tests/heap_test.c](tests/heap_test.c) tem os testes de unidade, que o `make test` também roda no Valgrind. Uma falha
mostra o arquivo, a linha e a condição que era falsa.

- Os casos vazio, com um item e cheio, e uma alocação que falha.
- Construir a partir de 4096 chaves em três ordens faz menos de 2 comparações por chave.
- 20.000 operações aleatórias para cada uma de cinco sementes fixas: depois de cada uma, a ordem do heap é conferida, e
  o menor item e o tamanho são comparados com os de um vetor ordenado.
- `heap_sort()` contra `qsort()` em vetores de todos os tamanhos de 0 a 300, ordenados, invertidos, aleatórios e com
  muitos valores iguais, e em registros maiores que o espaço usado na troca. Ele não aloca nada.

O `make test` também roda `sorting_times` em tamanhos pequenos; ele falha quando uma ordenação não dá os códigos em
ordem. As sessões gravadas em `tests/heap/` rodam os programas e comparam o que eles imprimem, como descreve o
[README da área](../README.pt-BR.md#testes):

- `priority_queue/tasks`: as tarefas saem por prioridade, e as de mesma prioridade, na ordem em que entraram.
- `priority_queue/build-and-sort`: constrói um heap com nove números, tira um e ordena três listas.
- `priority_queue/wrong-commands`: o que não é número, uma tarefa comprida demais e uma lista vazia recebem uma
  explicação, e o programa continua.
- `heap_costs/table`: as contagens acima, sempre iguais porque as chaves vêm de uma semente fixa.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitações

- O heap só acha o menor item. Procurar outro leva $\Theta(n)$, e não há operação para mudar a prioridade de um item
  que já está nele.
- Itens que empatam na comparação saem sem ordem definida, e a ordenação não é estável. A lista de tarefas compara
  também a ordem de chegada, para contornar isso.
- O vetor cresce e nunca encolhe; `heap_free` devolve a memória dele.
- A lista de tarefas desenha até 31 tarefas.
- As ordenações de `sorting_times` não são quatro jeitos de ordenar a mesma coisa: duas movem registros num vetor e
  duas religam os nós de uma lista.

## Além do enunciado

- O heap como árvore: `build/heap/priority_queue` o desenha depois de cada operação, com o número de comparações.
- As comparações de cada operação para tamanhos crescentes: `build/heap/heap_costs`.
- O heapsort contra as outras ordenações da área: `make times`.

### Os tempos

`sorting_times` ordena quatro vezes os mesmos produtos de 208 bytes, com códigos de uma semente fixa. `heap_sort()` e
`qsort()`, o da biblioteca do C, ordenam um vetor e movem os registros. A ordenação por inserção e a por seleção são
as funções de [product_sorting.c](../sorting/README.pt-BR.md), sem mudanças, que ordenam a lista duplamente encadeada
dele religando nós. Cada tempo é o tempo de processador só da ordenação, sem montar o vetor ou a lista e sem ler nem
imprimir, e é a mediana de 5 execuções. Os programas são compilados com `-O2`. Uma execução no container, num Intel
Core i7 de 13ª geração, deu:

```text
Milliseconds to sort products of 208 bytes by code, median of 5 runs

 products       heap sort           qsort  insertion sort  selection sort
     1000           0.393           0.047           1.783           1.223
     2000           0.916           0.182           8.123           5.219
     4000           1.948           0.308          39.183          25.236
     8000           4.215           0.766         197.831         126.247
    16000           9.187           1.362        1341.749        1162.618
```

O dobro de produtos leva no heapsort pouco mais que o dobro do tempo, como diz $n \log n$, e nas duas ordenações da
lista, pelo menos quatro vezes mais, como diz $n^2$. O `qsort()` é várias vezes mais rápido que o `heap_sort()`. Outra
execução, com a máquina ocupada, deu tempos de 1,5 a 2,5 vezes maiores e a mesma ordem entre as ordenações a partir de
1000 produtos.

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- WILLIAMS, J. W. J. Algorithm 232: Heapsort. Communications of the ACM, 7(6), 1964. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- FLOYD, R. W. Algorithm 245: Treesort. Communications of the ACM, 7(12), 1964. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
