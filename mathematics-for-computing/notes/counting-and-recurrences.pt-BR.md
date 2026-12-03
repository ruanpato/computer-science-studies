[English](counting-and-recurrences.md) · **Português**

# Contagem, recorrências e indução

De quantas maneiras, com que rapidez o número cresce, e a fórmula vale para todo tamanho? A contagem dá os números sem uma lista,
uma recorrência dá cada um a partir de menores, uma forma fechada vai direto a ele, e a indução demonstra que tudo isso concorda
para todo $n$, o que nenhum programa consegue fazer por tentativa.

**Antes de ler:** somas, potências e fatoriais. A última parte sobre recorrências usa as raízes de uma equação do segundo grau.
**Neste repositório:** [discrete-mathematics](../discrete-mathematics/README.pt-BR.md) lista, conta e confere tudo o que está
abaixo. [stirling-triangles](../../computer-organization/stirling-triangles/README.pt-BR.md) calcula os números de Stirling em
assembly RISC-V, e [randomised-algorithms](../../probability-and-statistics/randomised-algorithms/README.pt-BR.md) usa esses números
e a recorrência do quicksort.

## Contar sem listar

### Duas regras

- **Produto.** Quando uma escolha tem $a$ opções e, seja qual for a escolhida, a seguinte tem $b$, há $ab$ maneiras de fazer as
  duas.
- **Divisão.** Quando uma lista mostra cada coisa exatamente $d$ vezes, o número de coisas é o comprimento da lista dividido por
  $d$.

### Quatro maneiras de tomar $k$ de $n$ coisas

| A ordem | Repetir | Quantas | Por quê |
|---|---|---|---|
| importa | pode | $n^k$ | $n$ opções, $k$ vezes |
| importa | não pode | $n(n-1)\cdots(n-k+1) = \frac{n!}{(n-k)!}$ | uma opção a menos por vez |
| não importa | não pode | $`\binom nk = \frac{n!}{k!\,(n-k)!}`$ | a linha de cima mostra cada grupo nas suas $k!$ ordens |
| não importa | pode | $\binom{n+k-1}{k}$ | estrelas e barras, abaixo |

**Estrelas e barras.** Escreva cada escolha como as posições dos seus tipos, da menor para a maior, e some $0, 1, 2, \dots, k - 1$ a
elas. As somas são $k$ posições diferentes de 1 a $n + k - 1$, e subtrair os mesmos números traz a escolha de volta. Então os dois
lados são iguais em número. No desenho de costume, cada coisa é uma estrela e $n - 1$ barras separam os tipos:
$\star\star\mid\mid\star\mid$ leva duas do primeiro tipo e uma do terceiro.

### Exemplo resolvido

Dois salgados entre coxinha, esfiha, pamonha e pastel. Em ordem, $4 \cdot 3 = 12$. Cada par aparece em $2! = 2$ ordens, então há
$12/2 = 6$ pares. Com repetição, $\binom{5}{2} = 10$: os seis pares e dois de cada um dos quatro. `count` os lista, e compara o
comprimento da lista com a fórmula.

### O triângulo de Pascal

Para escolher $k$ de $n$ coisas, olhe para a última. Sem ela, as $k$ vêm das outras $n - 1$. Com ela, só $k - 1$ vêm. Nenhum grupo
está nos dois casos, e nenhum está fora dos dois:

$$
\binom nk = \binom{n-1}{k} + \binom{n-1}{k-1} \qquad (n \ge 1,\ k \ge 1) .
$$

Com $\binom n0 = 1$ e $\binom 0k = 0$ para $k \ge 1$, isso faz o triângulo inteiro só com somas. Por exemplo,
$\binom 94 = \binom 84 + \binom 83 = 70 + 56 = 126$. A linha $n$ soma $2^n$, porque os dois lados contam os grupos de qualquer
tamanho: cada uma das $n$ coisas está no grupo ou não está.

### Listar

Para conferir uma contagem, o programa lista as coisas, sempre na ordem de um dicionário, e faz cada uma a partir da anterior:

- a **próxima permutação** mantém o maior começo que pode. Da direita para a esquerda, acha o primeiro item menor que o vizinho da
  direita, troca esse item pelo menor dos maiores depois dele, e inverte o resto. Depois de `0 3 2 1` vem `1 0 2 3`;
- o **próximo grupo** move a última posição que ainda pode andar, e põe as outras logo atrás dela. Entre 5 coisas, `0 3 4` vai para
  `1 2 3`.

### Custo

$\binom nk$ leva $\min(k, n - k)$ produtos e o mesmo número de divisões, sempre em números inteiros: depois de $i$ passos o valor é
$\binom{n-k+i}{i}$. Listar leva pelo menos um passo por coisa, e há $10! = 3{.}628{.}800$ ordens de 10 itens. Por isso as listas são
só para casos pequenos.

## Recorrências

Uma recorrência dá um termo a partir de menores. Uma forma fechada dá o termo sem eles. O trabalho tem seis, cada uma com as duas
coisas:

| Recorrência | O que conta | Regra | Forma fechada |
|---|---|---|---|
| `hanoi` | movimentos para $n$ discos | $T_n = 2T_{n-1} + 1$, $T_0 = 0$ | $2^n - 1$ |
| `pizza` | maior número de pedaços depois de $n$ cortes retos | $P_n = P_{n-1} + n$, $P_0 = 1$ | $\frac{n(n+1)}{2} + 1$ |
| `fibonacci` | maneiras de subir $n - 1$ degraus de um em um ou de dois em dois | $F_n = F_{n-1} + F_{n-2}$, $F_0 = 0$, $F_1 = 1$ | $\frac{\varphi^n - \psi^n}{\sqrt 5}$ |
| `derangements` | maneiras de devolver $n$ chapéus, todos às cabeças erradas | $D_n = (n-1)(D_{n-1} + D_{n-2})$, $D_0 = 1$, $D_1 = 0$ | $\sum_{i=0}^{n} (-1)^i \frac{n!}{i!}$ |
| `catalan` | maneiras de casar $n$ pares de parênteses | $C_n = \sum_{i=0}^{n-1} C_i C_{n-1-i}$, $C_0 = 1$ | $\frac{1}{n+1}\binom{2n}{n}$ |
| `merge` | maior número de comparações do merge sort para $n$ itens | $M_n = M_{\lfloor n/2 \rfloor} + M_{\lceil n/2 \rceil} + n - 1$, $M_0 = M_1 = 0$ | $nL - 2^L + 1$, com $L = \lceil \log_2 n \rceil$ |

Aqui $\varphi = \frac{1 + \sqrt 5}{2}$ e $\psi = \frac{1 - \sqrt 5}{2}$, e a forma fechada de `merge` é para $n \ge 1$.

### Desenrolar

Ponha a regra dentro dela mesma até o padrão aparecer. Nas torres de Hanói, os $n - 1$ discos menores saem, o maior anda, e os
outros voltam para cima dele:

$$
T_n = 2T_{n-1} + 1 = 4T_{n-2} + 2 + 1 = 8T_{n-3} + 4 + 2 + 1 = \dots = 2^n T_0 + 2^{n-1} + \dots + 2 + 1 = 2^n - 1 .
$$

As reticências são um palpite, e uma indução faz dele uma demonstração: $2(2^{n-1} - 1) + 1 = 2^n - 1$.

### Olhar as diferenças

De $n$ para $n + 1$ itens, só uma das metades do merge sort ganha um item, e ela tinha $\lfloor n/2 \rfloor$. Então as diferenças
seguem uma regra mais simples:

$$
M_{n+1} - M_n = \left(M_{\lfloor n/2 \rfloor + 1} - M_{\lfloor n/2 \rfloor}\right) + 1, \qquad M_2 - M_1 = 1 .
$$

Dividir $n$ por dois tira um bit, então $M_{n+1} - M_n$ é o número de bits de $n$, e $M_n$ é o número de bits de
$1, 2, \dots, n - 1$ juntos. Seja $L$ o número de bits de $n - 1$. Para cada $j$ de 1 a $L$, os números com pelo menos $j$ bits são
os de $2^{j-1}$ a $n - 1$, e

$$
M_n = \sum_{j=1}^{L} \left(n - 2^{j-1}\right) = nL - 2^L + 1 .
$$

### Incluir e excluir

Em quantas das $n!$ maneiras todos os chapéus vão para cabeças erradas? Tire de todas as maneiras as que acertam o chapéu 1, e as
que acertam o chapéu 2, e assim por diante. As maneiras que acertam dois chapéus foram tiradas duas vezes, então ponha essas de
volta, e continue. Há $\binom ni$ grupos de $i$ chapéus e $(n - i)!$ ordens para os outros:

$$
D_n = \sum_{i=0}^{n} (-1)^i \binom ni (n-i)! = n! \sum_{i=0}^{n} \frac{(-1)^i}{i!} .
$$

A soma é o começo da série de $1/e$, e o que falta fica abaixo de $\frac{1}{n+1}$ depois do produto por $n!$. Então $D_n$ é o
inteiro mais próximo de $n!/e$ para $n \ge 1$. Das 40.320 ordens de 8 chapéus, 14.833 não têm ninguém com o certo, ou 36,8%, e a
fração é quase a mesma para 80 chapéus. Em ponto flutuante, `round(n! / e)` está certo até $n = 18$ e errado a partir de $n = 19$, e
a soma em números inteiros não tem esse limite.

A regra da tabela olha para o último chapéu, que vai para uma das $n - 1$ outras cabeças. Se o chapéu dessa cabeça vai para a
última, as duas fizeram uma troca, e as outras são um caso com $n - 2$. Se não vai, proíba esse chapéu na última cabeça, como se
fosse o dela, e há um caso com $n - 1$.

### Números de Stirling

Os dois tipos olham para a última de $n$ coisas, como o triângulo de Pascal.

- O **segundo tipo**, $`{n \brace k}`$, conta as maneiras de dividir $n$ coisas em $k$ grupos, nenhum vazio. A última coisa está
  sozinha, ou entra em um dos $k$ grupos das outras: $`{n \brace k} = {n-1 \brace k-1} + k {n-1 \brace k}`$.
- O **primeiro tipo**, $`{n \brack k}`$, conta as maneiras de sentar $n$ pessoas em $k$ mesas redondas, nenhuma vazia. A última
  pessoa abre uma mesa, ou senta à direita de uma das $n - 1$ outras: $`{n \brack k} = {n-1 \brack k-1} + (n - 1) {n-1 \brack k}`$.

Os dois valem 1 para $n = k = 0$, e 0 quando só um dos dois é 0. O segundo tipo tem uma forma fechada. Incluindo e excluindo, as
maneiras de mandar $n$ coisas para $k$ grupos *com nome* sem deixar nenhum vazio são a soma abaixo, e os nomes fazem cada divisão
aparecer $k!$ vezes:

```math
{n \brace k} = \frac{1}{k!} \sum_{j=0}^{k} (-1)^{k-j} \binom kj j^n , \qquad {4 \brace 2} = \frac{0 - 2 \cdot 1 + 16}{2} = 7 .
```

O primeiro tipo não tem nada tão curto para todo $k$. As primeiras colunas são $`{n \brack 1} = (n-1)!`$ e
$`{n \brack 2} = (n-1)!\, H_{n-1}`$, com $H_m = 1 + \frac12 + \dots + \frac1m$, e a linha inteira tem o produto da
[última demonstração](#o-produto-crescente).

O texto sobre [números de Stirling em RISC-V](../../computer-organization/notes/stirling-recursion-and-wide-integers.pt-BR.md) tem
os mesmos triângulos e como eles são calculados em registradores de 32 bits. Cada triângulo que aqueles programas gravaram é igual,
linha por linha, ao que é calculado aqui, até as últimas linhas que cabem em 64 bits: 21 do primeiro tipo e 26 do segundo.

### Um termo sem os anteriores

A regra de Fibonacci diz que $x^2$ pode ser trocado por $x + 1$ em um polinômio cujas potências representam termos. Então $x^n$ vira
$a + bx$, e $F_n = a F_0 + b F_1$. Elevar o polinômio ao quadrado dobra $n$, então cerca de $\log_2 n$ quadrados chegam a $x^n$, com
a mesma [exponenciação por quadrados](modular-arithmetic.pt-BR.md#potências) das potências modulares. `linear_term` faz isso para
qualquer regra $t_n = c_1 t_{n-1} + \dots + c_k t_{n-k}$, e acha $F_{5000}$, de 1.045 dígitos, em 13 quadrados.

### No código

Cada entrada de `RECURRENCES` em [recurrences.py](../discrete-mathematics/discrete/recurrences.py) tem a regra e a forma fechada
como duas funções que não compartilham nada. `golden_power` calcula $\varphi^n$ como $\frac{a + b\sqrt 5}{2}$ com $a$ e $b$
inteiros, então a forma fechada de Fibonacci também é exata.

## Funções geradoras

A **função geradora** de uma sequência é a série que tem os termos dela como coeficientes, $A(x) = a_0 + a_1 x + a_2 x^2 + \dots$.
Ninguém dá um valor a $x$. As potências são os lugares onde os termos estão escritos, e o produto de duas séries soma $a_i b_{n-i}$
no lugar $n$. Uma regra que desloca a sequência vira um produto por $x$, e uma recorrência vira uma equação.

### Exemplo resolvido: Fibonacci

Multiplique $F_n = F_{n-1} + F_{n-2}$ por $x^n$, e some para todo $n \ge 2$:

$$
F(x) - x = x F(x) + x^2 F(x) \quad \Longrightarrow \quad F(x) = \frac{x}{1 - x - x^2} .
$$

A divisão longa de $x$ por $1 - x - x^2$ dá $x + x^2 + 2x^3 + 3x^4 + 5x^5 + \dots$, e cada passo da divisão *é* a recorrência. Para
a forma fechada, $\varphi + \psi = 1$ e $\varphi\psi = -1$, então $1 - x - x^2 = (1 - \varphi x)(1 - \psi x)$. A fração se separa em
duas, e cada uma é uma série geométrica:

```math
\frac{x}{1 - x - x^2} = \frac{1}{\sqrt 5}\left(\frac{1}{1 - \varphi x} - \frac{1}{1 - \psi x}\right) = \sum_{n \ge 0} \frac{\varphi^n - \psi^n}{\sqrt 5}\, x^n .
```

É a fórmula da tabela. Como $\left|\psi^n / \sqrt 5\right| < \frac12$, $F_n$ é o inteiro mais próximo de $\varphi^n/\sqrt 5$.

### O mesmo para as outras

- Hanói: $`\frac{x}{(1-x)(1-2x)} = \frac{1}{1-2x} - \frac{1}{1-x}`$, cujos coeficientes são $2^n - 1$.
- Uma coluna do segundo tipo: a regra vira $S_k(x) = x S_{k-1}(x) + kx S_k(x)$, então

  $`\displaystyle S_k(x) = \frac{x}{1 - kx} S_{k-1}(x) = \frac{x^k}{(1-x)(1-2x)\cdots(1-kx)} .`$

- Catalan: a soma de produtos é um quadrado, $C(x) = 1 + x C(x)^2$. `series.catalan` começa com zeros e aplica o lado direito várias
  vezes. O produto por $x$ faz cada passada acertar mais um coeficiente.

### No código

Em [series.py](../discrete-mathematics/discrete/series.py) uma série é a lista dos seus primeiros coeficientes. `quotient` é a
divisão longa, para um divisor que começa com 1:

```python
for n in range(terms):
    back = sum(below[i] * found[n - i] for i in range(1, min(n, len(below) - 1) + 1))
    found.append((above[n] if n < len(above) else 0) - back)
```

## Demonstrações por indução

Uma afirmação $P(n)$ sobre todo inteiro a partir de $n_0$ tem infinitos casos. A indução demonstra todos com dois fatos:

1. a **base**: $P(n_0)$ é verdadeira;
2. o **passo**: para todo $n \ge n_0$, *se* $P(n)$ é verdadeira, então $P(n + 1)$ é verdadeira.

O passo não diz que $P(n)$ é verdadeira. Diz que a verdade vai de cada caso para o seguinte, e a base é onde ela começa. Um programa
consegue conferir a base e quantos casos tiver tempo de conferir, e nunca chega à palavra *todo*. Por isso cada demonstração abaixo
tem um programa ao lado (`check`), que compara os dois lados para $n$ pequeno. Isso serve para achar um erro na fórmula, e não
demonstra nada sobre o caso seguinte.

### O taco de hóquei

**Afirmação.** Para todo $n \ge 0$ e todo $k$ de 0 a $n$,

$$
\binom kk + \binom{k+1}{k} + \dots + \binom nk = \binom{n+1}{k+1} .
$$

No triângulo de Pascal, a soma desce por uma diagonal, e a resposta está uma linha abaixo e para o lado, como a ponta de um taco.

**Base.** Para $n = 0$ só existe $k = 0$, e $\binom 00 = 1 = \binom 11$.

**Passo.** Suponha que vale para $n$ e todo $k$ até $n$. Para $n + 1$ e $k \le n$, a soma tem um termo a mais. Os outros termos são
$\binom{n+1}{k+1}$ pela hipótese, e a regra de Pascal junta os dois:

$$
\binom{n+1}{k+1} + \binom{n+1}{k} = \binom{n+2}{k+1} .
$$

Para $k = n + 1$ a soma tem só o termo $\binom{n+1}{n+1} = 1$, e $\binom{n+2}{n+2} = 1$. Então vale para $n + 1$ e todo $k$ até
$n + 1$. ∎

Confira com `check hockey-stick`: $\binom 22 + \binom 32 + \binom 42 + \binom 52 = 1 + 3 + 6 + 10 = 20 = \binom 63$.

### A identidade de Cassini

**Afirmação.** Para todo $n \ge 1$, $F_{n-1}F_{n+1} - F_n^2 = (-1)^n$.

**Base.** Para $n = 1$, $F_0 F_2 - F_1^2 = 0 \cdot 1 - 1 = -1$.

**Passo.** Suponha que vale para $n$. Troque $F_{n+2}$ por $F_{n+1} + F_n$, ponha $F_{n+1}$ em evidência, e troque $F_{n+1} - F_n$
por $F_{n-1}$:

$$
F_n F_{n+2} - F_{n+1}^2 = F_n^2 + F_n F_{n+1} - F_{n+1}^2 = F_n^2 - F_{n+1}\left(F_{n+1} - F_n\right) = F_n^2 - F_{n+1}F_{n-1} = -(-1)^n = (-1)^{n+1} .
$$

∎

Confira com `check cassini`: $13 \cdot 34 - 21^2 = 442 - 441 = 1$. A identidade também diz que dois vizinhos da sequência não têm
fator em comum, porque ele dividiria 1.

### O produto crescente

**Afirmação.** Para todo $n \ge 0$, como polinômios em $x$,

```math
x(x+1)(x+2)\cdots(x+n-1) = \sum_{k=0}^{n} {n \brack k} x^k .
```

**Base.** Para $n = 0$ o produto não tem fatores e é 1, e $`{0 \brack 0} = 1`$.

**Passo.** Suponha que vale para $n$. O produto para $n + 1$ tem um fator a mais, $x + n$:

```math
(x + n)\sum_{k=0}^{n} {n \brack k} x^k = \sum_{k=1}^{n+1} {n \brack k-1} x^k + \sum_{k=0}^{n} n {n \brack k} x^k .
```

Para $k$ de 1 a $n$, o coeficiente de $x^k$ é $`{n \brack k-1} + n {n \brack k}`$, a regra de $`{n+1 \brack k}`$. Para $k = n + 1$
ele é $`{n \brack n} = 1 = {n+1 \brack n+1}`$, em que a regra faz cada $`{n \brack n}`$ igual ao anterior, e o primeiro é 1. Para
$k = 0$ ele é $`n {n \brack 0}`$, que é 0: para $n = 0$ por causa do fator, e para os outros porque $`{n \brack 0} = 0`$. E
$`{n+1 \brack 0} = 0`$. ∎

Com $x = 1$, a linha soma $n!$: cada permutação é uma maneira de sentar as pessoas, em que cada uma senta ao lado daquela para quem
é mandada. Confira com `check rising`, que compara os dois lados para $2n + 2$ valores de $x$. Dois polinômios de grau $n$ que
concordam em mais de $n$ valores são o mesmo, então para cada $n$ essa conferência é completa, e ainda assim só para aquele $n$.

### Um palpite falso

Ponha $n$ pontos em um círculo e trace todas as cordas, sem três delas pelo mesmo ponto. Em quantas regiões elas cortam o círculo?
De 1 a 5 pontos: 1, 2, 4, 8, 16. O palpite é $2^{n-1}$, e `check chords` para no sexto caso, com 31.

Trace as cordas uma de cada vez. Cada uma acrescenta uma região, e mais uma por corda que cruza, então as regiões são 1, mais as
cordas, mais os cruzamentos. Uma corda são dois pontos. Um cruzamento são quatro pontos, porque só uma das três maneiras de formar
pares com quatro pontos de um círculo se cruza. Então o número é

$$
R_n = 1 + \binom n2 + \binom n4 = \binom{n-1}{0} + \binom{n-1}{1} + \binom{n-1}{2} + \binom{n-1}{3} + \binom{n-1}{4} ,
$$

em que a regra de Pascal separa os dois coeficientes, para $n \ge 1$. São os cinco primeiros números da linha $n - 1$. Até $n = 5$ a
linha não tem outros, e soma $2^{n-1}$. A partir de $n = 6$ ela tem mais, e o palpite falha.

```mermaid
xychart-beta
    title "Regiões de um círculo: o palpite (em cima) e a verdade (embaixo)"
    x-axis "pontos" 1 --> 8
    y-axis "regiões" 0 --> 130
    line [1, 2, 4, 8, 16, 32, 64, 128]
    line [1, 2, 4, 8, 16, 31, 57, 99]
```

Onde uma indução para o palpite quebraria? No passo: nada faz o ponto $n + 1$ dobrar as regiões. Cinco casos que concordam não
consertam isso.

## Erros comuns

- **Contar uma ordem que não importa.** Uma lista com cada grupo em todas as suas ordens é $k!$ vezes mais longa. Listar um caso com
  3 ou 4 coisas mostra isso.
- **Um passo que precisa de dois casos anteriores.** A regra de Fibonacci volta dois termos, então uma demonstração que usa $P(n)$ e
  $P(n - 1)$ precisa de duas bases. A demonstração de Cassini usa só $P(n)$, e uma basta.
- **Um passo que falha nos primeiros casos.** O passo tem de funcionar da base em diante, sem exceção. Muitas demonstrações falsas
  quebram exatamente ali.
- **Dividir cedo demais.** $\binom nk$ como $n/k \cdot (n-1)/(k-1) \cdots$ sai dos inteiros. Multiplicar primeiro, na ordem de
  `binomial`, sempre dá divisão exata.
- **Acreditar no ponto flutuante.** $\varphi^n/\sqrt 5$ e $n!/e$ só arredondam para o número certo enquanto ele tem menos dígitos do
  que o tipo guarda.
- **Calcular uma recorrência chamando a si mesma.** O
  [texto sobre os números de Stirling](../../computer-organization/notes/stirling-recursion-and-wide-integers.pt-BR.md) conta as
  chamadas repetidas. Guardar os termos, como `follow` faz, calcula cada um deles uma vez.

## Teste seu entendimento

1. De quantas maneiras dá para ordenar as letras de BANANA? (Divisão: $`\frac{6!}{3!\,2!} = 60`$.)
2. Três bolas de sorvete entre 5 sabores, repetidos ou não: quantas taças? Tente `count --way multisets --take 3` com cinco nomes.
   ($\binom 73 = 35$.)
3. Demonstre por indução que $F_1 + F_2 + \dots + F_n = F_{n+2} - 1$ para $n \ge 1$. (Base: $1 = 2 - 1$. Passo: some $F_{n+1}$ aos
   dois lados.)
4. Que sequência tem a função geradora $\frac{1}{(1-x)^2}$? (O produto de $1 + x + x^2 + \dots$ por si mesma: $1, 2, 3, 4, \dots$)
5. Calcule $`{5 \brace 2}`$ das duas maneiras. (Regra: $`{4 \brace 1} + 2 {4 \brace 2} = 1 + 14 = 15`$. Forma fechada:
   $\frac{32 - 2}{2} = 15$.)
6. Quantas regiões 7 pontos fazem? ($1 + 21 + 35 = 57$.)

## Referências

- GRAHAM, R. L.; KNUTH, D. E.; PATASHNIK, O. Matemática concreta: fundamentos para a ciência da computação. 2. ed. LTC, 1995.
  Recorrências, coeficientes binomiais, números de Stirling e funções geradoras, com profundidade.
- ROSEN, K. H. Matemática discreta e suas aplicações. 6. ed. McGraw-Hill, 2009. Contagem, indução, recorrências e funções geradoras,
  com muitos exercícios.
- GERSTING, J. L. Fundamentos matemáticos para a ciência da computação: um tratamento moderno de matemática discreta. 5. ed. LTC, 2004.
  Demonstrações, indução, recorrências e contagem, para a computação.
- KNUTH, D. E. Two notes on notation. The American Mathematical Monthly, 99(5), 403-422, 1992. As chaves e os colchetes dos números
  de Stirling.

Onde e quando cada item foi conferido está nas
[referências de matemática para computação](../../docs/references/mathematics-for-computing.md).
