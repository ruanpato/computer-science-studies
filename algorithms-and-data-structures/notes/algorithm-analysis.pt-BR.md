[English](algorithm-analysis.md) · **Português**

# Análise de algoritmos

Quanto tempo um programa leva em uma entrada mil vezes maior? A análise responde sem rodá-lo: conta os passos como uma
função do tamanho $n$ da entrada e guarda como essa função cresce. Este texto explica a notação do crescimento, as
recorrências dos programas que chamam a si mesmos e o custo de uma sequência inteira de operações. Cada previsão é
comparada depois com as comparações que as ordenações deste repositório fizeram.

**Antes de ler:** somatórios, logaritmos e demonstrações por indução, e
[Ordenação e busca](sorting-and-searching.pt-BR.md), que explica o merge sort, o quick sort e a busca binária. **Neste
repositório:** [análise de algoritmos](../algorithm-analysis/README.pt-BR.md), que calcula cada número deste texto e
desenha os gráficos dele; e a [bancada de ordenação](../data-structures/sorting-bench/README.pt-BR.md), que mediu as
ordenações.

Neste texto, $\lg n$ é o logaritmo na base 2, $\ln n$ o natural, $\lfloor x \rfloor$ e $\lceil x \rceil$ arredondam
para baixo e para cima, e $H_n = 1 + \frac{1}{2} + \cdots + \frac{1}{n}$, que é $\ln n + 0{,}577$ e mais um pouco.

## Contar os passos

O tempo de um programa depende da máquina, do compilador e do que mais estiver rodando. O número de vezes que ele faz
alguma coisa não depende. Por isso o primeiro passo é escolher uma operação que represente as outras e contá-la. Numa
ordenação, é a comparação de dois itens.

A contagem depende do tamanho da entrada e também da própria entrada:

| Caso | O que ele conta | Ordenação por inserção |
|---|---|---|
| Melhor | o mínimo de passos de uma entrada de tamanho $n$ | $n - 1$, quando os itens já estão em ordem |
| Pior | o máximo | $\frac{n(n-1)}{2}$, quando estão na ordem inversa |
| Médio | a média sobre todas as entradas de tamanho $n$, aqui todas as ordens com a mesma chance | $\frac{n(n-1)}{4} + n - H_n$ |

A média sai de um item por vez. O item que tem outros $i$ já ordenados antes dele é comparado com cada um dos maiores,
$\frac{i}{2}$ em média, e com mais um, que o faz parar, a não ser que ele seja o menor dos $i + 1$, o que tem chance
de $\frac{1}{i+1}$:

$$
\sum_{i=1}^{n-1} \left( \frac{i}{2} + 1 - \frac{1}{i+1} \right) = \frac{n(n-1)}{4} + n - H_n .
$$

Para 16.384 itens isso dá 67.121.142, e uma entrada embaralhada da bancada levou 66.831.193, 0,43% a menos. As
entradas ordenada e invertida levaram exatamente $n - 1$ e $\frac{n(n-1)}{2}$.

## Crescimento: O, Ômega e Theta

A fórmula acima tem três termos, e para 16.384 itens o primeiro sozinho é 99,98% dela. A constante na frente dele muda
com a operação que foi contada, e com a máquina quando vira tempo. O que sobra é que o dobro dos itens leva quatro
vezes mais passos. A notação diz exatamente isso.

### As definições

Sejam $f$ e $g$ funções de $n$ que são positivas de algum ponto em diante.

```math
\begin{aligned}
f(n) = O(g(n)) &\iff \exists \, c > 0, \; n_0 : \quad f(n) \le c \, g(n) \quad \text{para todo } n \ge n_0 \cr
f(n) = \Omega(g(n)) &\iff \exists \, c > 0, \; n_0 : \quad f(n) \ge c \, g(n) \quad \text{para todo } n \ge n_0 \cr
f(n) = \Theta(g(n)) &\iff f(n) = O(g(n)) \text{ e } f(n) = \Omega(g(n))
\end{aligned}
```

Em palavras: de algum tamanho em diante, $f$ fica abaixo de um múltiplo de $g$, acima de um, ou entre dois. O sinal de
igual é um costume, e quer dizer "é uma das funções que". $O$ é um teto, $\Omega$ é um piso, e $\Theta$ é os dois, e é
o que diz o crescimento.

Nenhum dos três é sinônimo de pior, melhor ou caso médio. Cada caso é uma função de $n$ e tem o próprio teto e o
próprio piso. O pior caso da ordenação por inserção é $\Theta(n^2)$, e o melhor é $\Theta(n)$. Sobre todas as entradas
de uma vez, é certo dizer que ela leva $O(n^2)$ e $\Omega(n)$ comparações, e nenhum $\Theta$ serve.

### Casos resolvidos

**$3n^2 + 10n + 5 = \Theta(n^2)$.** O piso é imediato: ela é pelo menos $3n^2$ a partir de $n_0 = 1$. Para o teto,
tome $c = 4$. Então $3n^2 + 10n + 5 \le 4n^2$ pede $10n + 5 \le n^2$, que é falso em $n = 10$, onde os dois lados são
105 e 100, e verdadeiro a partir de $n_0 = 11$, onde são 115 e 121. Qualquer $c > 3$ serve, com outro $n_0$.

**$\frac{n(n-1)}{2} = \Theta(n^2)$.** Ela é no máximo $\frac{1}{2} n^2$. E é pelo menos $\frac{1}{4} n^2$ quando
$n - 1 \ge \frac{n}{2}$, a partir de $n_0 = 2$.

**$n \lg n$ não é $O(n)$.** Suponha que $n \lg n \le c n$ a partir de algum $n_0$. Então $\lg n \le c$, que é falso
para todo $n > 2^c$. Nenhuma constante basta, e é só isso que a demonstração precisa dizer.

**$\lg^2 n = O(\sqrt{n})$, mas não cedo.** Com $n = 2^k$, as duas são $k^2$ e $2^{k/2}$. Em $n = 16$ o quadrado do
logaritmo é 16, e a raiz é 4. Elas se encontram em $n = 65536$, onde as duas são 256, e só dali em diante a raiz é
maior. Qualquer potência de $n$ acaba acima de qualquer potência de $\lg n$, e o $n_0$ pode estar longe.

**A base de um logaritmo não importa.** $\log_b n = \frac{\lg n}{\lg b}$, então duas bases diferem por uma constante.
É por isso que se escreve $\Theta(\log n)$ sem base.

### Quanto cada uma cresce

| $n$ | $\lg n$ | $n \lg n$ | $n^2$ | $2^n$ |
|---|---|---|---|---|
| 16 | 4 | 64 | 256 | 65.536 |
| 1.024 | 10 | 10.240 | 1.048.576 | um número de 309 algarismos |
| 1.048.576 | 20 | 20.971.520 | cerca de $1{,}1 \times 10^{12}$ | um número de 315.653 algarismos |

Em eixos que são os dois logarítmicos, uma potência $n^k$ é uma reta de inclinação $k$. De baixo para cima, as linhas
são $\lg n$, $n$, $n \lg n$ e $n^2$:

```mermaid
xychart-beta
    title "lg do número de passos"
    x-axis "lg n" [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    y-axis "lg dos passos" 0 --> 20
    line [0, 1, 1.58, 2, 2.32, 2.58, 2.81, 3, 3.17, 3.32]
    line [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    line [1, 3, 4.58, 6, 7.32, 8.58, 9.81, 11, 12.17, 13.32]
    line [2, 4, 6, 8, 10, 12, 14, 16, 18, 20]
```

A linha de $2^n$ não cabe: em $\lg n = 10$ ela estaria na altura 1024.

### Achar o crescimento de uma medida

No outro sentido, que crescimento umas medidas seguem? Para cada candidata $g$, escolha a constante $c$ que faz
$c g(n)$ passar mais perto dos pontos, e fique com a candidata que passa mais perto. Com os pontos $(n_i, y_i)$ e a
distância em logaritmos, para um fator pesar o mesmo em 256 itens e em um milhão, a melhor constante é uma média:

$$
\ln c = \frac{1}{m} \sum_{i=1}^{m} \ln \frac{y_i}{g(n_i)} .
$$

O `run fit` faz isso com nove candidatas. O desvio é a distância típica entre um ponto e a curva:

| Itens aleatórios | Comparações: melhor ajuste | Desvio | Tempo: melhor ajuste | Desvio |
|---|---|---|---|---|
| Inserção | $0{,}250 n^2$ | 1,9% | $n^2$ | 6,3% |
| Inserção binária | $0{,}871 n \lg n$ | 2,7% | $n^2$ | 8,8% |
| Merge sort | $0{,}903 n \lg n$ | 3,1% | $n \lg n$ | 16,6% |
| Quick sort | $1{,}154 n \lg n$ | 8,8% | $n \lg n$ | 16,4% |
| Heap sort | $1{,}759 n \lg n$ | 4,2% | $n \lg n$ | 16,4% |
| Inserção da lista | $0{,}748 n^2$ | 0,7% | $n^2 \lg n$ | 28,5% |

As comparações dão o crescimento certo nas 36 séries da bancada. Os tempos mostram duas coisas que as contagens não
mostram. A inserção binária economiza comparações e ainda move $\Theta(n^2)$ itens, então o tempo dela é quadrático: a
operação contada tem de ser a que pesa. E o tempo da ordenação da lista se ajusta a $n^2 \lg n$, embora o programa não
tenha nenhum logaritmo: o ajuste achou uma curva que se dobra como o tempo, o que a
[bancada de ordenação](../data-structures/sorting-bench/README.pt-BR.md#como-ler-os-gráficos) explica pela memória. Um
ajuste descreve os tamanhos que foram medidos, e não garante nada sobre os outros.

## Recorrências

Um programa que chama a si mesmo tem um custo que se escreve com ele mesmo. Contando comparações, para $n$ itens:

| Algoritmo | Recorrência | Solução |
|---|---|---|
| Merge sort, pior caso | $M(n) = M(\lfloor n/2 \rfloor) + M(\lceil n/2 \rceil) + n - 1$, com $M(1) = 0$ | $n \lceil \lg n \rceil - 2^{\lceil \lg n \rceil} + 1 = \Theta(n \log n)$ |
| Busca binária, pior caso | $S(n) = S(\lfloor n/2 \rfloor) + 1$, com $S(0) = 0$ | $\lfloor \lg n \rfloor + 1 = \Theta(\log n)$ |
| Quick sort, pior caso | $Q(n) = Q(n - 1) + n - 1$, com $Q(0) = Q(1) = 0$ | $\frac{n(n-1)}{2} = \Theta(n^2)$ |
| Quick sort, média | $A(n) = n - 1 + \frac{2}{n} \sum_{i=0}^{n-1} A(i)$, com $A(0) = 0$ | $2(n + 1)H_n - 4n = \Theta(n \log n)$ |

A intercalação de $n$ itens faz no máximo $n - 1$ comparações, porque o último item vai para o lugar sem nenhuma. A
busca binária é a da inserção binária, que procura o lugar de um item novo entre $n$: ela compara uma vez e continua
em um de dois lados, de $\lfloor n/2 \rfloor$ e de $\lceil n/2 \rceil - 1$ itens. O quick sort compara o pivô com os
outros $n - 1$. Na média, o pivô é o menor item, o segundo e assim por diante com a mesma chance, então os dois lados
têm $i$ e $n - 1 - i$ itens, e cada tamanho aparece duas vezes na soma.

As próximas três seções as resolvem de três maneiras.

## A árvore de recursão

### Como funciona

1. Desenhe as chamadas como uma árvore, e ponha em cada nó o que aquela chamada faz sozinha, sem as chamadas que ela faz.
2. Some cada nível.
3. Some os níveis.

### Exemplo: merge sort

O pior caso de 8 itens. Em cada nó, o número de itens e as comparações da intercalação dele:

```mermaid
flowchart TB
    a["8 itens: 7"] --> b["4 itens: 3"] & c["4 itens: 3"]
    b --> d["2 itens: 1"] & e["2 itens: 1"]
    c --> f["2 itens: 1"] & g["2 itens: 1"]
    d --> h["1: 0"] & i["1: 0"]
    e --> j["1: 0"] & k["1: 0"]
    f --> l["1: 0"] & m["1: 0"]
    g --> q["1: 0"] & p["1: 0"]
```

Os níveis custam 7, 6, 4 e 0, o que dá 17. Para $n = 2^k$, o nível $j$ tem $2^j$ chamadas de $\frac{n}{2^j}$ itens e custa
$2^j \left( \frac{n}{2^j} - 1 \right) = n - 2^j$, então

$$
M(n) = \sum_{j=0}^{k-1} (n - 2^j) = n k - (2^k - 1) = n \lg n - n + 1,
$$

e $8 \cdot 3 - 8 + 1 = 17$. No melhor caso, como em itens ordenados, uma metade acaba antes, e uma intercalação faz
$\frac{n}{2}$ comparações. Aí cada um dos $k$ níveis custa $\frac{n}{2}$, e o total é $\frac{n}{2} \lg n$, 12 para 8
itens.

### Exemplo: busca binária

Uma busca faz uma chamada só, então a árvore dela é um caminho. No pior caso, entre 8 itens:

```mermaid
flowchart LR
    a["8 itens: 1"] --> b["4 itens: 1"] --> c["2 itens: 1"] --> d["1 item: 1"] --> e["0 itens: 0"]
```

Cada nível custa 1, e o tamanho cai pela metade até ser 0, o que leva $\lfloor \lg n \rfloor + 1$ níveis: 4 comparações.

### Exemplo: quick sort

Quando um lado está sempre vazio, a árvore também é um caminho, mas perde um item por vez. Para 5 itens que já estão
em ordem:

```mermaid
flowchart LR
    a["5 itens: 4"] --> b["4 itens: 3"] --> c["3 itens: 2"] --> d["2 itens: 1"] --> e["1 item: 0"]
```

Ela custa $4 + 3 + 2 + 1 = 10$, e em geral $\frac{n(n-1)}{2}$.

E se o pivô for ruim, mas nem tanto, com um quarto dos itens sempre de um lado? As chamadas são então de tamanhos
diferentes, $T(n) = T(\frac{n}{4}) + T(\frac{3n}{4}) + n$:

```mermaid
flowchart TB
    a["n"] --> b["n/4"] & c["3n/4"]
    b --> d["n/16"] & e["3n/16"]
    c --> f["3n/16"] & g["9n/16"]
```

Cada um desses níveis ainda soma $n$. O ramo mais curto acaba no nível $\log_4 n$, e até ali os níveis estão inteiros.
O mais longo acaba em $\log_{4/3} n$, e nenhum nível custa mais do que $n$. Então

$$
n \log_4 n \le T(n) \le n \log_{4/3} n + O(n),
$$

e os dois lados são $\Theta(n \log n)$. Uma fração constante de cada lado basta, seja qual for a fração. O $T(n)$
calculado é $1{,}24 n \lg n$ para 1.048.576 itens.

## Substituição

### Como funciona

1. Arrisque a solução, por exemplo a partir da árvore ou de uma tabela de valores pequenos.
2. Prove-a por indução: ponha o palpite no lugar das chamadas recursivas e chegue ao palpite para $n$.

### Exemplo: merge sort

O palpite é $M(n) = n \lg n - n + 1$ para as potências de dois. Ele vale para $n = 1$, onde os dois lados são 0. Se
vale para $\frac{n}{2}$, então

```math
\begin{aligned}
M(n) &= 2 \left( \frac{n}{2} \lg \frac{n}{2} - \frac{n}{2} + 1 \right) + n - 1 \cr
     &= n (\lg n - 1) - n + 2 + n - 1 = n \lg n - n + 1 .
\end{aligned}
```

Um palpite errado falha na indução. Tente $M(n) \le c n$: as chamadas dão $2 \cdot c \frac{n}{2} + n - 1 = cn + n - 1$,
que não é no máximo $c n$ para nenhum $c$. Dá vontade de dizer que $cn + n - 1$ também é $O(n)$, e é, mas a indução
tem de chegar ao mesmo $c$ de que partiu. Senão a constante cresce a cada nível, e há $\lg n$ deles.

### Exemplo: busca binária

O palpite é $S(n) = \lfloor \lg n \rfloor + 1$, e ele vale para $n = 1$, onde $S(1) = S(0) + 1 = 1$. Dividir ao meio e
arredondar para baixo tira 1 do logaritmo arredondado,
$\lfloor \lg \lfloor n/2 \rfloor \rfloor = \lfloor \lg n \rfloor - 1$, então

$$
S(n) = S(\lfloor n/2 \rfloor) + 1 = \lfloor \lg n \rfloor - 1 + 1 + 1 = \lfloor \lg n \rfloor + 1 .
$$

### Exemplo: quick sort

No pior caso, o palpite $\frac{n(n-1)}{2}$ dá $\frac{(n-1)(n-2)}{2} + n - 1 = \frac{(n-1)(n-2+2)}{2}$, que é o palpite
de novo.

Para a média, o palpite é $A(n) \le 2 n \ln n$. Ele vale para $n = 1$, e a soma da recorrência fica abaixo de uma
integral, porque $x \ln x$ é crescente:

```math
\sum_{i=1}^{n-1} i \ln i \le \int_1^n x \ln x \, dx = \frac{n^2}{2} \ln n - \frac{n^2}{4} + \frac{1}{4} .
```

Então

$$
A(n) \le n - 1 + \frac{2}{n} \cdot 2 \left( \frac{n^2}{2} \ln n - \frac{n^2}{4} + \frac{1}{4} \right)
     = 2 n \ln n - 1 + \frac{1}{n} \le 2 n \ln n .
$$

Como $2 \ln n = 1{,}386 \lg n$, o quick sort faz, para $n$ grande e em média, no máximo 39% mais comparações do que
$n \lg n$.

### A média exata do quick sort

A soma pode ser eliminada. Multiplique a recorrência por $n$, escreva-a também para $n - 1$, e subtraia:

$$
n A(n) - (n - 1) A(n - 1) = 2 A(n - 1) + 2(n - 1) .
$$

Divida por $n(n + 1)$, e os dois lados da recorrência ficam com a mesma forma, a um passo um do outro:

$$
\frac{A(n)}{n + 1} = \frac{A(n - 1)}{n} + \frac{2(n - 1)}{n(n + 1)}
= \frac{A(n - 1)}{n} + \frac{4}{n + 1} - \frac{2}{n} .
$$

Somar os passos de 1 a $n$ dá $\frac{A(n)}{n+1} = 4 (H_{n+1} - 1) - 2 H_n = 2 H_n + \frac{4}{n+1} - 4$, e assim

$$
A(n) = 2(n + 1) H_n - 4n \approx 1{,}386 n \lg n - 2{,}846 n .
$$

## O teorema mestre

### Como funciona

Muitas recorrências são $T(n) = a T(\frac{n}{b}) + f(n)$, com $a \ge 1$ chamadas de tamanho $\frac{n}{b}$, $b > 1$. Na
árvore delas, o nível $j$ tem $a^j$ chamadas, e o último tem $a^{\log_b n} = n^{\log_b a}$ folhas. O teorema compara a
raiz, que custa $f(n)$, com as folhas:

| Caso | Condição | Onde está o custo | Solução |
|---|---|---|---|
| 1 | $f(n) = O(n^{\log_b a - \varepsilon})$ para algum $\varepsilon > 0$ | nas folhas | $T(n) = \Theta(n^{\log_b a})$ |
| 2 | $f(n) = \Theta(n^{\log_b a})$ | o mesmo em cada nível | $T(n) = \Theta(n^{\log_b a} \log n)$ |
| 3 | $f(n) = \Omega(n^{\log_b a + \varepsilon})$ para algum $\varepsilon > 0$, e $a f(\frac{n}{b}) \le c f(n)$ para algum $c < 1$ e $n$ grande | na raiz | $T(n) = \Theta(f(n))$ |

Com $f(n) = n^k$, o nível $j$ custa $a^j \left( \frac{n}{b^j} \right)^k = n^k \left( \frac{a}{b^k} \right)^j$. É uma
soma geométrica, e os três casos são a razão dela: acima de 1 o último termo decide, em 1 todos os termos são iguais,
e abaixo de 1 o primeiro decide. Arredondar $\frac{n}{b}$ para cima ou para baixo não muda a resposta.

### Exemplo

| Recorrência | $n^{\log_b a}$ | Caso | Solução |
|---|---|---|---|
| Merge sort: $2 T(\frac{n}{2}) + n$ | $n$ | 2 | $\Theta(n \log n)$ |
| Busca binária: $T(\frac{n}{2}) + 1$ | $n^0 = 1$ | 2 | $\Theta(\log n)$ |
| Quick sort com o pivô sempre no meio: $2 T(\frac{n}{2}) + n$ | $n$ | 2 | $\Theta(n \log n)$ |
| Construir um heap com dois menores e uma raiz que desce: $2 T(\frac{n}{2}) + \lg n$ | $n$ | 1 | $\Theta(n)$ |
| Três chamadas em metades: $3 T(\frac{n}{2}) + n$ | $n^{1{,}585}$ | 1 | $\Theta(n^{1{,}585})$ |
| Duas chamadas em metades e trabalho quadrático: $2 T(\frac{n}{2}) + n^2$ | $n$ | 3 | $\Theta(n^2)$ |

A quarta linha é a razão de a [construção de um heap](queues-and-heaps.pt-BR.md) ser linear. Na quinta,
$\log_2 3 = 1{,}585$.

### Onde ele não se aplica

**As chamadas não têm um tamanho em comum.** O pior caso do quick sort é $Q(n - 1) + n - 1$, em que o tamanho cai por
uma subtração, e a média dele é uma soma sobre todos os tamanhos. A divisão em $\frac{n}{4}$ e $\frac{3n}{4}$ tem dois
tamanhos. O teorema não diz nada sobre os três, e a árvore, a substituição e a subtração acima os resolvem.

**A raiz e as folhas estão perto, e não são iguais.** Tome $T(n) = 2 T(\frac{n}{2}) + n \lg n$ com $T(1) = 1$. As
folhas são $n$, e $n \lg n$ é maior, mas não por uma potência de $n$: $\frac{n \lg n}{n} = \lg n$ fica abaixo de
$n^\varepsilon$ para todo $\varepsilon > 0$. O caso 2 falha porque $f$ é maior, e o caso 3 porque não é maior o
bastante. A árvore responde. Para $n = 2^k$, o nível $j$ tem $2^j$ chamadas de tamanho $2^{k-j}$, e custa $n (k - j)$:

$$
T(n) = n + \sum_{j=0}^{k-1} n (k - j) = n + n \frac{k(k+1)}{2} = \Theta(n \log^2 n) .
$$

Do outro lado, $T(n) = 2 T(\frac{n}{2}) + \frac{n}{\lg n}$ tem níveis que custam $\frac{n}{k - j}$. A soma é
$n + n H_k = \Theta(n \log \log n)$, que não é o que o caso 1 nem o caso 2 dariam.

| $n$ | $2^5$ | $2^{10}$ | $2^{20}$ | $2^{40}$ |
|---|---|---|---|---|
| $2 T(\frac{n}{2}) + n \lg n$, dividida por $n \lg n$ | 3,200 | 5,600 | 10,550 | 20,525 |
| a mesma, dividida por $n \lg^2 n$ | 0,640 | 0,560 | 0,527 | 0,513 |

A primeira linha cresce sem fim, então $n \lg n$ não é a resposta. A segunda se assenta em $\frac{1}{2}$.

### No código

O `run master A B K P` resolve $A T(\frac{n}{B}) + n^K \lg^P n$: imprime o caso, o custo de cada nível e a razão
acima. O `master.py` decide o caso, e os testes comparam cada resposta com a recorrência calculada até $2^{80}$.

## As previsões ao lado das medidas

A [bancada de ordenação](../data-structures/sorting-bench/README.pt-BR.md) contou as comparações de cada ordenação em
tamanhos que dobram de 256 a 1.048.576. Nos gráficos abaixo, as barras são o que ela contou, e as linhas são as
fórmulas deste texto. Os números estão divididos por $n$, o que transforma $n \lg n$ em uma reta em $\lg n$ e mostra
uma diferença que o tamanho dos números esconderia.

### Merge sort

As barras são a entrada aleatória. A linha sobre elas é a média, e a de baixo é o melhor caso, $\frac{\lg n}{2}$:

```mermaid
xychart-beta
    title "Merge sort: comparações por item"
    x-axis "lg n" [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]
    y-axis "comparações / n" 0 --> 20
    bar [6.79, 7.74, 8.77, 9.73, 10.75, 11.74, 12.74, 13.73, 14.73, 15.74, 16.74, 17.73, 18.74]
    line [6.74, 7.74, 8.74, 9.74, 10.74, 11.74, 12.74, 13.74, 14.74, 15.74, 16.74, 17.74, 18.74]
    line [4, 4.5, 5, 5.5, 6, 6.5, 7, 7.5, 8, 8.5, 9, 9.5, 10]
```

A média tem uma recorrência própria. Quando uma metade de $p$ itens se junta a uma de $q$, todos em ordem aleatória,
os itens que sobram no fim, que não precisam de comparação, são $\frac{p}{q+1} + \frac{q}{p+1}$ em média: um item da
primeira metade sobra quando é maior do que os $q$ da outra, uma chance de $\frac{1}{q+1}$, e o mesmo no outro
sentido. Então $M_a(n) = 2 M_a(\frac{n}{2}) + n - \frac{2n}{n+2}$ para uma potência de dois, que é cerca de
$n \lg n - 1{,}26 n$, entre o pior caso e o melhor e perto do pior. Para 1.048.576 itens ela dá 19.645.598
comparações, e a bancada contou 19.645.476. Em itens ordenados e em invertidos ela contou exatamente
$\frac{n}{2} \lg n$ em todos os tamanhos, 10.485.760 no último.

### Busca binária

A inserção binária faz uma busca para cada item novo. O que ela leva para $2n$ itens e não para $n$ são $n$ buscas,
entre $n$ e $2n - 1$ itens, e dividir por $n$ dá uma delas. As barras são a entrada aleatória, e as linhas são o pior
caso, $\lfloor \lg n \rfloor + 1$, e o melhor, $\lfloor \lg (n + 1) \rfloor$, em que o lugar está sempre no lado
menor:

```mermaid
xychart-beta
    title "Busca binária entre n e 2n - 1 itens: comparações por busca"
    x-axis "lg n" [8, 9, 10, 11, 12, 13]
    y-axis "comparações" 0 --> 15
    bar [8.67, 9.55, 10.65, 11.61, 12.62, 13.6]
    line [9, 10, 11, 12, 13, 14]
    line [8, 9, 10, 11, 12, 13]
```

O dobro dos itens custa uma comparação a mais. Em itens invertidos, todo lugar está na ponta do lado maior, e a
ordenação leva o pior caso de todas as buscas dela,
$\sum_{i=1}^{n-1} (\lfloor \lg i \rfloor + 1) = n \lceil \lg n \rceil - 2^{\lceil \lg n \rceil} + 1$. É a mesma
fórmula do pior caso do merge sort, e a bancada a contou até a última comparação: 212.993 para 16.384 itens.

### Quick sort

As barras são a entrada aleatória, e a linha é a média:

```mermaid
xychart-beta
    title "Quick sort: comparações por item"
    x-axis "lg n" [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]
    y-axis "comparações / n" 0 --> 28
    bar [8.14, 8.86, 10.39, 12.11, 13.76, 15.32, 16.49, 18.81, 18.3, 20.2, 23, 24.04, 25.67]
    line [8.3, 9.66, 11.03, 12.41, 13.79, 15.18, 16.56, 17.95, 19.34, 20.72, 22.11, 23.49, 24.88]
```

As barras não ficam em cima da linha como as do merge sort. Uma média não diz nada sobre o quanto uma entrada pode se
afastar dela, e para isso existe o desvio padrão, que aqui é perto de $0{,}65 n$ comparações. Ele também tem uma
fórmula exata,

$$
\sigma^2(n) = 7n^2 - 4(n+1)^2 \sum_{i=1}^{n} \frac{1}{i^2} - 2(n+1)H_n + 13n,
$$

que o `recurrences.py` confere com a recorrência da média dos quadrados. As 13 entradas aleatórias da bancada estão
entre 1,61 desvio abaixo da média e 1,38 acima. O desvio cresce como $n$ e a média como $n \log n$, então para
entradas grandes quase toda ordem leva perto da média.

Em itens ordenados, o pivô é sempre o maior. Com o logaritmo das comparações, as barras e a linha sobre elas são
$\frac{n(n-1)}{2}$, e a linha de baixo é a média dos mesmos tamanhos:

```mermaid
xychart-beta
    title "Quick sort em itens ordenados: lg das comparações"
    x-axis "lg n" [8, 9, 10, 11, 12, 13, 14]
    y-axis "lg das comparações" 0 --> 28
    bar [14.99, 17, 19, 21, 23, 25, 27]
    line [14.99, 17, 19, 21, 23, 25, 27]
    line [11.05, 12.27, 13.46, 14.63, 15.79, 16.92, 18.05]
```

As inclinações são 2 e um pouco mais de 1. Para 16.384 itens, são 134.209.536 comparações onde a entrada aleatória
levou 270.173.

## Análise amortizada

Algumas operações são baratas quase sempre, e caras de vez em quando. O pior caso de uma operação, vezes o número de
operações, é então um teto muito acima da verdade. A **análise amortizada** acha quanto uma sequência inteira custa no
pior caso, e divide. Não há sorte nela: não é uma média sobre entradas.

### Como funciona

Um **vetor dinâmico** é um vetor que cresce. Ele tem uma capacidade, e quando está cheio a próxima inserção no fim faz
um vetor com o dobro da capacidade e copia tudo para ele:

```text
acrescenta(vetor, item):
    se vetor.tamanho = vetor.capacidade:
        muda os itens para um vetor de max(1, 2 * vetor.capacidade) lugares
    põe o item no primeiro lugar livre; vetor.tamanho = vetor.tamanho + 1
```

Conte um para cada item escrito, novo ou copiado. Um acréscimo custa 1, ou 1 mais o tamanho quando tem de copiar:

| Acréscimo | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| Capacidade depois dele | 1 | 2 | 4 | 4 | 8 | 8 | 8 | 8 | 16 |
| Custo | 1 | 2 | 3 | 1 | 5 | 1 | 1 | 1 | 9 |
| Total | 1 | 3 | 6 | 7 | 12 | 13 | 14 | 15 | 24 |

O pior de $n$ acréscimos custa $n$, e isso daria $O(n^2)$ para todos. Os três métodos abaixo dão $3n$.

### O método agregado

Some tudo. Os $n$ itens novos são $n$ escritas, e as cópias acontecem quando o tamanho é 1, 2, 4, 8 e assim por
diante, abaixo de $n$:

$$
n + \sum_{j=0}^{\lceil \lg n \rceil - 1} 2^j = n + 2^{\lceil \lg n \rceil} - 1 < n + 2n = 3n .
$$

Então um acréscimo custa menos de 3, amortizado. Para 9 acréscimos são $9 + 16 - 1 = 24$, como na tabela.

### O método contábil

Cobre um preço fixo por operação, guarde o que ela não gasta, e mostre que a poupança nunca acaba. Cada acréscimo paga
3: 1 para escrever o item, 1 para a primeira vez que ele for copiado, e 1 para copiar um item que já foi copiado e não
tem mais nada. Quando o vetor de capacidade $2m$ enche, os últimos $m$ itens têm 2 guardados cada um, que são os $2m$
que a próxima cópia custa.

A poupança depois de $n$ acréscimos é $3n - (n + 2^{\lceil \lg n \rceil} - 1) = 2n - 2^{\lceil \lg n \rceil} + 1$.
Como $2^{\lceil \lg n \rceil} < 2n$, ela é sempre positiva. Com um preço de 2 não seria: depois de 3 acréscimos os
pagamentos são 6 e os custos são 6, e depois de 5 são 10 e 12.

### O método do potencial

Dê a cada estado da estrutura um número, o **potencial** $\Phi$ dele, como se a poupança estivesse guardada ali. O
custo amortizado de uma operação é o custo dela mais a mudança do potencial:

$$
\hat{c}_i = c_i + \Phi_i - \Phi_{i-1}, \qquad \sum_{i=1}^{n} \hat{c}_i = \sum_{i=1}^{n} c_i + \Phi_n - \Phi_0 .
$$

Se $\Phi_n \ge \Phi_0$, os custos amortizados são um teto para os reais. O trabalho está em escolher $\Phi$. Aqui o
vetor deve ter $\Phi$ igual ao tamanho quando está cheio, para pagar a cópia, e quase nada depois dela:

$$
\Phi = 2 \cdot \text{tamanho} - \text{capacidade} .
$$

- **Um acréscimo sem cópia** custa 1, e o tamanho cresce 1: $\hat{c} = 1 + 2 = 3$.
- **Um acréscimo que copia $m$ itens** custa $m + 1$. Antes dele, o tamanho e a capacidade são $m$, e $\Phi = m$.
  Depois dele, são $m + 1$ e $2m$, e $\Phi = 2$: $\hat{c} = m + 1 + 2 - m = 3$.

O primeiro acréscimo custa 1 e leva $\Phi$ de 0 a 1, então dá 2. No gráfico, as barras são o custo de cada acréscimo,
e a linha é o potencial depois dele. Cada barra alta está onde a linha cai, e a queda paga por ela:

```mermaid
xychart-beta
    title "33 acréscimos: custo e potencial"
    x-axis "acréscimo" [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33]
    y-axis "escritas" 0 --> 34
    bar [1, 2, 3, 1, 5, 1, 1, 1, 9, 1, 1, 1, 1, 1, 1, 1, 17, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 33]
    line [1, 2, 2, 4, 2, 4, 6, 8, 2, 4, 6, 8, 10, 12, 14, 16, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 2]
```

### Por que tem de multiplicar

Um vetor que cresce $s$ lugares por vez, em vez de dobrar, copia $s$, $2s$, $3s$ e assim por diante. As cópias de
$n$ acréscimos são cerca de $\frac{n^2}{2s}$, e cada acréscimo custa $\Theta(n)$, amortizado. Escritas por acréscimo,
até o $n$-ésimo:

| $n$ | 17 | 65 | 257 | 1.025 | 4.097 |
|---|---|---|---|---|---|
| O dobro da capacidade | 2,82 | 2,95 | 2,99 | 3,00 | 3,00 |
| 16 lugares a mais | 1,94 | 3,46 | 9,47 | 33,47 | 129,47 |

Qualquer fator $g > 1$ serve: as cópias são uma soma geométrica, e um acréscimo custa no máximo cerca de
$1 + \frac{g}{g-1}$, que é 3 para $g = 2$, 4 para $g = 1{,}5$ e 6 para $g = 1{,}25$. Um fator menor copia mais e deixa
menos lugares vazios.

### Tirar itens

Para devolver memória, o vetor também tem de encolher, e a regra óbvia está errada. Se ele cai para a metade assim que
está meio cheio, está cheio de novo logo depois, então o próximo acréscimo copia tudo, e a próxima retirada copia tudo
outra vez. Em uma sequência que alterna as duas nesse ponto, cada operação custa cerca do tamanho.

Cair para a metade só quando sobra **um quarto** deixa o vetor meio cheio depois de qualquer das duas cópias, e longe
dos dois limites. O potencial é então

```math
\Phi = \begin{cases}
2 \cdot \text{tamanho} - \text{capacidade} & \text{quando o vetor está pelo menos meio cheio} \cr
\frac{1}{2} \, \text{capacidade} - \text{tamanho} & \text{quando está menos do que meio cheio,}
\end{cases}
```

que é 0 quando o vetor está meio cheio, e tanto quanto a próxima cópia precisa quando está cheio ou com um quarto. Um
acréscimo custa no máximo 3 e uma retirada no máximo 2, amortizados, em qualquer ordem.

### No código

O `DynamicArray`, em `amortized.py`, muda os itens de verdade e devolve o que cada operação escreveu. O `run array 33`
imprime a tabela dos três métodos, com `--step` ou `--factor` para as outras regras. O
[heap](../data-structures/heap/README.pt-BR.md) deste repositório também dobra o vetor dele.

## Erros comuns

- **Ler $O$ como "cresce como".** Uma ordenação que leva $\Theta(n \log n)$ também é $O(n^2)$ e $O(2^n)$. Use $\Theta$
  quando souber os dois lados.
- **Usar $\Omega$ para o melhor caso e $O$ para o pior.** Eles são limites de uma função, e qualquer dos casos é uma
  função.
- **Escolher só pelo crescimento.** O crescimento decide de algum tamanho em diante. Antes dele decidem as constantes,
  e $\lg^2 n$ é maior do que $\sqrt{n}$ até 65.536.
- **Mudar a constante no meio de uma indução.** Chegar a $cn + n$ e chamar isso de $O(n)$ faz qualquer custo parecer
  linear.
- **Usar o teorema mestre quando $f$ é maior por um logaritmo.** Olhe a razão $\frac{f(n)}{n^{\log_b a}}$: se ela não
  é uma constante e não está a pelo menos uma potência de $n$ de uma, o teorema não diz nada.
- **Misturar amortizado e médio.** A média do quick sort pode falhar em uma entrada azarada. As 3 escritas por
  acréscimo valem para toda sequência, e não para cada acréscimo dela.
- **Contar uma operação que não pesa.** A inserção binária faz $\Theta(n \log n)$ comparações e é quadrática.

## Teste-se

1. Ache um $c$ e um $n_0$ que provem $n^2 + 100 n = O(n^2)$. Existe um $n_0$ para $c = 1$?
2. Quantas comparações o merge sort faz no pior caso de 5 itens? Use a recorrência, e depois a fórmula com
   $\lceil \lg n \rceil$.
3. Resolva $T(n) = 4 T(\frac{n}{2}) + n$ e $T(n) = 4 T(\frac{n}{2}) + n^2$ com o teorema mestre, e confira com
   `run master 4 2 1` e `run master 4 2 2`.
4. Por que o teorema mestre não resolve $T(n) = T(n - 1) + 1$? Qual é a solução?
5. Um vetor triplica a capacidade quando está cheio. Quanto custa um acréscimo, amortizado? Compare com
   `run array 1000 --factor 3`.
6. Um ajuste do tempo de um programa dá $n^{1{,}5}$ com um desvio de 42%, e $n^2$ com 45%. O que se pode dizer do
   crescimento dele?

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. A notação, as três maneiras de resolver uma recorrência, uma demonstração do teorema mestre, e a análise amortizada com uma tabela que cresce e encolhe.
- DASGUPTA, S.; PAPADIMITRIOU, C.; VAZIRANI, U. Algoritmos. 1. ed. McGraw-Hill Brasil, 2009. Divisão e conquista, e o teorema mestre para $f(n) = n^k$ como uma soma geométrica.
- GREENE, D. H.; KNUTH, D. E. Mathematics for the analysis of algorithms. 3. ed. Birkhäuser, 2007. Recorrências e somas que o teorema mestre não alcança, para quem quer ir além.
- KNUTH, D. E. Big Omicron and big Omega and big Theta. ACM SIGACT News, 8(2), 1976. As definições dos três símbolos como são usadas aqui.
- BENTLEY, J. L.; HAKEN, D.; SAXE, J. B. A general method for solving divide-and-conquer recurrences. ACM SIGACT News, 12(3), 1980. O teorema mestre é adaptado do método deste artigo.
- AKRA, M.; BAZZI, L. On the solution of linear recurrence equations. Computational Optimization and Applications, 10(2), 1998. Recorrências cujas chamadas têm tamanhos diferentes, como a divisão em um quarto e três quartos.
- SEDGEWICK, R. Implementing quicksort programs. Communications of the ACM, 21(10), 1978. O quick sort na prática, com a análise dele.
- TARJAN, R. E. Amortized computational complexity. SIAM Journal on Algebraic Discrete Methods, 6(2), 1985. A análise amortizada, com a contabilidade e o potencial.

O ISBN de cada livro e o DOI de cada artigo estão nas
[referências da área](../../docs/references/algorithms-and-data-structures.md).
