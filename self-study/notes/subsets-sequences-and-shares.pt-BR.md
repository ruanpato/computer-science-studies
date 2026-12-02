[English](subsets-sequences-and-shares.md) · **Português**

# Subconjuntos, sequências e partilhas

Três programas pequenos desta área se apoiam cada um numa ideia de matemática discreta: os subconjuntos de
um conjunto, contados em binário; uma sequência definida por uma recorrência; e a divisão inteira com o seu
resto. Este texto explica cada ideia e a acompanha no programa que a usa.

**Antes de ler:** laços, vetores em C ou listas em Python, e números binários.
**Neste repositório:** [subsets](../subsets/README.pt-BR.md), [Fibonacci iterativo](../iterative-fibonacci/README.pt-BR.md)
e [divisor de tropas](../troop-splitter/README.pt-BR.md).

## Os subconjuntos de um conjunto, contados em binário

Cada elemento de um conjunto está dentro de um subconjunto ou fora dele, e a escolha de um elemento não
limita a de outro. Um conjunto com $n$ elementos tem, portanto, $2^n$ subconjuntos, o seu **conjunto das
partes**:

$$
|\mathcal{P}(S)| = 2^{|S|}
$$

Numere os elementos de $0$ a $n - 1$. Um subconjunto passa a ser um número de $n$ bits cujo bit $j$ vale 1
quando o elemento $j$ está nele, e contar de $0$ a $2^n - 1$ visita cada subconjunto exatamente uma vez.

### Como funciona

```text
para number de 0 até 2^n - 1:
    subset = vazio
    para j de 0 até n - 1:
        se o bit j de number vale 1:
            põe o elemento j em subset
    imprime subset
```

O bit $j$ de `number` vale 1 quando `number & (1 << j)` não é zero: o 1 deslocado é uma **máscara** que
deixa só aquele bit.

### Exemplo resolvido

As letras de "Gato" formam o conjunto $`\{A, G, O, T\}`$, então $n = 4$ e há $2^4 = 16$ subconjuntos. O
elemento 0 é o A e o elemento 3 é o T; os bits estão escritos com o bit 3 à esquerda.

| number | bits (T O G A) | subconjunto |
|---:|---|---|
| 0 | 0000 | `{ }` |
| 1 | 0001 | `{A}` |
| 2 | 0010 | `{G}` |
| 3 | 0011 | `{AG}` |
| 4 | 0100 | `{O}` |
| 5 | 0101 | `{AO}` |
| 9 | 1001 | `{AT}` |
| 14 | 1110 | `{GOT}` |
| 15 | 1111 | `{AGOT}` |

O programa imprime os dezesseis subconjuntos nesta ordem, de `{ }` a `{AGOT}`.

### De uma linha a um conjunto

Uma linha pode repetir letras e misturar maiúsculas e minúsculas, e um conjunto não. Antes de contar, o
programa guarda uma marca por letra do alfabeto, marca cada letra que lê, maiúscula ou minúscula, e depois
escreve as letras marcadas em ordem alfabética. "Ana Banana" vira $`\{A, B, N\}`$: somem as repetições, a
diferença entre maiúsculas e minúsculas e o espaço. O que estiver fora de A a Z, letras acentuadas
inclusive, é pulado.

### Custo

São $2^n$ subconjuntos e cada um é montado em $n$ passos, então o tempo é $\Theta(n \cdot 2^n)$. A saída
cresce na mesma velocidade. Um subconjunto de $k$ letras ocupa $k + 3$ caracteres (as chaves e a quebra de
linha), e há $\binom{n}{k}$ deles, então os subconjuntos ocupam

$$
\sum_{k=0}^{n} \binom{n}{k}(k + 3) = n \cdot 2^{n-1} + 3 \cdot 2^n
$$

caracteres, mais um para o espaço de `{ }`. Para as 26 letras isso dá $2^{30} + 1$ bytes, cerca de 1,07 GB,
na tela e de novo no arquivo.

### No código

A `permutations` do [subsets.c](../subsets/subsets.c) conta com `number` a partir de 1 e para com este
teste:

```c
max = ~(1 << strlen(name));
while (max & number) {
```

`max` tem todos os bits ligados, menos o bit $n$. Enquanto `number` está abaixo de $2^n$, algum bit dele
abaixo de $n$ está ligado, e `max & number` não é zero; em $2^n$ só o bit $n$ está ligado e o laço acaba. O
laço de dentro anda com a `mask` um bit para a esquerda a cada passo, com o mesmo teste. O conjunto vazio é
impresso antes do laço. A `letters_used` marca as letras, e a `set_letters` escreve o conjunto de volta em
`name`.

## Uma sequência definida por uma recorrência

Os números de Fibonacci começam com 0 e 1, e cada número seguinte é a soma dos dois anteriores:

$$
F_0 = 0, \qquad F_1 = 1, \qquad F_n = F_{n-1} + F_{n-2} \quad (n \ge 2)
$$

### Como funciona

Uma função que segue a definição ao pé da letra chama a si mesma duas vezes para cada número, e as mesmas
chamadas voltam muitas vezes. A árvore de chamadas de $F_4$ calcula $F_2$ duas vezes e $F_1$ três vezes:

```mermaid
flowchart TD
    F4[F4] --> F3[F3]
    F4 --> F2a[F2]
    F3 --> F2b[F2]
    F3 --> F1a[F1]
    F2a --> F1b[F1]
    F2a --> F0a[F0]
    F2b --> F1c[F1]
    F2b --> F0b[F0]
```

O número de chamadas cresce como $\varphi^n$, com $\varphi = \frac{1 + \sqrt{5}}{2} \approx 1{,}618$. A
versão iterativa guarda os números que já tem e soma os dois últimos para obter o próximo:

```text
sequence = [0, 1]
enquanto a sequência tem menos de count números:
    acrescenta sequence[-1] + sequence[-2]
imprime os count primeiros números
```

### Exemplo resolvido

Para uma contagem de 10, a lista começa como `[0, 1]` e ganha um número a cada volta do laço:

| tamanho antes | os dois últimos | acrescentado |
|---:|---|---:|
| 2 | 0, 1 | 1 |
| 3 | 1, 1 | 2 |
| 4 | 1, 2 | 3 |
| 5 | 2, 3 | 5 |
| 6 | 3, 5 | 8 |
| 7 | 5, 8 | 13 |
| 8 | 8, 13 | 21 |
| 9 | 13, 21 | 34 |

O programa imprime `0 1 1 2 3 5 8 13 21 34`. Para uma contagem de 1 o laço não roda, e só o primeiro número,
0, é impresso; para 0 ou menos, nada é.

### Custo

$n - 2$ somas para $n$ números, ou seja, $\Theta(n)$ somas em vez do número exponencial de chamadas, e
$\Theta(n)$ de memória para a lista. Os inteiros do Python não têm tamanho fixo, então os números continuam
exatos conforme crescem.

### No código

O [iterative_fibonacci.py](../iterative-fibonacci/iterative_fibonacci.py) lê a contagem com `input()`,
acrescenta `sequence[len(sequence) - 1] + sequence[len(sequence) - 2]` enquanto a lista é menor que a
contagem e imprime cada número seguido de um espaço.

## Partilhar pela divisão inteira

Dividir $a$ itens entre $k$ pessoas dá a cada uma o **quociente** $q$, e o que não se divide por igual é o
**resto** $r$:

$$
a = k \cdot q + r, \qquad q = \left\lfloor \frac{a}{k} \right\rfloor, \qquad 0 \le r < k
$$

Em Python, `a // k` é o quociente e `a % k` o resto, e a linguagem garante que
`a == (a // k) * k + a % k`.

### Como funciona

O divisor de tropas dá ao primeiro comandante $q + r$ de cada tropa e a cada um dos outros $q$. Nada se
perde, porque

$$
(q + r) + (k - 1) \cdot q = k \cdot q + r = a ,
$$

e o primeiro comandante fica com no máximo $k - 1$ a mais de cada tropa do que os outros.

### Exemplo resolvido

O `troops.in` tem 17132 Guerreiros, 15687 Tropeiros e 18427 Atiradores de nível 1. Divididos entre três
comandantes:

| tropa | $a$ | $q$ | $r$ | primeiro | cada outro |
|---|---:|---:|---:|---:|---:|
| Guerreiro | 17132 | 5710 | 2 | 5712 | 5710 |
| Tropeiro | 15687 | 5229 | 0 | 5229 | 5229 |
| Atirador | 18427 | 6142 | 1 | 6143 | 6142 |

Nas doze tropas do arquivo, o primeiro comandante recebe 111421 e cada um dos outros 111411, e
$111421 + 2 \cdot 111411 = 334243$, o total do arquivo.

### Custo

Uma divisão por tropa e por comandante: $\Theta(t \cdot k)$ para $t$ tropas e $k$ comandantes.

### No código

O laço sob `# Splitting` do [troops.py](../troop-splitter/troops.py) acrescenta a cada comandante uma nova
`Troop` com `troops[i].get_quantity() // count`, mais `troops[i].get_quantity() % count` para o comandante 0.

## Erros comuns

- **Contar um passo a mais.** Contar os subconjuntos até $2^n$ em vez de $2^n - 1$ acrescenta um número cujos
  bits estão todos fora do conjunto, e o conjunto vazio sai duas vezes.
- **Deslocar além da largura do tipo.** Em C, `1 << n` sobre um `int` é indefinido quando $n$ chega à
  largura do tipo. O programa de subconjuntos desloca no máximo 26 posições, o que cabe.
- **Recursão que recalcula.** O Fibonacci recursivo ao pé da letra leva cerca de 1,5 s para $F_{35}$ na
  imagem `python`, e cerca de $\varphi^5 \approx 11$ vezes mais a cada 5 somados a $n$; guardar os últimos
  valores o torna linear.
- **Jogar fora o resto.** Dar a todos `a // k` e nada mais perde $r$ itens de cada tropa.

## Confira

1. Quantas linhas de subconjuntos o programa imprime para "Ana Banana", e por que a primeira linha diz 10?
2. Que número representa o subconjunto $`\{A, T\}`$ no exemplo de "Gato", e qual representa $`\{G, O\}`$?
3. Mude o `iterative_fibonacci.py` para guardar só os dois últimos números. Quanta memória ele passa a usar?
4. Escreva uma divisão que dê os $r$ itens que sobram um a cada um dos $r$ primeiros comandantes, e confira
   com o `troops.in` que duas partes de uma tropa nunca diferem em mais de 1.

## Referências

Os ISBNs, o DOI e onde cada entrada foi conferida estão nas
[referências de estudo por conta própria](../../docs/references/self-study.md).

- KNUTH, D. E. The Art of Computer Programming, Volume 4A: Combinatorial Algorithms, Part 1. Addison-Wesley,
  2011. A seção 7.2, sobre gerar todas as possibilidades, para os subconjuntos como números de $n$ bits.
- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. 2012. Para a
  notação assintótica e o custo dos algoritmos.
- Documentação do Python 3.14: as operações bit a bit sobre inteiros, e a divisão inteira e o resto da
  referência de expressões.
