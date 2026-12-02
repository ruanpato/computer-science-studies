[English](markov-chain-monte-carlo.md) · **Português**

# Monte Carlo via cadeias de Markov

A regra de Bayes dá uma posteriori como priori vezes verossimilhança, dividida por um número que a faz somar 1. Esse
número é uma integral sobre todos os parâmetros, e na maioria dos modelos ninguém consegue calculá-la. O Monte Carlo via
cadeias de Markov (MCMC) sorteia da posteriori sem ele: constrói uma cadeia de Markov cuja distribuição estacionária é a
posteriori, e a deixa andar. Este texto explica por que isso funciona, três jeitos de fazer, e como perceber quando deu
errado.

**Antes de ler:** a [atualização bayesiana](bayesian-updating.pt-BR.md), e a distribuição estacionária e o balanço
detalhado das [cadeias de Markov](markov-chains.pt-BR.md#o-longo-prazo).
**Neste repositório:** o [MCMC do zero](../bayesian-and-stochastic/mcmc/README.pt-BR.md) calcula todos os números abaixo.

## Sorteios no lugar de integrais

Seja $p(x)$ uma densidade conhecida a menos de uma constante, como $`p(\theta \mid y) \propto p(y \mid \theta)\, p(\theta)`$.
O que se quer dela são médias: uma média, uma variância, a probabilidade de um intervalo. Com sorteios $x_1, \dots, x_n$ de
$p$,

```math
\mathrm{E}\, f(x) \approx \frac1n \sum_{t=1}^{n} f(x_t),
```

e isso também vale quando os sorteios vêm de uma cadeia de Markov com distribuição estacionária $p$. Eles não são
independentes, então é preciso um número maior deles, e os primeiros dependem de onde a cadeia começou, então são jogados
fora (o **aquecimento**).

Uma posteriori que já se conhece é um bom primeiro teste. Sir Pounce, o gato do escritório, quebrou 13 canecas em 20
passeios, depois de uma priori $\mathrm{Beta}(4, 6)$. A posteriori é $\mathrm{Beta}(17, 13)$, com média 0,5667 e desvio
padrão 0,0890. O amostrador recebe a priori vezes a verossimilhança e tem de achá-los.

## Metropolis-Hastings

### Como funciona

A partir do estado atual $x$:

1. **proponha** um estado $y$ de alguma distribuição $q(x, y)$, como uma normal em volta de $x$;
2. calcule a razão $`r = \dfrac{p(y)\, q(y, x)}{p(x)\, q(x, y)}`$;
3. **aceite** $y$ com probabilidade $\min(1, r)$. Se não, fique em $x$, e conte $x$ mais uma vez.

A constante de $p$ aparece em cima e embaixo, e se cancela. Um passo para cima é sempre aceito e um passo para baixo, às
vezes. Quando $q$ é simétrica ela também se cancela, e a regra é a de Metropolis, $r = p(y)/p(x)$.

### Por que funciona

A cadeia vai de $x$ a outro estado $y$ com probabilidade $P(x, y) = q(x, y) \min(1, r)$. Multiplique por $p(x)$:

```math
p(x)\, P(x, y) = p(x)\, q(x, y) \min\left(1, \frac{p(y)\, q(y, x)}{p(x)\, q(x, y)}\right)
= \min\big(p(x)\, q(x, y),\ p(y)\, q(y, x)\big).
```

O lado direito não muda quando $x$ e $y$ trocam de lugar, então $p(x) P(x, y) = p(y) P(y, x)$. Isso é o
[**balanço detalhado**](markov-chains.pt-BR.md#balanço-detalhado): flui tanto de $x$ para $y$ quanto de volta. Somando em
$x$,

```math
\sum_x p(x)\, P(x, y) = p(y) \sum_x P(y, x) = p(y),
```

então mais um passo não muda $p$, que é o que estacionária quer dizer. Se as propostas conseguem chegar a todo lugar em que
$p > 0$, a distribuição estacionária é uma só. Com estados contínuos as somas viram integrais, e o argumento é o mesmo.

### Exemplo resolvido: três estados

O gato escolhe um petisco com pesos 1 (atum), 2 (queijo) e 3 (pastel). A proposta é um dos outros dois petiscos, com
probabilidade $\frac12$ cada. Do queijo para o atum a razão é $\frac12$, e do pastel para o queijo é $\frac23$:

```mermaid
flowchart LR
    s0((atum))
    s1((queijo))
    s2((pastel))
    s0 -->|0,5| s1
    s0 -->|0,5| s2
    s1 -->|0,25| s0
    s1 -->|0,25| s1
    s1 -->|0,5| s2
    s2 -->|0,1667| s0
    s2 -->|0,3333| s1
    s2 -->|0,5| s2
```

O alvo é $(\frac16, \frac13, \frac12)$. O fluxo do atum para o queijo é $\frac16 \cdot \frac12 = \frac1{12}$, e o de volta é
$\frac13 \cdot \frac14 = \frac1{12}$. Entre o atum e o pastel eles são $\frac16 \cdot \frac12$ e $\frac12 \cdot \frac16$, e
entre o queijo e o pastel, $\frac13 \cdot \frac12$ e $\frac12 \cdot \frac13$. A regra comparou pesos dois a dois, e nunca
somou $1 + 2 + 3$.

### Exemplo resolvido: um passo numa posteriori

Nas canecas, $p(x) \propto x^{16}(1 - x)^{12}$. De $x = 0{,}5$ a proposta é $y = 0{,}6$:

$$
r = \left(\frac{0{,}6}{0{,}5}\right)^{16} \left(\frac{0{,}4}{0{,}5}\right)^{12} = 18{,}488 \cdot 0{,}06872 = 1{,}2705,
$$

então o passo é aceito. De 0,6 de volta a 0,5 a razão é $1/1{,}2705 = 0{,}7871$, e ele seria aceito 79 vezes em 100. No
código a razão é uma diferença de logaritmos, porque um produto de muitas verossimilhanças não cabe num double.

### A correção de Hastings

Suponha que o parâmetro é positivo, e que a proposta o multiplica: $y = x e^{s z}$, com $z$ uma normal padrão. A densidade
de $y$ é a normal de $\ln y$ dividida por $y$, então $q(y, x)/q(x, y) = y/x$, e a razão precisa desse fator. Sem ele a
cadeia ainda se acomoda, em $p(x)/x$ em vez de $p(x)$. Uma Gama de média 3 sai com média 2, e nada nos traços parece
errado. Os testes rodam as duas versões.

### Que tamanho deve ter um passo?

Passos pequenos demais são quase sempre aceitos e não vão a lugar nenhum. Passos grandes demais são quase sempre
rejeitados. Nas canecas, com quatro cadeias de 5.000 sorteios para cada escala:

| escala | aceitos | lag 1 | sorteios efetivos |
|---:|---:|---:|---:|
| 0,05 | 98,1% | 0,998 | 16 |
| 0,6 | 81,9% | 0,882 | 1.047 |
| 2,4 | 44,1% | 0,616 | 4.712 |
| 10 | 12,6% | 0,845 | 1.703 |
| 30 | 4,2% | 0,943 | 487 |

A escala está em unidades da largura da posteriori. Para um alvo normal e passos normais de escala $s$, a parte aceita é
exatamente $\frac2\pi \arctan\frac2s$, que dá 44% para $s = 2{,}4$. A melhor parte cai com o número de parâmetros, em
direção a 23%. O programa procura uma parte de 44% com um parâmetro e de 35% com dois. Ele muda a escala durante o
aquecimento e depois a fixa: uma cadeia que se adapta ao próprio passado deixa de ser uma cadeia de Markov.

### Custo

Um cálculo da densidade por sorteio. A distância percorrida por um passeio aleatório cresce com a raiz quadrada do número
de passos, então uma posteriori estreita pede muitos deles.

### No código

`mcmc/samplers.py`, `metropolis`, para todas as cadeias de uma vez:

```python
accept = np.log1p(-rng.random(chains)) < ratio
state[accept] = proposal[accept]
```

Um parâmetro com limites é sorteado numa coordenada sem eles, $\ln\frac{p}{1 - p}$ para uma probabilidade e
$\ln \sigma^2$ para uma variância. A densidade ganha então o fator da mudança de variável, $p(1 - p)$ ou $\sigma^2$.

## Amostragem de Gibbs

### Como funciona

Divida os parâmetros em blocos, e sorteie um bloco por vez da distribuição dele **dados todos os outros**. Uma rodada por
todos os blocos é uma **varredura**. Ela precisa de um modelo cujas distribuições condicionais sejam conhecidas.

### Por que funciona

Uma atualização do bloco $a$ dado o resto $b$ vai de $(a, b)$ a $(a', b)$ com probabilidade $p(a' \mid b)$. Então

```math
p(a, b)\, p(a' \mid b) = p(b)\, p(a \mid b)\, p(a' \mid b),
```

que é igual quando $a$ e $a'$ trocam de lugar. Cada atualização satisfaz o balanço detalhado, então cada uma deixa $p$ como
está, e uma depois da outra também. Ela também é um Metropolis-Hastings com a condicional como proposta: a razão é sempre
1, e nada é rejeitado.

Uma atualização sozinha não chega a todo lugar, já que $b$ nunca muda. A varredura chega, se os blocos não a prenderem. Dois
parâmetros que têm de ser sempre iguais a prenderiam, porque nenhum pode se mover sozinho.

### Exemplo resolvido: uma normal com média e variância desconhecidas

A feira de Brejo vende pastéis de 120 gramas, dizem. Doze foram pesados:
118, 124, 109, 131, 97, 122, 115, 127, 103, 120, 112 e 126, com média $\bar y = 117$ e quadrados em volta dela que somam
1.150. A priori é $\sigma^2 \sim \text{Gama-Inversa}(a, b)$ e $\mu \mid \sigma^2 \sim N(m, \sigma^2/k)$, com
$m = 120$, $k = 1$, $a = 2$ e $b = 200$.

Multiplicar a priori pela verossimilhança e guardar o que depende de cada parâmetro dá as duas condicionais:

$$
\mu \mid \sigma^2, y \sim N\left(m', \frac{\sigma^2}{k'}\right), \qquad
\sigma^2 \mid \mu, y \sim \text{Gama-Inversa}\left(a + \frac{n + 1}{2},
b + \frac12 \Big[\sum_i (y_i - \mu)^2 + k(\mu - m)^2\Big]\right),
$$

com $k' = k + n = 13$ e $m' = (km + n\bar y)/k' = 117{,}23$. Uma varredura são duas linhas de código.

Esta priori é conjugada, então a resposta também é conhecida:

$$
a' = a + \frac n2 = 8, \qquad b' = b + \frac{1150}{2} + \frac{k n (\bar y - m)^2}{2k'} = 779{,}15,
$$

a variância é $\text{Gama-Inversa}(a', b')$ com média $b'/(a' - 1) = 111{,}31$, e o peso médio segue uma t de Student com
$2a'$ graus de liberdade em volta de 117,23, com desvio padrão $\sqrt{b'/(k'(a' - 1))} = 2{,}926$. Os 120 gramas prometidos
estão dentro do intervalo de 95%, de 111,43 a 123,03. Quatro cadeias de 5.000 varreduras dão 117,23 e 110,81, dentro dos
erros de Monte Carlo delas, e quase todo sorteio conta como um independente.

### Quando ela é lenta

Com duas coordenadas normais de correlação $\rho$, as condicionais são $x \mid y \sim N(\rho y, 1 - \rho^2)$ e a mesma coisa
para $y$. Ponha uma na outra: depois de uma varredura, $x' = \rho^2 x + \text{ruído}$. A autocorrelação no lag $k$ é
$\rho^{2k}$, 0,9025 no lag 1 para $\rho = 0{,}95$. Os passos seguem os eixos e o morro é diagonal, então eles são curtos.

### Variáveis discretas

A condicional de uma variável discreta se acha tentando cada um dos valores dela. Ponha cada um na probabilidade conjunta
com todo o resto fixo, e sorteie em proporção aos resultados. Numa rede bayesiana, só importam os fatores que mencionam a
variável: a tabela dela e as dos seus filhos. A função `categorical` de `mcmc/samplers.py` sorteia a partir de pesos dados
como logaritmos, e um teste amostra uma rede de três variáveis com ela.

### No código

`mcmc/samplers.py`, `gibbs`, recebe uma lista de atualizações. Cada uma escreve valores novos nas suas colunas:

```python
def mean(state, rng):
    spread = np.sqrt(np.exp(state[:, 1]) / self.k)
    state[:, 0] = self.m + spread * rng.standard_normal(len(state))
```

## Monte Carlo hamiltoniano

Um passeio aleatório esquece a direção a cada passo. O **Monte Carlo hamiltoniano** a mantém por um tempo, com o gradiente
de $\ln p$.

### Como funciona

Dê ao estado um momento $v$, uma normal padrão, e defina a energia $H = -\ln p(x) + \frac12 v^2$. Pense numa bola sobre uma
superfície de altura $-\ln p$. O movimento dela conserva a energia, e o **leapfrog** o segue em passos de tamanho
$\varepsilon$:

$$
v \leftarrow v + \frac\varepsilon2 \nabla \ln p(x), \qquad x \leftarrow x + \varepsilon v, \qquad
v \leftarrow v + \frac\varepsilon2 \nabla \ln p(x).
$$

Depois de $L$ saltos, aceite o fim com probabilidade $\min(1, e^{H - H'})$, e sorteie um momento novo.

### Por que funciona

O leapfrog pode ser desfeito: vire o momento ao contrário, e os mesmos passos voltam. Ele também conserva volumes, já que
cada linha dele desloca uma variável por uma função da outra. Então ele é uma proposta simétrica para o par $(x, v)$, cuja
densidade é $e^{-H}$, e a aceitação é a de Metropolis. Esquecer $v$ deixa os sorteios de $x$. Com o movimento exato nada
seria rejeitado; os erros do leapfrog são pequenos, e a aceitação os corrige sem deixar nenhum viés.

### Exemplo resolvido

No cume estreito com $\rho = 0{,}95$, quatro cadeias de 5.000 sorteios:

| amostrador | aceitos | sorteios efetivos | cálculos |
|---|---:|---:|---:|
| Metropolis | 34,0% | 266 | 24.084 |
| Gibbs | 100% | 963 | 48.000 |
| Hamiltoniano, 10 saltos | 85,0% | 51.094 | 264.084 |

Os sorteios do Metropolis têm um R-hat de 1,011 e seriam recusados. Cada sorteio hamiltoniano custa onze cálculos e vale
muito mais que onze sorteios dos outros. Os sorteios efetivos são mais que os 20.000 feitos porque os consecutivos caem em
lados opostos, o que torna a média deles melhor que a de sorteios independentes. Na posteriori fácil dos pastéis, o Gibbs
ganha: 376 sorteios efetivos por mil cálculos, contra 31.

## Deu certo?

A teoria é sobre uma cadeia que anda para sempre. Os diagnósticos olham os sorteios de uma que parou.

### O traço

O valor contra o tempo, com várias cadeias a partir de começos distantes. Quando está tudo bem as cadeias se sobrepõem e
parecem grama. Uma onda lenta é uma cadeia que se move pouco demais, e faixas paralelas são cadeias que nunca se
encontraram.

### Autocorrelação e tamanho efetivo da amostra

Com autocorrelações $\rho_k$, a média de $n$ sorteios tem variância

```math
\frac{\sigma^2}{n}\, \tau, \qquad \tau = 1 + 2 \sum_{k \ge 1} \rho_k,
```

como se houvesse só $n/\tau$ sorteios independentes, o **tamanho efetivo da amostra**. Para o Gibbs no cume,
$\tau = \frac{1 + \rho^2}{1 - \rho^2} = 19{,}5$, e 20.000 sorteios valem 1.025.

Os $\rho_k$ estimados em lags distantes são só ruído. Numa cadeia reversível as somas $\rho_{2j} + \rho_{2j+1}$ são
positivas e nunca crescem, então a soma é cortada no primeiro par que não é positivo (a regra de Geyer).

### R-hat

Tome $M$ cadeias de $n$ sorteios. Seja $W$ a média das variâncias delas, e $B/n$ a variância das médias. Se as cadeias viram
a mesma distribuição, $W$ já é a variância do todo. Se não, as médias somam a ela:

$$
\hat R = \sqrt{\frac{\frac{n - 1}{n} W + \frac Bn}{W}}.
$$

Cada cadeia é antes cortada em duas metades, para que uma que deriva discorde de si mesma. O conselho usual é ter
$\hat R < 1{,}01$ para toda quantidade, e pelo menos 400 sorteios efetivos. A versão com **postos** troca os sorteios pelos
quantis normais dos postos deles, e fica com o maior de dois valores: um para o lugar das cadeias, e outro para a dispersão
delas. Ela também serve para distribuições sem variância.

**Exemplo resolvido.** Duas cadeias: 0, 2, 0, 2 e 2, 4, 2, 4. As quatro metades têm médias 1, 1, 3, 3 e variância 2 cada,
então $W = 2$, $B/n = \frac43$ e $n = 2$. Daí $\hat R = \sqrt{(1 + \frac43)/2} = \sqrt{7/6} = 1{,}0801$.

### O que eles não conseguem mostrar

A posteriori `hills` tem metade da massa em volta de $-6$ e metade em volta de 6. Com passos de 0,9 nenhuma cadeia atravessa
o vale, e cada uma sozinha parece perfeita: o traço é grama, e a autocorrelação morre depois de 20 sorteios. Quatro cadeias
de começos distantes dão $\hat R = 6{,}5$, porque há duas de cada lado. Se as quatro tivessem começado do mesmo lado,
$\hat R$ seria 1. Os diagnósticos conseguem mostrar que algo está errado, e nunca que está tudo certo.

### Quão perto da resposta exata?

O **erro padrão de Monte Carlo** de uma média é $\sigma/\sqrt{\text{tamanho efetivo}}$. Toda comparação do trabalho tem uma
tolerância de 4,5 deles, como explica [o simulado contra o exato](markov-chains.pt-BR.md#o-simulado-contra-o-exato). Uma
variância é a média de $(x - \mu)^2$, e a probabilidade de um intervalo é a média de uma função que vale 0 ou 1, então cada
uma tem o seu próprio erro e o seu tamanho efetivo.

### No código

`mcmc/diagnostics.py`: `autocorrelation`, pela transformada rápida de Fourier; `effective_size`, `rhat`, `rank_rhat` e
`standard_error`.

## Uma posteriori sem forma fechada

A que distância da borda uma caneca está a salvo? Canecas ficaram em seis distâncias, oito em cada uma, e Sir Pounce quebrou
8, 7, 5, 3, 1 e 0 delas. O modelo é uma [regressão logística](logistic-regression-and-naive-bayes.pt-BR.md): o logit da
probabilidade é $a + bz$, com $z$ a distância a partir de 15 cm em dezenas de centímetros, e prioris normais de desvio
padrão 2,5. Nenhuma priori é conjugada dela, e as condicionais não são distribuições com nome, então não há um amostrador de
Gibbs fácil. O Metropolis não se importa.

Com dois parâmetros, a resposta exata ainda se acha somando a densidade numa malha de $401 \times 401$ pontos: $a$ tem média
$-0{,}632$ e $b$ tem média $-2{,}871$. Com dez parâmetros a malha teria $401^{10}$ pontos, e o amostrador precisaria de
algumas linhas a mais. É por isso que ele existe.

## Erros comuns

- Descartar os passos rejeitados. Ficar faz parte da regra: sem os estados repetidos, a cadeia tem outra distribuição.
- Esquecer a proposta na razão quando ela não é simétrica, ou o fator da mudança de variável ao sortear um logaritmo ou um
  logit.
- Ajustar a escala enquanto se guardam os sorteios.
- Rodar uma cadeia só, ou várias a partir do mesmo lugar.
- Ficar com um sorteio em cada dez "para torná-los independentes". Isso joga informação fora; o tamanho efetivo já conta a
  correlação.
- Dar mais dígitos do que o erro de Monte Carlo permite.

## Teste-se

1. No exemplo dos petiscos, qual é a probabilidade de ficar com o pastel? (Resposta: as duas propostas são rejeitadas com
   probabilidade $1 - \frac13$ e $1 - \frac23$, então
   $\frac12 \cdot \frac23 + \frac12 \cdot \frac13 = \frac12$.)
2. Uma cadeia tem $\rho_k = 0{,}5^k$. Quantos sorteios independentes valem 9.000 dos sorteios dela? (Resposta: $\tau = 3$,
   então 3.000.)
3. Rode `./run self-study/bayesian-and-stochastic/mcmc run sample hills --scale 0.3 --seed 1` e depois com `--scale 4`. Que
   linhas do relatório mudam, e qual você leria primeiro?
4. Por que a amostragem de Gibbs nunca rejeita? Escreva a razão de Metropolis-Hastings com $q = p(a' \mid b)$.

## Referências

- METROPOLIS, N. et al. Equation of State Calculations by Fast Computing Machines. The Journal of Chemical Physics, 21(6),
  1087–1092, 1953. A regra para propostas simétricas.
- HASTINGS, W. K. Monte Carlo sampling methods using Markov chains and their applications. Biometrika, 57(1), 97–109, 1970.
  A razão com a proposta dentro.
- GEMAN, S.; GEMAN, D. Stochastic Relaxation, Gibbs Distributions, and the Bayesian Restoration of Images. IEEE
  Transactions on Pattern Analysis and Machine Intelligence, PAMI-6(6), 721–741, 1984. A amostragem de Gibbs, para imagens.
- GELFAND, A. E.; SMITH, A. F. M. Sampling-Based Approaches to Calculating Marginal Densities. Journal of the American
  Statistical Association, 85(410), 398–409, 1990. A amostragem de Gibbs para posterioris.
- DUANE, S. et al. Hybrid Monte Carlo. Physics Letters B, 195(2), 216–222, 1987. O movimento com energia conservada como
  proposta.
- GELMAN, A.; RUBIN, D. B. Inference from Iterative Simulation Using Multiple Sequences. Statistical Science, 7(4), 457–472,
  1992. Várias cadeias, e o R-hat.
- GEYER, C. J. Practical Markov Chain Monte Carlo. Statistical Science, 7(4), 473–483, 1992. Onde cortar a soma das
  autocorrelações.
- VEHTARI, A. et al. Rank-Normalization, Folding, and Localization: An Improved $\hat R$ for Assessing Convergence of MCMC.
  Bayesian Analysis, 16(2), 667–718, 2021. Os postos, as duas metades e os limiares.
- ROBERTS, G. O.; GELMAN, A.; GILKS, W. R. Weak convergence and optimal scaling of random walk Metropolis algorithms. The
  Annals of Applied Probability, 7(1), 110–120, 1997. A parte de propostas aceitas em muitas dimensões.
- GELMAN, A. et al. Bayesian Data Analysis. 3. ed. CRC Press, 2013. O modelo normal com a priori conjugada, e os
  amostradores com exemplos.

Onde e quando cada entrada foi conferida está nas [referências de estudo por conta própria](../../docs/references/self-study.md).
