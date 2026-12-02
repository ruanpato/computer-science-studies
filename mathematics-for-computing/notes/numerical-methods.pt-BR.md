[English](numerical-methods.md) · **Português**

# Métodos numéricos

A maioria das equações, das integrais e das equações diferenciais não tem uma fórmula para a resposta. Um método
numérico dá uma sequência de números que se aproxima dela, e duas perguntas decidem se ele presta: com que
velocidade o erro diminui, e onde ele para de diminuir? Este texto responde às duas para os métodos clássicos,
com a fórmula de cada um ao lado do erro que ele comete na prática.

**Antes de ler:** derivadas, o teorema de Taylor, integrais, matrizes, e que um double guarda cerca de 16
algarismos significativos ([álgebra linear no computador](linear-algebra.pt-BR.md) fala mais de arredondamento).
**Neste repositório:** [métodos numéricos](../numerical-methods/README.pt-BR.md), que implementa tudo o que está
aqui e desenha os gráficos com `run plot`; os métodos diretos para $Ax = b$ estão em
[álgebra linear computacional](../linear-algebra/README.pt-BR.md).

```mermaid
flowchart TD
    Q{O que se pede?} -->|"f(x) = 0"| R{Há um intervalo em que f muda de sinal?}
    R -->|sim, e a segurança importa| B[bisseção]
    R -->|há um ponto perto da raiz| D{A derivada é conhecida?}
    D -->|sim| N[Newton]
    D -->|não| S[secante]
    Q -->|"A x = b"| L{A é grande, esparsa e dominante ou positiva definida?}
    L -->|sim| G[Gauss-Seidel]
    L -->|não| E[LU com pivoteamento]
    Q -->|"uma curva por pontos"| I[forma de Lagrange ou de Newton, nos nós de Chebyshev se der para escolher]
    Q -->|"uma área"| A[Simpson, ou trapézios num período inteiro]
    Q -->|"y' = f(t, y)"| O{O problema é rígido?}
    O -->|não| K[Runge-Kutta, com passo adaptativo]
    O -->|sim| M[um método implícito]
```

## A ordem de convergência, e o piso embaixo dela

Dois tipos de método aparecem abaixo, e "ordem" tem um sentido para cada um.

- **Métodos com um passo $h$** (interpolação, integração, equações diferenciais) têm um erro de cerca de
  $C h^p$. A ordem é $p$: com metade do passo o erro fica $2^p$ vezes menor.
- **Iterações** (raízes, Gauss-Seidel) vão de um erro $e_k$ para $|e_{k+1}| \approx C |e_k|^p$. Com $p = 1$ o
  erro é multiplicado pela **taxa** $C < 1$ a cada vez, o que acrescenta o mesmo número de algarismos por
  iteração. Com $p = 2$ o número de algarismos certos dobra.

As duas podem ser medidas só com os erros. Com o logaritmo, $p$ é uma inclinação:

$$
p \approx \frac{\ln(e_1/e_2)}{\ln(h_1/h_2)} \quad\text{para dois passos,}\qquad
p \approx \frac{\ln(e_{k+1}/e_k)}{\ln(e_k/e_{k-1})} \quad\text{para três iterações.}
$$

O computador arredonda cada operação, com um erro relativo de até cerca de
$\varepsilon = 2^{-52} \approx 2{,}2 \times 10^{-16}$ em precisão dupla. O erro do método diminui com $h$; o do
arredondamento não, e pode até crescer, porque um passo menor quer dizer mais operações:

```math
\text{erro} \approx \underbrace{C h^p}_{\text{método}} + \underbrace{c\,\varepsilon / h^q}_{\text{arredondamento}},
```

com $q = 0$ quando os arredondamentos não se acumulam, como numa soma de números positivos, e $q = 1$ quando
cada um dos $1/h$ passos carrega os arredondamentos dos anteriores. Há um passo melhor que os outros, e além
dele mais trabalho dá uma resposta pior. `run orders` imprime a ordem medida de cada método ao lado da teórica,
e o ponto em que o arredondamento passa a dominar.

## Bisseção

Se $f$ é contínua e $f(a)$ e $f(b)$ têm sinais opostos, $f$ vale zero em algum ponto entre $a$ e $b$. Olhe o
ponto médio, fique com a metade em que o sinal ainda muda, e repita.

### Como funciona

```text
repita:
    m <- a + (b - a) / 2
    se f(m) = 0 ou (b - a) / 2 <= tol: devolva m
    se f(m) tem o sinal de f(a): a <- m
    senão:                       b <- m
```

Depois de $k$ iterações o ponto médio $m_k$ está a no máximo metade de um intervalo que foi dividido ao meio
$k - 1$ vezes:

$$
|m_k - r| \le \frac{b - a}{2^k},
$$

então o número de iterações é conhecido antes de começar: $\lceil \log_2((b - a)/\text{tol}) \rceil$. A ordem é
1 e a taxa é $1/2$, um algarismo a cada $3{,}3$ iterações, seja qual for a $f$.

### Exemplo resolvido: o pato de borracha

Um pato redondo de raio 1, quatro vezes mais leve que a água, afunda até deslocar o próprio peso. Uma calota de
altura $x$ tem volume $\pi x^2 (3 - x)/3$, e um quarto da esfera é $\pi/3$, então

$$
x^2 (3 - x) = 1 \iff f(x) = x^3 - 3x^2 + 1 = 0 .
$$

Com $f(0) = 1$ e $f(1) = -1$ há uma raiz entre eles. Os pontos médios são $0{,}5$ ($f = 0{,}375$, vá para a
direita), $0{,}75$ ($f = -0{,}266$, vá para a esquerda), $0{,}625$ ($f = 0{,}072$, vá para a direita),
$0{,}6875$... e 40 iterações dão 12 algarismos de $x = 1 - 2\cos 80^\circ = 0{,}652703644666139$.

### Quando falha

- **Sem mudança de sinal.** $x^2 + 1$ não tem raiz e $(x - 1)^2$ tem uma sem cruzar o eixo: em $[0, 3]$ as duas
  são positivas nas duas pontas, e a bisseção não as distingue.
- **Uma mudança de sinal sem raiz.** $1/x$ em $[-1, 2]$ muda de sinal num polo, e a bisseção caminha até ele. O
  teorema precisa de uma $f$ contínua. O sintoma é que $|f(m)|$ cresce em vez de diminuir.

### No código

`numerical_methods/roots.py`: `bisection` compara os sinais de $f(a)$ e $f(m)$ em vez de testar se
$f(a) f(m) < 0$, um produto que pode virar zero por underflow, e calcula o ponto médio como `a + (b - a) / 2`.

## O método de Newton

Perto de um ponto $x_k$, $f$ se parece com a sua tangente. O método de Newton toma a raiz da tangente como o
próximo ponto.

### Como funciona

De $f(x_k) + f'(x_k)(x - x_k) = 0$,

$$
x_{k+1} = x_k - \frac{f(x_k)}{f'(x_k)} .
$$

Seja $r$ a raiz e $e_k = x_k - r$. O teorema de Taylor em torno de $x_k$ dá
$0 = f(r) = f(x_k) - e_k f'(x_k) + \tfrac12 e_k^2 f''(\xi)$. Divida por $f'(x_k)$ e use a fórmula de $x_{k+1}$:

```math
e_{k+1} = \frac{f''(\xi)}{2 f'(x_k)} \, e_k^2 .
```

A ordem é 2, desde que $f'(r) \ne 0$ e que o ponto inicial esteja perto o bastante para $e_0$ diminuir.

### Exemplo resolvido

O pato outra vez, a partir de $x_0 = 1$, com $f'(x) = 3x^2 - 6x$:

| $k$ | $x_k$ | erro | algarismos certos |
|---|---|---|---|
| 0 | 1,000000000000000 | $3{,}5 \times 10^{-1}$ | 0 |
| 1 | 0,666666666666667 | $1{,}4 \times 10^{-2}$ | 1 |
| 2 | 0,652777777777778 | $7{,}4 \times 10^{-5}$ | 4 |
| 3 | 0,652703646836132 | $2{,}2 \times 10^{-9}$ | 8 |
| 4 | 0,652703644666139 | $1{,}1 \times 10^{-16}$ | todos |

A constante da fórmula é $|f''(r) / 2f'(r)| = 0{,}395$, e
$0{,}395 \cdot (7{,}41 \times 10^{-5})^2 = 2{,}17 \times 10^{-9}$, o erro de $x_3$.

```mermaid
xychart-beta
    title "A profundidade do pato: log10 do erro"
    x-axis "iteração" [1, 2, 3, 4, 5]
    y-axis "log10 do erro" -17 --> 0
    line [-0.8, -1.0, -1.6, -1.5, -2.5]
    line [-0.8, -1.8, -2.9, -5.1, -8.4]
    line [-1.9, -4.1, -8.7, -16.0, -15.7]
```

De cima para baixo: bisseção, o método da secante e Newton. Um double tem espaço para quatro passos de Newton, o
último dos quais já é arredondamento, então a ordem é medida com números de 600 algarismos: 2,0000.

### Uma raiz dupla

Quando $f'(r) = 0$ também, como em $f(x) = (x - 1)^2 = x^2 - 2x + 1$, o passo é $f/f' = (x - 1)/2$: cada
iteração corta o erro pela metade, ordem 1 com taxa $1/2$, não mais rápido que a bisseção. O arredondamento
também é pior. Perto da raiz $f(x)$ é $(x - 1)^2$, e o computador soma números de tamanho 1 para chegar a ele,
com um erro de cerca de $\varepsilon$; então $f(x)$ não se distingue de 0 quando
$|x - 1| < \sqrt{\varepsilon} \approx 1{,}5 \times 10^{-8}$. A partir de $1{,}9$ o método para depois de 27
iterações com $f(x) = 0$ exatamente e um erro de $5 \times 10^{-9}$. Metade dos algarismos se perde, e nenhum
método que só olhe para $f$ pode trazê-los de volta.

### Quando falha

- **Uma tangente horizontal.** Em $x = 0$ e $x = 2$ o pato tem $f' = 0$, e não há próximo ponto.
- **Um ciclo.** Para $x^3 - 2x + 2$, Newton vai de 0 para 1 e de 1 para 0, para sempre. Pontos iniciais perto de
  0 são puxados para o mesmo ciclo, embora haja uma raiz em $-1{,}7693$.
- **Divergência.** Para $\arctan x$ os passos passam do ponto, e além de $|x_0| = 1{,}3917$ cada um termina mais
  longe que o anterior.

A bisseção é lenta e não falha dessas maneiras; as bibliotecas combinam as duas coisas, com Newton ou a secante
dentro de um intervalo que ainda tem uma mudança de sinal.

### No código

`roots.py`: `newton(f, derivative, x0)` para quando um passo é pequeno, lembra os pontos visitados para
reconhecer um ciclo, e informa cada falha com um erro diferente. `expression.py` aplica as regras de derivação a
uma fórmula digitada no terminal, de modo que `run root "cos(x) - x" --start 1` não precisa da derivada.

## O método da secante

Quando $f'$ não é conhecida, use a inclinação da reta pelos dois últimos pontos:

```math
x_{k+1} = x_k - f(x_k) \, \frac{x_k - x_{k-1}}{f(x_k) - f(x_{k-1})} .
```

Os erros seguem $|e_{k+1}| \approx C |e_k| |e_{k-1}|$. Ponha $|e_{k+1}| = A |e_k|^p$ nisso, e os expoentes têm
que satisfazer $p^2 = p + 1$, então

$$
p = \frac{1 + \sqrt 5}{2} \approx 1{,}618 .
$$

Newton calcula $f$ e $f'$ em cada iteração, o método da secante só $f$: dois passos da secante custam mais ou
menos o mesmo que um de Newton, e têm ordem $p^2 = 2{,}618$. Para $x^2 - 2$ a partir de 1 e 2 os pontos são
$4/3$ e $7/5$, e o erro fica abaixo de $10^{-15}$ depois de seis. Se dois valores são iguais, como os de
$x^2 - 2$ em $-1$ e $1$, a secante é horizontal, e o método para.

## Gauss-Seidel

A eliminação resolve $Ax = b$ em cerca de $\tfrac23 n^3$ operações e preenche os zeros de uma matriz esparsa
pelo caminho. Um método iterativo só multiplica por $A$, melhora uma aproximação, e pode parar cedo.

### Como funciona

Resolva a equação da linha $i$ para $x_i$, com o valor mais novo de todo o resto:

$$
x_i^{(k+1)} = \frac{1}{a_{ii}} \Bigl( b_i - \sum_{j < i} a_{ij} x_j^{(k+1)} - \sum_{j > i} a_{ij} x_j^{(k)} \Bigr),
\qquad i = 1, \dots, n .
$$

Uma passagem pelas linhas é uma *varredura*. Com $A = L + D + U$, a parte estritamente inferior, a diagonal e a
parte estritamente superior, uma varredura é $`(L + D)\, x^{(k+1)} = b - U x^{(k)}`$. A solução satisfaz a mesma
equação, e a diferença das duas diz o que acontece com o erro:

$$
e^{(k+1)} = T e^{(k)}, \qquad T = -(L + D)^{-1} U .
$$

O método converge de qualquer ponto inicial exatamente quando o **raio espectral** $\rho(T)$, o maior
$|\lambda|$ dos autovalores, é menor que 1, e então $\rho(T)$ é a taxa. Calcular $\rho(T)$ custa mais do que
resolver o sistema, então na prática se confere uma de duas condições suficientes:

- $A$ é **estritamente diagonal dominante**: $|a_{ii}| > \sum_{j \ne i} |a_{ij}|$ em toda linha;
- $A$ é **simétrica positiva definida**, o que Cholesky decide.

### Exemplo resolvido

$2x + y = 3$ e $x + 2y = 3$, a partir de $(0, 0)$. A primeira varredura dá $x = 3/2$ e, com esse novo $x$,
$y = (3 - 3/2)/2 = 3/4$; a segunda, $x = (3 - 3/4)/2 = 9/8$ e $y = 15/16$. Aqui

```math
T = -\begin{bmatrix} 2 & 0 \\ 1 & 2 \end{bmatrix}^{-1} \begin{bmatrix} 0 & 1 \\ 0 & 0 \end{bmatrix}
= \begin{bmatrix} 0 & -\tfrac12 \\ 0 & \tfrac14 \end{bmatrix},
```

com autovalores $0$ e $\tfrac14$, e os erros de $y$ são $1, \tfrac14, \tfrac1{16}, \dots$

### Exemplo resolvido: uma fila de lhamas

$n$ lhamas dormem em fila, cada uma tão quente quanto a média das duas vizinhas, com 10 graus do lado de fora de
uma ponta e um forno a 38 na outra. As equações são $-x_{i-1} + 2x_i - x_{i+1} = 0$, a solução é uma reta, e
para esta matriz $\rho(T) = \cos^2(\pi/(n + 1))$. Com $n = 8$ ele é $0{,}8830$ e com $n = 16$ é $0{,}9662$:
quanto mais longa a fila, mais devagar viaja o calor do forno, a cerca de $`0{,}23\,(n + 1)^2`$ varreduras por
algarismo.

```mermaid
xychart-beta
    title "Gauss-Seidel em 16 lhamas: log10 do erro relativo"
    x-axis "varreduras" [0, 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200]
    y-axis "log10 do erro" -16 --> 0
    line [0.0, -1.5, -3.0, -4.5, -6.0, -7.5, -9.0, -10.5, -12.0, -13.5, -14.7, -14.7, -14.7]
```

A inclinação da linha é $100 \log_{10} 0{,}9662 = -1{,}49$ por cem varreduras. Depois de cerca de 980 varreduras
ela fica plana: as correções estão abaixo do arredondamento dos números que corrigem.

### Quando falha

- **Um zero na diagonal**: a fórmula divide por $a_{ii}$. Outra ordem das equações pode ajudar.
- **$\rho(T) \ge 1$.** Para $x + 3y = 5$, $4x + y = 9$ cada varredura multiplica o erro por 12. Com as duas
  equações trocadas de lugar a matriz é dominante, e o mesmo método ganha um algarismo por varredura. Com
  $\rho(T) = 1$, como em $x + y = 2$, $x - y = 1$, ele oscila para sempre entre os mesmos pontos.

Um resíduo $b - Ax$ pequeno não quer dizer um erro pequeno: como na
[eliminação](linear-algebra.pt-BR.md#condicionamento), o erro pode ser $\kappa(A)$ vezes maior.

### No código

`linear_systems.py`: `gauss_seidel` faz as varreduras, `convergence` dá as duas condições e $\rho(T)$, calculado
como o limite de $\lVert T^k \rVert^{1/k}$ elevando ao quadrado repetidas vezes, e `dominant_order` procura uma
ordem das linhas que torne a matriz dominante. A solução direta e Cholesky vêm de `linear_algebra`.

## Interpolação polinomial

Por $n$ pontos com $x_i$ diferentes passa exatamente um polinômio de grau no máximo $n - 1$: a diferença de dois
polinômios desses teria $n$ raízes. As duas formas clássicas escrevem o mesmo polinômio de dois jeitos.

### A forma de Lagrange

Construa, para cada nó, um polinômio que vale 1 nele e 0 nos outros:

```math
\ell_i(t) = \prod_{j \ne i} \frac{t - x_j}{x_i - x_j}, \qquad p(t) = \sum_{i=1}^{n} y_i \, \ell_i(t) .
```

Não há nada a preparar, e cada valor custa $O(n^2)$.

### A forma de Newton

Acrescente um nó por vez, com um termo que é zero em todos os anteriores:

$$
p(t) = c_1 + c_2 (t - x_1) + c_3 (t - x_1)(t - x_2) + \cdots
$$

Os coeficientes são **diferenças divididas**, $c_k = f[x_1, \dots, x_k]$, com $f[x_i] = y_i$ e

$$
f[x_i, \dots, x_j] = \frac{f[x_{i+1}, \dots, x_j] - f[x_i, \dots, x_{j-1}]}{x_j - x_i} .
$$

A tabela custa $O(n^2)$ uma vez, e cada valor $O(n)$, de dentro para fora:
$p = c_1 + (t - x_1)(c_2 + (t - x_2)(c_3 + \cdots))$. Um ponto a mais acrescenta um coeficiente e não mexe nos
outros.

### Exemplo resolvido

Por $(0, 1)$, $(1, 3)$ e $(3, 13)$. Lagrange, em $t = 2$:

```math
\ell = \Bigl( \tfrac{(2-1)(2-3)}{(0-1)(0-3)},\; \tfrac{(2-0)(2-3)}{(1-0)(1-3)},\; \tfrac{(2-0)(2-1)}{(3-0)(3-1)} \Bigr)
= \bigl( -\tfrac13,\, 1,\, \tfrac13 \bigr), \qquad p(2) = -\tfrac13 + 3 + \tfrac{13}{3} = 7 .
```

Newton: as primeiras diferenças são $(3 - 1)/1 = 2$ e $(13 - 3)/2 = 5$, a segunda é $(5 - 2)/3 = 1$, e
$p(t) = 1 + 2t + t(t - 1) = t^2 + t + 1$, que vale 7 em 2.

### O erro, e o fenômeno de Runge

Para uma $f$ suave, em cada $t$ há um $\xi$ no intervalo com

$$
f(t) - p(t) = \frac{f^{(n)}(\xi)}{n!} \prod_{i=1}^{n} (t - x_i) .
$$

Num intervalo de comprimento $h$ o produto é no máximo $h^n$: **a ordem é o número de nós**, como foi medido
para 2, 3, 4 e 5 nós. Essa é a ordem quando o intervalo encolhe. Manter o intervalo e acrescentar nós é outra
história. As derivadas de $f(x) = 1/(1 + 25x^2)$ crescem tão depressa quanto $n!$, e nas pontas de $[-1, 1]$ o
produto é muito maior que no meio quando os nós são igualmente espaçados. O polinômio oscila ali, mais a cada
nó. Os **nós de Chebyshev**

$$
x_i = \cos\Bigl( \frac{2i - 1}{2n} \pi \Bigr), \qquad i = 1, \dots, n,
$$

se amontoam perto das pontas, e fazem o maior valor do produto ser o menor possível.

| nós | 6 | 10 | 14 | 20 | 30 | 60 |
|---|---|---|---|---|---|---|
| maior erro, igualmente espaçados | $0{,}43$ | $0{,}30$ | $1{,}1$ | $8{,}6$ | $330$ | $3{,}1 \times 10^{7}$ |
| maior erro, Chebyshev | $0{,}56$ | $0{,}27$ | $0{,}12$ | $0{,}038$ | $0{,}0052$ | $1{,}3 \times 10^{-5}$ |

### Onde o arredondamento passa a dominar

Para $e^x$ as derivadas não crescem, e os dois tipos de nó funcionam, até o arredondamento. Se os valores $y_i$
têm erros de até $\delta$, o polinômio tem erros de até $\Lambda_n \delta$, com a **constante de Lebesgue**

$$
\Lambda_n = \max_t \sum_{i=1}^{n} |\ell_i(t)| .
$$

Ela cresce como $2^n$ para nós igualmente espaçados ($5889$ para 20 nós, $3{,}4$ milhões para 30) e como
$\tfrac2\pi \ln n$ para os de Chebyshev ($2{,}9$ e $3{,}1$).

```mermaid
xychart-beta
    title "Interpolação de exp em [-1, 1]: log10 do maior erro"
    x-axis "nós" ["2", "6", "10", "14", "20", "30", "40", "50", "60"]
    y-axis "log10 do erro" -16 --> 0
    line [-0.3, -4.0, -8.4, -13.1, -11.7, -9.0, -6.1, -3.4, -0.4]
    line [-0.4, -4.3, -9.2, -14.4, -14.5, -14.6, -14.4, -14.4, -14.3]
```

Em cima, os nós igualmente espaçados: de 14 nós em diante, cada nó acrescenta um arredondamento amplificado, e
em 60 não sobra nada. Embaixo, os nós de Chebyshev, que ficam na precisão de um double.

### Quando falha

Dois nós com o mesmo $x$ zeram um denominador nas duas formas: nenhuma função passa pelos dois pontos se os $y$
forem diferentes. Medidas que repetem um $x$ pedem mínimos quadrados, e não interpolação.

### No código

`interpolation.py`: `lagrange`, `divided_differences`, `newton_polynomial` com o método `add`, `equispaced`,
`chebyshev` e `lebesgue_constant`.

## As regras do trapézio e de Simpson

Corte $[a, b]$ em $n$ painéis de largura $h = (b - a)/n$, troque $f$ por algo fácil de integrar em cada um, e
some.

### Como funciona

Uma reta em cada painel dá a regra do trapézio composta, e uma parábola em cada par de painéis dá a de Simpson,
que precisa de um $n$ par:

$$
T_n = h \Bigl( \frac{f_0}{2} + f_1 + \cdots + f_{n-1} + \frac{f_n}{2} \Bigr), \qquad
S_n = \frac h3 \bigl( f_0 + 4f_1 + 2f_2 + 4f_3 + \cdots + 4f_{n-1} + f_n \bigr) .
$$

A fórmula do erro da interpolação, integrada em cada painel e somada, dá

$$
\int_a^b f - T_n = -\frac{b - a}{12} h^2 f''(\xi), \qquad
\int_a^b f - S_n = -\frac{b - a}{180} h^4 f^{(4)}(\eta) :
$$

ordens 2 e 4. Simpson é exata para cúbicas embora use parábolas, porque o erro de $x^3$ nas duas metades de um
par de painéis se cancela. As duas são parentes: $S_{2n} = (4T_{2n} - T_n)/3$, a combinação em que o $h^2$ das
duas somas de trapézios desaparece.

### Exemplo resolvido

$\int_0^1 e^x dx = e - 1 = 1{,}718281828$:

| painéis | $T_n$ | erro | $S_n$ | erro |
|---|---|---|---|---|
| 2 | 1,753931092 | $3{,}6 \times 10^{-2}$ | 1,718861152 | $5{,}8 \times 10^{-4}$ |
| 4 | 1,727221905 | $8{,}9 \times 10^{-3}$ | 1,718318842 | $3{,}7 \times 10^{-5}$ |
| 8 | 1,720518592 | $2{,}2 \times 10^{-3}$ | 1,718284155 | $2{,}3 \times 10^{-6}$ |

Cada vez que o número de painéis dobra, o primeiro erro fica 4 vezes menor e o segundo 16. Isso também dá uma
estimativa sem conhecer a resposta: o que falta em $S_{2n}$ é cerca de $(S_{2n} - S_n)/15$, aqui
$-2{,}3 \times 10^{-6}$ para $n = 4$.

```mermaid
xychart-beta
    title "A integral de exp em [0, 1]: log10 do erro"
    x-axis "painéis" ["2", "8", "32", "128", "512", "2048", "8192", "32768"]
    y-axis "log10 do erro" -16 --> 0
    line [-1.4, -2.7, -3.9, -5.1, -6.3, -7.5, -8.7, -9.9]
    line [-3.2, -5.6, -7.1, -7.1, -6.8, -7.1, -7.1, -7.1]
    line [-3.2, -5.6, -8.0, -10.4, -12.9, -15.2, -16.0, -16.0]
```

A linha reta é a regra do trapézio em precisão dupla. As outras duas são Simpson, com números de 32 bits
($\varepsilon \approx 1{,}2 \times 10^{-7}$), em que não adianta passar de 16 painéis, e com 64 bits, em que o
limite fica perto de 4096. A soma tem termos positivos e é feita em metades, então os arredondamentos não se
acumulam ($q = 0$) e o piso é plano.

### Quando a ordem não é a prometida

- **$f$ não é suave.** $\sqrt x$ tem inclinação infinita em 0, e as duas regras caem para a ordem $3/2$ em
  $[0, 1]$: o que resta é o erro do primeiro painel. A estimativa por 15 fica então pequena demais; a razão dos
  erros, 2,83 em vez de 16, denuncia isso.
- **$f$ não tem valor num nó.** $1/\sqrt x$ tem integral 2 em $[0, 1]$, e as regras param em $f(0)$.
- **$f$ tem um polo entre os nós.** $1/(x - 1/3)^2$ não tem integral em $[0, 1]$, e com 8 painéis sai um número
  assim mesmo. Dobrar os painéis mostra que ele não se estabiliza.
- **Um período inteiro de uma função suave** é a exceção feliz: o erro do trapézio cai mais depressa que
  qualquer potência de $h$, e doze painéis dão dez algarismos de $\int_0^{2\pi} e^{\cos x} dx$.

### No código

`quadrature.py`: `trapezoid` e `simpson` calculam na precisão dada por `dtype`, e `doubling_estimate` é a
estimativa do erro.

## Euler e Runge-Kutta

Um problema de valor inicial dá um valor de partida e uma inclinação para cada ponto: $y' = f(t, y)$,
$y(t_0) = y_0$. Siga a inclinação por um tempo curto $h$, olhe de novo, e repita.

### Como funciona

Euler usa a inclinação do começo do passo. O método clássico de Runge-Kutta de quarta ordem (RK4) experimenta a
inclinação no começo, duas vezes no meio e no fim, e segue uma média ponderada:

$$
\text{Euler:}\quad y_{k+1} = y_k + h f(t_k, y_k), \qquad
\text{RK4:}\quad y_{k+1} = y_k + \frac h6 (k_1 + 2k_2 + 2k_3 + k_4),
$$

```math
k_1 = f(t_k, y_k),\;
k_2 = f\bigl(t_k + \tfrac h2, y_k + \tfrac h2 k_1\bigr),\;
k_3 = f\bigl(t_k + \tfrac h2, y_k + \tfrac h2 k_2\bigr),\;
k_4 = f(t_k + h, y_k + h k_3) .
```

Euler fica com os dois primeiros termos da série de Taylor $y(t + h) = y + hy' + \tfrac{h^2}{2}y'' + \cdots$,
então um passo tem um erro de $O(h^2)$, e os $1/h$ passos de um intervalo somam $O(h)$: ordem 1. RK4 concorda
com a série até $h^4$: $O(h^5)$ num passo e ordem 4 no fim. Quando $f$ não depende de $y$, RK4 é a regra de
Simpson.

### Exemplo resolvido: um boato entre capivaras

Uma capivara em vinte conhece um boato, e ele se espalha quando uma que conhece encontra uma que não conhece:
$y' = 2y(1 - y)$, $y(0) = 0{,}05$, cuja solução é $y = 1/(1 + 19e^{-2t})$. Dois passos de Euler com $h = 0{,}5$:

$$
y_1 = 0{,}05 + 0{,}5 \cdot 2 \cdot 0{,}05 \cdot 0{,}95 = 0{,}0975, \qquad
y_2 = 0{,}0975 + 0{,}5 \cdot 2 \cdot 0{,}0975 \cdot 0{,}9025 = 0{,}1855 .
$$

Os valores certos são $0{,}1252$ e $0{,}2800$. Dois passos de RK4 dão $0{,}1249$ e $0{,}2791$, com quatro vezes
mais cálculos de $f$. Euler com oito passos, o mesmo custo, só chega a $0{,}2475$.

```mermaid
xychart-beta
    title "O boato até t = 4: log10 do maior erro"
    x-axis "passos" ["4", "8", "16", "32", "64", "128", "256", "512", "1024", "2048", "4096"]
    y-axis "log10 do erro" -14 --> 0
    line [-0.5, -0.7, -1.0, -1.3, -1.6, -1.9, -2.2, -2.0, -1.6, -1.2, -0.9]
    line [-0.5, -0.7, -1.0, -1.3, -1.6, -1.9, -2.2, -2.5, -2.8, -3.1, -3.4]
    line [-1.6, -2.9, -4.0, -5.1, -6.2, -7.0, -6.8, -6.9, -6.5, -6.4, -6.0]
    line [-1.6, -2.9, -4.0, -5.1, -6.3, -7.5, -8.7, -9.9, -11.1, -12.3, -13.5]
```

De cima para baixo na ponta direita: Euler com 16 bits, Euler com 64, RK4 com 32 e RK4 com 64. Aqui os
arredondamentos de cada passo ficam na solução ($q = 1$), então depois do melhor passo o erro volta a subir. O
melhor $h$ equilibra $h^p$ com $\varepsilon/h$, o que dá $h \approx \varepsilon^{1/(p+1)}$:

| método | $\varepsilon$ | $\varepsilon^{1/(p+1)}$ | melhor passo encontrado |
|---|---|---|---|
| Euler, 16 bits | $9{,}8 \times 10^{-4}$ | $0{,}031$ | $4/256 = 0{,}016$ |
| RK4, 32 bits | $1{,}2 \times 10^{-7}$ | $0{,}041$ | $4/128 = 0{,}031$ |
| RK4, 64 bits | $2{,}2 \times 10^{-16}$ | $0{,}00074$ | $4/8192 = 0{,}00049$ |

### Problemas rígidos: um passo longo demais

Um termostato nervoso corrige a temperatura cinquenta vezes mais depressa do que o dia muda:
$y' = -50(y - \cos t) - \sin t$, $y(0) = 1$, cuja solução é simplesmente $y = \cos t$. Para seguir um cosseno de
$0$ a $2$, dez ou vinte passos deveriam bastar. Mas tome um erro $\delta$ em $y$. A equação o multiplica por
$e^{-50h}$ num passo, o que o faz sumir; Euler o multiplica por

$$
R(z) = 1 + z, \quad z = -50h, \qquad\text{e RK4 por}\qquad R(z) = 1 + z + \frac{z^2}{2} + \frac{z^3}{6} + \frac{z^4}{24} .
$$

Se $|R(z)| > 1$ o erro cresce a cada passo. Para Euler isso acontece quando $50h > 2$, e para RK4 quando
$50h > 2{,}7853$, a raiz de $R(-x) = 1$ que o trabalho acha por bisseção.

| passos | $50h$ | maior erro, Euler | maior erro, RK4 |
|---|---|---|---|
| 30 | 3,333 | $7{,}3 \times 10^{7}$ | $2{,}4 \times 10^{7}$ |
| 37 | 2,703 | $1{,}9 \times 10^{5}$ | $3{,}7 \times 10^{-3}$ |
| 45 | 2,222 | $3{,}7$ | $3{,}9 \times 10^{-4}$ |
| 51 | 1,961 | $7{,}7 \times 10^{-4}$ | $1{,}8 \times 10^{-4}$ |

Um problema é **rígido** quando o passo é limitado pela estabilidade e não pela precisão, como aqui. Os métodos
deste texto são explícitos, e todos têm um limite assim. Os métodos implícitos põem $y_{k+1}$ dentro de $f$ e
resolvem uma equação em cada passo, e os feitos para problemas rígidos não têm esse limite.

### A descida do gradiente é Euler

Minimize uma função $J$ seguindo a inclinação dela morro abaixo: $z' = -\nabla J(z)$. Um passo de Euler nessa
equação é

$$
z_{k+1} = z_k - h \nabla J(z_k),
$$

a descida do gradiente com a **taxa de aprendizado** $h$. Quando $J$ é a perda de uma regressão linear, a
Hessiana $H$ é constante, um erro na direção de um autovetor de $H$ com autovalor $\lambda$ é multiplicado por
$1 - h\lambda$, e o limite de estabilidade é $h < 2/L$, com $L$ o maior autovalor. É o mesmo 2 do termostato, e
uma regressão com variáveis de escalas muito diferentes é um problema rígido.
[Regressão linear de três jeitos](../../self-study/notes/linear-regression.pt-BR.md#o-passo-e-o-número-de-condição)
continua daqui: o passo $1/L$, o número de condição e a escala das variáveis. `run stiff` mostra os dois casos,
e um teste confere que Euler daqui e a descida do gradiente de lá passam pelas mesmas perdas, passo a passo.

O método de Newton também é parente dela. Num mínimo $J' = 0$, e Newton em $J'$ é $x - J'(x)/J''(x)$: uma
descida cujo passo é o inverso da curvatura. Numa função quadrática ele chega em um passo.

### A escolha do passo

O método adaptativo calcula duas respostas, de ordens 5 e 4, com as mesmas sete inclinações, com os coeficientes
de Dormand e Prince. A diferença $E$ entre elas estima o erro do passo. Se $E$ está dentro da tolerância, o
passo é aceito; em qualquer caso, como $E \propto h^5$, o próximo passo é

```math
h_{\text{novo}} = 0{,}9 \, h \, \Bigl( \frac{\text{tolerância}}{E} \Bigr)^{1/5},
```

no máximo cinco vezes mais longo ou mais curto. O boato leva 21 passos para uma tolerância relativa de
$10^{-6}$, de $0{,}005$ a $0{,}3$ de comprimento. No termostato os passos ficam sozinhos perto do limite de
estabilidade, porque um mais longo aparece como erro.

### Quando falha

- **Um passo além do limite de estabilidade** dá oscilações que crescem, e depois um overflow.
- **Uma solução sem limite.** $y' = y^2$, $y(0) = 1$ é $1/(1 - t)$. Um passo fixo atravessa $t = 1$ sem
  perceber, e o adaptativo encurta os passos até parar ali.
- **Um invariante que não é mantido.** Um cuco numa mola mantém $x^2 + v^2$ constante, e Euler o multiplica por
  $1 + h^2$ em cada passo: o cuco balança cada vez mais.

### No código

`ode.py`: `euler`, `rk4` e `adaptive` aceitam um número ou um vetor, então um sistema de equações não precisa de
nada especial; `amplification` é $R(z)$.

## Erros comuns

- **Usar o menor passo possível.** Além do melhor passo, o arredondamento ganha, e o tempo também foi perdido.
- **Acreditar na ordem do livro sem medi-la.** Corte o passo pela metade e olhe a razão dos erros. Uma razão
  errada quer dizer um defeito no programa, uma função que não é suave, ou arredondamento.
- **Parar Newton porque $f(x)$ é pequeno.** Numa raiz dupla $f$ é zero em todos os algarismos com metade dos
  algarismos de $x$ errados.
- **Acrescentar nós para consertar um polinômio que oscila.** Escolha nós de Chebyshev, ou use pedaços de grau
  baixo.
- **Culpar a precisão quando uma solução explode.** Tente primeiro um passo um pouco menor: no limite de
  estabilidade, um passo a mais em cinquenta muda tudo.
- **Iterar num sistema denso pequeno.** LU leva menos tempo que algumas centenas de varreduras, e não precisa de
  condições sobre $A$.

## Confira o que aprendeu

1. Quantas bisseções dão um erro de $10^{-9}$ num intervalo de comprimento 4?
2. Newton tem erros $10^{-2}$ e depois $10^{-5}$ em duas iterações. De que tamanho será, mais ou menos, o
   próximo?
3. Rode `solve examples/stubborn-goats.txt`, e depois troque as duas linhas numa cópia do arquivo. Calcule os
   dois raios espectrais à mão.
4. Com $x = u^2$, a integral de $\sqrt x$ em $[0, 1]$ vira a de $2u^2$. Rode `integrate "sqrt(x)" 0 1` e
   `integrate "2*x**2" 0 1`. Por que Simpson é exata na segunda?
5. Rode `ode "-100*(y - cos(t))" --to 1 --steps 40`. Que erros você espera para 40, 80 e 160 passos, antes de
   lê-los?
6. Com números de 16 bits, qual é o melhor passo de RK4 no boato, por $\varepsilon^{1/(p+1)}$? Confira com
   `studies.ode_curve`.

## Referências

- SÜLI, E.; MAYERS, D. F. An Introduction to Numerical Analysis. Cambridge University Press, 2003. Todos os
  métodos deste texto, com as demonstrações das ordens.
- RUGGIERO, M. A. G.; LOPES, V. L. R. Cálculo numérico: aspectos teóricos e computacionais. 2. ed. Makron Books,
  1996. Um livro-texto em português, com muitos exemplos resolvidos.
- FRANCO, N. M. B. Cálculo numérico. Prentice Hall, 2007. Um livro-texto em português, com aplicações.
- BARROSO, L. C. et al. Cálculo numérico (com aplicações). 2. ed. Harbra, 1987. Um livro-texto em português, com
  os métodos em forma de algoritmos.
- GOLUB, G. H.; VAN LOAN, C. F. Matrix Computations. 4. ed. Johns Hopkins University Press, 2013. Capítulo 11:
  Gauss-Seidel e os métodos iterativos que vieram depois.
- TREFETHEN, L. N. Approximation Theory and Approximation Practice. SIAM, 2013. Interpolação em pontos de
  Chebyshev, o fenômeno de Runge e as constantes de Lebesgue.
- BERRUT, J.-P.; TREFETHEN, L. N. Barycentric Lagrange Interpolation. SIAM Review, 46(3), 501–517, 2004. Um
  jeito de escrever a forma de Lagrange que custa tão pouco quanto a de Newton.
- HAIRER, E.; NØRSETT, S. P.; WANNER, G. Solving Ordinary Differential Equations I: Nonstiff Problems. 2. ed.
  Springer, 1993. Métodos de Runge-Kutta, as condições de ordem e o controle do passo.
- HAIRER, E.; WANNER, G. Solving Ordinary Differential Equations II: Stiff and Differential-Algebraic Problems.
  2. ed. Springer, 1996. Estabilidade e métodos implícitos.
- DORMAND, J. R.; PRINCE, P. J. A family of embedded Runge-Kutta formulae. Journal of Computational and Applied
  Mathematics, 6(1), 19–26, 1980. Os coeficientes do método adaptativo.
- HIGHAM, N. J. Accuracy and Stability of Numerical Algorithms. 2. ed. SIAM, 2002. Erros de arredondamento, e
  como as somas os acumulam.

Onde e quando cada referência foi conferida está nas
[referências de matemática para computação](../../docs/references/mathematics-for-computing.md).
