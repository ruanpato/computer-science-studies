[English](comparing-heuristics.md) · **Português**

# Comparar heurísticas

Uma busca que lança dados dá outra resposta a cada vez, e um mapa pode combinar com uma busca que é ruim na maioria dos outros. Então "A é
melhor do que B" é uma frase sobre muitas execuções e muitos mapas, e pede mais do que duas médias. Este texto vai do plano de um experimento
às conclusões dele: o que contar como uma observação, os testes de postos para duas e para muitas técnicas, o que fazer com muitas comparações, e
como dizer quão grande é uma diferença.

**Antes de ler:** como as buscas funcionam e o que é o orçamento delas, em [Heurísticas de busca](search-heuristics.pt-BR.md); o que são um valor-p e um
intervalo, em [Intervalos de confiança e testes](../../probability-and-statistics/notes/intervals-and-tests.pt-BR.md).
**Neste repositório:** [comparação estatística das heurísticas de busca](../heuristic-comparison/README.pt-BR.md), cujos comandos rodam os exemplos
abaixo. A saída deles é em inglês.

## O plano

```mermaid
flowchart LR
    Q[pergunta] --> P[plano: mapas, orçamento,<br/>execuções, testes, nível]
    P --> R[execuções]
    R --> O[um número por<br/>mapa e técnica]
    O --> F{Friedman:<br/>alguma diferença?}
    F -- não --> S[parar]
    F -- sim --> W[Wilcoxon<br/>para cada par]
    W --> H[correção de Holm]
    H --> E[quão grande?<br/>efeitos e intervalos]
```

O plano é escrito antes das execuções. Depois de vê-las, é fácil demais escolher o resumo, os mapas ou o teste em que a favorita ganha, e não
perceber. Quase toda busca ganha em alguns mapas, e os teoremas
[*no free lunch*](search-heuristics.pt-BR.md#comparar-de-forma-justa) dizem por que isso não é um acaso.

### O que é uma observação

A pergunta costuma ser "que busca devo usar num mapa que ainda não vi?". A resposta generaliza dos mapas que foram tentados para outros, então a
amostra são os *mapas*. Se há 24 mapas, há 24 observações, por mais execuções que cada um tenha tido.

As execuções num mapa têm o mapa em comum. Quinze execuções dizem que comprimento têm os percursos de A *neste mapa*, e mais quinze dizem isso com
mais precisão. Elas não podem dizer o que acontece em outros mapas. Tomá-las por observações independentes é *pseudorreplicação*, o nome que
Hurlbert deu a isso na ecologia. Quinze folhas de uma árvore não são quinze árvores.

Então: muitas execuções, depois um número para cada mapa e técnica, como a mediana, e então o teste nesses números. Numa simulação com duas
buscas que são igualmente boas no conjunto de todos os mapas, e cada uma melhor em alguns, esta é a frequência com que um teste no nível de 5%
diz que elas diferem:

```text
$ python -m comparison pitfall
Two techniques that are equally good, on 24 instances, 4,000 times
  runs  pairs: medians  false alarms  pairs: every run  false alarms
     1              24          4.7%                24          4.7%
     5              24          5.1%               120         18.8%
    15              24          4.9%               360         40.4%
    50              24          4.7%              1200         63.6%

  None is better over all the instances. A test at the level of 5% may say that they differ in 5% of the
  experiments; with 24 pairs the exact one does in 4.91%.
  Here each one is better on some instances. Taking every run for a pair breaks the promise, and more
  runs make it worse: they say more and more about the same 24 instances, and nothing about others.
```

Mais execuções pioram o jeito errado. Os testes ficam cada vez mais seguros de uma diferença que existe, nestes 24 mapas e não em geral.

## Duas técnicas: os postos sinalizados

### Como funciona

Em cada mapa, tome a diferença $d_i$ entre as duas técnicas. O teste de Wilcoxon usa os sinais das diferenças e a *ordem* dos tamanhos delas:

1. dê aos tamanhos $`\lvert d_i \rvert`$ os postos de 1 para cima; tamanhos iguais dividem a média dos postos deles;
2. some os postos das diferenças positivas, $W^+$, e os das negativas, $W^-$;
3. se as técnicas são iguais, cada posto tem o seu sinal por uma moeda lançada. O valor-p é a probabilidade de que $2^n$ lançamentos igualmente
   prováveis deixem as somas pelo menos tão longe uma da outra.

Os pares são por mapa, o que tira da comparação o tamanho e a dificuldade do mapa. Nenhuma distribuição normal é necessária. O necessário é que, sem
diferença entre as técnicas, $d_i$ e $-d_i$ sejam igualmente prováveis.

### Exemplo resolvido

Em seis mapas, A foi 4, 1, 6, 2 e 5 mais curta, e uma vez 3 mais longa:

| Mapa | $d$ | posto de $`\lvert d \rvert`$ | sinal |
|---|---:|---:|:---:|
| 1 | −4 | 4 | − |
| 2 | −1 | 1 | − |
| 3 | 3 | 3 | + |
| 4 | −6 | 6 | − |
| 5 | −2 | 2 | − |
| 6 | −5 | 5 | − |

$W^+ = 3$ e $W^- = 18$. Os postos positivos são algum subconjunto de $`\{1, 2, 3, 4, 5, 6\}`$, e há $2^6 = 64$. Os que têm soma de no máximo 3 são
$`\{\}`$, $`\{1\}`$, $`\{2\}`$, $`\{3\}`$ e $`\{1, 2\}`$: cinco, e mais cinco estão igualmente longe do outro lado. O valor-p é $`10/64 = 0{,}156`$.
Cinco vitórias em seis não são muita evidência.

```text
$ python -m comparison signs -4 -1 3 -6 -2 -5
Wilcoxon's signed ranks for 6 differences, zeros by pratt
  difference  rank  sign
  -4             4     -
  -1             1     -
  3              3     +
  -6             6     -
  -2             2     -
  -5             5     -

  The ranks add up to 3 with a plus and 18 with a minus.
  Of the 2^6 = 64 ways to give them signs, 10 are as far apart: p = 5/32 = 0.1562.
  effect -0.71; shift -3, 95% interval from -6 to 3
```

Mesmo seis vitórias em seis só dão $`2/64 = 0{,}031`$, e cinco em cinco $`2/32 = 0{,}0625`$. Com cinco mapas, nenhum resultado chega ao nível de 5%.

### Contar sem listar

Para 24 mapas há 16.777.216 subconjuntos. As somas deles são contadas acrescentando um posto por vez, como se conta troco com moedas. Seja $`c_r(s)`$
o número de subconjuntos dos $r$ primeiros postos com a soma $s$. Um subconjunto ou tem o posto $r$ ou não tem:

```math
c_r(s) = c_{r-1}(s) + c_{r-1}(s - r) , \qquad c_0(0) = 1 .
```

Isso serve também para postos divididos. Eles terminam em meio, então o programa conta em meios. Para muitos pares a soma é quase normal, com média
$n(n+1)/4$ e variância $n(n+1)(2n+1)/24$ sem empates, e tabelas e programas usam isso.

### Uma diferença de zero

Duas buscas muitas vezes acham o mesmo percurso, e zero não tem sinal. Há duas regras usuais. A *de Wilcoxon* tira os zeros antes e dá postos aos outros
a partir de 1. A *de Pratt* dá postos a tudo, e depois tira os zeros, de modo que a menor diferença de verdade tem o posto depois dos deles. Com as
diferenças 0, 2, −3 e 5 a primeira dá os postos 1, 2, 3 e a segunda 2, 3, 4. A regra de Wilcoxon tem uma propriedade estranha: um zero que vira uma
diferença positiva pequena pode tornar *mais fraca* a evidência de um deslocamento positivo, porque todos os outros postos mudam. Com 0, −4, −6, 10, −9
e 11, a soma dos postos positivos é pelo menos tão grande em $`13/32 = 0{,}406`$ dos jeitos, e com 0,5 no lugar do zero em $`27/64 = 0{,}422`$. O trabalho
usa a de Pratt, e `run choices` mostra que aqui as conclusões são as mesmas com as duas.

## Muitas técnicas: Friedman

### Como funciona

Com $k$ técnicas, dê postos a elas em cada mapa, com 1 para o percurso mais curto. Se todas são iguais, toda ordem é igualmente provável, e os postos
médios $`\bar R_1, \dots, \bar R_k`$ em $n$ mapas ficam perto de $(k + 1)/2$. A estatística mede quão longe eles estão:

```math
\chi^2_F = \frac{12\, n}{k(k+1)} \sum_{j=1}^{k} \left(\bar R_j - \frac{k+1}{2}\right)^2
```

Ela é comparada com um qui-quadrado de $k - 1$ graus de liberdade. Dividida pelo maior valor possível dela, $n(k - 1)$, é o *W de Kendall*: 0 quando os
mapas não concordam nada, e 1 quando todos têm a mesma ordem.

### Exemplo resolvido

Três técnicas em quatro mapas:

| Mapa | A | B | C | postos |
|---|---:|---:|---:|:---:|
| 1 | 10 | 12 | 15 | 1, 2, 3 |
| 2 | 20 | 21 | 29 | 1, 2, 3 |
| 3 | 33 | 31 | 40 | 2, 1, 3 |
| 4 | 41 | 44 | 50 | 1, 2, 3 |

Os postos médios são 1,25, 1,75 e 3, em torno de 2. Então

```math
\chi^2_F = \frac{12 \cdot 4}{3 \cdot 4} \left( 0{,}75^2 + 0{,}25^2 + 1^2 \right) = 4 \cdot 1{,}625 = 6{,}5 , \qquad W = \frac{6{,}5}{4 \cdot 2} = 0{,}81 .
```

Um qui-quadrado com 2 graus de liberdade é pelo menos 6,5 com probabilidade $`e^{-3{,}25} = 0{,}039`$. Listar os $6^4 = 1296$ jeitos de ordenar as quatro
linhas dá exatamente $`54 / 1296 = 0{,}042`$: a aproximação já é boa para tabelas pequenas.

O teste diz que *alguma* técnica difere. Quais é a próxima pergunta.

## Muitos pares: Holm

Oito técnicas fazem $8 \cdot 7 / 2 = 28$ pares. Se nada difere e cada par é testado a 5%, algo é achado em muitos experimentos: com 28 testes
independentes seria em $`1 - 0{,}95^{28} = 76\%`$ deles. O nível deve ser da *família* inteira de afirmações.

A correção de *Bonferroni* testa cada um de $m$ pares em $\alpha / m$. A de *Holm* vai melhor com a mesma promessa. Ela vai do menor valor-p para cima e
compara o primeiro com $\alpha / m$, o segundo com $\alpha / (m - 1)$, e assim por diante, e para no primeiro que é grande demais.

Por que funciona: olhe para as hipóteses verdadeiras, $m_0$ delas, e para a primeira destas que o procedimento encontra. Antes dela havia no máximo
$m - m_0$ outras, então ela foi comparada com no máximo $\alpha / m_0$. A probabilidade de que algum de $m_0$ valores-p seja tão pequeno é no máximo
$`m_0 \cdot \alpha / m_0 = \alpha`$, também quando os testes dependem uns dos outros, como dependem pares com uma técnica em comum.

**Exemplo resolvido.** Os valores-p 0,01, 0,04, 0,03 e 0,005. Em ordem, eles são multiplicados por 4, 3, 2 e 1:

| p | vezes | produto | corrigido: nunca menor do que o anterior |
|---:|---:|---:|---:|
| 0,005 | 4 | 0,02 | 0,02 |
| 0,01 | 3 | 0,03 | 0,03 |
| 0,03 | 2 | 0,06 | 0,06 |
| 0,04 | 1 | 0,04 | 0,06 |

A 5%, os dois primeiros são afirmados. O último fica abaixo de 0,05 sozinho, e mesmo assim não é afirmado, porque o terceiro não foi.

## Quão grande é a diferença

Um valor-p mistura o tamanho de uma diferença com o número de mapas. Com 24 mapas, ganhar em todos dá $2/2^{24}$, por um fio ou por um quilômetro. Três
números dizem mais:

- **vitórias, empates e derrotas** nos mapas;
- a **correlação bisserial por postos**, $`(W^- - W^+) / (W^- + W^+)`$: a parte dos postos que fala por A, menos a parte que fala por B. Ela é
  $`15/21 = 0{,}71`$ no exemplo dos seis mapas;
- a **estimativa de Hodges e Lehmann**: a mediana das médias de cada duas diferenças, cada uma também consigo mesma. É o deslocamento que deixa as duas
  somas de postos o mais iguais possível. Os deslocamentos que o teste não rejeita são o intervalo dela.

Para percursos, tome antes os logaritmos dos custos. A diferença de dois logaritmos é uma razão, então um deslocamento de 0,0039 diz "0,39% mais longo"
em mapas pequenos e grandes.

Duas buscas que são próximas, mapa por mapa, com tudo o que o teste soma:

```text
$ python -m comparison pair annealing local
annealing against local, instance by instance, from the smallest difference up
  instance          annealing   local   ratio  annealing longer  annealing shorter
  uniform-50-102        5,929   5,929  +0.00%
  clusters-50-104       1,261   1,261  +0.00%
  clusters-100-111      3,497   3,498  -0.03%                                    3
  uniform-100-109       7,833   7,829  +0.05%                 4
  uniform-125-113       8,649   8,639  +0.12%                 5
  clusters-75-107       2,837   2,842  -0.18%                                    6
  uniform-150-117       9,280   9,302  -0.24%                                    7
  clusters-75-108       2,968   2,978  -0.34%                                    8
  clusters-100-112      4,202   4,218  -0.38%                                    9
  uniform-150-118       9,120   9,156  -0.39%                                   10
  uniform-100-110       8,103   8,069  +0.42%                11
  uniform-75-106        6,689   6,727  -0.56%                                   12
  uniform-125-114       8,951   9,006  -0.61%                                   13
  clusters-50-103       1,267   1,277  -0.78%                                   14
  clusters-125-115      4,773   4,812  -0.81%                                   15
  uniform-200-122      10,634  10,721  -0.81%                                   16
  clusters-125-116      5,284   5,330  -0.86%                                   17
  uniform-75-105        6,260   6,193  +1.08%                18
  uniform-200-121      10,757  10,896  -1.28%                                   19
  clusters-200-124      5,742   5,826  -1.44%                                   20
  clusters-150-120      4,682   4,758  -1.60%                                   21
  uniform-50-101        5,877   5,781  +1.66%                22
  clusters-200-123      6,129   6,258  -2.06%                                   23
  clusters-150-119      4,635   4,733  -2.07%                                   24

  The ranks add up to 60 where annealing is longer and to 237 where it is shorter. 2 instances had the same median: ranked, and without a sign.
  p = 0.0100 exactly, and 0.0114 by the normal approximation.
  With the other pairs, Holm makes it 0.0300: they differ.
  The tours of annealing are 0.43% shorter than those of local.
  Alone, the 95% interval goes from -0.82% to -0.14%.
```

O recozimento ganha em 17 mapas, perde em 5, e as maiores vitórias dele são maiores do que as maiores derrotas. O valor-p sozinho é 0,01, e com os
outros 27 pares à vista é 0,03. A diferença fica abaixo de um por cento.

## Diferenças críticas

Uma figura popular põe os postos médios numa linha e junta as técnicas que estão mais perto do que a *diferença crítica* do teste de Nemenyi:

```math
CD = \frac{q_\alpha}{\sqrt 2} \sqrt{\frac{k(k+1)}{6n}}
```

Aqui $q_\alpha$ é o tamanho que a amplitude de $k$ números normais padrão passa com probabilidade $\alpha$. Para 8 técnicas e 24 mapas é $`CD = 2{,}14`$
postos.

A figura é fácil de ler, e tem uma armadilha que Benavoli, Corani e Mangili apontam. O posto médio de A depende de quem mais está na tabela. Acrescente
técnicas que às vezes caem entre A e B, e os postos médios delas se afastam, embora nada em A e B tenha mudado. Os postos sinalizados só olham para as
duas. No experimento do trabalho, os dois testes não concordam sobre 12 dos 28 pares (`run diagram`).

## O que um teste não pode dizer

- **Nada sobre mapas diferentes dos da amostra.** Os 24 mapas vêm de dois geradores.
- **Nada sobre outro orçamento.** As curvas se cruzam: uma busca que precisa esfriar fica um tempo no seu primeiro percurso e está perto do topo no fim
  (`run curves`).
- **Que duas técnicas são iguais.** Não achar uma diferença pode querer dizer que havia mapas de menos. O intervalo diz o que ainda é possível.
- **Que uma é melhor em toda parte.** No experimento, o vizinho mais próximo ganha da evolução com $`p = 0{,}03`$ depois da correção. A evolução é mais
  curta em 7 dos 8 mapas menores, e mais longa em todos os mapas de 125 cidades ou mais. O teste somou duas histórias diferentes.
- **Que a ideia é melhor.** O experimento compara programas com parâmetros. Hooker defende outro tipo de experimento, que pergunta *por que* uma busca
  funciona, mudando uma coisa por vez.

## Erros comuns

- Tomar cada execução por uma observação. O número de pares deve ser o número de mapas.
- Parear as execuções pelas sementes. A semente 7 em dois programas diferentes não tem nada em comum.
- Testar todos os pares sem uma correção, ou só o par que pareceu melhor.
- Escolher os parâmetros da própria técnica nos mapas da comparação, e não os das outras.
- Dar um valor-p sem o tamanho da diferença, ou "significativo" no sentido de "grande".
- Usar o teste t nos custos em si: os mapas maiores decidem, e uma execução ruim move muito uma média.
- Escolher a regra para os zeros, o resumo ou os mapas depois dos resultados.

## Confira você mesmo

1. Com 10 mapas, qual é o menor valor-p que os postos sinalizados podem dar? Ele basta para 28 pares com a correção de Holm a 5%? E com 11?
2. Calcule o valor-p das diferenças 2, 3, −1 e 4 listando os subconjuntos, e confira com `run signs 2 3 -1 4`.
3. Por que multiplicar por 1000 todos os custos de um mapa não muda o teste de Friedman? O que isso faria com o teste nas diferenças simples, e por que
   os logaritmos consertam?
4. Rode `run pitfall --spread 0`. Por que agora não há problema em tomar as execuções por pares?
5. Rode `run pair nearest evolution`. Que conclusão você poria num relatório?
6. Os três valores-p de uma família são 0,02, 0,02 e 0,02. O que Holm diz a 5%?

## Referências

- WILCOXON, F. Individual Comparisons by Ranking Methods. *Biometrics Bulletin*, 1(6), 1945. DOI 10.2307/3001968. Os postos sinalizados.
- PRATT, J. W. Remarks on Zeros and Ties in the Wilcoxon Signed Rank Procedures. *Journal of the American Statistical Association*, 54(287), 1959.
  DOI 10.1080/01621459.1959.10501526. Os zeros.
- FRIEDMAN, M. The Use of Ranks to Avoid the Assumption of Normality Implicit in the Analysis of Variance. *Journal of the American Statistical
  Association*, 32(200), 1937. DOI 10.1080/01621459.1937.10503522. O teste para muitas técnicas.
- AICKIN, M.; GENSLER, H. Adjusting for multiple testing when reporting research results: the Bonferroni vs Holm methods. *American Journal of
  Public Health*, 86(5), 1996. DOI 10.2105/AJPH.86.5.726. A correção de Holm e por que preferi-la.
- HOLLANDER, M.; WOLFE, D. A.; CHICKEN, E. Nonparametric Statistical Methods. 3. ed. Wiley, 2014. Todos os testes de postos, a estimativa e o
  intervalo.
- KERBY, D. S. The Simple Difference Formula. *Comprehensive Psychology*, 3, 2014. DOI 10.2466/11.IT.3.1. A correlação bisserial por postos.
- DERRAC, J. et al. A practical tutorial on the use of nonparametric statistical tests as a methodology for comparing evolutionary and swarm
  intelligence algorithms. *Swarm and Evolutionary Computation*, 1(1), 2011. DOI 10.1016/j.swevo.2011.02.002. O caminho inteiro, para buscas.
- BENAVOLI, A.; CORANI, G.; MANGILI, F. Should we really use post-hoc tests based on mean-ranks? *arXiv*, 2015. DOI 10.48550/arXiv.1505.02288.
  Contra comparar pares por postos médios.
- HURLBERT, S. H. Pseudoreplication and the Design of Ecological Field Experiments. *Ecological Monographs*, 54(2), 1984. DOI 10.2307/1942661. Folhas
  e árvores.
- HOOKER, J. N. Testing heuristics: We have it all wrong. *Journal of Heuristics*, 1(1), 1995. DOI 10.1007/BF02430364. Experimentos que explicam.
