[English](dynamic-programming-and-greedy.md) · **Português**

# Programação dinâmica, escolhas gulosas e divisão e conquista

Três formas de construir a resposta de um problema a partir das respostas de problemas menores. Elas diferem em quantos
problemas menores existem e em quantos deles é preciso resolver: todas as partes, cada parte repetida uma vez só, ou apenas a
que uma regra escolhe.

**Antes de ler:** [Análise de algoritmos](algorithm-analysis.pt-BR.md), para o $\Theta$ e as recorrências.
**Neste repositório:** as listas de [técnicas avançadas de programação](../advanced-programming-techniques/README.pt-BR.md),
principalmente a [lista 4](../advanced-programming-techniques/list-04/README.pt-BR.md) e a
[lista 5](../advanced-programming-techniques/list-05/README.pt-BR.md).

## Divisão e conquista

Dividir a entrada em partes que não dependem umas das outras, resolver cada uma do mesmo jeito e juntar as respostas. O merge
sort divide pela posição e trabalha ao juntar; o quick sort trabalha ao dividir. Os dois estão em
[Ordenação e busca](sorting-and-searching.pt-BR.md).

### Exemplo resolvido

Um mapa de bits pode ser escrito como uma árvore: uma região com todos os bits iguais é aquele bit, e qualquer outra é um `D`
seguido dos seus quatro quartos, em que uma linha ou coluna ímpar vai para os primeiros quartos. Três linhas de quatro bits:

```text
0 0 1 1
0 0 1 1
0 1 0 0
```

```mermaid
graph TD
    all["tudo: D"] --> a["cima à esquerda: 0"]
    all --> b["cima à direita: 1"]
    all --> c["baixo à esquerda: D"]
    all --> d["baixo à direita: 0"]
    c --> e["0"]
    c --> f["1"]
```

O quarto de baixo à esquerda é a linha `0 1`, que não tem metade de baixo, então ele tem duas partes e não quatro. Ler a árvore
a partir do topo, cada vértice antes das suas partes, dá `D01D010`.

### Custo

Para saber se uma região é uniforme, a solução olha os $n$ bits dela, e depois os de cada quarto:

$$
T(n) = 4 T(n/4) + \Theta(n) = \Theta(n \log n)
$$

Cada nível da divisão olha cada bit uma vez, e são cerca de $\log_4 n$ níveis.

### No código

[`uva_183.cpp`](../advanced-programming-techniques/list-04/uva_183.cpp): `quarters` é a divisão, a mesma para `compress`, que
escreve a árvore, e para `expand`, que a lê. A divisão é o único lugar que sabe dos tamanhos ímpares e dos quartos vazios.

## Programação dinâmica

Às vezes as partes se repetem. O menor número de moedas de 1, 3 e 4 que soma 6 sai do menor número que soma 5, 3 ou 2, e o 2 é
preciso de novo para o 3 e para o 5:

```mermaid
graph LR
    6 --> 5
    6 --> 3
    6 --> 2
    5 --> 4
    5 --> 2
    5 --> 1
    3 --> 2
    3 --> 0
    4 --> 3
    4 --> 1
    4 --> 0
    2 --> 1
    1 --> 0
```

Uma recursão que segue todas as setas resolve as mesmas quantias várias vezes, e o número de chamadas cresce de forma
exponencial. Mas só existem sete quantias. A **programação dinâmica** resolve cada uma uma vez, numa ordem em que o que ela
precisa está pronto, e escreve a resposta numa tabela:

| quantia | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| menos moedas | 0 | 1 | 2 | 1 | 1 | 2 | 2 |

Ela precisa de duas coisas. A melhor resposta tem de conter as melhores respostas das suas partes: se o 3 dentro do melhor 6
pudesse ser feito com menos moedas, o 6 também poderia. E as partes, que são os **estados**, têm de ser poucas. Para achar os
estados, pergunte o que o resto da solução precisa saber das escolhas já feitas. Aqui é só a quantia que falta.

### Exemplo resolvido

A **distância de edição** entre duas palavras é o menor número de inserções, remoções e trocas de uma letra que transforma uma
na outra. Olhe o fim das duas: ou a última letra de $x$ sai, ou a última de $y$ foi inserida, ou as duas ficam juntas, de graça
se forem iguais. Então os estados são os começos das duas palavras. Seja $D(i, j)$ a distância entre as $i$ primeiras letras de
$x$ e as $j$ primeiras de $y$:

$$
D(i, j) = \min(D(i-1, j) + 1, \quad D(i, j-1) + 1, \quad D(i-1, j-1) + [x_i \neq y_j])
$$

com $D(i, 0) = i$ e $D(0, j) = j$. O colchete vale 1 quando as letras diferem e 0 quando não. De `casa` para `asas`:

| | | a | s | a | s |
|---|---|---|---|---|---|
| | **0** | 1 | 2 | 3 | 4 |
| c | **1** | 1 | 2 | 3 | 4 |
| a | 2 | **1** | 2 | 2 | 3 |
| s | 3 | 2 | **1** | 2 | 2 |
| a | 4 | 3 | 2 | **1** | **2** |

A resposta é a última célula, 2. As células em negrito são um caminho de volta a partir dela, que diz as edições: tirar o `c`,
manter `asa`, inserir um `s`. Uma comparação posição por posição diria 4, porque nunca desloca uma palavra ao longo da outra.

### Custo

O tempo é o número de estados vezes o trabalho de cada um: $\Theta(nm)$ para palavras de $n$ e $m$ letras. Cada linha só precisa
da linha de cima, então a memória pode ser uma linha, a não ser que se queiram as próprias edições.

### Menos estados

Com duas palavras de 100 000 letras a tabela tem $10^{10}$ células. O URI 2017 só quer a distância quando ela é no máximo
$k \leq 100$, e há duas formas de usar isso. Numere as diagonais da tabela por $j - i$.

- **Uma faixa.** Cada passo para longe da diagonal principal é uma inserção ou uma remoção, então uma célula a mais de $k$
  diagonais de distância tem mais de $k$ edições. Guarde $2k + 1$ células em cada linha: $\Theta(kn)$.
- **Diagonais como estados.** Ao longo de uma diagonal a distância nunca diminui, então basta saber até onde cada diagonal chega
  com $0$ edições, com $1$, e assim por diante. A partir de cada lugar, letras iguais são de graça. Para `casa` e `asas`: sem
  edição, a diagonal principal não sai do começo; com uma, a remoção do `c` leva a diagonal $-1$ por `asa` até o fim de `casa`;
  com duas, a inserção do `s` chega à última célula. São três números úteis, e não 25 células. Também é $O(kn)$, e para na
  resposta.

### No código

[`uri_2017_band.cpp`](../advanced-programming-techniques/list-05/uri_2017_band.cpp) é a faixa, e
[`uri_2017.cpp`](../advanced-programming-techniques/list-05/uri_2017.cpp) vai por diagonais: `reach[d]` é quantas letras de $x$
a diagonal `d` já tomou. Na mesma entrada de 100 000 letras, com $k = 100$, a primeira levou 1,75 s e a segunda 0,04 s, num
notebook ocupado.

## Escolhas gulosas

Um algoritmo guloso faz a escolha que parece melhor agora e nunca volta atrás, então resolve um problema menor, e não todos. Ele
é curto e rápido, e muitas vezes errado: com as moedas de 1, 3 e 4, pegar a maior moeda que cabe faz o 6 como $4 + 1 + 1$, e
$3 + 3$ tem uma moeda a menos. Ele precisa de uma demonstração.

### O argumento da troca

Pegue qualquer solução que não segue a regra, mude-a num lugar pequeno para que siga a regra um pouco mais, e mostre que ela não
piorou. Se isso pode ser repetido até a solução ser a do algoritmo, então essa é tão boa quanto qualquer outra.

Um sapateiro tem trabalhos, faz um de cada vez, e paga por cada dia que um trabalho espera para começar. O trabalho $i$ leva
$T_i$ dias e custa $S_i$ centavos por dia de espera. Em que ordem fazê-los? Pegue dois vizinhos numa ordem qualquer, $i$ e
depois $j$, que começam após $w$ dias. Trocá-los não muda a espera de nenhum outro trabalho. Os dois pagam

$$
w S_i + (w + T_i) S_j \quad \text{nesta ordem, e} \quad w S_j + (w + T_j) S_i \quad \text{trocados.}
$$

A diferença é $T_i S_j$ contra $T_j S_i$: o $i$ deve vir antes quando $T_i / S_i < T_j / S_j$. Uma ordem com dois vizinhos contra
essa regra melhora com a troca, então a melhor ordem vai por $T / S$.

### Exemplo resolvido

| Trabalho | $T$ (dias) | $S$ (centavos por dia) | $T / S$ |
|---|---|---|---|
| A | 3 | 9 | 0,33 |
| B | 1 | 1 | 1 |
| C | 2 | 8 | 0,25 |

| Regra | Ordem | Multa |
|---|---|---|
| o mais curto primeiro | B, C, A | $1 \times 8 + 3 \times 9 = 35$ |
| a maior multa primeiro | A, C, B | $3 \times 8 + 5 \times 1 = 29$ |
| o menor $T / S$ primeiro | C, A, B | $2 \times 9 + 5 \times 1 = 23$ |

As três regras parecem certas. O argumento diz qual é, e 23 é mesmo a menor das seis ordens.

### No código

[`uva_10026.cpp`](../advanced-programming-techniques/list-04/uva_10026.cpp) é uma ordenação por $T_i S_j < T_j S_i$. Ele
multiplica porque uma divisão arredondaria, e duas razões iguais poderiam sair diferentes. A ordenação é estável, porque o
problema pede a primeira ordem entre as empatadas.

Outros algoritmos gulosos desta área têm as suas próprias demonstrações: o de Dijkstra pega o vértice mais próximo ([Caminhos
mínimos](shortest-paths.pt-BR.md)), e os de Prim e de Kruskal pegam a aresta mais leve de um corte ([Grafos](graphs.pt-BR.md)).

## Qual delas

| Pergunta | Resposta | Técnica |
|---|---|---|
| As partes são independentes, e cada uma é diferente? | sim | divisão e conquista |
| As partes se repetem, e as diferentes são poucas? | sim | programação dinâmica |
| Existe uma regra para a próxima escolha, com uma demonstração? | sim | gulosa |
| Nenhuma dessas? | | uma busca exaustiva, com o máximo de cortes possível |

Quando uma regra parece certa e a demonstração não vem, peça um contraexemplo ao computador. Comece pelo programa mais lento que
com certeza está certo, o que tenta tudo, e compare os dois em milhares de entradas pequenas sorteadas. As pequenas bastam: as
moedas acima falham no 6. É o que o [`tests/stress.py`](../advanced-programming-techniques/tests/stress.py) faz com as soluções
das listas. Ele pode derrubar uma regra e não pode provar uma.

## Erros comuns

- **Um estado que esquece alguma coisa.** Se o mesmo estado pode ser alcançado por duas escolhas que deixam opções diferentes em
  aberto, a tabela as mistura. Acrescente ao estado o que falta, como o último elemento usado ou os usos que sobram.
- **Uma ordem em que uma célula não está pronta.** Cada estado tem de vir depois dos que ele lê. Uma linha só é a armadilha de
  sempre: a célula de cima, a da esquerda e a da diagonal são três momentos diferentes do mesmo vetor.
- **Zero no lugar de "impossível".** Um estado sem solução precisa de um valor que perca todas as comparações, e que não estoure
  quando se soma 1 a ele.
- **Uma regra gulosa testada só nos exemplos.** Dois ou três exemplos concordam com muitas regras erradas.
- **Comparar razões com uma divisão.** Multiplique, e confira se o produto cabe no tipo.

## Confira o que entendeu

1. A distância de `ab` para `ba` é 2. Quantos caminhos de volta há a partir da última célula da tabela dela, e que edições cada
   um quer dizer?
2. Com as moedas de 1, 5, 10 e 25, a maior moeda primeiro está certa. Onde o argumento falha para 1, 3 e 4?
3. Mude o `uva_10026.cpp` para ordenar pela maior multa, compile com `make` e rode
   `python3 tests/stress.py list-04/uva_10026.cpp`. Qual é o tamanho da entrada que mostra o erro?
4. A conferência de uma região uniforme do mapa de bits pode ser feita em tempo constante depois que as somas a partir do canto
   estão prontas. Em que se transforma a recorrência, e qual é a resposta dela?
5. O que uma célula da distância de edição deve guardar para que o programa imprima as edições, e por que uma linha só não
   basta?

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Divisão e conquista, programação dinâmica e algoritmos gulosos, cada um com um capítulo próprio.
- WAGNER, R. A.; FISCHER, M. J. The string-to-string correction problem. Journal of the ACM, 21(1), 1974. A tabela da distância de edição.
- UKKONEN, E. Algorithms for approximate string matching. Information and Control, 64(1-3), 1985. A faixa e as diagonais.
- SMITH, W. E. Various optimizers for single-stage production. Naval Research Logistics Quarterly, 3(1-2), 1956. A ordem pela razão, para trabalhos com pesos diferentes.

O DOI ou ISBN de cada uma está nas [referências da área](../../docs/references/algorithms-and-data-structures.md).
