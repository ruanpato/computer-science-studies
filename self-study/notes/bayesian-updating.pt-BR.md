[English](bayesian-updating.md) · **Português**

# Atualização bayesiana de uma proporção

Uma moeda, uma goleira ou um gato acerta em cada tentativa com uma probabilidade $p$ desconhecida. A
estatística bayesiana trata o próprio $p$ como incerto, descreve essa incerteza com uma distribuição e a
atualiza com os dados pela regra de Bayes. Para dados binomiais e uma priori Beta, a atualização tem forma
fechada, o que faz dela o primeiro modelo a aprender. Este texto a deduz, compara os intervalos de
credibilidade dela com os intervalos de confiança da estatística frequentista, mede com que frequência cada
intervalo contém o $p$ verdadeiro e prevê tentativas futuras.

**Antes de ler:** a [distribuição binomial](../../probability-and-statistics/notes/binomial-distribution.pt-BR.md),
o que são uma densidade e uma função de distribuição acumulada, e uma integral como área.
**Neste repositório:** o [modelo Beta-Binomial](../bayesian-and-stochastic/beta-binomial/README.pt-BR.md), que
parte da verossimilhança da [calculadora binomial](../../probability-and-statistics/binomial-distribution/README.pt-BR.md).

## A regra de Bayes para uma proporção

Antes dos dados, o que se acredita sobre $p$ é uma densidade **a priori** $\pi(p)$ em $[0, 1]$. Os dados,
$x$ sucessos em $n$ tentativas, têm a **verossimilhança** binomial
$L(p) = P(X = x \mid p) = \binom{n}{x} p^x (1 - p)^{n - x}$. A regra de Bayes dá a **posteriori**, o que se
acredita depois dos dados:

```math
\pi(p \mid x) = \frac{L(p)\,\pi(p)}{\int_0^1 L(t)\,\pi(t)\,dt} \;\propto\; L(p)\,\pi(p).
```

O denominador, a **evidência** $P(x)$, não depende de $p$: só faz a posteriori integrar 1.

## A priori Beta conjugada

A **distribuição Beta** com parâmetros $a, b > 0$ tem a densidade

```math
\pi(p) = \frac{p^{a - 1} (1 - p)^{b - 1}}{B(a, b)}, \qquad B(a, b) = \int_0^1 t^{a-1} (1 - t)^{b-1}\,dt
= \frac{\Gamma(a)\,\Gamma(b)}{\Gamma(a + b)},
```

com média $a / (a + b)$, variância $ab / \big((a + b)^2 (a + b + 1)\big)$ e, quando $a, b > 1$, moda
$(a - 1)/(a + b - 2)$. $\mathrm{Beta}(1, 1)$ é a densidade uniforme.

### Como funciona

Multiplique a verossimilhança por uma priori Beta e guarde só o que depende de $p$:

```math
\pi(p \mid x) \;\propto\; p^x (1 - p)^{n - x} \cdot p^{a - 1} (1 - p)^{b - 1}
= p^{(a + x) - 1} (1 - p)^{(b + n - x) - 1}.
```

Essa é de novo a forma de uma densidade Beta, então a constante tem de ser $1 / B(a + x, b + n - x)$:

```math
\boxed{\;p \mid x \sim \mathrm{Beta}(a + x,\; b + n - x)\;}
```

Uma priori cuja posteriori fica na mesma família é **conjugada**. A atualização só soma os sucessos a $a$ e
os fracassos a $b$, então a priori vale como $a$ sucessos e $b$ fracassos imaginados, e dois lotes de dados
dão a mesma posteriori num passo ou em dois. A média a posteriori é uma média ponderada da média a priori e
da proporção observada:

$$
\frac{a + x}{a + b + n} = \frac{a + b}{a + b + n} \cdot \frac{a}{a + b} + \frac{n}{a + b + n} \cdot \frac{x}{n},
$$

e o peso dos dados cresce com $n$.

```mermaid
flowchart LR
    prior["priori Beta(a, b)"] --> update{"multiplica por p^x (1-p)^(n-x)"}
    data["x sucessos em n tentativas"] --> update
    update --> posterior["posteriori Beta(a + x, b + n - x)"]
    posterior -->|próximo lote de dados| update
```

### Exemplo resolvido

O escritório achava que Sir Pounce, o gato do escritório, derruba uma caneca da mesa em cerca de 4 de 10
passagens: uma priori $\mathrm{Beta}(4, 6)$, com média $0.4$. Depois ele atravessa a mesa 20 vezes e quebra 13
canecas:

```math
\mathrm{Beta}(4 + 13,\; 6 + 7) = \mathrm{Beta}(17, 13), \qquad
E[p \mid x] = \frac{17}{30} \approx 0.566667 = \frac{10}{30} \cdot 0.4 + \frac{20}{30} \cdot 0.65.
```

A posteriori tem moda $16/28 \approx 0.571429$ e desvio padrão
$\sqrt{17 \cdot 13 / (30^2 \cdot 31)} \approx 0.089001$.

### No código

`beta_binomial/beta.py`, `update`:

```python
return Beta(prior.a + successes, prior.b + trials - successes)
```

## Intervalos de credibilidade

Um **intervalo de credibilidade** de nível $1 - \alpha$ contém $1 - \alpha$ da posteriori: dados os dados e a
priori, $p$ está nele com essa probabilidade. Duas escolhas são comuns.

- O intervalo de **caudas iguais** deixa $\alpha/2$ de cada lado: as pontas são os quantis
  $F^{-1}(\alpha/2)$ e $F^{-1}(1 - \alpha/2)$ da posteriori.
- O intervalo de **maior densidade** é o mais curto com massa $1 - \alpha$; todo ponto de dentro tem
  densidade maior do que todo ponto de fora, então as pontas têm a mesma densidade.

### Como funciona

Todo intervalo com massa $1 - \alpha$ é $`[F^{-1}(t),\, F^{-1}(t + 1 - \alpha)]`$ para algum $t \in [0, \alpha]$.
Para uma densidade com um pico só, ou uma densidade que só desce ou só sobe, a largura é uma função de $t$
com um mínimo só, então uma **busca pela seção áurea** o encontra: guarde dois pontos internos do intervalo
de busca na razão áurea, descarte a parte além do mais largo dos dois e repita. Uma $\mathrm{Beta}(a, b)$ em
U, com $a, b < 1$, tem a maior densidade nas duas pontas, e o conjunto mais curto dela são dois pedaços, não
um intervalo.

### Exemplo resolvido

Para a $\mathrm{Beta}(17, 13)$ de Sir Pounce, a 95%:

| Intervalo | Inferior | Superior | Largura |
|---|---|---|---|
| caudas iguais | 0.389363 | 0.735545 | 0.346182 |
| maior densidade | 0.392475 | 0.738453 | 0.345978 |

A posteriori pende um pouco para a esquerda, então o intervalo mais curto anda um pouco para a direita do
de caudas iguais e economiza 0.0002 de largura. Para a $\mathrm{Beta}(1, 6)$, cuja densidade só desce, o
intervalo de maior densidade começa em 0: $`[0,\, 1 - 0.05^{1/6}] \approx [0, 0.393038]`$, porque
$F(t) = 1 - (1 - t)^6$.

### No código

`beta_binomial/intervals.py`, `equal_tailed` e `highest_density`; a busca para quando o intervalo de busca
fica mais estreito do que $10^{-12}$.

## Intervalos de confiança

Um **intervalo de confiança** frequentista é uma regra que transforma os dados num intervalo, e o nível dele
é uma propriedade da regra: em amostras repetidas com o $p$ verdadeiro fixo, o intervalo contém $p$ com
probabilidade $1 - \alpha$. Com $\hat p = x / n$ e $z = \Phi^{-1}(1 - \alpha/2) \approx 1.959964$ a 95%:

- **Wald:** $\hat p \pm z \sqrt{\hat p (1 - \hat p) / n}$, da aproximação normal com a variância estimada em
  $\hat p$. Para $x = 0$ ou $x = n$, a largura é 0.
- **Wilson:** os $p$ para os quais $|\hat p - p| \le z \sqrt{p (1 - p) / n}$, com a variância tomada no
  próprio $p$. Elevar ao quadrado dá uma equação do segundo grau em $p$, cujas raízes são

  $`\displaystyle \frac{x + z^2/2}{n + z^2} \;\pm\; \frac{z}{n + z^2} \sqrt{\frac{x (n - x)}{n} + \frac{z^2}{4}}.`$
- **Clopper-Pearson:** os $p$ que um teste de nível $\alpha/2$ em cada cauda não rejeitaria: a ponta inferior
  resolve $P(X \ge x \mid p) = \alpha/2$ e a superior $P(X \le x \mid p) = \alpha/2$. Como
  $P(X \ge x \mid p) = I_p(x, n - x + 1)$, as pontas são quantis da Beta:

  $`\displaystyle \Big[\,F^{-1}_{\mathrm{Beta}(x,\, n - x + 1)}(\alpha/2),\;\; F^{-1}_{\mathrm{Beta}(x + 1,\, n - x)}(1 - \alpha/2)\,\Big].`$

### Exemplo resolvido

A goleira do Sleepy Sloths Football Club não defende nenhum de cinco pênaltis: $x = 0$, $n = 5$.

| Intervalo (95%) | Inferior | Superior |
|---|---|---|
| Wald | 0 | 0 |
| Wilson | 0 | 0.434482 |
| Clopper-Pearson | 0 | $1 - 0.025^{1/5} \approx 0.521824$ |
| caudas iguais, priori uniforme $\to \mathrm{Beta}(1, 6)$ | 0.004211 | $1 - 0.025^{1/6} \approx 0.459258$ |
| maior densidade, priori uniforme | 0 | 0.393038 |

Wald afirma que $p = 0$ com certeza depois de cinco tentativas. Os outros intervalos ainda deixam espaço para
uma goleira que defende um terço dos pênaltis.

### No código

`beta_binomial/intervals.py`: `wald`, `wilson` e `clopper_pearson`, que chama `Beta(...).ppf`. Os testes
conferem cada ponta pela sua definição: as pontas de Wilson resolvem a equação do escore, e as de
Clopper-Pearson deixam $0.025$ em cada cauda da binomial, somada termo a termo.

## Cobertura

A **cobertura** de uma regra de intervalo num $p$ verdadeiro é a probabilidade de ela conter $p$. Para $n$
tentativas há só $n + 1$ resultados, então ela é uma soma finita exata:

```math
C(p) = \sum_{x = 0}^{n} \mathbf{1}\big[p \in I(x)\big]\, \binom{n}{x} p^x (1 - p)^{n - x}.
```

Conforme $p$ muda, resultados entram e saem da soma, então $C(p)$ dá saltos; uma regra de nível 95% deveria
mantê-la perto de 0,95. Uma simulação sorteia $X \sim \mathrm{B}(n, p)$ muitas vezes e conta; com $D$
sorteios o erro padrão é $\sqrt{C (1 - C) / D}$, e uma semente fixa a torna reprodutível.

### Exemplo resolvido

Para $n = 10$, a cobertura exata em nove valores de $p$ de 0,1 a 0,9, em média:

| Wald | Wilson | Clopper-Pearson | Jeffreys, $\mathrm{Beta}(\tfrac12, \tfrac12)$ | priori uniforme |
|---|---|---|---|---|
| 0.8267 | 0.9539 | 0.9869 | 0.9576 | 0.9539 |

Wald cai para 0,6497 em $p = 0,1$. Clopper-Pearson nunca fica abaixo de 0,95, porque cada ponta vem de uma
cauda exata, mas paga com intervalos mais largos. Wilson e o intervalo de credibilidade de Jeffreys, um
intervalo bayesiano lido como regra frequentista, ficam perto de 0,95 em média. A simulação com semente 2026
e 2000 sorteios por $p$ cai a menos de 2,3 erros padrão de cada valor exato.

### No código

`beta_binomial/coverage.py`: `exact_coverage` soma os termos da binomial, e `coverage_curve` sorteia com
`random.Random(seed).binomialvariate`. O `python -m beta_binomial coverage` imprime a tabela, e o
`python -m beta_binomial plot` desenha $C(p)$ para $p$ de 0,01 a 0,99.

## A preditiva a posteriori

O que as próximas $m$ tentativas vão dar? Faça a média da binomial sobre a posteriori:

```math
P(Y = k \mid x) = \int_0^1 \binom{m}{k} p^k (1 - p)^{m - k}\,
\frac{p^{a' - 1} (1 - p)^{b' - 1}}{B(a', b')}\,dp
= \binom{m}{k} \frac{B(a' + k,\, b' + m - k)}{B(a', b')},
```

com $a' = a + x$ e $b' = b + n - x$. Essa é a distribuição **Beta-Binomial**, com média $`m\,a'/(a' + b')`$ e
variância $`m\,a' b' (a' + b' + m) / \big((a' + b')^2 (a' + b' + 1)\big)`$: mais larga do que uma binomial com
$p$ fixo na média, porque carrega também a dúvida sobre $p$.

### Exemplo resolvido

Galileu, o galo, cantou em cada uma das 30 manhãs até agora. Com uma priori uniforme a posteriori é
$\mathrm{Beta}(31, 1)$, e para mais uma manhã

$$
P(\text{canta amanhã}) = \frac{B(32, 1)}{B(31, 1)} = \frac{31}{32} = 0.96875,
$$

que é a **regra de sucessão** de Laplace, $(x + 1)/(n + 2)$. Para as próximas 5 passagens de Sir Pounce, a
posteriori $\mathrm{Beta}(17, 13)$ dá uma média de $5 \cdot 17/30 \approx 2.8333$ canecas quebradas e as
probabilidades 0.022239, 0.111193, 0.250183, 0.316899, 0.226356 e 0.073130 para 0 a 5 delas.

### No código

`beta_binomial/beta.py`, `predictive_pmf`, em logaritmos: `log(comb(m, k)) + log_beta(a + k, b + m - k) - log_beta(a, b)`.

## Calculando a distribuição Beta

A função de distribuição acumulada de uma Beta é a **função beta incompleta regularizada**
$`I_x(a, b) = \frac{1}{B(a, b)} \int_0^x t^{a-1} (1 - t)^{b-1}\,dt`$, que não tem forma fechada elementar. Para
$a$ e $b$ inteiros ela é uma cauda binomial, $I_x(a, b) = P(Y \ge a)$ com $Y \sim \mathrm{B}(a + b - 1, x)$,
que os testes usam como conferência exata. Em geral ela é calculada por uma fração contínua, a da DLMF
§8.17(v), com os coeficientes que o código usa; os testes conferem o resultado com frações exatas e com o
SciPy:

```math
I_x(a, b) = \frac{x^a (1 - x)^b}{a\,B(a, b)} \cdot \cfrac{1}{1 + \cfrac{d_1}{1 + \cfrac{d_2}{1 + \cdots}}},
\quad
d_{2m} = \frac{m (b - m) x}{(a + 2m - 1)(a + 2m)},\;
d_{2m+1} = -\frac{(a + m)(a + b + m) x}{(a + 2m)(a + 2m + 1)},
```

que converge depressa para $x < (a + 1)/(a + b + 2)$; acima desse ponto, $I_x(a, b) = 1 - I_{1-x}(b, a)$. O
quantil $F^{-1}(q)$ vem da bisseção em $[0, 1]$, dividindo ao meio até as duas pontas serem doubles vizinhos.
O `beta_binomial/special.py` guarda as duas coisas, e os testes as comparam com frações exatas e com o SciPy.

## Erros comuns

- **Ler um intervalo de confiança como um de credibilidade.** "95% de confiança" é uma propriedade da regra
  em amostras repetidas, e não a probabilidade de $p$ estar neste intervalo; essa leitura precisa de uma
  priori, e aí é um intervalo de credibilidade.
- **Confiar no Wald para $n$ pequeno ou $\hat p$ extremo.** Para $n = 10$ a cobertura dele fica em 0,83 em
  média, e para $x = 0$ ele vira um ponto só.
- **Esquecer que a priori conta como dados.** $\mathrm{Beta}(4, 6)$ pesa tanto quanto 10 tentativas; com 20
  tentativas reais, ela ainda responde por um terço da média a posteriori.
- **Prever com $p$ fixo na estimativa.** Uma binomial com $p = 17/30$ é mais estreita do que a preditiva
  Beta-Binomial, e por isso confiante demais sobre as próximas tentativas.
- **Pedir o intervalo de maior densidade de uma Beta em U.** Com $a, b < 1$ os pontos mais densos são as duas
  pontas, e o conjunto mais curto não é um intervalo.

## Teste-se

1. Por que a posteriori depois de dois lotes de dados não depende da ordem deles? Confira com
   `python -m beta_binomial update --prior 1 1 -x 3 -n 4` e depois o segundo lote sobre a posteriori.
2. Com uma priori uniforme, qual é a posteriori depois de 0 sucessos em 5 tentativas, e por que o intervalo
   de maior densidade dela é $[0, 1 - 0.05^{1/6}]$?
3. Rode `python -m beta_binomial coverage -n 30`. Como a distância entre Wald e os outros intervalos muda com
   $n$?
4. Por que a preditiva Beta-Binomial é mais larga do que a binomial com $p = E[p \mid x]$? Compare as
   variâncias das duas para as próximas 10 passagens de Sir Pounce.

## Referências

- GELMAN, A. et al. Bayesian Data Analysis. 3. ed. CRC Press, 2013. Leia para o modelo binomial com priori
  Beta conjugada, os intervalos a posteriori e a distribuição preditiva a posteriori.
- BROWN, L. D.; CAI, T. T.; DASGUPTA, A. Interval Estimation for a Binomial Proportion. Statistical
  Science, 16(2), 101–133, 2001. Leia para a cobertura dos intervalos de Wald, Wilson, Clopper-Pearson e
  Jeffreys.
- WILSON, E. B. Probable Inference, the Law of Succession, and Statistical Inference. Journal of the
  American Statistical Association, 22(158), 209–212, 1927. O intervalo do escore.
- CLOPPER, C. J.; PEARSON, E. S. The Use of Confidence or Fiducial Limits Illustrated in the Case of the
  Binomial. Biometrika, 26(4), 404–413, 1934. O intervalo exato.
- NIST Digital Library of Mathematical Functions, §8.17, Incomplete Beta Functions. A fração contínua de
  $I_x(a, b)$.

Onde e quando cada entrada foi conferida está nas [referências de estudo por conta própria](../../docs/references/self-study.md).
