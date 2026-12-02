[English](linear-structures.md) · **Português**

# Estruturas lineares: vetores, pilhas e listas encadeadas

Vetores, pilhas e listas encadeadas guardam elementos em fila, um depois do outro. Elas diferem na forma como
essa fila fica na memória, e é isso que decide quais operações são baratas: chegar ao elemento de uma posição,
pôr ou tirar numa ponta, ou pôr ou tirar no meio.

**Antes de ler:** ponteiros em C e `struct`, de [funções e registros](functions-and-records.pt-BR.md), e as
listas de [fundamentos de programação](../programming-fundamentals/README.pt-BR.md).
**Neste repositório:** [ponteiros e alocação dinâmica](../data-structures/pointers-and-dynamic-allocation/README.pt-BR.md),
[pilha](../data-structures/stack/README.pt-BR.md), [lista simplesmente encadeada](../data-structures/singly-linked-list/README.pt-BR.md),
[lista duplamente encadeada](../data-structures/doubly-linked-list/README.pt-BR.md),
[lista circular](../data-structures/circular-linked-list/README.pt-BR.md) e o
[jogo de dominó](../data-structures/domino-game/README.pt-BR.md).

$n$ é o número de elementos na estrutura.

## Vetores e alocação dinâmica

Um vetor é um bloco de memória com os seus elementos lado a lado. Em C, o nome de um vetor é o endereço do seu
primeiro elemento, então `v + i` é o endereço do elemento `i` e `*(v + i)`, o mesmo que `v[i]`, o seu valor.
Chegar a qualquer posição é uma soma, qualquer que seja a posição.

`malloc` dá um bloco cujo tamanho é escolhido quando o programa roda. Um vetor que precisa crescer pede ao
`realloc` um bloco maior: quando a memória depois do bloco está livre, o bloco cresce no lugar; quando não
está, o `realloc` pega um bloco novo, copia nele os elementos antigos e libera o antigo. Nos dois casos, o
endereço do vetor pode mudar.

### Como funciona

`growing_array.c` começa com espaço para 5 inteiros e acrescenta mais 5 cada vez que fica cheio:

```text
capacidade = 5; v = malloc(capacidade inteiros); i = 0
repita:
    se i == capacidade:
        capacidade = capacidade + 5
        v = realloc(v, capacidade inteiros)
    leia v[i]; i = i + 1
até que o valor lido seja 0
```

### Exemplo resolvido

O teste `grows-past-five` digita 1, 2, 3, 4, 5, 6, 7 e 0. O sexto valor encontra o vetor cheio:

```mermaid
flowchart LR
    subgraph s1 ["depois de 1 a 5: capacidade 5, cheio"]
        a1["1"] --- a2["2"] --- a3["3"] --- a4["4"] --- a5["5"]
    end
    subgraph s2 ["realloc para 10, depois 6, 7 e 0"]
        b1["1"] --- b2["2"] --- b3["3"] --- b4["4"] --- b5["5"] --- b6["6"] --- b7["7"] --- b8["0"] --- b9[" "] --- b10[" "]
    end
    s1 -->|"i == capacidade"| s2
```

O programa imprime `|-------------Realloc-------------|` uma vez, entre o quinto e o sexto valor, e depois
os sete valores, sem o 0.

### Custo

Ler ou escrever uma posição é $\Theta(1)$. O custo se esconde no crescimento: quando todo `realloc` copia,
crescer de 5 em 5 copia $5 + 10 + 15 + \dots$ elementos, cerca de

$$
\sum_{k=1}^{n/5} 5k \approx \frac{n^2}{10},
$$

então ler $n$ valores pode levar $\Theta(n^2)$. Dobrar a capacidade copia $1 + 2 + 4 + \dots + n < 2n$
elementos no total, então cada valor custa $\Theta(1)$ em média ao longo de toda a execução ($\Theta(1)$
amortizado).

### No código

`growing_array.c` confere `if (i == capacity)` antes de cada leitura, e `student_records.c` aloca um vetor de
registros com um único `malloc`. Os programas de ponteiros imprimem cada endereço ao lado do seu valor, e os
endereços de elementos vizinhos diferem pelo tamanho de um elemento.

## Pilhas

Uma pilha devolve primeiro o último elemento que recebeu: o último a entrar é o primeiro a sair. Uma pilha de
pratos funciona assim, e uma chamada de função também, cujas variáveis locais ficam por cima das de quem a
chamou até ela retornar.

### Como funciona

Num vetor, uma pilha só precisa do índice do elemento do topo; `top = -1` quer dizer que ela está vazia.

```text
empilhar(x):  se top + 1 < capacidade: top = top + 1; itens[top] = x
desempilhar(): se top >= 0: x = itens[top]; top = top - 1; devolva x
```

### Exemplo resolvido

`reverse_words.c` empilha as letras de cada palavra e, no espaço ou na quebra de linha depois dela, as
desempilha por cima da palavra. Para `hello`:

```mermaid
flowchart LR
    subgraph push ["depois de empilhar h, e, l, l, o"]
        p4["o (top = 4)"] --- p3["l"] --- p2["l"] --- p1["e"] --- p0["h"]
    end
    subgraph pop ["desempilhando cinco vezes"]
        q["o, l, l, e, h"]
    end
    push --> pop
```

O teste `reverse-words` digita `hello stack world`, e o programa imprime `olleh kcats dlrow`.

### Custo

Empilhar e desempilhar mudam o topo e uma célula: $\Theta(1)$ cada. Uma pilha num vetor ocupa o espaço de toda
a sua capacidade desde o começo; uma pilha numa lista encadeada ocupa o espaço dos elementos que guarda, mais
um ponteiro para cada um.

### No código

`product_stack.c` aloca espaço para o número de produtos digitado no começo e recusa empilhar quando
`stack->top + 1 < count` é falso. `reverse_words.c` guarda a sua pilha num `char items[1123]` e escreve com
`p->items[++p->top] = c`, que primeiro move o topo e depois escreve.

As filas, em que o primeiro a entrar é o primeiro a sair, estão em [Filas e heaps](queues-and-heaps.pt-BR.md).

## Listas simplesmente encadeadas

Uma lista encadeada guarda cada elemento num nó próprio, alocado à parte, e cada nó guarda o endereço do
próximo. A lista é o endereço do seu primeiro nó, a cabeça, e o último nó aponta para `NULL`. Chegar à posição
$i$ é seguir $i$ ponteiros, mas pôr ou tirar um nó, depois de achado o lugar, muda só um ou dois ponteiros, e
nada é copiado.

### Como funciona

`sorted_integers.c` mantém a sua lista ordenada. Para inserir, ele anda a partir da cabeça enquanto os valores
são menores, guardando o nó antes do atual:

```text
inserir(lista, x):
    anterior = NULL; atual = lista
    enquanto atual != NULL e atual.valor < x:
        anterior = atual; atual = atual.próximo
    nó = novo nó com x
    se anterior == NULL: nó.próximo = atual; devolva nó     (nova cabeça)
    nó.próximo = anterior.próximo; anterior.próximo = nó; devolva lista
```

Remover anda da mesma forma até o nó com o valor e depois liga o `anterior` ao nó seguinte a ele.

### Exemplo resolvido

O teste `insert-and-remove` insere 5, 3, 8 e 1, e depois remove 3 e 42. Inserir o 1, o último valor, põe o
nó na cabeça; remover o 3 liga o 1 ao 5:

```mermaid
flowchart LR
    subgraph ins ["inserir 1 em 3, 5, 8: anterior fica NULL"]
        i0["1"] -->|"nova cabeça"| i1["3"] --> i2["5"] --> i3["8"] --> in["NULL"]
    end
    subgraph rem ["remover 3: anterior é 1"]
        r0["1"] -->|"era 3, agora 5"| r2["5"] --> r3["8"] --> rn["NULL"]
        r1["3, liberado"]
    end
    ins --> rem
```

42 não está na lista, então a busca chega a `NULL` e nada muda. O programa imprime `1 5 8`.

### Custo

Inserir ou remover na cabeça é $\Theta(1)$. Em qualquer outro lugar, a caminhada até o lugar é $O(n)$:
$\Theta(n)$ no pior caso, quando o lugar fica no fim ou o valor não existe. Cada nó ocupa o espaço de um valor
e de um ponteiro.

### No código

`insert()` em `sorted_integers.c` para em `cur->value < value`, então valores iguais entram antes dos que já
estão lá. `erase()` trata a cabeça à parte: devolve o segundo nó como nova cabeça e libera o primeiro.
`product_list.c` sempre insere na cabeça, em $\Theta(1)$.

## Listas duplamente encadeadas

Cada nó também aponta para o anterior, e a lista guarda o endereço do seu último nó. A lista pode ser
percorrida nos dois sentidos, um nó pode ser desligado a partir dos ponteiros que ele mesmo guarda, e o fim da
lista fica a um ponteiro de distância.

### Como funciona

Desligar um nó `x` já achado faz os seus dois vizinhos apontarem um para o outro. Um vizinho que não existe é
uma ponta da lista, então há quatro casos:

| Caso | O que muda |
|---|---|
| o único nó | `first = last = NULL` |
| o primeiro nó | `x.next.prev = NULL`; `first = x.next` |
| o último nó | `x.prev.next = NULL`; `last = x.prev` |
| um nó do meio | `x.prev.next = x.next`; `x.next.prev = x.prev` |

### Exemplo resolvido

O teste `insert-remove-list` insere no fim Rubber duck (código 1), Coffee (2) e Tea (3), e depois remove o
código 2, um nó do meio:

```mermaid
flowchart LR
    subgraph before ["antes"]
        a["1"] <--> b["2"] <--> c["3"]
    end
    subgraph after ["depois de remover o 2"]
        a2["1"] <--> c2["3"]
    end
    before --> after
```

A lista fica com Rubber duck e Tea; remover o código 1, o primeiro nó, deixa só Tea.

### Custo

Ligar um nó no fim e desligar um nó já achado são $\Theta(1)$. Achá-lo continua sendo uma caminhada, $O(n)$.
Cada nó guarda dois ponteiros.

### No código

`push()` em `doubly_linked_list.c` liga o nó novo depois de `list->last`, e `pop()` tem um ramo para cada caso
da tabela. O [jogo de dominó](../data-structures/domino-game/README.pt-BR.md) guarda as mãos, o monte e a mesa
em listas duplamente encadeadas, e joga nas duas pontas da mesa.

## Listas circulares

O último nó aponta de volta para o primeiro, então nenhum nó aponta para `NULL`. Uma caminhada começa na
cabeça e para quando volta a ela, o que é um laço `do ... while`, já que a cabeça também é onde ela para.
Programas que revezam em ciclo, como jogadores em volta de uma mesa, usam uma.

### Exemplo resolvido

`circular_list.c` insere 2, 1, 13, 37, 559, 5591 e 1123, e depois remove 5 e 5591:

```mermaid
flowchart LR
    head["cabeça"] --> a["37"] --> b["559"] --> c["13"] --> d["5591"] --> e["2"] --> f["1123"] --> g["1"]
    g -->|"volta à cabeça"| a
```

5 não está na lista, e remover o 5591 liga o 13 ao 2, então o programa imprime `37 559 13 2 1123 1`. Depois
de cada inserção, ele troca valores vizinhos uma vez, a partir da cabeça, então a ordem que imprime não é
ordenada.

### Custo

Só com a cabeça, inserir no fim percorre o círculo inteiro: $\Theta(n)$. Um ponteiro para o último nó, no lugar
da cabeça, alcança as duas pontas, já que a cabeça é `last.next`, e deixa essa inserção em $\Theta(1)$.

### No código

`print_list()` é o laço `do ... while`, e `erase()` começa no nó depois da cabeça e para quando volta a ela,
então nunca remove a cabeça de uma lista com mais de um nó.

## Vetores ou listas

| Operação | Vetor | Lista simplesmente encadeada | Lista duplamente encadeada |
|---|---|---|---|
| Chegar à posição $i$ | $\Theta(1)$ | $\Theta(i)$ | $\Theta(i)$ |
| Inserir ou remover no começo | $\Theta(n)$, deslocando | $\Theta(1)$ | $\Theta(1)$ |
| Inserir no fim | $\Theta(1)$ amortizado, dobrando | $\Theta(n)$, ou $\Theta(1)$ com um ponteiro para o último nó | $\Theta(1)$ |
| Inserir ou remover depois de um nó conhecido | $\Theta(n)$, deslocando | $\Theta(1)$ | $\Theta(1)$ |
| Achar um valor | $\Theta(n)$, ou $\Theta(\log n)$ se ordenado | $\Theta(n)$ | $\Theta(n)$ |
| Espaço extra por elemento | nenhum | um ponteiro | dois ponteiros |

Um vetor também mantém os seus elementos lado a lado, e um processador lê memória vizinha mais rápido que nós
espalhados, então percorrer um vetor é mais rápido que percorrer uma lista do mesmo tamanho.

## Erros comuns

- **Ligar na ordem errada.** Para inserir `nó` depois de `anterior`, escreva `nó.próximo = anterior.próximo`
  antes de `anterior.próximo = nó`; a outra ordem faz o nó apontar para si mesmo e perde o resto da lista.
- **Ler um nó depois de liberá-lo.** Guarde `próximo = x.próximo` antes de `free(x)` e continue a partir de
  `próximo`. A remoção de `product_sorting.c` lia um nó liberado até uma correção neste repositório, e o
  Valgrind acha o erro: rode os testes da área.
- **Esquecer a cabeça.** Inserir antes do primeiro nó, ou removê-lo, muda o endereço da própria lista, então a
  função precisa devolver a nova cabeça ou receber um ponteiro para ela.
- **Atribuir o `realloc` ao único ponteiro.** Quando o `realloc` falha, ele devolve `NULL` e mantém o bloco
  antigo, então `v = realloc(v, ...)` o perde. Guarde o resultado em outro ponteiro e confira-o antes.
- **Errar por um no topo de uma pilha.** Com `top = -1` para uma pilha vazia, a pilha está cheia quando
  `top + 1 == capacidade`, e não quando `top == capacidade`.

## Teste-se

1. `growing_array.c` cresce de 5 em 5. Quantas vezes ele chama o `realloc` para ler 100 valores, e quantas
   chamaria se dobrasse a capacidade, a partir de 5?
2. Por que uma pilha num vetor não precisa deslocar elementos, quando remover o primeiro elemento de um vetor
   precisa?
3. Numa lista duplamente encadeada só com o nó `x`, o que o ramo de um nó do meio faria, e por que o programa
   precisa de um ramo próprio para esse caso?
4. Troque a ordem das duas atribuições no fim de `insert()` em `sorted_integers.c`, compile com
   `make build/singly-linked-list/sorted_integers` e rode com `tests/singly-linked-list/sorted_integers/insert-and-remove.in`.
   O que acontece, e por quê?

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Vetores, pilhas e listas encadeadas, com as suas operações e custos.
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. Listas e pilhas, com código em C.

O ISBN de cada livro está nas [referências da área](../../docs/references/algorithms-and-data-structures.md).
