[English](sorting-and-searching.md) · **Português**

# Ordenação e busca

Achar um valor entre $n$ outros leva $n$ comparações quando nada se sabe sobre onde ele está. Ordenar os
valores antes permite à busca binária achá-lo em cerca de $\log_2 n$ comparações, e uma tabela hash vai além,
calculando a partir do próprio valor o lugar onde ele fica. Este texto acompanha duas ordenações simples,
duas que dividem os valores em partes, a busca binária e uma tabela hash com encadeamento, do jeito que os programas
deste repositório as fazem.

**Antes de ler:** vetores e listas encadeadas, em [Estruturas lineares](linear-structures.pt-BR.md), e
recursão.
**Neste repositório:** [ordenação](../data-structures/sorting/README.pt-BR.md), a
[bancada de ordenação](../data-structures/sorting-bench/README.pt-BR.md), que mede as ordenações,
[busca binária](../data-structures/binary-search/README.pt-BR.md) e
[hashing](../data-structures/hashing/README.pt-BR.md).

$n$ é o número de valores. Os exemplos das ordenações usam os códigos dos cinco produtos do teste
`random-fill` do programa de ordenação, na ordem em que são sorteados: 403, 210, 329, 889 e 625.

## Ordenação por inserção

Mantenha uma parte ordenada no começo e aumente-a um valor por vez: pegue o primeiro valor depois da parte
ordenada e leve-o para trás, passando pelos valores maiores antes dele, como quem ordena cartas na mão.

### Como funciona

```text
ordenação_por_inserção(v, n):
    para i = 1 até n - 1:
        x = v[i]; j = i - 1
        enquanto j >= 0 e x < v[j]:
            v[j + 1] = v[j]; j = j - 1     (desloca um valor maior uma casa para a direita)
        v[j + 1] = x
```

### Exemplo resolvido

| $i$ | Valor pego | Comparações | Deslocamentos | Depois |
|---|---|---|---|---|
| | | | | 403, 210, 329, 889, 625 |
| 1 | 210 | 1 | 1 | **210, 403**, 329, 889, 625 |
| 2 | 329 | 2 | 1 | **210, 329, 403**, 889, 625 |
| 3 | 889 | 1 | 0 | **210, 329, 403, 889**, 625 |
| 4 | 625 | 2 | 1 | **210, 329, 403, 625, 889** |

Cada deslocamento desfaz uma inversão, um par de valores na ordem errada. A lista começa com três: 403 e 210,
403 e 329, e 889 e 625.

```mermaid
flowchart LR
    subgraph s4 ["i = 4: pega 625"]
        a["210"] --- b["329"] --- c["403"] --- d["889"] --- e["625"]
    end
    subgraph s5 ["625 < 889: desloca 889; 625 > 403: para"]
        a2["210"] --- b2["329"] --- c2["403"] --- e2["625"] --- d2["889"]
    end
    s4 --> s5
```

### Custo

O número de deslocamentos é o número de inversões, $I$, e cada valor custa no máximo uma comparação a mais que
os seus deslocamentos, então a ordenação faz entre $n - 1$ e $n - 1 + I$ comparações. Um vetor ordenado tem
$I = 0$, o que dá $\Theta(n)$; um vetor em ordem inversa tem todos os pares invertidos,

$$
I = \binom{n}{2} = \frac{n(n-1)}{2},
$$

o que dá $\Theta(n^2)$, e uma ordem aleatória tem metade disso em média, também $\Theta(n^2)$. Ela ordena no
lugar, com $\Theta(1)$ de espaço extra, e é estável: valores iguais mantêm a sua ordem, já que um valor só
passa para trás de valores maiores.

### No código

- `insert_sorted()` em `binary_search.c` é o laço acima, rodado depois de cada valor lido. Os valores lidos
  antes já estão ordenados, então cada chamada custa até o número de valores lidos até ali.
- `insertion_sort()` em `product_sorting.c` ordena a lista duplamente encadeada de produtos religando nós,
  então cada deslocamento é uma troca de dois nós vizinhos. O laço de dentro continua até a cabeça mesmo
  depois que o nó para de andar, e compara mais uma vez cada par que acabou de trocar, então faz
  $\frac{n(n-1)}{2} + I$ comparações, 13 para estes cinco códigos: $\Theta(n^2)$, mesmo numa lista ordenada.
- `insertion_sort()` em `sorts.c`, da bancada de ordenação, ordena um vetor de qualquer tipo de item e para no
  primeiro que não é maior. `binary_insertion_sort()` acha o lugar com uma busca binária: faz $\Theta(n \log n)$
  comparações, e os mesmos deslocamentos.

## Ordenação por seleção

Para cada posição, a partir da primeira, ache o menor valor dali até o fim e troque-o para essa posição.

### Como funciona

```text
ordenação_por_seleção(v, n):
    para i = 0 até n - 2:
        m = i
        para j = i + 1 até n - 1:
            se v[j] < v[m]: m = j
        se m != i: troque v[i] e v[m]
```

### Exemplo resolvido

| $i$ | Menor a partir de $i$ | Comparações | Depois |
|---|---|---|---|
| | | | 403, 210, 329, 889, 625 |
| 0 | 210 | 4 | **210**, 403, 329, 889, 625 |
| 1 | 329 | 3 | **210, 329**, 403, 889, 625 |
| 2 | 403, já no lugar | 2 | **210, 329, 403**, 889, 625 |
| 3 | 625 | 1 | **210, 329, 403, 625, 889** |

### Custo

Ela sempre faz $\frac{n(n-1)}{2}$ comparações, aqui $4 + 3 + 2 + 1 = 10$, qualquer que seja a ordem, então leva
$\Theta(n^2)$ em todos os casos. Faz no máximo $n - 1$ trocas, menos que os deslocamentos da ordenação por
inserção na maioria das entradas, o que importa quando mover um valor é caro. Uma troca pode levar um valor
para além de outro igual, então ela não é estável.

### No código

`selection_sort()` em `product_sorting.c` guarda em `smallest` o nó com o menor código ou preço e o troca com
`I` religando os dois, em quatro casos: `I` primeiro e `smallest` último, `smallest` último, `I` primeiro, ou
nenhum numa ponta. Quando `smallest` é o nó logo depois de `I`, o laço segue a partir dele, na posição que acabou de
ser preenchida, e faz de novo as comparações dessa posição. `selection_sort()` em `sorts.c` é o pseudocódigo.

## Merge sort

Divida os valores em duas metades, ordene cada uma do mesmo jeito e as intercale: o menor valor que sobra está sempre na
frente de uma das duas metades ordenadas, então uma comparação o acha.

### Como funciona

```text
merge_sort(v, início, fim):                  (os valores de início até fim - 1)
    se fim - início < 2: devolva
    meio = início + (fim - início) / 2, arredondado para baixo
    merge_sort(v, início, meio); merge_sort(v, meio, fim)
    enquanto as duas metades têm valores:
        pegue a frente da metade direita se ela for menor, e senão a frente da esquerda
    pegue o que sobra numa das metades
```

Os valores pegos vão para um segundo vetor e depois voltam.

### Exemplo resolvido

```mermaid
flowchart TB
    a["403, 210, 329, 889, 625"] --> b["403, 210"] & c["329, 889, 625"]
    b --> d["403"] & e["210"]
    c --> f["329"] & g["889, 625"]
    g --> h["889"] & i["625"]
```

As intercalações vão de baixo para cima:

| Intercalação | Comparações | Resultado |
|---|---|---|
| 403 com 210 | 1 | 210, 403 |
| 889 com 625 | 1 | 625, 889 |
| 329 com 625, 889 | 1: 329 vai primeiro, e o resto não precisa de nenhuma | 329, 625, 889 |
| 210, 403 com 329, 625, 889 | 3: vão 210, 329 e 403, e o resto não precisa de nenhuma | 210, 329, 403, 625, 889 |

Foram 6 comparações, onde a ordenação por seleção faz 10.

### Custo

Uma intercalação de $n$ valores faz entre $\lfloor n/2 \rfloor$ e $n - 1$ comparações e move todos os valores, então

$$
T(n) = 2T\left(\tfrac{n}{2}\right) + \Theta(n), \qquad T(n) = \Theta(n \log n),
$$

em todos os casos: há cerca de $\log_2 n$ níveis de metades, e as intercalações de um nível levam $\Theta(n)$ juntas. O
segundo vetor ocupa $\Theta(n)$ de espaço. Ela é estável porque, entre dois valores iguais, o da metade esquerda vai
primeiro.

### No código

`merge_sort()` em `sorts.c` aloca o segundo vetor uma vez e o passa adiante. O que sobra na metade direita já está no
lugar, então ela copia só o resto da esquerda. Sem memória para o vetor, ela ordena por inserção.

## Quick sort

Escolha um valor, o **pivô**, e divida os outros em dois lados: os que não são maiores que ele e os que são. O pivô vai
para o meio dos dois lados, no lugar em que fica, e cada lado é ordenado do mesmo jeito. Todo o trabalho está na divisão,
e não há nada para intercalar.

### Como funciona

O pivô é o último valor. O marcador $m$ é o fim do lado dos valores que não são maiores:

```text
quick_sort(v, início, fim):                  (os valores de início até fim - 1)
    se fim - início < 2: devolva
    pivô = v[fim - 1]; m = início
    para i = início até fim - 2:
        se v[i] <= pivô: troque v[i] e v[m]; m = m + 1
    troque v[m] e v[fim - 1]
    quick_sort(v, início, m); quick_sort(v, m + 1, fim)
```

### Exemplo resolvido

| Valores a dividir | Pivô | Comparações | Depois | Lados |
|---|---|---|---|---|
| 403, 210, 329, 889, 625 | 625 | 4 | 403, 210, 329, **625**, 889 | 403, 210, 329 e 889 |
| 403, 210, 329 | 329 | 2 | 210, **329**, 403 | 210 e 403 |

Lados de um valor já estão ordenados, então ele termina com 210, 329, 403, 625, 889 depois de 6 comparações.

### Custo

Dividir $n$ valores leva $n - 1$ comparações. Quando os dois lados são quase iguais, a recorrência é a do merge sort,
$\Theta(n \log n)$, e para valores em ordem aleatória a média também é $\Theta(n \log n)$, como mostra a
[Análise de algoritmos](algorithm-analysis.pt-BR.md#a-média-exata-do-quick-sort). Quando o pivô é o menor ou o maior
valor, um lado fica vazio e o outro tem todo o resto:

$$
C(n) = C(n - 1) + n - 1 = \frac{n(n-1)}{2} = \Theta(n^2).
$$

Com o último valor como pivô, é o que acontece com valores já ordenados, em qualquer direção. Muitos valores iguais fazem
quase o mesmo: todos os valores iguais ao pivô vão para o lado esquerdo dele. As chamadas ficam então uma dentro da outra,
até $n$ delas, e cada uma ocupa espaço na pilha. Ele move os valores no lugar, e uma troca pode levar um deles para além de
outro igual, então ele não é estável.

### No código

`quick_sort()` em `sorts.c` é o pseudocódigo. A [bancada de ordenação](../data-structures/sorting-bench/README.pt-BR.md#os-limites-de-tamanho)
o mostra fazendo $\frac{n(n-1)}{2}$ comparações em itens ordenados e invertidos, e ficando sem pilha.

## Busca binária

Num vetor ordenado, compare o valor com o do meio: se for menor, só pode estar na primeira metade; se for
maior, só na segunda. Cada comparação corta o intervalo ao meio, até achar o valor ou o intervalo ficar vazio.

### Como funciona

`binary_search.c` segue isso, com o intervalo entre as posições `fir` e `las`:

```text
busca_binária(v, x, fir, las):
    se fir > las: devolva não achado
    mid = (fir + las) / 2, arredondado para baixo
    se x < v[mid]: devolva busca_binária(v, x, fir, mid - 1)
    se x > v[mid]: devolva busca_binária(v, x, mid + 1, las)
    devolva mid
```

### Exemplo resolvido

O teste `search-and-show` digita os dez valores 9, 2, 7, 4, 10, 1, 8, 3, 6 e 5, que o programa mantém
ordenados como 1 a 10 nas posições 0 a 9, e busca o 7:

| Passo | `fir` | `las` | `mid` | `v[mid]` | Depois |
|---|---|---|---|---|---|
| 1 | 0 | 9 | 4 | 5 | 7 > 5: busca de 5 a 9 |
| 2 | 5 | 9 | 7 | 8 | 7 < 8: busca de 5 a 6 |
| 3 | 5 | 6 | 5 | 6 | 7 > 6: busca de 6 a 6 |
| 4 | 6 | 6 | 6 | 7 | achado na posição 6 |

```mermaid
flowchart LR
    r1["0 a 9, meio 5"] -->|"7 > 5"| r2["5 a 9, meio 8"] -->|"7 < 8"| r3["5 a 6, meio 6"] -->|"7 > 6"| r4["6 a 6, meio 7: achado"]
```

O programa imprime `The value 7 is element 7 of the vector.`, contando a partir de 1. Um valor que não está
lá, como o 11, chega ao intervalo de 10 a 9, que é vazio.

### Custo

Cada passo faz uma comparação e corta o intervalo ao meio, então

$$
T(n) = T\left(\left\lfloor \tfrac{n}{2} \right\rfloor\right) + \Theta(1), \qquad T(n) = \Theta(\log n),
$$

e um intervalo de $n$ valores leva no máximo $\lfloor \log_2 n \rfloor + 1$ comparações: 4 para estes dez. A
recursão desce o mesmo tanto, então ocupa $\Theta(\log n)$ de espaço; um laço que muda `fir` e `las` ocuparia
$\Theta(1)$.

### No código

`binary_search()` em `binary_search.c` é o pseudocódigo. `binary_search()` em `product_sorting.c` busca na lista
ordenada com o mesmo corte ao meio, mas uma lista não tem posições para onde saltar: cada passo anda do começo
do intervalo até o meio dele, $\frac{n}{2} + \frac{n}{4} + \dots < n$ nós no total. Ela faz $O(\log n)$
comparações e $\Theta(n)$ passos.

## Hashing

Uma tabela hash guarda os seus valores em $m$ baldes e calcula o balde de um valor a partir do próprio valor,
com uma função hash $h$. Para achar um valor, ela olha só no balde $h(x)$. Dois valores com o mesmo balde
colidem; com **encadeamento**, cada balde guarda uma lista encadeada dos seus valores.

### Como funciona

`hash_table.c` tem $m = 8$ baldes e a função hash

$$
h(x) = ((x \bmod 8) + 8) \bmod 8.
$$

Em C, `%` mantém o sinal do dividendo, então `-3 % 8` é `-3`; somar 8 e tirar o resto de novo traz todo valor
para 0 a 7.

```text
inserir(x):  acrescenta x à lista do balde h(x)
buscar(x):   percorre a lista do balde h(x) até x ou até o fim
```

### Exemplo resolvido

O teste `chain-in-one-bucket` insere 3, 11 e 19, que vão todos para o balde 3, e o teste `negative-value`
insere -3 e 5, que vão os dois para o balde 5. Juntos, eles dão:

| $x$ | `x % 8` em C | $h(x)$ |
|---|---|---|
| 3 | 3 | 3 |
| 11 | 3 | 3 |
| 19 | 3 | 3 |
| -3 | -3 | 5 |
| 5 | 5 | 5 |

```mermaid
flowchart LR
    t["tabela"] --> k3["balde 3"] & k5["balde 5"]
    k3 --> v3["3"] --> v11["11"] --> v19["19"] --> n3["NULL"]
    k5 --> vm3["-3"] --> v5["5"] --> n5["NULL"]
```

Buscar o 19 percorre três nós do balde 3; buscar o -3 o acha no começo do balde 5, e o programa imprime
`The value is in 5`.

### Custo

Com $n$ valores em $m$ baldes, uma lista guarda em média o **fator de carga**

$$
\alpha = \frac{n}{m}
$$

valores. Quando a função hash espalha os valores por igual, uma busca custa $\Theta(1 + \alpha)$: um passo para
chegar ao balde e $\alpha$ em média ao longo da lista. Quando todos os valores colidem, a tabela é uma lista
só, e uma busca é $\Theta(n)$. Aqui $m$ fica em 8, então $\alpha$ cresce com $n$ e uma busca é $\Theta(n)$ em
tabelas grandes, em média 8 vezes mais curta que numa lista; uma tabela que dobra $m$ quando $\alpha$ passa de
um limite mantém a busca em $\Theta(1)$ em média.

### No código

`push()` em `hash_table.c` calcula o balde com `(new_node->value % MAX + MAX) % MAX`, percorre a lista uma vez
para imprimi-la e outra para chegar ao seu último nó, e liga o nó novo ali. Ligá-lo no começo da lista levaria
$\Theta(1)$. `search()` usa a mesma função e percorre uma lista.

## Lado a lado

| Algoritmo | Melhor | Médio | Pior | Espaço extra | Estável |
|---|---|---|---|---|---|
| Ordenação por inserção, vetor | $\Theta(n)$ | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(1)$ | sim |
| Ordenação por seleção | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(1)$ | não |
| Merge sort | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $\Theta(n)$ | sim |
| Quick sort, último valor como pivô | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $\Theta(n^2)$ | $\Theta(\log n)$ em média e $\Theta(n)$ no pior caso, recursivo | não |
| Busca binária, vetor | $\Theta(1)$ | $\Theta(\log n)$ | $\Theta(\log n)$ | $\Theta(\log n)$, recursiva | |
| Busca numa tabela hash com encadeamento | $\Theta(1)$ | $\Theta(1 + \alpha)$ | $\Theta(n)$ | $\Theta(n + m)$ para a tabela | |

## Erros comuns

- **Continuar a partir do nó que andou.** Numa ordenação que religa nós, o próximo nó a pegar é o que vinha
  depois do nó atual antes de ele andar. A ordenação por inserção de `product_sorting.c` continuava a partir
  do nó depois do novo lugar e passava de novo por todos os nós que tinha cruzado, até uma correção neste
  repositório: 4000 produtos levavam 37 s, e agora levam menos de 0,1 s.
- **Um quick sort em valores que já estão em ordem.** Com o primeiro ou o último valor como pivô, a entrada mais comum é a
  pior: leva $\Theta(n^2)$ e pode esgotar a pilha. Sorteie o pivô, ou use o do meio entre três, e faça a recursão só no
  lado menor, com um laço para o outro.
- **Uma intercalação que pega o valor da direita no empate.** Ela ainda ordena, mas valores iguais trocam de lugar, e a
  ordenação deixa de ser estável. Um teste com um campo só em cada item não percebe.
- **Um intervalo que não diminui.** Se uma metade da busca binária ainda contém o meio, por exemplo
  `busca(fir, mid)`, um intervalo de um ou dois valores nunca esvazia, e um valor ausente faz a recursão
  seguir até estourar a pilha. Deixe o meio de fora: `mid - 1` e `mid + 1`. A busca de `product_sorting.c`
  tinha esse defeito até uma correção neste repositório.
- **Buscar em valores que não estão ordenados.** A busca binária num vetor fora de ordem dá respostas erradas,
  sem erro nenhum. O programa de ordenação só permite a opção 9 depois de uma ordenação.
- **Estouro no meio.** Com posições grandes, `fir + las` pode passar do maior `int`; `fir + (las - fir) / 2` dá
  o mesmo meio sem estourar.
- **Um resto negativo.** Em C, `x % m` é negativo para um `x` negativo, e usá-lo como índice lê fora da
  tabela. `hash_table.c` punha o -3 no balde -3, e caía, até uma correção neste repositório.

## Teste-se

1. Quantos deslocamentos a ordenação por inserção faz em 5, 4, 3, 2, 1, e quantas trocas a ordenação por
   seleção faz nos mesmos valores?
2. Por que a ordenação por seleção é $\Theta(n^2)$ mesmo num vetor ordenado, quando a por inserção é
   $\Theta(n)$?
3. Siga à mão a busca binária do 1 e do 11 nos valores de 1 a 10, e confira a primeira com
   `make build/binary-search/binary_search && build/binary-search/binary_search < tests/binary-search/binary_search/search-and-show.in`,
   em `algorithms-and-data-structures/data-structures`.
4. Divida 5, 4, 3, 2, 1 com o último valor como pivô, como faz o quick sort, até o fim. Quantas comparações ele faz, e
   quantas o merge sort faz nos mesmos valores?
5. Em que balde de `hash_table.c` fica o -8, e em qual fica o -9? Insira-os pelo menu e liste a tabela para
   conferir.

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. O insertion sort, por que ele está correto e quanto custa, o merge sort, o quick sort com o último valor como pivô, e tabelas hash com encadeamento.
- DASGUPTA, S.; PAPADIMITRIOU, C.; VAZIRANI, U. Algoritmos. 1. ed. McGraw-Hill Brasil, 2009. Divisão e conquista, da qual a busca binária é o caso mais simples.
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. Ordenação, pesquisa e hashing, com código em C.
- HOARE, C. A. R. Quicksort. The Computer Journal, 5(1), 1962. O quick sort pelo autor dele, com outro jeito de dividir.
- SANTOS, C. S.; AZEREDO, P. A. Tabelas: organização e pesquisa. Bookman, 2008. Tabelas organizadas para a pesquisa.

O ISBN de cada livro e o DOI do artigo estão nas [referências da área](../../docs/references/algorithms-and-data-structures.md).
