[English](monte-carlo-simulation.md) · **Português**

# Distribuições, o teorema central do limite e Monte Carlo

Um computador tem um só tipo de acaso, um número qualquer entre 0 e 1. Este texto transforma esse número na Poisson, na
exponencial e na normal, mostra que a média de muitos sorteios de quase qualquer coisa é quase normal, e usa sorteios para
calcular números que não têm nada de aleatório.

**Antes de ler:** probabilidade, média e variância, como na [distribuição binomial](binomial-distribution.pt-BR.md).
**Neste repositório:** [monte-carlo](../monte-carlo/README.pt-BR.md) calcula todos os números abaixo. O próximo texto é
[Intervalos de confiança e testes](intervals-and-tests.pt-BR.md).

## Três distribuições

Sir Pounce, o gato do escritório, quebra canecas num ritmo constante, e esquece cada uma na mesma hora. Três perguntas têm três
distribuições.

**Quantas numa semana?** Com $\lambda$ em média, o número é **Poisson**:

```math
P(X = k) = e^{-\lambda}\, \frac{\lambda^k}{k!}, \qquad k = 0, 1, 2, \dots, \qquad
\mathrm{E}\,X = \lambda, \quad \mathrm{Var}(X) = \lambda .
```

É a [binomial](binomial-distribution.pt-BR.md) com muitas tentativas e uma probabilidade pequena: $n$ instantes, cada um com uma
caneca em $\lambda/n$ dos casos, para um $n$ enorme.

**Quanto tempo até a próxima?** Com taxa $r$ por minuto, a espera é **exponencial**:

```math
f(x) = r\, e^{-r x}, \qquad P(X \le x) = 1 - e^{-r x}, \qquad x \ge 0, \qquad
\mathrm{E}\,X = \frac1r, \quad \mathrm{Var}(X) = \frac1{r^2} .
```

Ela não tem memória: depois de dez minutos quietos a espera é tão longa quanto no começo.

**Quanto pesa um pastel?** Muitas causas pequenas se somam, e o peso é **normal**, com densidade

```math
f(x) = \frac{1}{\sigma \sqrt{2\pi}}\, e^{-\frac{(x - \mu)^2}{2 \sigma^2}}, \qquad
\mathrm{E}\,X = \mu, \quad \mathrm{Var}(X) = \sigma^2 .
```

A função de distribuição dela não tem fórmula com as funções usuais. O programa a escreve com a função erro,
$P(Z \le z) = \frac12 \mathrm{erfc}(-z/\sqrt2)$.

## De uma uniforme a qualquer coisa

### Como funciona

Seja $U$ uniforme entre 0 e 1, e seja $F(x) = P(X \le x)$ a função de distribuição que se quer. O menor $x$ com $F(x) > U$ tem essa
distribuição, porque ele é no máximo $x$ exatamente quando $U < F(x)$, e isso acontece com probabilidade $F(x)$.

- **Exponencial.** Resolva $1 - e^{-rx} = U$: $`\;x = -\ln(1 - U)/r`$.
- **Poisson.** Some $P(X = 0) + P(X = 1) + \dots$ até a soma passar de $U$. Com as somas numa tabela, uma busca binária acha o lugar.
- **Normal.** Não há fórmula para resolver, e Box e Muller usam duas uniformes e um plano. O ponto $(Z_1, Z_2)$ com duas normais
  padrão independentes tem um ângulo uniforme, e o quadrado da sua distância ao centro é exponencial com média 2:

```math
R = \sqrt{-2 \ln (1 - U_1)}, \qquad Z_1 = R \cos(2 \pi U_2), \qquad Z_2 = R\, \mathrm{sen}(2 \pi U_2).
```

### Exemplo resolvido

Com $U = 0{,}4$ e $r = 0{,}5$, a espera é $-\ln(0{,}6)/0{,}5 = 1{,}0217$ minuto.

Com $\lambda = 3{,}2$ as primeiras probabilidades da Poisson são 0,0408, 0,1304, 0,2087 e 0,2226, e as somas delas são 0,0408,
0,1712, 0,3799 e 0,6025. A primeira acima de 0,4 é a quarta, e então $X = 3$.

Com $U_1 = 0{,}5$ e $U_2 = 0{,}125$, a distância é $\sqrt{-2 \ln 0{,}5} = 1{,}1774$ e o ângulo é um oitavo de volta. As duas normais
são $1{,}1774 \cdot \cos 45° = 0{,}8326$.

### Os sorteios e a fórmula

20.000 sorteios da Poisson com média 3,2. As barras são os sorteios, e a linha é a fórmula:

```mermaid
xychart-beta
    title "20,000 Poisson numbers with mean 3.2"
    x-axis "k" ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"]
    y-axis "share of the draws, and formula"
    bar [0.039, 0.127, 0.213, 0.223, 0.179, 0.111, 0.062, 0.028, 0.012, 0.004]
    line [0.041, 0.130, 0.209, 0.223, 0.178, 0.114, 0.061, 0.028, 0.011, 0.004]
```

Quão perto é perto o bastante? A média de $n$ sorteios tem desvio padrão $\sigma/\sqrt n$, o seu **erro padrão**. Aqui ele é
$`\sqrt{3{,}2/20\,000} = 0{,}0126`$, e a média saiu 3,2098, que está a 0,77 deles. Os testes deste trabalho aceitam 4,5 erros padrão,
que um programa certo ultrapassa 7 vezes em um milhão.

### O mesmo número de duas maneiras

A Poisson conta eventos, e a exponencial é a espera entre eles. Então um número de Poisson também pode ser sorteado somando esperas
exponenciais com taxa 1 até passarem de $\lambda$, e contando quantas couberam. Isso precisa de um sorteio para cada evento, e a
tabela precisa de um sorteio ao todo. Os testes conferem que as duas maneiras dão a mesma distribuição.

### Custo

Uma uniforme para uma exponencial, uma para uma normal em média, e uma mais uma busca binária para uma Poisson. A tabela tem cerca
de $\lambda + 12\sqrt\lambda$ números.

## O teorema central do limite

Sorteie $n$ valores independentes com média $\mu$ e desvio padrão $\sigma$, e tome a média deles, $\bar X$. Então

```math
\mathrm{E}\,\bar X = \mu, \qquad \mathrm{dp}(\bar X) = \frac{\sigma}{\sqrt n}, \qquad
P\!\left(\frac{\bar X - \mu}{\sigma / \sqrt n} \le z\right) \to P(Z \le z) \quad \text{quando } n \to \infty .
```

As duas primeiras são exatas para todo $n$. A terceira é o **teorema central do limite**: a forma do que foi sorteado desaparece, e a
normal é o que sobra. É por isso que ela aparece onde muitas causas pequenas e independentes se somam.

### Exemplo resolvido

20.000 médias de $n$ esperas exponenciais, em erros padrão a partir da média verdadeira (`python -m montecarlo limit`). Mais escuro é
mais:

```text
     1 |                        @@@@@@@@%##*++=----:::::::..............|
     2 |                    .+%@@@@@@@@@%%%#*++===--:::::...............|
     5 |              . ..:-=+#%%@@@@@@@@%%##**===----::::..............|
    30 |       .........::--=+**#%%@@@@@@@%%###++==--::::...............|
   200 |   ............:::-===+*##%%@@@@@@@%%##*++==-::::...............|
normal |...............:::--==+**#%%@@@@@@@@%%#**+==--:::...............|
      -4                                0                               4
```

A que distância da normal está cada uma? Tome a maior diferença entre as duas funções de distribuição. Para algumas fontes ela pode
ser calculada de forma exata, porque a soma tem uma distribuição conhecida:

| $n$ | Esperas exponenciais | Poisson com média 0,7 | Uma rifa com 2 prêmios em 100 |
|---:|---:|---:|---:|
| 1 | 0,1587 | 0,2952 | 0,5368 |
| 5 | 0,0596 | 0,1420 | 0,5292 |
| 30 | 0,0243 | 0,0577 | 0,3285 |
| 200 | 0,0094 | 0,0225 | 0,1288 |

A diferença diminui como $1/\sqrt n$, a partir de um lugar que depende de quão torta é a fonte. "30 bastam" é verdade para muitas
fontes e falso para a rifa: com 30 bilhetes, 55 pessoas em 100 não ganham nada, e nenhum sino tem essa forma.

### Onde ele falha

Uma lanterna gira num ritmo constante e ilumina uma parede reta. Os lugares que ela ilumina seguem a distribuição de **Cauchy**, cuja
densidade $1/(\pi(1 + x^2))$ cai tão devagar que ela não tem média nem variância. A média de $n$ deles tem a mesma distribuição que um
só. Em 20.000 médias, a metade do meio tem largura 1,960 para $n = 1$ e 1,958 para $n = 200$ (a exata é 2). O teorema pede uma
variância, e fala sério.

### No código

`montecarlo/limit.py`, `exact_distance`. A soma de $n$ esperas com taxa 1 é no máximo $x$ exatamente quando pelo menos $n$ eventos
aconteceram até $x$, e então a distribuição da soma vem da Poisson:

```python
terms = k * np.log(sums[inside])[:, None] - sums[inside][:, None] - logs
found[inside] = 1 - np.exp(terms).sum(axis=1)
```

## Estimativas de Monte Carlo

Um número que pode ser escrito como uma média pode ser calculado fazendo médias. Se $`\theta = \mathrm{E}\,g(X)`$, então

$$
\hat\theta = \frac1n \sum_{i=1}^{n} g(X_i), \qquad
\mathrm{dp}(\hat\theta) = \frac{\sigma_g}{\sqrt n},
$$

e pelo teorema central do limite o erro é quase normal. Atire dardos num quadrado. A fração que cai dentro de um quarto de círculo é
$\pi/4$ em média, e assim cada dardo vale 4 ou 0, com média $\pi$ e desvio padrão $\sqrt{\pi(4 - \pi)} = 1{,}642$.

### Exemplo resolvido

O que sobra de um pastel depois de duas mordidas? Ele era meio círculo de raio 10 cm, e cada mordida é um círculo de 3 cm ou de 2 cm em
torno de um ponto da borda. Atire $n$ migalhas na bandeja de 20 cm por 10 cm, e multiplique por 200 a fração que cai no pastel. Essa
área também tem fórmula, com as partes que dois círculos têm em comum, $50\pi - 13{,}235 - 6{,}016 = 137{,}828$, e assim a estimativa
pode ser corrigida (`python -m montecarlo estimate pastel`):

| Migalhas | Uma execução | Erro de 40 execuções | $\sigma/\sqrt n$ |
|---:|---:|---:|---:|
| 100 | 158,00 | 9,3544 | 9,2569 |
| 1.000 | 139,20 | 2,779 | 2,9273 |
| 10.000 | 138,88 | 0,89722 | 0,92569 |
| 100.000 | 138,19 | 0,34109 | 0,29273 |

O mesmo para os dardos e o $\pi$, com os erros medidos como barras e os esperados como uma linha. Cada passo são dez vezes mais dardos, e
meia unidade do logaritmo:

```mermaid
xychart-beta
    title "pi from darts, 40 runs"
    x-axis "darts" ["100", "1000", "10000", "100000"]
    y-axis "log10 of the error"
    bar [-0.77, -1.29, -1.76, -2.20]
    line [-0.78, -1.28, -1.78, -2.28]
```

### Custo

Mais um dígito custa cem vezes mais pontos. Numa reta, uma soma sobre pontos igualmente espaçados é muito melhor. Mas o erro do Monte
Carlo não depende do número de dimensões, e uma malha com 10 pontos de lado tem $10^{20}$ deles em 20 dimensões.

### Gastar melhor os pontos

O $\sqrt n$ fica, e $\sigma$ pode ser diminuído. Para $`\int_0^1 e^x\,dx = e - 1`$, quatro maneiras de gastar 100 cálculos da função
(`python -m montecarlo race`):

| Maneira | Ideia | Erro padrão | Pontos simples que valem um |
|---|---|---:|---:|
| plain | $e^U$ | 0,049197 | 1 |
| antithetic | $\frac12(e^U + e^{1 - U})$: quando um é grande demais, o outro é pequeno demais | 0,0088459 | 31 |
| control | $`e^U - 1{,}6903\,(U - \frac12)`$: o que passa da conta em $U$, cuja média é conhecida, é tirado de $e^U$ | 0,0062771 | 61 |
| stratified | um ponto em cada um de 100 pedaços iguais | 0,00051595 | 9.092 |

A última vence o próprio $\sqrt n$ para uma função suave de uma variável: o erro dela cai como $n^{-3/2}$.

## Erros comuns

- **Comparar sem um erro padrão.** "3,21 está perto de 3,2" não quer dizer nada antes de se saber que 20.000 sorteios erram por 0,0126.
- **Usar $\ln U$ quando $U$ pode ser 0.** O gerador dá números de 0 até logo abaixo de 1, e $1 - U$ nunca é 0.
- **Esperar que os dados fiquem normais.** Mais dados dão uma imagem mais nítida da mesma distribuição torta. É a média deles que fica
  normal.
- **Confiar em $n = 30$.** Depende da fonte.
- **Fazer a média do que não tem média.** Uma série longa de sorteios de Cauchy parece calma até que um sorteio mova tudo.
- **Escolher a semente depois de ver os resultados.**

## Confira o que aprendeu

1. O que $U = 0{,}9$ dá para a exponencial com $r = 0{,}5$, e para a Poisson com média 3,2? As somas da Poisson continuam com 0,7806 e
   0,8946.
2. Quantos dardos são precisos para um erro padrão de 0,001 em $\pi$? (Cerca de $1{,}642^2 \cdot 10^6 = 2{,}7$ milhões.)
3. Rode `python -m montecarlo limit raffle --sizes 200 1000 5000`. Onde as faixas ficam lisas? Quantos prêmios uma amostra tem em média
   ali?
4. Por que a ideia antitética não ajuda em $\int_0^1 (x - \frac12)^2 dx$?

## Referências

- MAGALHÃES, M. N.; LIMA, A. C. P. Noções de probabilidade e estatística. 7. ed. Edusp, 2011. As três distribuições.
- BUSSAB, W. O.; MORETTIN, P. A. Estatística básica. 5. ed. Saraiva, 2002. A distribuição da média da amostra.
- FELLER, W. An introduction to probability theory and its applications. 3. ed. Wiley, 1968. v. 1. A Poisson como limite da binomial, e
  o que ela descreve.
- BOX, G. E. P.; MULLER, M. E. A note on the generation of random normal deviates. The Annals of Mathematical Statistics, 29(2),
  610-611, 1958. Duas normais a partir de duas uniformes, em duas páginas.
- METROPOLIS, N.; ULAM, S. The Monte Carlo method. Journal of the American Statistical Association, 44(247), 335-341, 1949. O nome e a
  ideia.

Onde e quando cada entrada foi conferida está nas
[referências de probabilidade e estatística](../../docs/references/probability-and-statistics.md).
