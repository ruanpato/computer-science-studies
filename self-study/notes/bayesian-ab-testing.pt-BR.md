[English](bayesian-ab-testing.md) · **Português**

# Teste A/B bayesiano

Duas variantes da mesma coisa são mostradas a pessoas diferentes, e cada pessoa diz sim ou não. Qual variante tem a
maior taxa de sim, e quanto custa escolher agora? Este texto responde com duas posterioris Beta, põe a resposta ao
lado do teste z de duas proporções nas mesmas contagens, e mostra o que os dois fazem quando alguém olha os dados
várias vezes.

**Antes de ler:** a posteriori Beta de uma taxa, em
[atualização bayesiana de uma proporção](bayesian-updating.pt-BR.md), e o que são um teste e um valor-p, em
[intervalos de confiança e testes](../../probability-and-statistics/notes/intervals-and-tests.pt-BR.md).
**Neste repositório:** [teste A/B bayesiano](../bayesian-and-stochastic/ab-testing/README.pt-BR.md), em cima do
[modelo Beta-Binomial](../bayesian-and-stochastic/beta-binomial/README.pt-BR.md).

## Duas taxas, duas posterioris

A variante A foi vista por $n_A$ pessoas e $x_A$ disseram sim; o mesmo para B. As pessoas são outras e não influenciam
umas às outras, então cada taxa tem a própria posteriori. Com a mesma priori $\mathrm{Beta}(a_0, b_0)$ para as duas:

```math
A \sim \mathrm{Beta}(a, b) = \mathrm{Beta}(a_0 + x_A,\ b_0 + n_A - x_A),
\qquad
B \sim \mathrm{Beta}(c, d) = \mathrm{Beta}(a_0 + x_B,\ b_0 + n_B - x_B).
```

Aqui $A$ e $B$ são as próprias taxas desconhecidas. Tudo o que vem abaixo é uma pergunta sobre essas duas
distribuições independentes.

### Exemplo

O capitão Nestor tem duas placas no píer. "Balsa, 2 moedas" encheu 24 lugares com 200 pessoas que passaram, e "Balsa,
2 moedas. Quem pilota é a capivara" encheu 36 com outras 200. A partir da priori uniforme, $\mathrm{Beta}(1, 1)$:

| | contagem | taxa observada | posteriori | média | intervalo de 95% |
|---|---|---|---|---|---|
| A | 24/200 | 0,12 | $\mathrm{Beta}(25, 177)$ | 0,1238 | 0,0821 a 0,1724 |
| B | 36/200 | 0,18 | $\mathrm{Beta}(37, 165)$ | 0,1832 | 0,1330 a 0,2392 |

Os dois intervalos se sobrepõem. Isso não resolve a questão, porque intervalos que se sobrepõem ainda podem esconder
uma diferença clara. A pergunta é sobre $B - A$, então ela precisa da distribuição da diferença.

### No código

`Counts.posterior`, em `abtest/counts.py`, chama o `update` do modelo Beta-Binomial. `Difference`, em
`abtest/posterior.py`, tem a densidade, a função de distribuição e o intervalo de $B - A$.

## A probabilidade de B ser melhor

$P(B > A)$ é o volume das duas posterioris sobre a metade do quadrado em que a taxa de B é a maior. Há três caminhos
até ela.

### Por sorteios

Sorteie um par de taxas das posterioris, veja se a de B é maior e repita $D$ vezes. A proporção $\hat p$ dos pares em
que isso acontece estima $P(B > A)$, com erro padrão $`\sqrt{\hat p\,(1 - \hat p)/D}`$. Cem vezes mais sorteios dão mais
uma casa decimal.

### Por uma integral

Fixe a taxa de B em $x$. B é melhor quando A está abaixo de $x$, o que tem a probabilidade $F_A(x)$. Faça a média
sobre B:

```math
P(B > A) = \int_0^1 f_B(x)\, F_A(x)\, dx .
```

A densidade pode ser infinita em 0 ou em 1 quando um parâmetro é menor que 1. No logit $u = \ln\frac{x}{1 - x}$ esse
problema some: a densidade de $u$ é

```math
g(u) = \frac{e^{a u}}{(1 + e^{u})^{a + b}\, B(a, b)},
```

suave na reta inteira, com um pico em $\ln(a / b)$ e caudas que caem exponencialmente. Para uma função assim a regra
mais simples de todas, de passos iguais e pesos iguais, tem um erro que cai exponencialmente quando o passo diminui.
Cerca de 100 pontos dão dez casas decimais.

### Por uma soma

Quando $c$ é um número inteiro, a integral é uma soma finita. Dê a B mais um sucesso, e a função de distribuição dele
cai

```math
F_{c,d}(x) - F_{c+1,d}(x) = \frac{x^{c} (1 - x)^{d}}{c\, B(c, d)} .
```

Multiplique pela densidade de A e integre. O que resta é uma função beta:

```math
P(B_{c+1,d} > A) - P(B_{c,d} > A) = \frac{h}{c},
\qquad
h = \frac{B(a + c,\ b + d)}{B(a, b)\, B(c, d)} .
```

Comece em $c = 1$, onde $P(B > A) = B(a, b + d)/B(a, b)$, e some um passo de cada vez. Todos os termos são positivos,
então nada se cancela. O mesmo passo, dado ao longo das linhas e das colunas, preenche uma tabela para todos os pares
de contagens de uma vez, e é isso que torna baratos milhares de experimentos simulados.

### Exemplo

A foi mostrada a uma pessoa, que disse não. B foi mostrada a uma pessoa, que disse sim. A partir da priori uniforme,
$A \sim \mathrm{Beta}(1, 2)$ e $B \sim \mathrm{Beta}(2, 1)$, então $F_A(x) = 2x - x^2$ e $f_B(x) = 2x$:

```math
P(B > A) = \int_0^1 2x\,(2x - x^2)\,dx = \frac{4}{3} - \frac{1}{2} = \frac{5}{6} .
```

Pela soma, com $a = 1$, $b = 2$ e $d = 1$: em $c = 1$ ela vale $B(1, 3)/B(1, 2) = \frac{1/3}{1/2} = \frac{2}{3}$. O
passo até $c = 2$ soma $`B(2, 3)/\big(B(1, 2)\,B(1, 1)\big) = \frac{1/12}{1/2} = \frac{1}{6}`$. O total é $\frac{5}{6}$
outra vez.

Para as duas placas, $P(B > A) = 0{,}952654$. Uma rodada de 100.000 sorteios deu 0,952230, com erro padrão de
0,000674.

### Custo

Os sorteios custam $\Theta(D)$ para um erro da ordem de $D^{-1/2}$. A soma custa $\Theta(c)$. A integral custa uma
função beta incompleta por ponto, e o número de pontos não cresce com as contagens. Uma tabela de todos os $(n + 1)^2$
pares de contagens custa $\Theta(n^2)$ ao todo, uma constante para cada um.

### No código

`by_draws`, `by_quadrature`, `by_sum` e `as_fraction`, em `abtest/posterior.py`, e `table`, em `abtest/tables.py`.
`python -m abtest prob` mostra os três caminhos lado a lado.

## A perda esperada

Uma probabilidade não diz nada sobre tamanho. B pode ser melhor com probabilidade 0,95 e por quase nada. A **perda
esperada** de uma escolha é quanto da taxa ela entrega, em média sobre a posteriori. Ela conta 0 onde a escolha está
certa:

```math
L_A = E\big[\max(B - A,\ 0)\big],
\qquad
L_B = E\big[\max(A - B,\ 0)\big] .
```

Ela também tem forma fechada. Com $m_A$ e $m_B$ as duas médias, $`x\, f_{c,d}(x) = m_B\, f_{c+1,d}(x)`$, então um fator
$B$ dentro do valor esperado é mais um sucesso de B:

```math
E[B\, ; B > A] = m_B\, P(B_{c+1,d} > A) = m_B\, P(B > A) + \frac{h}{c + d} .
```

Para A o sinal do passo é o oposto, e a diferença dos dois é

```math
L_A = (m_B - m_A)\, P(B > A) + h \left( \frac{1}{a + b} + \frac{1}{c + d} \right) .
```

$L_B$ é a mesma coisa com as duas variantes trocadas. Uma conferência vem de graça: $\max(D, 0) - \max(-D, 0) = D$,
então $L_A - L_B = m_B - m_A$.

### Exemplo

No caso com uma pessoa em cada variante, $m_A = \frac13$, $m_B = \frac23$ e
$`h = B(3, 3)/\big(B(1, 2)\, B(2, 1)\big) = \frac{1/30}{1/4} = \frac{2}{15}`$. Então

```math
L_A = \frac13 \cdot \frac56 + \frac{2}{15} \cdot \frac23 = \frac{11}{30},
\qquad
L_B = -\frac13 \cdot \frac16 + \frac{2}{15} \cdot \frac23 = \frac{1}{30},
```

e a diferença é $\frac13$, a diferença das médias.

Para as duas placas, $L_A = 0{,}0601$ e $L_B = 0{,}0007$. Ficar com a capivara perde em média 0,7 passageiro em cada
1000 pessoas que passam, e ficar com a placa antiga perde 60.

### No código

`expected_losses` tem a forma fechada, `losses_by_quadrature` a integral e `loss_by_draws` a média dos sorteios.

## As mesmas contagens num teste z

O teste frequentista faz outra pergunta: se as duas taxas fossem iguais, com que frequência as contagens ficariam pelo
menos tão distantes? Com uma taxa para as duas, o melhor palpite é $q = (x_A + x_B)/(n_A + n_B)$, e

```math
z = \frac{x_B/n_B - x_A/n_A}{\sqrt{q\,(1 - q)\left(\frac{1}{n_A} + \frac{1}{n_B}\right)}}
```

fica perto de uma normal padrão quando as contagens não são pequenas. O valor-p bilateral é a probabilidade de
$\lvert z \rvert$ ou mais. O quadrado de $z$ é a estatística qui-quadrado da tabela de duas linhas e duas colunas.

### Exemplo

Para as placas, $q = 60/400 = 0{,}15$ e o erro padrão é $\sqrt{0{,}15 \cdot 0{,}85 \cdot 0{,}01} = 0{,}0357$. Então
$z = 0{,}06/0{,}0357 = 1{,}68$, e o valor-p é 0,0929. No nível de 5% o teste não rejeita.

Quatro perguntas do povoado de Vila Sossego, com três regras. O teste pede $p < 0{,}05$, a posteriori pede uma
vencedora com probabilidade de 0,975 ou mais, e a perda pede uma escolha que perca 0,005 ou menos:

| | A | B | $P(B > A)$ | $L_A$ | $L_B$ | valor-p | teste | posteriori | perda |
|---|---|---|---|---|---|---|---|---|---|
| balsa (`ferry`) | 24/200 | 36/200 | 0,9527 | 0,0601 | 0,0007 | 0,0929 | ninguém | ninguém | B |
| sopa (`soup`) | 100/1000 | 103/1000 | 0,5877 | 0,0070 | 0,0040 | 0,8242 | ninguém | ninguém | B |
| sino (`bell`) | 1/8 | 5/9 | 0,9601 | 0,3489 | 0,0034 | 0,0637 | ninguém | ninguém | B |
| coral (`choir`) | 90/1000 | 54/1000 | 0,0009 | 0,000003 | 0,0359 | 0,0018 | A | A | A |

O teste e a posteriori concordam nas quatro, e não é por acaso. Com uma priori vaga e muitas pessoas, $P(B > A)$ fica
perto de $\Phi(z)$, que é 1 menos o valor-p unilateral. As placas têm 0,9527 e 0,9536. Com as 17 tentativas do sino os
dois ficam mais distantes, 0,9601 e 0,9681. Uma probabilidade de 0,975 faz, portanto, o papel de um valor-p bilateral
de 0,05.

A regra da perda discorda porque pergunta outra coisa. As duas sopas são quase iguais, então qualquer uma serve, e a
regra fica com B quase sem evidência de que ela é melhor.

### O que cada número diz

| Número | Diz | Não diz |
|---|---|---|
| $P(B > A) = 0{,}95$ | dadas a priori e as contagens, B tem a maior taxa com essa probabilidade | por quanto; nem que 95% dessas afirmações estão certas quando a priori está errada |
| $L_B = 0{,}0007$ | ficar com B perde isso da taxa, em média sobre a posteriori | que B é melhor: ela também é pequena quando as duas são iguais |
| intervalo de credibilidade | a diferença está dentro com probabilidade 0,95, dada a priori | o que acontece com outra priori |
| valor-p 0,09 | com taxas iguais, 9 experimentos em 100 ficariam pelo menos tão distantes | que as taxas são iguais com probabilidade 0,09, nem que B é melhor com 0,91 |
| intervalo de confiança | a receita contém a diferença verdadeira em cerca de 95% dos experimentos | que este contém a diferença com probabilidade 0,95 |

### No código

`abtest/ztest.py` tem o teste, e `exact_size` soma a probabilidade de cada par de contagens que ele rejeita.
`python -m abtest cases` mostra a tabela.

## A priori conta como pessoas

Uma priori $\mathrm{Beta}(a_0, b_0)$ vale $a_0 + b_0$ pessoas em cada variante, vistas antes da primeira. A mesma
priori dos dois lados puxa as duas taxas para o mesmo lugar, então uma priori forte faz toda diferença parecer menor.
Para as placas:

| Priori | Vale | Média de $B - A$ | $P(B > A)$ | $L_B$ |
|---|---|---|---|---|
| $\mathrm{Beta}(0{,}5;\ 0{,}5)$, de Jeffreys | 1 | +0,0597 | 0,9539 | 0,0007 |
| $\mathrm{Beta}(1, 1)$, uniforme | 2 | +0,0594 | 0,9527 | 0,0007 |
| $\mathrm{Beta}(6, 44)$ | 50 | +0,0480 | 0,9382 | 0,0008 |
| $\mathrm{Beta}(60, 440)$ | 500 | +0,0171 | 0,8316 | 0,0016 |
| $\mathrm{Beta}(1200, 8800)$ | 10.000 | +0,0012 | 0,6018 | 0,0013 |

As quatro últimas linhas discordam sobre as mesmas 400 pessoas. Qual está certa depende do que se sabe sobre placas.
Se dezenas de placas anteriores tiveram todas taxas entre 0,09 e 0,15, então $\mathrm{Beta}(60, 440)$ as descreve, e a
priori uniforme, que acha uma taxa de 0,8 tão provável quanto uma de 0,12, não descreve. A próxima seção mostra quanto
esse erro custa.

## Olhar várias vezes

Ninguém espera pelo fim. Alguém olha as contagens depois de cada 50 pessoas em cada variante, e para quando há uma
vencedora.

```mermaid
flowchart LR
    S[mais 50 pessoas veem cada variante] --> L{a regra aponta<br/>uma vencedora?}
    L -- sim --> W[para e declara]
    L -- não --> M{ainda há pessoas?}
    M -- sim --> S
    M -- não --> N[termina sem vencedora]
```

### Quando as duas variantes são iguais

Sejam as duas taxas 0,12. Toda vencedora é um alarme falso. Com que frequência aparece um até cada olhada?

A resposta não precisa de simulação. Guarde uma tabela com a probabilidade de cada par de contagens que ainda está em
andamento. Um novo grupo de 50 espalha cada célula pelas linhas e pelas colunas por uma binomial. O que cai num par em
que a regra para é retirado e somado aos alarmes falsos. A simulação de 20.000 experimentos tem então um número exato
com que concordar.

| Olhadas | Pessoas em cada | teste z, $p < 0{,}05$ | posteriori, 0,975 | perda até 0,005 |
|---|---|---|---|---|
| 1 | 50 | 0,054 | 0,040 | 0,275 |
| 2 | 100 | 0,087 | 0,075 | 0,484 |
| 5 | 250 | 0,145 | 0,134 | 0,810 |
| 10 | 500 | 0,197 | 0,186 | 0,971 |
| 20 | 1000 | 0,251 | 0,241 | 0,9999 |

Com uma olhada no fim, em 1000 pessoas, o teste e a posteriori dão 0,050. Com vinte olhadas, os dois se enganam cerca
de uma vez em quatro. Os números de um experimento vagueiam, e cada olhada é mais uma chance de pegá-los longe do
meio. **A posteriori não é imune a isso.** O nível de 5% era uma promessa do teste, e as olhadas a quebraram. A
posteriori nunca fez essa promessa.

A regra da perda declara uma vencedora quase sempre. Com taxas iguais a escolha não custa nada, então, pela medida
dela, ela nunca erra.

### O que a posteriori promete

Suponha que as taxas venham mesmo da priori: para cada experimento, a natureza sorteia $A$ e $B$ dela. Sejam os dados
$y$ tudo o que foi visto até a regra parar. A decisão de parar foi tomada só com os dados, então, com
$\theta = (A, B)$, a probabilidade dela dado $y$ é a mesma para todo $\theta$. Ela aparece no numerador e no
denominador da regra de Bayes, e se cancela:

```math
p(\theta \mid y, \text{parou}) = \frac{p(\theta)\, p(y \mid \theta)\, p(\text{parou} \mid y)}
{\int p(\theta')\, p(y \mid \theta')\, p(\text{parou} \mid y)\, d\theta'} = p(\theta \mid y) .
```

Então, entre os experimentos que pararam afirmando "a vencedora é melhor com probabilidade 0,98", 98% das vencedoras
são melhores, não importa quantas olhadas houve. Isso é **calibração**, e é uma média sobre a priori. Ela não diz nada
sobre os experimentos com duas taxas iguais, que uma priori contínua nunca sorteia.

### E quando a priori está errada

A promessa tem uma condição: a priori da análise precisa ser a distribuição de onde as taxas vêm. Quebre a condição e
veja. Cada linha tem 20.000 experimentos com até 20 olhadas, e a regra que pede 0,975:

| As taxas vêm de | A priori é | Declarou | Afirmou | Acertou | Perda prometida | Perda real |
|---|---|---|---|---|---|---|
| $\mathrm{Beta}(1, 1)$ | $\mathrm{Beta}(1, 1)$ | 0,951 | 0,996 | 0,996 | 0,00009 | 0,00009 |
| $\mathrm{Beta}(60, 440)$ | $\mathrm{Beta}(1, 1)$ | 0,444 | 0,984 | 0,895 | 0,00016 | 0,00097 |
| $\mathrm{Beta}(60, 440)$ | $\mathrm{Beta}(60, 440)$ | 0,209 | 0,981 | 0,982 | 0,00009 | 0,00008 |

Na segunda linha as taxas verdadeiras são próximas uma da outra, e a priori uniforme não sabe disso. Ela leva a sério
as diferenças enormes do começo. Afirma 98% e acerta menos de 90%, e a perda real é cerca de seis vezes a prometida.

O número de olhadas volta a importar. Com as mesmas 1000 pessoas e a mesma priori errada, uma olhada no fim afirma
0,993 e acerta 0,982, e cem olhadas afirmam 0,981 e acertam 0,845. Uma priori errada faz pouco mal quando os dados são
muitos, e olhar cedo é decidir quando eles são poucos.

### O que fazer

- Decidir quantas pessoas são necessárias antes de começar, e olhar uma vez. As duas abordagens fazem então o que
  dizem.
- Para olhar mais de uma vez com um teste, usar um método feito para isso, que pede evidência mais forte em cada
  olhada.
- Para olhar mais de uma vez com uma posteriori, escolher a priori a partir de experimentos anteriores, e simular a
  regra com taxas plausíveis, como acima, antes de usá-la.

### No código

`abtest/looks.py`: `exact_equal` carrega a tabela, `simulate` joga os experimentos com as três regras nas mesmas
pessoas, `exact_drawn` acha os números calibrados sem sorteios, e `Runs.calibration` compara o que foi afirmado com o
que era verdade. `python -m abtest looks` e `python -m abtest worlds` mostram as tabelas.

## Erros comuns

- **Ler $1 - p$ como a probabilidade de B ser melhor.** O valor-p supõe que as taxas são iguais. Com uma priori vaga,
  $P(B > A)$ fica perto de 1 menos *metade* do valor-p bilateral, e com outra priori pode ficar longe disso.
- **Comparar dois intervalos a olho.** Os intervalos das duas taxas podem se sobrepor quando o intervalo da diferença
  não contém 0.
- **Tomar uma perda pequena por evidência.** A perda é pequena quando a escolha está certa, e também quando a escolha
  não importa.
- **Dizer que um teste bayesiano pode ser olhado à vontade.** Ele cumpre a promessa dele, em média sobre a priori, se
  a priori estiver certa. Ele não mantém a taxa de alarmes falsos.
- **Integrar sobre a posteriori larga.** Vista dos pontos da larga, a estreita é um degrau entre dois pontos. O
  `abtest` tira os pontos da mais estreita das duas.
- **Confiar no teste z com um punhado de sim.** Com uma taxa de 0,02 e 20 pessoas em cada variante, ele rejeita 0,0008
  das vezes em vez de 0,05.

## Teste o que aprendeu

1. A foi mostrada a uma pessoa, que disse sim, e B a uma pessoa, que disse não. Sem nenhuma integral, quanto vale
   $P(B > A)$ a partir da priori uniforme?
2. As duas variantes têm a posteriori $\mathrm{Beta}(1, 1)$. Por que cada perda esperada é $\frac16$?
3. Um relatório diz $P(B > A) = 0{,}96$ e $L_A = 0{,}0004$. Vale a pena trocar A por B?
4. A regra pede 0,975, as taxas são iguais e as olhadas nunca acabam. A proporção de alarmes falsos pode ficar em
   0,05? Experimente `python -m abtest looks --step 10 --looks 100`.
5. Em quais dos três mundos de `python -m abtest worlds` o teste z é calibrado, quando a afirmação é lida da
   posteriori no momento em que ele para? Por quê?

## Referências

Onde e quando cada entrada foi conferida está nas
[referências de estudo por conta própria](../../docs/references/self-study.md).

- GELMAN, A. et al. Bayesian Data Analysis. 3. ed. CRC Press, 2013. Modelos conjugados, e o papel da coleta dos dados
  numa análise.
- ARMITAGE, P.; MCPHERSON, C. K.; ROWE, B. C. Repeated Significance Tests on Accumulating Data. Journal of the Royal
  Statistical Society, Series A, 132(2), 1969. O que olhadas repetidas fazem com um teste.
- WASSERSTEIN, R. L.; LAZAR, N. A. The ASA Statement on p-Values: Context, Process, and Purpose. The American
  Statistician, 70(2), 129–133, 2016. O que um valor-p é e o que não é.
- ROUDER, J. N. Optional stopping: No problem for Bayesians. Psychonomic Bulletin & Review, 21(2), 301–308, 2014. A
  calibração de uma posteriori depois de qualquer regra de parada.
- DE HEIDE, R.; GRÜNWALD, P. D. Why optional stopping can be a problem for Bayesians. Psychonomic Bulletin & Review,
  28(3), 795–812, 2021. O que resta dela quando a priori não é a distribuição de onde as taxas vêm.
- DENG, A.; LU, J.; CHEN, S. Continuous Monitoring of A/B Tests without Pain: Optional Stopping in Bayesian Testing.
  In: IEEE International Conference on Data Science and Advanced Analytics, 243–252, 2016. A mesma questão em
  experimentos online.
- TREFETHEN, L. N.; WEIDEMAN, J. A. C. The Exponentially Convergent Trapezoidal Rule. SIAM Review, 56(3),
  385–458, 2014. Por que passos iguais bastam para a integral no logit.
