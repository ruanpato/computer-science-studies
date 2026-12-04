[English](support-vector-machines.md) · **Português**

# Máquinas de vetores de suporte e kernels

Duas classes e uma reta entre elas: muitas retas servem, e uma máquina de vetores de suporte escolhe a que tem a
estrada vazia mais larga em volta. Essa escolha é um problema convexo que tem um gêmeo, o dual, e os dois juntos
provam a própria resposta. O gêmeo só precisa dos produtos entre as amostras, e trocar esse produto por outro, um
kernel, entorta a estrada sem mexer no algoritmo. Este texto deduz os dois problemas, duas maneiras de resolvê-los, e
o truque do kernel.

**Antes de ler:** retas como $w^\top x + b = 0$, gradientes, e a regressão logística como a vizinha que usa outra
perda (veja [Regressão logística e Naive Bayes](logistic-regression-and-naive-bayes.pt-BR.md)).
**Neste repositório:**
[máquinas de vetores de suporte do zero](../machine-learning/support-vector-machines/README.pt-BR.md), de onde vem
cada exemplo abaixo. A [competição Titanic](../../machine-learning/titanic-competition/README.pt-BR.md) usa a do
scikit-learn.

## A estrada mais larga

A Vila Sossego quer uma estrada entre os gansos da Dona Zulmira e os tomates do Seu Anselmo. Ponha a classe da amostra
$i$ como $`y_i \in \{-1, 1\}`$, ganso ou tomate, e deixe o modelo ser

```math
f(x) = w^\top x + b, \qquad \text{resposta} = \text{sinal de } f(x) .
```

A reta $f(x) = 0$ é o meio da estrada. Uma reta não muda quando $w$ e $b$ são multiplicados pelo mesmo número, então a
escala está livre, e nós a fixamos pedindo que as amostras mais próximas tenham $|f(x)| = 1$. As beiras da estrada são
então as retas $f(x) = -1$ e $f(x) = 1$. Ir de $x$ a $`x + t\,w / \lVert w \rVert`$ muda $f$ em
$`t \lVert w \rVert`$, então cada beira está à distância

```math
\frac{1}{\lVert w \rVert} \quad \text{do meio, e a estrada tem} \quad \frac{2}{\lVert w \rVert} \quad \text{de largura.}
```

A estrada mais larga é a que tem o menor $w$ que ainda mantém todos longe dela:

```math
\min_{w, b} \ \tfrac12 \lVert w \rVert^2 \qquad \text{com} \quad y_i\, (w^\top x_i + b) \ge 1 \ \text{para todo } i .
```

### Quando não dá para manter todos longe

Depois de uma noite de vento os gansos e os tomates se misturam, e nenhuma reta cumpre tudo aquilo. Deixe cada amostra
quebrar a sua condição em $\xi_i \ge 0$, por um preço $C$ a unidade:

```math
\min_{w, b, \xi} \ \tfrac12 \lVert w \rVert^2 + C \sum_{i=1}^n \xi_i \qquad \text{com} \quad
y_i\, (w^\top x_i + b) \ge 1 - \xi_i, \quad \xi_i \ge 0 .
```

Para $w$ e $b$ dados, o $\xi_i$ mais barato é $\max(0, 1 - y_i f(x_i))$, a **perda hinge** da amostra. Então o
problema é igual a um sem condições, o **primal**:

```math
P(w, b) = \tfrac12 \lVert w \rVert^2 + C \sum_{i=1}^n \max\bigl(0,\ 1 - y_i\, (w^\top x_i + b)\bigr) .
```

Uma penalidade ao quadrado mais uma perda: o esqueleto da regressão logística, com outra perda. A diferença é a parte
plana. De $y_i f(x_i) = 1$ em diante, uma amostra não custa nada e não puxa nada. As que ainda puxam, ou que estão
exatamente na sua beira e a seguram, são os **vetores de suporte**.

### Exemplo

Seis estacas, em metros. Gansos em $(2, 0)$, $(0, 2)$ e $(1, 0)$; tomates em $(3, 3)$, $(4, 3)$ e $(3, 5)$. Os gansos
mais próximos estão na reta $x + y = 2$ e o tomate mais próximo na reta $x + y = 6$. Tente a estrada entre essas duas
retas: o meio é $x + y = 4$, e a escala que dá $-1$ e $1$ nas beiras é

```math
w = \bigl(\tfrac12, \tfrac12\bigr), \qquad b = -2, \qquad f(x, y) = \tfrac12 x + \tfrac12 y - 2 .
```

| Amostra | Classe | $f$ | $y_i f(x_i)$ | Onde |
|---|---|---:|---:|---|
| $(2, 0)$ e $(0, 2)$ | ganso | $-1$ | $1$ | na beira |
| $(1, 0)$ | ganso | $-3/2$ | $3/2$ | além dela |
| $(3, 3)$ | tomate | $1$ | $1$ | na beira |
| $(4, 3)$ | tomate | $3/2$ | $3/2$ | além dela |
| $(3, 5)$ | tomate | $2$ | $2$ | além dela |

Não há ninguém na estrada, então $P = \tfrac12 \lVert w \rVert^2 = \tfrac14$, e a estrada tem
$`2 / \lVert w \rVert = 2 \sqrt2 \approx 2{,}83`$ m de largura. Existe uma mais larga? O desenho diz que não. O dual
vai provar.

### O que o C faz

Um $C$ pequeno torna barato deixar amostras na estrada, então a estrada é larga, e muitas amostras opinam. Um $C$
grande encarece cada uma delas, e a estrada se estreita até obedecer só às poucas em volta da reta. Nas 120 amostras
da manhã depois do vento (`run knobs`), com 4.000 novas tiradas da mesma receita:

| $C$ | Vetores de suporte | $1 / \lVert w \rVert$, em metros | Acerta nas suas amostras | Acerta nas novas |
|---:|---:|---:|---:|---:|
| 0,001 | 63 | 6,24 | 0,933 | 0,914 |
| 0,01 | 35 | 2,85 | 0,967 | 0,925 |
| 0,1 | 22 | 1,45 | 0,975 | 0,923 |
| 1 | 16 | 0,96 | 0,967 | 0,926 |
| 10 | 16 | 0,88 | 0,975 | 0,922 |

## Descendo a hinge

### Uma inclinação onde não há nenhuma

$P$ é convexa, e tem uma quina onde quer que uma amostra tenha $y_i f(x_i) = 1$. Numa quina não há gradiente. Há
**subgradientes**: qualquer vetor $g$ com $P(v) \ge P(u) + g^\top (v - u)$ para todo $v$, a inclinação de um plano que
toca a função em $u$ e nunca passa por cima dela. Para a hinge como função da margem $m = y f(x)$, a inclinação é $-1$
para $m < 1$, $0$ para $m > 1$, e qualquer coisa entre as duas em $m = 1$. Então, com uma parcela $s_i$ de 0 a 1 que
vale 1 aquém da beira e 0 além dela,

```math
\partial_w P \ni w - C \sum_i s_i\, y_i\, x_i, \qquad \partial_b P \ni - C \sum_i s_i\, y_i .
```

Em palavras: $w$ encolhe sozinho, e cada amostra que está na estrada ou do lado errado o puxa com a força $C$.

### Como funciona

```text
w = 0
para t = 1, 2, 3, ...
    b = o intercepto que minimiza as perdas hinge, com este w
    s = quanto cada amostra puxa ali: 1 aquém da sua beira, 0 além, uma parcela em cima dela
    v = C * soma de s_i y_i x_i
    w = (1 - 2/(t + 1)) w + 2/(t + 1) v
```

Dois detalhes fazem isso funcionar bem.

**O intercepto não é percorrido, é resolvido.** Com $w$ fixo, as perdas são uma função convexa de um só número $b$,
feita de pedaços retos com uma quina em $b_i = y_i - w^\top x_i$ para cada amostra. Ordene as quinas e pegue aquela em
que a inclinação muda de sinal. As amostras nessa quina puxam com a parcela que faz $\sum_i s_i y_i = 0$. O que sobra,
$\min_b P(w, b)$, é uma função só de $w$.

**O passo vem da curvatura.** Essa função contém $`\tfrac12 \lVert w \rVert^2`$, então se curva para cima pelo menos
tanto quanto uma parábola de curvatura 1. Para funções assim o passo $2 / (t + 1)$ dá um erro que cai como $1/t$. Um
passo constante ficaria pulando de um lado para o outro de uma quina.

### Custo

Cada passo custa $O(nd)$ pelos produtos e $O(n \log n)$ pelo intercepto, e não precisa de nenhuma matriz $n \times n$.
O preço é o $1/t$: cada algarismo novo custa dez vezes mais passos. Na manhã depois do vento (`run race`), a distância
até o melhor valor, como parcela dele, é no máximo

| Passos | 1 | 10 | 100 | 1.000 | 10.000 |
|---|---:|---:|---:|---:|---:|
| gap / valor | 5,97 | 5,97 | 1,49 | 0,038 | 0,00043 |

Como ele pode dizer "no máximo" sem conhecer o melhor valor? Esse número é o **gap de dualidade**, que vem a seguir.

### No código

[linear.py](../machine-learning/support-vector-machines/svm/linear.py) é o laço, e `best_intercept` e `subgradient`
estão em [objective.py](../machine-learning/support-vector-machines/svm/objective.py). Um teste compara o subgradiente
com diferenças finitas em 200 retas nas quais nenhuma amostra está perto da sua quina, e confere a própria definição
numa reta em que três amostras estão sobre ela.

## O dual

### Dedução

Volte ao problema com $\xi$, e cobre por cada condição quebrada em vez de proibi-la. Com um multiplicador
$\alpha_i \ge 0$ para $y_i f(x_i) \ge 1 - \xi_i$ e $\mu_i \ge 0$ para $\xi_i \ge 0$, a **lagrangiana** é

```math
L(w, b, \xi, \alpha, \mu) = \tfrac12 \lVert w \rVert^2 + C \sum_i \xi_i
- \sum_i \alpha_i \bigl( y_i\, (w^\top x_i + b) - 1 + \xi_i \bigr) - \sum_i \mu_i\, \xi_i .
```

Num ponto que respeita as condições, as duas últimas somas subtraem algo que não é negativo, então ali
$L \le \tfrac12 \lVert w \rVert^2 + C \sum_i \xi_i$, para quaisquer multiplicadores. Logo, o mínimo de $L$ sobre
**todos** os $w$, $b$ e $\xi$ está abaixo do valor de cada ponto permitido. Para achar esse mínimo, iguale as
derivadas a zero:

```math
\begin{aligned}
\frac{\partial L}{\partial w} = 0 &\ \Rightarrow\ w = \sum_i \alpha_i\, y_i\, x_i \cr
\frac{\partial L}{\partial b} = 0 &\ \Rightarrow\ \sum_i \alpha_i\, y_i = 0 \cr
\frac{\partial L}{\partial \xi_i} = 0 &\ \Rightarrow\ \alpha_i + \mu_i = C, \ \text{então} \ 0 \le \alpha_i \le C .
\end{aligned}
```

Se a segunda ou a terceira falha, $L$ é linear em $b$ ou em $\xi_i$ com uma inclinação, o seu mínimo é $-\infty$, e o
limite não diz nada. Onde elas valem, os termos com $b$ e $\xi$ somem, e a primeira posta no resto deixa

```math
D(\alpha) = \sum_i \alpha_i - \tfrac12 \sum_i \sum_j \alpha_i\, \alpha_j\, y_i\, y_j\, x_i^\top x_j,
\qquad 0 \le \alpha_i \le C, \quad \sum_i \alpha_i\, y_i = 0 .
```

Maximizar $D$ dá o melhor desses limites inferiores: esse é o **dual**. Mostramos a **dualidade fraca**, que
$D(\alpha) \le P(w, b)$ para todo $\alpha$ permitido e toda reta. Como o problema é convexo e as suas condições são
lineares, os melhores valores também são iguais: a **dualidade forte** (Boyd e Vandenberghe, capítulo 5).

### A resposta traz a própria garantia

Pegue uma reta qualquer e um $\alpha$ permitido qualquer. O melhor valor está entre $D(\alpha)$ e $P(w, b)$, então a
reta está no máximo $P - D$ acima da melhor. Quando os dois se encontram, ambos são ótimos, e ninguém precisa confiar
no programa que os achou.

É assim que a descida de cima sabe onde está. O seu $w$ é sempre uma média ponderada de vetores
$`v = \sum_i (C s_i)\, y_i\, x_i`$. A mesma média dos números $C s_i$ é um $\alpha$ que o dual permite, porque
$0 \le C s_i \le C$ e $\sum_i s_i y_i = 0$. O limite inferior sai de graça. Visto do dual, o mesmo laço é o método de
Frank e Wolfe, também chamado de gradiente condicional (Bach, 2015).

### Quem segura a estrada

No melhor par de pontos a lagrangiana subtrai exatamente zero, então cada produto é zero:
$\alpha_i (y_i f(x_i) - 1 + \xi_i) = 0$ e $`(C - \alpha_i)\, \xi_i = 0`$. Essas são as condições de Karush, Kuhn e
Tucker, e elas separam as amostras em três grupos:

| $\alpha_i$ | $y_i f(x_i)$ | A amostra está | O quanto opina |
|---|---|---|---|
| $0$ | $\ge 1$ | fora da estrada, do seu lado | nada |
| entre $0$ e $C$ | $= 1$ | exatamente na sua beira | o quanto for preciso |
| $C$ | $\le 1$ | na estrada, ou do lado errado | o limite |

Como $w = \sum_i \alpha_i y_i x_i$, só as duas últimas linhas constroem a estrada. Treine de novo só com os vetores de
suporte e nada muda. Também se conclui que tirar uma amostra que não é vetor de suporte não muda nada, e essa amostra
é classificada corretamente. Então o erro da validação que tira uma amostra por vez é no máximo a parcela de vetores
de suporte: 16 de 120 na manhã depois do vento com $C = 1$, 13,3%. É um limite frouxo. Em 4.000 amostras novas a
máquina erra 7,4%.

### Exemplo

As seis estacas outra vez. Só as três das beiras podem ter $\alpha > 0$. Os dois gansos são parecidos, então chame os
seus multiplicadores de $a$; daí $\sum_i \alpha_i y_i = 0$ dá ao tomate de $(3, 3)$ o multiplicador $2a$, e

```math
w = 2a\,(3, 3) - a\,(2, 0) - a\,(0, 2) = (4a, 4a) .
```

Da beira $f = -1$ em $(2, 0)$ até a beira $f = 1$ em $(3, 3)$, $f$ cresce 2, e $w^\top (1, 3) = 16a$. Então
$a = \tfrac18$: os multiplicadores são $\tfrac18, \tfrac18, 0, \tfrac14, 0, 0$, e $w = (\tfrac12, \tfrac12)$, como
antes. Agora a demonstração:

```math
D = \sum_i \alpha_i - \tfrac12 \lVert w \rVert^2 = \tfrac12 - \tfrac14 = \tfrac14 = P .
```

Os dois se encontram, então nenhuma estrada é mais larga. `run hand` imprime esta tabela. Repare que aqui
$\lVert w \rVert^2 = \sum_i \alpha_i$: isso vale sempre que ninguém está no limite $C$. E com qualquer
$C \ge \tfrac14$ a resposta é a mesma, já que ninguém pede mais que $\tfrac14$.

## O truque do kernel

### A ideia

Olhe o dual de novo. As amostras só aparecem nos produtos $x_i^\top x_j$. O mesmo vale para a resposta,
$`f(x) = \sum_i \alpha_i y_i\, x_i^\top x + b`$. Então suponha que cada amostra seja antes mandada para outro lugar
por um mapa $\phi$, com mais variáveis, onde uma fronteira plana pode bastar. Tudo o que o dual precisa lá é

```math
K(x, z) = \phi(x)^\top \phi(z) ,
```

um número para cada par. Se $K$ pode ser calculado sem calcular $\phi$, então nem o treino nem a resposta vão algum
dia até esse outro espaço. Esse é o **truque do kernel**:

```math
\max_\alpha \ \sum_i \alpha_i - \tfrac12 \sum_i \sum_j \alpha_i\, \alpha_j\, y_i\, y_j\, K(x_i, x_j),
\qquad f(x) = \sum_i \alpha_i\, y_i\, K(x_i, x) + b .
```

Lá $w$ é $\sum_i \alpha_i y_i \phi(x_i)$, que pode ter entradas demais para ser escrito. O seu comprimento não é
problema: $\lVert w \rVert^2 = \sum_{ij} \alpha_i \alpha_j y_i y_j K(x_i, x_j)$.

### O kernel polinomial

$K(x, z) = (x^\top z + 1)^2$ no plano, aberto:

```math
\begin{aligned}
(x_1 z_1 + x_2 z_2 + 1)^2 &= 1 + 2 x_1 z_1 + 2 x_2 z_2 + x_1^2 z_1^2 + 2 x_1 x_2 z_1 z_2 + x_2^2 z_2^2 \cr
&= \phi(x)^\top \phi(z), \quad
\phi(x) = \bigl(1,\ \sqrt2\, x_1,\ \sqrt2\, x_2,\ x_1^2,\ \sqrt2\, x_1 x_2,\ x_2^2\bigr) .
\end{aligned}
```

Seis variáveis pelo preço de um produto, uma soma e um quadrado. Em geral $`(\gamma\, x^\top z + c)^p`$ é o produto de
todos os monômios até o grau $p$, que são $\binom{d + p}{p}$. Para os 64 pixels de um dígito pequeno e $p = 3$ são
47.905, e o kernel ainda custa 64 multiplicações e um cubo.

### O kernel RBF

$K(x, z) = e^{-\gamma \lVert x - z \rVert^2}$ é 1 para amostras iguais e some com a distância, num comprimento de
cerca de $1 / \sqrt{\gamma}$. O seu espaço tem infinitas variáveis:

```math
e^{-\gamma \lVert x - z \rVert^2} = e^{-\gamma \lVert x \rVert^2}\, e^{-\gamma \lVert z \rVert^2}
\sum_{k=0}^\infty \frac{(2\gamma)^k}{k!}\, (x^\top z)^k ,
```

kernels polinomiais de todos os graus, somados. Cada vetor de suporte é um morro (ou um buraco) em volta de si, e $f$
é a soma deles.

### Que funções são kernels?

Aquelas para as quais existe algum $\phi$: as simétricas cuja matriz $K_{ij} = K(x_i, x_j)$ nunca tem um autovalor
negativo, para nenhum conjunto de amostras. A matriz de um kernel de verdade dá
$`u^\top K u = \lVert \sum_i u_i \phi(x_i) \rVert^2 \ge 0`$, então o dual é côncavo e não tem picos falsos. Com outra
função o programa talvez ainda pare em algum lugar, e o que ele achou não tem estrada nenhuma por trás.

### Exemplo

Quatro cantos de um quadrado. Tomates em $(1, 1)$ e $(-1, -1)$, gansos em $(1, -1)$ e $(-1, 1)$. Nenhuma reta os
separa, e a melhor máquina linear é $w = 0$. Com $K(x, z) = (x^\top z + 1)^2$ a matriz do kernel tem 9 na diagonal, já
que $x^\top x = 2$, e 1 em todo o resto, já que os outros produtos são $-2$ e $0$. Por simetria os quatro
multiplicadores são iguais, $\alpha$ cada um, e

```math
D = 4 \alpha - \tfrac12 \alpha^2 \bigl( \underbrace{4 \cdot 9}_{i = j} + \underbrace{4 \cdot 1}_{\text{mesma classe}} - \underbrace{8 \cdot 1}_{\text{outra classe}} \bigr)
= 4 \alpha - 16 \alpha^2 ,
```

cujo pico está em $\alpha = \tfrac18$, com $D = \tfrac14$. Então $w = \sum_i \alpha_i y_i \phi(x_i)$ é zero em todas
as variáveis menos $`\sqrt2\, x_1 x_2`$, onde vale $\tfrac{1}{\sqrt2}$. Logo

```math
f(x_1, x_2) = \tfrac{1}{\sqrt2} \cdot \sqrt2\, x_1 x_2 = x_1 x_2 .
```

A máquina descobriu sozinha o sinal do produto (`run hand --dataset four-corners`).

### Um lago e duas valas

Noutro dia os gansos estão num lago redondo e os tomates em volta, com um em cada vinte perdido. E depois há duas
valas curvas que entram uma na outra. A mesma máquina com quatro kernels, $C = 1$, quanto acerta em 4.000 amostras
novas (`run kernels`, e o mesmo com `--dataset ditches`):

| Kernel | Lago | Valas |
|---|---:|---:|
| linear | 0,765 | 0,862 |
| polinomial, grau 2 | 0,911 | 0,861 |
| polinomial, grau 3 | 0,925 | 0,965 |
| RBF | 0,924 | 0,954 |

Um círculo é um polinômio de grau 2, e esse kernel basta para o lago, onde ninguém consegue mais que 0,95. A fronteira
entre as valas é um S, e ali o grau 2 não é melhor que uma reta.

### O que o gama faz

Com um $\gamma$ grande cada amostra só é ouvida por perto. A máquina decora cada uma e não tem opinião longe delas.
Com um $\gamma$ pequeno todas são ouvidas em toda parte e $f$ é quase plana. $C$ e $\gamma$ trabalham juntos: amostras
novas das duas valas, por `run knobs --dataset ditches`,

| $\gamma$ | $C = 0{,}1$ | $C = 1$ | $C = 10$ | $C = 100$ |
|---:|---:|---:|---:|---:|
| 0,001 | 0,799 | 0,840 | 0,865 | 0,873 |
| 0,01 | 0,842 | 0,912 | 0,964 | 0,966 |
| 0,1 | 0,964 | **0,971** | 0,967 | 0,958 |
| 1 | 0,964 | 0,970 | 0,945 | 0,942 |
| 10 | 0,645 | 0,772 | 0,780 | 0,780 |

Os lugares bons ficam numa diagonal: um $\gamma$ menor com um $C$ maior. Por isso os dois são procurados juntos, numa
malha de potências. `run page` escreve uma página com dois controles deslizantes que mostra a estrada para cada ponto
de uma malha dessas.

### No código

[kernels.py](../machine-learning/support-vector-machines/svm/kernels.py) tem os três kernels, e `polynomial_features`
escreve $\phi$ por extenso. Um teste confere que os dois lados concordam para 1 a 4 variáveis e graus de 1 a 5.

## Otimização mínima sequencial

O dual é um problema quadrático em $n$ números com limites e uma equação. Programas para problemas quadráticos em
geral guardam a matriz inteira e mais. O **SMO** o resolve a lápis, dois multiplicadores por vez.

### Como funciona

Ponha $\beta_i = \alpha_i y_i$, o multiplicador com o sinal da sua classe. Então $\sum_i \beta_i = 0$, e um número
sozinho não pode se mexer, mas dois podem: $\beta_i$ ganha $t$ e $\beta_j$ perde $t$. Ao longo dessa reta o dual é uma
parábola. Com $F_i = y_i - \sum_j K_{ij} \beta_j$, a inclinação de $D$ em $\beta_i$,

```math
D(t) - D(0) = t\, (F_i - F_j) - \tfrac12 t^2\, (K_{ii} + K_{jj} - 2 K_{ij}) .
```

O pico está em $t = (F_i - F_j) / (K_{ii} + K_{jj} - 2 K_{ij})$, ou no limite, se ele vier antes. O denominador é o
quadrado da distância entre $\phi(x_i)$ e $\phi(x_j)$.

```text
beta = 0, F = y
repita
    i = a amostra com o maior F entre aquelas cujo beta ainda pode crescer
    se F_i - (o menor F entre aquelas cujo beta ainda pode diminuir) <= tolerância: pare
    j = a que pode diminuir e cujo passo mais aumentaria D
    t = o pico da parábola, ou o limite
    beta_i += t,  beta_j -= t,  F -= t (K_i - K_j)
b = o F das amostras entre os limites
```

**Por que ele pode parar ali.** $F_i$ também é o intercepto que poria a amostra $i$ exatamente na sua beira, já que
$b = F_i$ dá $f(x_i) = y_i$. As condições da tabela de cima dizem que nenhuma amostra que pode crescer tem um $F$
acima do $b$, e nenhuma que pode diminuir tem um abaixo. Se o maior das primeiras não está acima do menor das
segundas, há um $b$ que serve a todas, e as condições valem.

### Exemplo

Os quatro cantos, a partir de $\beta = 0$ e $F = y = (1, 1, -1, -1)$.

| Passo | $i$ | $j$ | $F_i - F_j$ | $K_{ii} + K_{jj} - 2K_{ij}$ | $t$ | $\beta$ depois | $F$ depois |
|---:|---|---|---:|---:|---:|---|---|
| 1 | $(1, 1)$ | $(1, -1)$ | 2 | $9 + 9 - 2 = 16$ | $\tfrac18$ | $(\tfrac18, 0, -\tfrac18, 0)$ | $(0, 1, 0, -1)$ |
| 2 | $(-1, -1)$ | $(-1, 1)$ | 2 | 16 | $\tfrac18$ | $(\tfrac18, \tfrac18, -\tfrac18, -\tfrac18)$ | $(0, 0, 0, 0)$ |

Todos os $F$ são iguais a 0, então $b = 0$, e acabou em dois passos.

### Custo

Um passo custa $O(n)$ se a linha do kernel estiver à mão. O número de passos não se sabe antes: 75 no dia calmo, 829
na manhã depois do vento com $C = 1$ e 35.283 com $C = 100$. A matriz do kernel ocupa $n^2$ números. Este trabalho a
guarda inteira, e uma biblioteca guarda as linhas usadas por último. Uma resposta custa um kernel para cada vetor de
suporte. É por isso que as máquinas com kernel são para milhares de amostras, e as lineares, pelo primal, para
milhões.

### No código

[smo.py](../machine-learning/support-vector-machines/svm/smo.py). Um teste resolve 60 problemas pequenos de forma
exata, com frações, experimentando todas as maneiras de pôr cada multiplicador em 0, em $C$ ou entre eles, e pede o
mesmo valor.

## Que problema a biblioteca resolve?

Quatro nomes do scikit-learn dizem "máquina de vetores de suporte linear", e eles minimizam coisas diferentes. Com as
perdas hinge $h_i$:

| No scikit-learn | Minimiza |
|---|---|
| `SVC(kernel="linear")` | $\tfrac12 \lVert w \rVert^2 + C \sum h_i$: o problema deste texto |
| `LinearSVC(loss="hinge")` | $\tfrac12 \lVert w \rVert^2 + \tfrac12 b^2 + C \sum h_i$: o intercepto também paga |
| `LinearSVC()` | $\tfrac12 \lVert w \rVert^2 + \tfrac12 b^2 + C \sum h_i^2$: e as perdas vão ao quadrado |
| `SGDClassifier(loss="hinge")` | $\tfrac{\alpha}{2} \lVert w \rVert^2 + \tfrac1n \sum h_i$: o primeiro dividido por $nC$, se $\alpha = \tfrac{1}{nC}$ |

Um intercepto penalizado quer dizer que a resposta depende de onde está a origem. Na manhã depois do vento as
inclinações $\lVert w \rVert$ dos três primeiros são 1,046, 0,772 e 0,459 (`run problems`). Antes de dizer que dois
programas discordam, pergunte se eles receberam o mesmo problema. O valor responde: cada reta é a melhor da sua
própria coluna, e de nenhuma outra.

## Erros comuns

- **Variáveis em unidades diferentes.** $`\lVert w \rVert`$ e os kernels as somam. Padronize, com a média e o desvio
  só da parte de treino.
- **O $\gamma$ padrão em dados crus.** `scale` é $1 / (d \cdot \mathrm{Var}(X))$, que conserta um fator comum e não
  variáveis de tamanhos diferentes.
- **Ler $f(x)$ como uma probabilidade.** É uma distância em unidades de meia estrada. Transformá-la em probabilidade
  pede uma calibração em dados que a máquina não viu.
- **Comparar o $C$ com o $\lambda$ de outra penalidade.** O $C$ multiplica as perdas, então um $C$ grande é pouca
  regularização; e multiplica a soma delas, então o mesmo $C$ com mais amostras é uma regularização mais fraca.
- **Contar vetores de suporte como medida de qualidade.** Com $\gamma = 10$ nas valas quase todas as amostras são
  vetores de suporte porque ninguém é ouvido por mais ninguém.
- **Comparar os multiplicadores de dois programas quando há amostras repetidas.** As cópias podem dividir os seus de
  muitas maneiras. Compare o valor, ou $f$.

## Teste o que aprendeu

1. Mude o ganso de $(1, 0)$ para $(0, 0)$. O que acontece com a estrada? E o ganso de $(2, 0)$ para $(3, 0)$? (Nada:
   ele não é vetor de suporte. O segundo agora está na estrada, então a estrada muda.)
2. Para as seis estacas, $\alpha = (\tfrac{1}{16}, \tfrac{1}{16}, 0, \tfrac18, 0, 0)$ é permitido. O que ele garante?
   ($w = (\tfrac14, \tfrac14)$ e $D = \tfrac14 - \tfrac{1}{16} = \tfrac{3}{16}$, então nenhuma reta tem valor abaixo
   de $\tfrac{3}{16}$.)
3. Quantas variáveis tem $(x^\top z + 1)^3$ para 30 medidas? ($\binom{33}{3} = 5456$.)
4. Duas amostras iguais de classes diferentes são escolhidas como par pelo SMO. Qual é a curvatura, e onde o passo
   termina? (0; no limite, já que a parábola é uma reta que sobe.)
5. Por que a descida não diz nada de útil nos dez primeiros passos da corrida? (O primeiro gap é $P(0) - D(0)$, e os
   primeiros passos, de tamanho 1, 2/3 e 1/2, pulam muito além das retas boas. O melhor valor visto ainda é o de
   $w = 0$.)
6. Rode `./run self-study/machine-learning/support-vector-machines run road --dataset ditches --kernel rbf --gamma 5`.
   Onde está a estrada agora, e por que não há largura em metros?

## Referências

- CORTES, C.; VAPNIK, V. Support-vector networks. Machine Learning, 20(3), 1995. A estrada com um preço para quem está
  sobre ela.
- BOSER, B. E.; GUYON, I. M.; VAPNIK, V. N. A training algorithm for optimal margin classifiers. COLT, 1992. A estrada
  mais larga, o seu dual e os kernels.
- BOYD, S.; VANDENBERGHE, L. Convex Optimization. Cambridge University Press, 2004. O capítulo 5, sobre a lagrangiana,
  a dualidade fraca e a forte e as condições de Karush, Kuhn e Tucker.
- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009. O capítulo 12,
  a máquina como uma perda com uma penalidade.
- BISHOP, C. M. Pattern Recognition and Machine Learning. Springer, 2006. O capítulo 6, sobre kernels, e o capítulo 7,
  sobre máquinas com poucos vetores de suporte.
- SHALEV-SHWARTZ, S.; SINGER, Y.; SREBRO, N.; COTTER, A. Pegasos: primal estimated sub-gradient solver for SVM.
  Mathematical Programming, 127(1), 2011. A descida no primal com passos que caem como $1/t$.
- BACH, F. Duality between subgradient and conditional gradient methods. SIAM Journal on Optimization, 25(1), 2015.
  Por que a descida carrega consigo um ponto do dual.
- KEERTHI, S. S.; SHEVADE, S. K.; BHATTACHARYYA, C.; MURTHY, K. R. K. Improvements to Platt's SMO algorithm for SVM
  classifier design. Neural Computation, 13(3), 2001. O par que mais quebra as condições, e os dois limiares que dizem
  quando parar.
- CHANG, C.-C.; LIN, C.-J. LIBSVM: a library for support vector machines. ACM Transactions on Intelligent Systems and
  Technology, 2(3), 2011. O solucionador por trás do `SVC`, com a sua escolha do par.

Os ISBNs, os DOIs e onde cada um foi conferido estão nas
[referências do estudo por conta própria](../../docs/references/self-study.md).
