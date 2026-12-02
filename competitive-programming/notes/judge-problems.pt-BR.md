[English](judge-problems.md) · **Português**

# Resolver problemas de juiz

Um juiz online guarda problemas, cada um com uma tarefa, um formato de entrada, um formato exato de saída e um
conjunto de entradas que nunca mostra. Uma solução é aceita quando, em cada entrada escondida, imprime a saída
esperada byte a byte dentro do limite de tempo. A maior parte do trabalho é o próprio problema, mas uma solução
também falha por motivos menores: lê a entrada no formato errado, imprime uma casa decimal a mais ou estoura um
inteiro. Este texto trata desses motivos menores e das poucas ideias que os primeiros problemas de um juiz usam
muitas vezes.

**Antes de ler:** um primeiro curso de programação: ler da entrada padrão, laços, tipos inteiros e de ponto
flutuante.
**Neste repositório:** os [trabalhos do URI Online Judge](../uri-online-judge/README.pt-BR.md), em C, C++,
Pascal e Python, e o [índice de técnicas](../techniques/README.pt-BR.md).

## Ler a entrada no formato dela

O juiz manda a entrada inteira pela entrada padrão e a fecha. Um problema dá a entrada num destes formatos, e
o laço que a lê segue o formato:

| Formato | Como o programa sabe quando parar | Exemplo neste repositório |
|---|---|---|
| um caso | depois de um caso | [`1001.cpp`](../uri-online-judge/cpp/1001.cpp) lê dois inteiros |
| contagem primeiro | depois do número de casos dado na primeira linha | [`1165.c`](../uri-online-judge/c/1165.c) |
| valor de fim | quando lê um valor que o problema marca como fim, muitas vezes 0 | [`1437.c`](../uri-online-judge/c/1437.c) |
| até o fim | quando a leitura falha porque a entrada acabou | [`1987.c`](../uri-online-judge/c/1987.c) |

### Como funciona

```text
contagem primeiro: ler t; repetir t vezes: ler um caso, resolver, imprimir
valor de fim:      laço: ler n; se n é o valor de fim, parar; ler o resto do caso, resolver, imprimir
até o fim:         enquanto ler um caso der certo: resolver, imprimir
```

Em C, `scanf` devolve quantos valores leu, ou `EOF` quando a entrada acabou antes do primeiro; em Python,
`input()` lança `EOFError`, e `sys.stdin` pode ser lido linha a linha num `for`.

### Exemplo resolvido

O `1987.c` lê até o fim: `while (scanf("%d %s", &n, m) != EOF)`. Com a entrada abaixo, o laço roda duas
vezes, e a terceira chamada de `scanf` devolve `EOF`:

```text
$ printf '4 1236\n3 1001\n' | build/1987
12 sim
2 nao
```

O `1437.c` para num 0 de fim. Cada caso é uma contagem e uma sequência de giros, `D` à direita e `E` à
esquerda, a partir do norte:

```text
$ printf '3\nDDE\n5\nEEEEE\n0\n' | build/1437
L
O
```

```mermaid
stateDiagram-v2
    direction LR
    N --> L: D
    L --> S: D
    S --> O: D
    O --> N: D
    N --> O: E
    O --> S: E
    S --> L: E
    L --> N: E
```

`DDE` passa por N, L, S e volta a L; cinco giros à esquerda passam por N, O, S, L, N e O.

### Custo

Ler é linear no tamanho da entrada, e em entradas grandes o jeito de ler pesa: em C++, o `cin` mantido em
sincronia com a E/S padrão de C é mais lento que o `scanf`. As duas versões da 1633 em
[técnicas avançadas de programação](../../algorithms-and-data-structures/advanced-programming-techniques/README.pt-BR.md)
leem a mesma entrada com `cin` e com `scanf`.

### No código

O `1165.c` é o formato de contagem primeiro: `scanf("%d", &count); while (count--) { ... }`. O `1234.c` e o
`1239.c` leem linhas até o fim com `while (fgets(v, 51, stdin) != NULL)`.

## Imprimir a saída exata

O juiz compara bytes: `X = 5` e `X=5` são respostas diferentes, e `0.5` e `0.50` também. O problema dá as
palavras, os espaços, as quebras de linha e o número de casas decimais. Duas coisas pedem cuidado.

**Casas decimais.** `printf("%.2f", x)` arredonda `x` para duas casas; `setprecision(4)` depois de `fixed` faz
o mesmo em C++, e `f"{x:.4f}"` em Python. Truncar em vez de arredondar dá um último dígito diferente na metade
das vezes.

**Frações binárias.** Um `double` guarda uma soma de potências de dois, então a maior parte das frações
decimais fica guardada como a soma mais próxima, e não exatamente:

$$
0{,}1 = \frac{1}{10} \approx 0{,}1000000000000000055511151231257827\ldots
$$

Por isso `0.1 + 0.2 == 0.3` é falso (a soma é `0.30000000000000004`), e `f"{2.675:.2f}"` imprime `2.67`,
porque o valor guardado é $2{,}67499999999999982\ldots$, um pouco abaixo do meio. Uma comparação como
`media >= 7` ou `x == 4.9` sobre um valor calculado pode dar qualquer um dos dois resultados perto do limite.

### Exemplo resolvido

O [`1005.py`](../uri-online-judge/python/1005.py) imprime uma média ponderada com cinco casas:

```math
\text{média} = \frac{3{,}5\,a + 7{,}5\,b}{11}
```

Para $a = 5$ e $b = 7$, a média é $70/11 = 6{,}363636\ldots$, impressa como `MEDIA = 6.36364`: a quinta casa
sobe por causa do 3 que vem depois dela.

### No código

O [`1040.py`](../uri-online-judge/python/1040.py) compara uma média calculada com limites e tem um comentário
dizendo que um valor da entrada teve de ser tratado à parte para o juiz aceitar a solução, que é o tipo de falha
que uma comparação de valores de ponto flutuante perto de um limite dá. Comparar com uma pequena tolerância,
como `x >= 7 - 1e-9`, ou trabalhar em décimos inteiros, evita a falha.

## Divisão inteira e resto

Muitos dos primeiros problemas dividem uma quantidade em unidades: segundos em horas, minutos e segundos
([`1019.cpp`](../uri-online-judge/cpp/1019.cpp)), dias em anos, meses e dias
([`1020.cpp`](../uri-online-judge/cpp/1020.cpp)), ou um valor em cédulas e moedas
([`1018.cpp`](../uri-online-judge/cpp/1018.cpp), [`1021.cpp`](../uri-online-judge/cpp/1021.cpp)). Com a
divisão inteira $\lfloor\cdot\rfloor$ e o resto $\bmod$, cada unidade $d_i$, da maior para a menor, leva

$$
q_i = \left\lfloor \frac{r_{i-1}}{d_i} \right\rfloor, \qquad r_i = r_{i-1} \bmod d_i, \qquad r_0 = n.
$$

### Exemplo resolvido

$3725$ segundos: $\lfloor 3725 / 3600 \rfloor = 1$ hora, resto $125$; $\lfloor 125 / 60 \rfloor = 2$ minutos,
resto $5$ segundos. A `1019` imprime `1:2:5`.

Um valor de 576 em cédulas de 100, 50, 20, 10, 5, 2 e 1:

| Cédula $d_i$ | Resto antes | Cédulas $q_i$ | Resto depois |
|---|---|---|---|
| 100 | 576 | 5 | 76 |
| 50 | 76 | 1 | 26 |
| 20 | 26 | 1 | 6 |
| 10 | 6 | 0 | 6 |
| 5 | 6 | 1 | 1 |
| 2 | 1 | 0 | 1 |
| 1 | 1 | 1 | 0 |

Nove cédulas ao todo.

### Por que pegar a maior primeiro funciona aqui

Pegar tantas unidades da maior quantas couberem é um algoritmo guloso, e ele dá o menor número de cédulas só
para alguns conjuntos de unidades. Para 100, 50, 20, 10, 5, 2 e 1, dá. Com as unidades 4, 3 e 1, não: para 6
ele pega $4 + 1 + 1$, três peças, quando $3 + 3$ usa duas. Um conjunto de unidades em que a escolha gulosa é
sempre a melhor se chama canônico; para qualquer outro, o menor número de peças vem de programação dinâmica
sobre os valores de 0 a $n$.

### Custo

Uma divisão e um resto por unidade: $O(k)$ para $k$ unidades. O `1018.cpp` subtrai cada cédula num laço, o
que leva $O(n / d_i)$ passos para a unidade $d_i$ e imprime a mesma saída.

## A soma dos dígitos e o resto por 3

O [`1987.c`](../uri-online-judge/c/1987.c) soma os dígitos de um número que pode ser longo demais para qualquer
tipo inteiro e diz, só por essa soma, se o número é múltiplo de 3. Funciona porque $10 \equiv 1 \pmod 3$, então
toda potência de 10 deixa resto 1:

```math
n = \sum_i a_i\,10^i \equiv \sum_i a_i \pmod 3.
```

Para 1236, $1 + 2 + 3 + 6 = 12$, múltiplo de 3, e $1236 = 3 \times 412$. Para 1001 a soma é 2, e
$1001 = 3 \times 333 + 2$. O mesmo vale para 9, já que $10 \equiv 1 \pmod 9$.

## Testar a solução antes de enviar

O juiz diz só se a solução foi aceita e em que tipo de erro ela falhou. Testar em entradas próprias, antes de
enviar, acha a maior parte dos erros mais cedo:

1. as entradas do exemplo do próprio problema;
2. os limites: o menor e o maior valor, uma linha vazia, um caso só;
3. valores em que a resposta muda, como uma média exatamente no limite.

Neste repositório, cada trabalho guarda entradas e as saídas gravadas a partir delas, e o
[`check-solutions.sh`](../uri-online-judge/check-solutions.sh) compila cada solução e compara:

```mermaid
flowchart LR
    S[arquivo-fonte] --> B{compila?}
    B -- não --> F[FAILED: não compila]
    B -- sim --> C[cada in/&lt;p&gt;in&lt;n&gt;]
    C --> R[roda com limite de tempo]
    R --> O{out/&lt;p&gt;out&lt;n&gt; gravada?}
    O -- sim --> D{mesmos bytes?}
    D -- sim --> OK[ok]
    D -- não --> F2[FAILED: mostra a diferença]
    O -- não --> E{terminou sem erro?}
    E -- sim --> OK
    E -- não --> F3[FAILED: código de saída]
```

Uma saída gravada diz o que a solução imprimiu quando foi gravada, e não que o juiz a aceita; ela protege a
solução contra mudanças, como um teste de caracterização.

## Erros comuns

- **Uma quebra de linha ou um espaço a menos ou a mais.** A saída parece certa e é recusada. Compare com
  `diff`, como a checagem faz, e não a olho.
- **Estouro.** O [`1151.c`](../uri-online-judge/c/1151.c) guarda números de Fibonacci num `int` e num vetor de
  47: o 47º número, $`F_{46} = 1\,836\,311\,903`$, é o último que cabe abaixo de $2^{31} - 1$, e um 48º seria
  escrito depois do fim do vetor.
- **Comparar valores de ponto flutuante por igualdade.** Veja a seção sobre frações binárias acima.
- **Um buffer pequeno demais para a linha mais longa.** `fgets(v, 51, stdin)` guarda no máximo 50 caracteres;
  uma linha mais longa é lida em dois pedaços.
- **Não conferir o que o `scanf` devolve.** Numa entrada noutro formato, as variáveis ficam com valores antigos
  ou sem valor, e o programa imprime algo sem sentido em vez de parar.

## Teste-se

1. Qual dos formatos de entrada o [`1272.c`](../uri-online-judge/c/1272.c) lê? Confira rodando-o numa entrada
   sua em `competitive-programming/uri-online-judge/c`: `make build/1272 && build/1272`.
2. Divida 289 nas cédulas da `1018`, à mão com a tabela acima, e confira com
   `printf '289\n' | python3 1018.py` em `competitive-programming/uri-online-judge/python`.
3. Dê um valor, além de 6, para o qual as unidades 4, 3 e 1 precisam de menos peças do que a escolha gulosa usa.
4. Por que 123456789 é múltiplo de 9? Confira com `printf '9 123456789\n' | build/1987`, que responde para 3.

## Referências

- SKIENA, S. S.; REVILLA, M. A. Programming challenges: the programming contest training manual. Springer,
  2003. Como os juízes online funcionam e o que esperam de uma solução, com problemas para treinar.
- DASGUPTA, S.; PAPADIMITRIOU, C.; VAZIRANI, U. Algoritmos. 1. ed. McGraw-Hill Brasil, 2009. O capítulo de
  algoritmos com números, para a aritmética modular, e o capítulo de algoritmos gulosos.
- KLEINBERG, J.; TARDOS, É. Algorithm design. Pearson/Addison-Wesley, 2006. O capítulo de algoritmos gulosos,
  e como provar que uma escolha gulosa é a melhor.

O ISBN de cada livro está nas [referências da área](../../docs/references/competitive-programming.md).
