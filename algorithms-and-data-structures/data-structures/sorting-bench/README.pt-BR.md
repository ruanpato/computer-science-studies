[English](README.md) · **Português**

# Bancada de ordenação

Nove ordenações atrás de uma só assinatura de função, rodadas em quatro tipos de entrada de tamanho crescente. A
bancada conta as comparações, mede o tempo e a pilha de cada ordenação, grava um arquivo CSV e desenha o crescimento de
cada uma ao lado de $n$, $n \log n$ e $n^2$.

| | |
|---|---|
| Área | [Estruturas de dados](../README.pt-BR.md) |
| Linguagem e ferramentas | C11 para as ordenações e as medidas, Python com a biblioteca padrão para os gráficos; GCC, Make e Valgrind |
| Roda em | `c-cpp` |

## O que pede

- Todos os algoritmos de ordenação da área atrás da mesma assinatura de função, com um contador de comparações.
- Entradas aleatória, ordenada, invertida e com muitos repetidos, a partir de uma semente fixa.
- O tempo mediano de várias execuções, e as comparações, por algoritmo, entrada e tamanho, num arquivo CSV.
- Gráficos do tempo e das comparações contra o tamanho, em eixos lineares e log-log.
- Um comando só, que mede e desenha.

| Arquivo | O que faz |
|---|---|
| `sorts.h`, `sorts.c` | Ordenação por inserção, por inserção com busca binária, por seleção, merge sort e quick sort num vetor de itens de qualquer tamanho. |
| `list_sorts.c` | As ordenações por inserção e por seleção de [product_sorting.c](../sorting/README.pt-BR.md), como são, atrás da mesma assinatura. |
| `sorting_bench.c` | Monta as entradas, roda as ordenações e grava as linhas do CSV. |
| `charts.py` | Lê um arquivo CSV, desenha quatro arquivos SVG e imprime uma tabela do crescimento. |
| `bench.sh` | O comando único: `sorting_bench` e depois `charts.py`. |
| `measurements.csv` | Uma execução gravada da bancada inteira, que o `charts.py` desenha quando não recebe outro arquivo. |

As outras duas ordenações são `heap_sort()`, do [heap](../heap/README.pt-BR.md), e o `qsort()` da biblioteca do C.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run algorithms-and-data-structures/data-structures run                         # mede tudo e desenha, em cerca de 2 minutos
./run algorithms-and-data-structures/data-structures run --largest 4096          # o mesmo até 4096 itens, em segundos
./run algorithms-and-data-structures/data-structures run --list                  # os algoritmos, as entradas e os limites
./run algorithms-and-data-structures/data-structures test                        # compila e testa a área
./run algorithms-and-data-structures/data-structures shell                       # um terminal na imagem
```

O `run` grava `measurements.csv` e os quatro gráficos em `build/sorting-bench/`, dentro da pasta da área, e mostra o
progresso quando está num terminal. `run --help` lista as opções: o maior tamanho, o número de execuções, a semente, e
só um algoritmo ou uma entrada. No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

No terminal da imagem, `python3 sorting-bench/charts.py` desenha as medidas gravadas sem medir de novo.

### Nativo

Em `algorithms-and-data-structures/data-structures`:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc`, `make` e `python3` do gerenciador de pacotes | `make bench` |
| macOS | Xcode Command Line Tools (`xcode-select --install`), que trazem Clang, Make e Python | `make bench` |
| Windows | WSL, com os requisitos do Linux | `make bench` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows. As contagens das duas
ordenações da lista dependem de uma opção que o Clang também tem, `-fsanitize-coverage=trace-cmp`, e foram conferidas só
com o GCC.

### Exemplo

As linhas da entrada aleatória na tabela que a bancada imprime no fim, das medidas gravadas:

```text
$ python3 sorting-bench/charts.py | grep -E 'times|^algorithm| random '
                                                                      comparisons times         time times
algorithm                  input          items  comparisons     time  measured  expected     measured  expected
insertion sort             random        16,384   66,831,193   276 ms      4.02  4.00 n^2         3.96  4.00 n^2
binary insertion sort      random        16,384      206,641   205 ms      2.17  2.15 n log n     4.19  4.00 n^2
selection sort             random        16,384  134,209,536   553 ms      4.00  4.00 n^2         4.38  4.00 n^2
insertion sort of the list random        16,384  201,024,352   1.77 s      4.01  4.00 n^2         7.19  4.00 n^2
selection sort of the list random        16,384  134,226,982   1.03 s      4.00  4.00 n^2         7.09  4.00 n^2
merge sort                 random     1,048,576   19,645,476   172 ms      2.11  2.11 n log n     2.00  2.11 n log n
quick sort                 random     1,048,576   26,918,405   161 ms      2.14  2.11 n log n     2.03  2.11 n log n
heap sort                  random     1,048,576   38,706,304   220 ms      2.11  2.11 n log n     2.12  2.11 n log n
qsort() of the C library   random     1,048,576   19,645,476   122 ms      2.11  -                2.31  -
```

As duas colunas `times` dizem por quanto a última duplicação do tamanho multiplicou as comparações e o tempo.

### De outros trabalhos

A [análise de algoritmos](../../algorithm-analysis/README.pt-BR.md) lê as medidas e as põe ao lado do que a teoria prevê.

[sorts.h](sorts.h) tem as funções, com os argumentos do `qsort()`. O [measurements.csv](measurements.csv) gravado tem uma
linha para cada algoritmo, entrada e tamanho:

| Coluna | O que é |
|---|---|
| `algorithm`, `input` | os nomes que `--list` imprime |
| `size` | o número de itens, uma potência de dois a partir de 256 |
| `comparisons` | as chamadas da função de comparação numa execução |
| `stack_bytes` | até onde na pilha a função de comparação foi chamada, a partir da função que chama a ordenação |
| `runs` | o número de execuções com tempo medido |
| `median_us`, `fastest_us`, `slowest_us` | o tempo de processador dessas execuções, em microssegundos |

## Conceitos

### Uma assinatura, e onde as comparações são contadas

Toda ordenação recebe o que o `qsort()` recebe: o vetor, o número de itens, o tamanho de um item e uma função de
comparação. A bancada conta nessa função, então não muda uma ordenação para contar as comparações dela. As execuções com
tempo medido usam outra função de comparação, sem o contador.

As ordenações de `product_sorting.c` ordenam uma lista duplamente encadeada e comparam dois códigos com `<`, sem uma
função para trocar. O `list_sorts.c` inclui o programa como ele é e é compilado com `-fsanitize-coverage=trace-cmp`, que
faz o compilador chamar uma função antes de cada comparação de dois números. O `list_sorts.c` define essa função e, para
dois códigos, chama a função de comparação da bancada. As duas ordenações dele copiam o vetor para uma lista, ordenam a
lista e a copiam de volta, e as cópias estão no tempo delas.

```mermaid
flowchart LR
    bench["sorting_bench.c<br/>conta em compare()"] -->|"items, count, size, compare"| array["sorts.c, heap.c, qsort()"]
    bench -->|"o mesmo"| list["list_sorts.c"]
    list -->|"uma lista de produtos"| program["product_sorting.c,<br/>sem mudanças"]
    program -->|"antes de cada < de dois códigos"| list
    array -->|compare| bench
    list -->|compare| bench
```

### As entradas

| Entrada | Chaves de $n$ itens |
|---|---|
| `random` | $0$ a $n - 1$, cada uma uma vez, embaralhadas |
| `sorted` | $0$ a $n - 1$ |
| `reversed` | $n - 1$ a $0$ |
| `duplicates` | 16 números diferentes, ao acaso |

Os números aleatórios vêm de um gerador do repositório e de uma semente fixa, então as entradas e as comparações são as
mesmas em toda execução e em todo sistema. Um item tem 8 bytes: a chave e o lugar em que ele começou. Depois de cada
execução, a bancada usa os lugares para conferir que o resultado é uma permutação da entrada.

### Quanto custa cada ordenação

| Ordenação | Comparações, melhor | Comparações, médio | Comparações, pior | Movimentos de itens, pior | Espaço extra | Estável |
|---|---|---|---|---|---|---|
| Inserção | $\Theta(n)$ | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(1)$ | sim |
| Inserção binária | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $\Theta(n^2)$ | $\Theta(1)$ | sim |
| Seleção | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(n)$ | $\Theta(1)$ | não |
| Inserção, da lista | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(n^2)$ | nenhum, ela religa nós | $\Theta(1)$ | sim |
| Seleção, da lista | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(n^2)$ | nenhum, ela religa nós | $\Theta(1)$ | não |
| Merge sort | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $\Theta(n)$ | sim |
| Quick sort, em torno do último item | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(n)$ de pilha no pior caso | não |
| Heapsort | $\Theta(n)$ | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $\Theta(1)$ | não |

O melhor caso do heapsort é o dos itens todos iguais. As cópias da lista são $\Theta(n)$ de espaço extra que o
`list_sorts.c` acrescenta. O padrão do C não diz nada sobre como o `qsort()` ordena nem quanto ele custa.

[Ordenação e busca](../../notes/sorting-and-searching.pt-BR.md) explica as ordenações desta tabela com exemplos, e
[Filas e heaps](../../notes/queues-and-heaps.pt-BR.md), o heapsort.

### Como ler os gráficos

Cada arquivo tem um painel para cada algoritmo, todos com os mesmos eixos, e uma linha para cada entrada. Num navegador,
o ponteiro sobre uma marca mostra os números dela.

Em **eixos lineares**, os gráficos vão até o último tamanho que todas as ordenações alcançam. Um custo de $n^2$ se curva
para cima: em 16.384 ele é 4 vezes mais alto que em 8.192. As ordenações de $n \log n$ ficam no chão do mesmo gráfico.

Em **eixos log-log**, distâncias iguais são fatores iguais, então um custo $c n^k$ é uma reta de inclinação $k$, e a
constante $c$ só a move para cima ou para baixo:

$$
\log (c n^k) = \log c + k \log n .
$$

As linhas tracejadas são $n$, $n \log_2 n$ e $n^2$ comparações, ou o mesmo tanto de nanossegundos nos gráficos do tempo.
Uma ordenação cresce como a linha tracejada à qual a linha dela é paralela, e não como aquela de que ela está perto.
$n \log n$ não é bem uma reta: a inclinação dela é um pouco maior que 1 e cai em direção a 1.

| Painel | Ao lado das linhas tracejadas | O que ver |
|---|---|---|
| Inserção | paralela a $n^2$; `sorted` está sobre $n$ | `random` tem metade das comparações de `reversed`, já que metade dos pares está fora de ordem |
| Inserção binária | comparações sobre $n \log_2 n$, tempo paralelo a $n^2$ | ela poupa comparações, e não movimentos: com 323 vezes menos comparações que a inserção na entrada aleatória, leva cerca de três quartos do tempo |
| Seleção | as quatro entradas numa linha só, paralela a $n^2$ | a ordem da entrada não muda nada |
| Inserção e seleção da lista | paralelas a $n^2$, também em `sorted` | o programa volta até a cabeça mesmo quando o item está no lugar |
| Merge sort | paralelo a $n \log_2 n$ | `sorted` e `reversed` levam cerca de metade das comparações: uma metade acaba primeiro, e o resto da outra não precisa de nenhuma |
| Quick sort | `random` é paralela a $n \log_2 n$; as outras, a $n^2$ | 16 chaves diferentes bastam para deixá-lo quadrático, com cerca de $\frac{n^2}{2 \cdot 16}$ comparações |
| Heapsort | acima de $n \log_2 n$ e paralelo a ela | quase o dobro das comparações do merge sort |
| `qsort()` | como o merge sort | nesta biblioteca do C, a da GNU, versão 2.41, ele faz as mesmas comparações que o `merge_sort()` em todas as linhas do arquivo |

Na última duplicação, as comparações seguem o crescimento com menos de 2% de diferença. Os tempos não o seguem tão de
perto. Outros programas disputam a máquina, e o custo de chegar a um item também muda com o tamanho: de 8.192 para 16.384
nós aleatórios, as duas ordenações da lista fazem 4 vezes as comparações e levam 7 vezes mais tempo. Um nó tem 224 bytes,
então 16.384 deles são 3,7 MB que a ordenação percorre de novo para cada item. Uma causa provável é que eles deixam de
caber nos caches mais rápidos, o que a bancada não mede.

### Os limites de tamanho

Uma ordenação quadrática de um milhão de itens levaria mais de meia hora por execução, então cada algoritmo tem um maior
tamanho para cada entrada, que `--list` imprime e que a bancada imprime antes de medir:

```text
$ build/sorting-bench/sorting_bench --list | grep quick
algorithms: insertion binary-insertion selection list-insertion list-selection merge quick heap qsort
quick stops at 16384 items on these inputs: sorted, reversed, duplicates
```

O quick sort tem mais um motivo para parar. Quando o último item é o maior, tudo vai para um lado, e a ordenação chama a
si mesma uma vez para cada item, cada chamada dentro da outra. A coluna `stack_bytes` mostra isso: 655.417 bytes para
8.192 itens ordenados e 1.310.777 para o dobro, 80 para cada item. Nesse ritmo, os 8 MiB de pilha que o Linux costuma dar
a um programa acabam perto dos 100.000 itens, e o sistema para o programa. A demonstração mostra isso com menos pilha:

```text
$ (ulimit -s 256; build/sorting-bench/sorting_bench --algorithm quick --input sorted --runs 1)
quick stops at 16384 items on these inputs: sorted
algorithm,input,size,comparisons,stack_bytes,runs,median_us,fastest_us,slowest_us
quick,sorted,256,32640,20537,1,74.001,74.001,74.001
quick,sorted,512,130816,41017,1,269.444,269.444,269.444
quick,sorted,1024,523776,81977,1,1146.709,1146.709,1146.709
quick,sorted,2048,2096128,163897,1,4332.640,4332.640,4332.640
Segmentation fault (core dumped)
```

Um pivô sorteado deixa a entrada ordenada tão boa quanto qualquer outra, e fazer a recursão só no lado menor mantém a
profundidade abaixo de $\log_2 n$, qualquer que seja o pivô. Esta ordenação não faz nenhuma das duas coisas, para que o
pior caso possa ser visto.

## Testes

[tests/sorts_test.c](tests/sorts_test.c) tem os testes de unidade das ordenações, que o `make test` roda no Valgrind:

- Cada uma das nove ordenações devolve uma permutação ordenada da entrada, para tamanhos até 300 e as quatro entradas. As
  estáveis mantêm os itens iguais em ordem, e as outras a mudam em pelo menos uma das entradas.
- As comparações são as que seguem de cada algoritmo: as inversões da entrada para as ordenações por inserção,
  $\frac{n(n-1)}{2}$ para a por seleção e para o quick sort em itens ordenados e invertidos, e $k$ para uma busca binária
  entre $2^k - 1$ itens. O mesmo teste mostra que toda comparação da lista é contada.
- Itens de 158 bytes, e uma alocação que falha: o merge sort segue por inserção, e as ordenações da lista não mudam nada.

[tests/test_bench.py](tests/test_bench.py) roda o programa e os gráficos de ponta a ponta. Ele compara comparações e nunca
tempos, então uma máquina ocupada não o faz falhar.

- Duas execuções contam o mesmo, e outra semente só muda as entradas que vêm dela.
- O programa conta de novo o que o `measurements.csv` diz, até 2.048 itens, e o arquivo tem todos os tamanhos até os
  limites.
- O quick sort esgota uma pilha pequena com itens ordenados, e não com itens aleatórios.
- Cada gráfico tem um painel para cada algoritmo e uma marca para cada medida, dentro da figura.
- A última duplicação multiplica as comparações pelo que diz o crescimento de cada algoritmo, com menos de 2% de
  diferença.
- A tabela deste README é a que o `charts.py` imprime.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitações

- Os tempos são de uma máquina só: um Intel Core i7 de 13ª geração, num container, com `-O2`, a mediana de 5 execuções, em
  2026-12-03, enquanto outros programas rodavam nela. São tempos de processador, e outra execução dá outros.
- Toda ordenação chama a função de comparação por um ponteiro e copia os itens com `memcpy`, como o `qsort()` tem que
  fazer. Uma ordenação escrita para um só tipo de item seria mais rápida, e as constantes do tempo mudariam.
- Os itens têm 8 bytes. Com itens maiores, mover pesa mais que comparar, o que favorece a ordenação por seleção e as da
  lista.
- Cada tamanho tem uma entrada aleatória só. As comparações dela ficam perto da média das entradas aleatórias, e não são
  essa média.
- As ordenações da lista contam as comparações que o compilador vê. Os testes conferem o número com o GCC 14.
- `stack_bytes` depende do compilador e das opções dele: com `-O2`, a segunda chamada do quick sort é um salto e não ocupa
  pilha.
- Os gráficos são arquivos SVG em `build/`, que o Git ignora.

## Além do enunciado

- A ordenação por inserção com busca binária, que separa o custo de comparar do custo de mover.
- A pilha que cada ordenação ocupa, e o quick sort ficando sem ela: o último passo da demonstração sobre ordenação.
- O crescimento que cada duplicação do tamanho mostra, ao lado do teórico, para as comparações e para o tempo: a tabela no
  fim do `run`.
- Uma barra de progresso enquanto a bancada roda num terminal.

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- HOARE, C. A. R. Quicksort. The Computer Journal, 5(1), 1962. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
