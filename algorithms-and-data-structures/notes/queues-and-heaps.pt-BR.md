[English](queues-and-heaps.md) · **Português**

# Filas e heaps

Uma fila atende quem chegou primeiro, e uma fila de prioridades atende quem tem mais urgência. As duas cabem num vetor
simples, sem ponteiro nenhum, se o vetor for lido do jeito certo: como um círculo para a fila, e como uma árvore para a
fila de prioridades. A árvore, chamada heap, também ordena.

**Antes de ler:** vetores, como eles crescem e pilhas, em [Estruturas lineares](linear-structures.pt-BR.md); ordenação
por inserção e por seleção, em [Ordenação e busca](sorting-and-searching.pt-BR.md).
**Neste repositório:** [fila e deque](../data-structures/queue-and-deque/README.pt-BR.md) e
[heap](../data-structures/heap/README.pt-BR.md).

$n$ é o número de itens na estrutura, e $\log_2$ é o logaritmo na base 2.

## Filas num vetor circular

Numa fila, o primeiro a entrar é o primeiro a sair: os itens entram atrás e saem pela frente. Num vetor, a parte de trás
é fácil, porque é o fim dos itens. O problema é a frente: se o primeiro item ficar sempre na casa 0, cada remoção
desloca todos os outros, em $\Theta(n)$.

A saída é deixar a frente andar. O vetor guarda `head`, a casa do primeiro item, e `count`, o número de itens. Uma
remoção só soma um a `head` e deixa uma casa livre atrás dela. Quando a parte de trás chega ao fim do vetor, ela continua
na casa 0, nas casas que a frente liberou, então o vetor funciona como um círculo.

### Como funciona

O item da posição $i$ da fileira, contando de 0, está na casa $(\text{head} + i) \bmod \text{capacidade}$.

```text
enfileirar(x):
    se count == capacidade: crescer()
    casas[(head + count) mod capacidade] = x
    count = count + 1

desenfileirar():
    se count == 0: não há o que tirar
    x = casas[head]
    head = (head + 1) mod capacidade
    count = count - 1
    devolva x

crescer():
    novo = um vetor com o dobro das casas
    para i = 0 até count - 1: novo[i] = casas[(head + i) mod capacidade]
    casas = novo; head = 0
```

Um **deque**, ou fila de duas pontas, acrescenta as duas operações que faltam: inserir na frente, que volta `head` uma
casa, da 0 para a última, e remover atrás, que só tira um de `count`.

### Exemplo resolvido

O teste `queue-wraps-and-grows` começa com capacidade 4. Duck, Moose e Yeti entram, Duck sai, Gnome e Kraken entram, e
depois vem Bigfoot:

| Operação | Casa 0 | Casa 1 | Casa 2 | Casa 3 | `head` | `count` |
|---|---|---|---|---|---|---|
| enfileirar Duck, Moose, Yeti | Duck | Moose | Yeti | | 0 | 3 |
| desenfileirar, que dá Duck | | Moose | Yeti | | 1 | 2 |
| enfileirar Gnome | | Moose | Yeti | Gnome | 1 | 3 |
| enfileirar Kraken, na casa $(1 + 3) \bmod 4 = 0$ | Kraken | Moose | Yeti | Gnome | 1 | 4 |

O vetor está cheio, e Bigfoot o faz crescer. Os itens estão em dois trechos, da frente até o fim do vetor e do começo do
vetor até a parte de trás, e a cópia os põe num só:

```mermaid
flowchart TB
    subgraph old ["capacidade 4, head 1"]
        direction LR
        a0["Kraken"] --- a1["Moose (frente)"] --- a2["Yeti"] --- a3["Gnome"]
    end
    subgraph new ["capacidade 8, head 0, depois Bigfoot"]
        direction LR
        b0["Moose (frente)"] --- b1["Yeti"] --- b2["Gnome"] --- b3["Kraken"] --- b4["Bigfoot"] --- b5["3 casas livres"]
    end
    old --> new
```

### Custo

Cada operação muda uma casa e um ou dois números: $\Theta(1)$. Crescer copia todos os itens, $\Theta(n)$, mas acontece
cada vez menos. A partir de uma capacidade de 4, as cópias de $n$ inserções somam

$$
4 + 8 + 16 + \dots + 2^k < 2 \cdot 2^k < 2n,
$$

em que $2^k$ é a última capacidade que encheu, então $2^k < n$. Distribuído pelas $n$ inserções, isso dá menos de 2
cópias para cada uma: a inserção é $\Theta(1)$ **amortizado**. A
[Análise de algoritmos](algorithm-analysis.pt-BR.md#análise-amortizada) tem mais duas maneiras de chegar a isso.

### No código

`circular_array.c` tem as quatro operações, e `queue.c` e `deque.c` dão a elas os nomes de cada estrutura. A primeira
linha abaixo é a fórmula da casa; a segunda é o passo para trás de uma inserção na frente, em que `head - 1` não serviria
para um `head` igual a 0, porque o número não tem sinal:

```c
return array->slots + (array->head + position) % array->capacity * array->item_size;
array->head = (array->head == 0 ? array->capacity : array->head) - 1;
```

## Heaps binários

Uma fila de prioridades devolve o menor item, qualquer que seja a ordem em que eles chegaram. Um vetor ordenado o tem na
hora, mas uma inserção desloca até $n$ itens; um vetor sem ordem insere na hora, mas uma remoção olha todos eles. O heap
fica entre os dois: mantém os itens numa ordem frouxa o bastante para ser barata e rígida o bastante para saber qual é o
menor.

Um **heap de mínimo** é uma árvore binária com duas propriedades:

- **formato:** todos os níveis estão cheios, menos o último, que é preenchido da esquerda;
- **ordem:** nenhum item é menor que o seu pai.

Pela propriedade de ordem, o menor item está na raiz. Pelo formato, um heap de $n$ itens tem altura
$\lfloor \log_2 n \rfloor$ e cabe num vetor, nível por nível, sem ponteiros. Com a raiz na posição 0, o item da posição
$i$ tem

$$
\text{pai}(i) = \left\lfloor \frac{i - 1}{2} \right\rfloor, \qquad
\text{esquerda}(i) = 2i + 1, \qquad
\text{direita}(i) = 2i + 2.
$$

Um heap não é uma árvore de busca: nada se diz sobre o filho esquerdo em relação ao direito, então procurar uma chave que
não é a menor significa, no pior caso, olhar todos os itens.

### Como funciona

Toda operação quebra a ordem num lugar só, e a conserta movendo um item para cima ou para baixo na árvore.

```text
subir(i):                                    descer(i):
    enquanto i > 0 e v[i] < v[pai(i)]:           repita:
        troque v[i] e v[pai(i)]                      m = o menor entre v[i] e os seus filhos
        i = pai(i)                                   se m é v[i]: pare
                                                     troque v[i] e m; i = a posição antiga de m
inserir(x):
    v[n] = x; n = n + 1                      extrair_mínimo():
    subir(n - 1)                                 troque v[0] e v[n - 1]; n = n - 1
                                                 descer(0)
                                                 devolva v[n]
```

### Exemplo resolvido

O teste `tasks` insere as prioridades 5, 3, 8 e 1. O 1 entra no fim, abaixo do 5, e sobe duas vezes:

```mermaid
flowchart LR
    subgraph s1 ["1 no fim: 1 < 5"]
        a3["3"] --> a5["5"] & a8["8"]
        a5 --> a1["1"]
    end
    subgraph s2 ["troca com o 5: 1 < 3"]
        b3["3"] --> b1["1"] & b8["8"]
        b1 --> b5["5"]
    end
    subgraph s3 ["troca com o 3: na raiz"]
        c1["1"] --> c3["3"] & c8["8"]
        c3 --> c5["5"]
    end
    s1 --> s2 --> s3
```

O vetor passa de `3 5 8 1` para `3 1 8 5` e para `1 3 8 5`. O programa diz `Added with 2 comparisons.`, uma para cada
nível que o item subiu.

Tirar o 1 desse heap põe o 5, o último item, na raiz: `5 3 8`. O menor filho da raiz é o 3, que é menor que 5, então os
dois trocam de lugar, e o heap fica `3 5 8`.

### Construir um heap

Com $n$ itens na mão, $n$ inserções levam $\Theta(n \log n)$ no pior caso. Há um jeito mais rápido, de Floyd: pôr todos no
vetor como estão e chamar `descer` para cada um que tem filho, do último deles de volta até a raiz. Quando chega a vez de
um item, as duas subárvores dele já são heaps, e é disso que `descer` precisa.

```text
construir(v, n):
    para i = piso(n / 2) - 1 descendo até 0: descer(i)
```

O teste `build-and-sort` constrói a partir de 9, 4, 7, 1, 8, 2, 6, 3 e 5. O último item com filho está na posição 3:

| $i$ | Item | O que acontece | Comparações | Vetor depois |
|---|---|---|---|---|
| | | | | 9 4 7 1 8 2 6 3 5 |
| 3 | 1 | menor que os filhos 3 e 5: fica | 2 | 9 4 7 1 8 2 6 3 5 |
| 2 | 7 | troca de lugar com o 2 | 2 | 9 4 **2** 1 8 **7** 6 3 5 |
| 1 | 4 | troca de lugar com o 1, e depois com o 3 | 4 | 9 **1** 2 **3** 8 7 6 **4** 5 |
| 0 | 9 | troca de lugar com o 1, o 3 e o 4 | 6 | **1 3** 2 **4** 8 7 6 **9** 5 |

As 14 comparações são as que o programa conta.

### Custo

Um item anda no máximo por um caminho, então uma inserção faz no máximo $\lfloor \log_2 n \rfloor$ comparações, e uma
remoção, no máximo o dobro, porque cada nível de descida compara também os dois filhos. As duas são $O(\log n)$, e olhar o
menor item é $\Theta(1)$.

Em ordem aleatória, uma inserção é bem mais barata que o seu pior caso. Metade dos itens de um heap está no último nível e
tende a ser grande, então um item novo costuma parar depois de um ou dois passos: `heap_costs` conta em média 2,29
comparações para 100.000 chaves aleatórias, em que $\log_2 n$ é 16,6. Uma remoção não tem essa sorte. Ela leva um item do
último nível para a raiz, e esse item costuma descer o caminho todo de volta.

Na construção, a maior parte dos itens está perto do fundo e tem pouco para andar. Há no máximo
$\lceil n / 2^{h+1} \rceil$ itens com altura $h$, e cada um desce no máximo $h$ níveis, então

$$
T(n) = \sum_{h=0}^{\lfloor \log_2 n \rfloor} \left\lceil \frac{n}{2^{h+1}} \right\rceil O(h)
     = O\left( n \sum_{h=0}^{\infty} \frac{h}{2^h} \right) = O(n),
$$

porque a última soma é 2. Mais exatamente, as alturas de todos os itens somam menos que $n$, e cada nível de descida faz 2
comparações, então a construção faz menos de $2n$ comparações em qualquer ordem. Com inserções é o contrário: a maior
parte dos itens está perto do fundo e tem muito para subir.

### No código

`sift_up()`, `sift_down()` e `order_items()` em `heap.c` são o pseudocódigo acima. `heap_extract_min()` copia o item da
casa que o heap acabou de ceder, depois que `remove_root()` o deixou lá. O heapsort usa isso também.

## Heapsort

Dá para ordenar um vetor pondo-o em ordem de heap e tirando os itens um por um. O truque que dispensa um segundo vetor é o
lugar para onde cada um vai: uma remoção troca a raiz com o último item do heap e encolhe o heap, então o item tirado fica
logo depois do heap. Com o **maior** item na raiz, um heap de máximo, o maior vai para a última posição, o segundo maior
para a anterior, e o vetor termina em ordem crescente.

### Como funciona

```text
heapsort(v, n):
    construa um heap de máximo com v[0 .. n - 1]
    enquanto o heap tiver mais de 1 item:
        troque a raiz e o último item do heap
        encolha o heap em 1
        descer(0)
```

### Exemplo resolvido

Ordenar 5, 3, 8 e 1. A barra separa o heap da parte que já está ordenada:

| Passo | Vetor | Comparações |
|---|---|---|
| início | 5 3 8 1 | |
| heap de máximo | 8 3 5 1 | 1 para o 3, 2 para o 5 |
| troca 8 e 1, desce o 1 | 5 3 1 \| 8 | 2 |
| troca 5 e 1, desce o 1 | 3 1 \| 5 8 | 1 |
| troca 3 e 1 | 1 \| 3 5 8 | 0 |

`sort 5 3 8 1`, no `priority_queue`, imprime `Sorted with 6 comparisons: 1 3 5 8`.

### Custo

A construção leva $O(n)$, e cada uma das $n - 1$ remoções leva $O(\log n)$, então a ordenação leva $O(n \log n)$ em todos
os casos, com $\Theta(1)$ de espaço extra. As ordenações por inserção e por seleção também ordenam no lugar, mas levam
$\Theta(n^2)$ numa entrada aleatória. O preço é que o heapsort pula pelo vetor, de uma posição para o dobro dela, e as
trocas levam itens por cima de iguais, então ele não é estável.

### No código

`heap_sort()` em `heap.c` faz um `heap_t` sobre o vetor de quem chamou, com `largest_first` ligado, e chama as mesmas
`order_items()` e `remove_root()` da fila de prioridades:

```c
heap_t heap = {items, item_size, count, count, compare, true};
order_items(&heap);
while (heap.count > 1)
    remove_root(&heap);
```

## Qual usar

| Estrutura | Inserir | Remover | O que devolve |
|---|---|---|---|
| Pilha, num vetor | $\Theta(1)$ amortizado | $\Theta(1)$ | o último que entrou |
| Fila, num vetor circular | $\Theta(1)$ amortizado | $\Theta(1)$ | o primeiro que entrou |
| Deque, num vetor circular | $\Theta(1)$ amortizado | $\Theta(1)$ | qualquer das pontas |
| Fila de prioridades, num vetor sem ordem | $\Theta(1)$ amortizado | $\Theta(n)$ | o menor |
| Fila de prioridades, num vetor ordenado | $O(n)$ | $\Theta(1)$ | o menor |
| Fila de prioridades, num heap | $O(\log n)$ | $O(\log n)$ | o menor |

## Erros comuns

- **Distinguir cheio de vazio só pelas duas pontas.** Num vetor circular que guarda `frente` e `trás`, as duas estão na
  mesma casa quando ele está vazio e quando está cheio. Guarde o número de itens, ou deixe sempre uma casa livre.
- **Aumentar um vetor circular só com `realloc`.** O trecho do começo do vetor antigo fica lá, e a fileira é cortada pelas
  casas novas. Copie os itens em ordem, ou mova um dos trechos.
- **Voltar a partir da casa 0.** `(head - 1) % capacidade` é negativo em C quando `head` é um 0 com sinal, e um número
  enorme quando ele não tem sinal. Teste o 0, ou some a capacidade antes do resto.
- **Trocar com qualquer filho menor.** `descer` precisa escolher o menor dos dois; o outro viraria pai de um item menor que
  ele.
- **Construir da raiz para baixo com `descer`.** As subárvores ainda não são heaps, e o resultado também não é. Vá do
  último item com filho de volta até a raiz.
- **Esperar que um heap esteja ordenado.** Só cada caminho da raiz para baixo está em ordem. `1 3 2 4 8 7 6 9 5` é um heap.

## Teste-se

1. Num vetor circular com capacidade 8, `head` 6 e `count` 5, que casas estão em uso? Em qual entra o próximo item?
2. Onde o primeiro `push-front` num deque vazio de capacidade 4 põe o item? Confira com `build/queue-and-deque/queues`.
3. O segundo menor item de um heap de mínimo com 10 itens pode estar na posição 5? E o maior, na posição 4?
4. Acompanhe à mão um `insert 2 ...` no heap `1 3 2 4 8 7 6 9 5`, e confira com `build 9 4 7 1 8 2 6 3 5` seguido de
   `insert 2 anything` no `priority_queue`.
5. Ao ordenar um vetor que já está em ordem crescente, o heapsort faz menos comparações? Tente `sort 1 2 3 4 5 6 7 8` e
   `sort 8 7 6 5 4 3 2 1`.

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Filas num vetor circular, heaps, o custo de construir um, heapsort e filas de prioridades.
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. Filas e heapsort, com código em C.
- WILLIAMS, J. W. J. Algorithm 232: Heapsort. Communications of the ACM, 7(6), 1964. O algoritmo que apresentou o heap.
- FLOYD, R. W. Algorithm 245: Treesort. Communications of the ACM, 7(12), 1964. A construção de um heap de baixo para cima.

O ISBN ou o DOI de cada um está nas [referências da área](../../docs/references/algorithms-and-data-structures.md).
