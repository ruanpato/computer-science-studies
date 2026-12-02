[English](hidden-markov-models.md) · **Português**

# Modelos ocultos de Markov

Alguma coisa passa de um estado a outro, e ninguém vê os estados: só um sinal que depende deles. O tempo lá
fora está oculto e o humor do gato é visível; o dado dentro do copo está oculto e o resultado é visível; a
classe gramatical de uma palavra está oculta e a palavra é visível. Um modelo oculto de Markov dá uma
probabilidade a essa situação, e três algoritmos respondem às três perguntas que se pode fazer sobre ela: quão
provável é o que foi visto, que estados explicam melhor o que foi visto, e como aprender o modelo a partir do
que foi visto.

**Antes de ler:** probabilidade condicional, as [cadeias de Markov](markov-chains.pt-BR.md#a-cadeia), a
[regra de Bayes](bayesian-updating.pt-BR.md#a-regra-de-bayes-para-uma-proporção) e a hipótese de Markov dos
[modelos de n-gramas](ngram-language-models.pt-BR.md).
**Neste repositório:** o trabalho [modelos ocultos de Markov](../bayesian-and-stochastic/hidden-markov-models/README.pt-BR.md),
que calcula todos os números abaixo, e a [etiquetagem morfossintática](part-of-speech-tagging.pt-BR.md), que usa o
Viterbi dele em frases.

## O modelo

Há $N$ **estados** e $M$ **símbolos**. Em cada posição $t = 1, \dots, T$ o processo está num estado $q_t$, que
é oculto, e emite um símbolo $o_t$, que é visto. Três tabelas o descrevem:

- as probabilidades **iniciais** $\pi_i = P(q_1 = i)$;
- as probabilidades de **transição** $a_{ij} = P(q_{t+1} = j \mid q_t = i)$;
- as probabilidades de **emissão** $b_i(k) = P(o_t = k \mid q_t = i)$.

Duas hipóteses o tornam tratável. O próximo estado depende só do atual, e cada símbolo depende só do estado
que o emite:

```mermaid
flowchart LR
    q1((q1)) --> q2((q2)) --> q3((q3)) --> more["..."]
    q1 --> o1["o1"]
    q2 --> o2["o2"]
    q3 --> o3["o3"]
```

Assim, a probabilidade de um caminho $q = q_1 \dots q_T$ junto com os símbolos $o = o_1 \dots o_T$ é um
simples produto:

```math
P(o, q) = \pi_{q_1}\, b_{q_1}(o_1) \prod_{t=2}^{T} a_{q_{t-1} q_t}\, b_{q_t}(o_t).
```

### Exemplo resolvido

Um escritório não tem janelas. Lá fora faz sol (S) ou chove (R, de *rainy*), e só o gato do escritório, Sir
Pounce, sabe: ele tira uma soneca junto à claraboia (*nap*), se esconde numa caixa (*box*), ou entra molhado e
se sacode em cima da impressora (*splash*).

| | inicial | para S | para R | nap | box | splash |
|---|---|---|---|---|---|---|
| **S** | 0,5 | 0,8 | 0,2 | 0,7 | 0,2 | 0,1 |
| **R** | 0,5 | 0,4 | 0,6 | 0,1 | 0,4 | 0,5 |

Em três dias ele foi visto na soneca, na caixa e se sacudindo. O caminho S, R, R explica isso com
probabilidade $0{,}5 \cdot 0{,}7 \cdot 0{,}2 \cdot 0{,}4 \cdot 0{,}6 \cdot 0{,}5 = 0{,}0084$. Há $2^3 = 8$ caminhos:

| Caminho | $P(o, q)$ | Caminho | $P(o, q)$ |
|---|---|---|---|
| S S S | 0,00448 | R S S | 0,00032 |
| S S R | 0,00560 | R S R | 0,00040 |
| S R S | 0,00112 | R R S | 0,00048 |
| S R R | **0,00840** | R R R | 0,00360 |

Esta tabela responde a todas as perguntas deste texto para três dias. Para $T$ dias ela tem $N^T$ linhas, e é
por isso que os algoritmos abaixo existem.

## Primeiro problema: a verossimilhança

Quão provável é a sequência vista, fosse qual fosse o tempo? É a soma dos caminhos:
$P(o) = \sum_q P(o, q) = 0{,}0244$.

### Como funciona

Muitos caminhos têm o mesmo começo, e o algoritmo **forward** soma esses começos uma vez só. Seja
$`\alpha_t(i) = P(o_1 \dots o_t,\; q_t = i)`$: a probabilidade do que foi visto até $t$ e de estar agora no
estado $i$. Para estar em $j$ em $t$, o processo estava em algum $i$ em $t - 1$, passou para $j$ e lá emitiu
$o_t$:

```math
\alpha_1(i) = \pi_i\, b_i(o_1), \qquad
\alpha_t(j) = \Big[\sum_{i=1}^{N} \alpha_{t-1}(i)\, a_{ij}\Big]\, b_j(o_t), \qquad
P(o) = \sum_{i=1}^{N} \alpha_T(i).
```

O algoritmo **backward** faz o mesmo a partir do fim. Com
$\beta_t(i) = P(o_{t+1} \dots o_T \mid q_t = i)$, o que ainda falta ver dado o estado atual:

```math
\beta_T(i) = 1, \qquad
\beta_t(i) = \sum_{j=1}^{N} a_{ij}\, b_j(o_{t+1})\, \beta_{t+1}(j), \qquad
P(o) = \sum_{i=1}^{N} \pi_i\, b_i(o_1)\, \beta_1(i).
```

### Exemplo resolvido

Os estados desenhados uma vez para cada dia formam uma **treliça**. Cada seta leva uma transição, cada nó o
símbolo do seu dia, e cada $\alpha$ soma o que chega:

```mermaid
flowchart LR
    S1(("S dia 1<br/>nap<br/>0,35")) -->|0,8| S2(("S dia 2<br/>box<br/>0,06"))
    S1 -->|0,2| R2(("R dia 2<br/>box<br/>0,04"))
    R1(("R dia 1<br/>nap<br/>0,05")) -->|0,4| S2
    R1 -->|0,6| R2
    S2 -->|0,8| S3(("S dia 3<br/>splash<br/>0,0064"))
    S2 -->|0,2| R3(("R dia 3<br/>splash<br/>0,018"))
    R2 -->|0,4| S3
    R2 -->|0,6| R3
```

- Dia 1, nap: $\alpha_1(S) = 0{,}5 \cdot 0{,}7 = 0{,}35$ e $\alpha_1(R) = 0{,}5 \cdot 0{,}1 = 0{,}05$.
- Dia 2, box: $\alpha_2(S) = (0{,}35 \cdot 0{,}8 + 0{,}05 \cdot 0{,}4) \cdot 0{,}2 = 0{,}06$ e
  $\alpha_2(R) = (0{,}35 \cdot 0{,}2 + 0{,}05 \cdot 0{,}6) \cdot 0{,}4 = 0{,}04$.
- Dia 3, splash: $\alpha_3(S) = (0{,}06 \cdot 0{,}8 + 0{,}04 \cdot 0{,}4) \cdot 0{,}1 = 0{,}0064$ e
  $\alpha_3(R) = (0{,}06 \cdot 0{,}2 + 0{,}04 \cdot 0{,}6) \cdot 0{,}5 = 0{,}018$.

O último dia soma $0{,}0064 + 0{,}018 = 0{,}0244$, a soma dos oito caminhos. O backward começa em 1 e vai para
a esquerda: $\beta_2 = (0{,}18;\ 0{,}34)$, $\beta_1 = (0{,}056;\ 0{,}096)$, e
$0{,}35 \cdot 0{,}056 + 0{,}05 \cdot 0{,}096 = 0{,}0244$ outra vez.

### Números que ficam pequenos demais

Cada passo multiplica por números menores que 1. Depois de algumas centenas de símbolos, $\alpha$ é menor que
o menor double e vira zero. Há dois remédios, e eles dão a mesma resposta.

- **Escala.** Depois de cada passo, dividir a linha pela soma dela, $c_t$, para que some 1. A linha escalada é
  $P(q_t = i \mid o_1 \dots o_t)$, a escala é $c_t = P(o_t \mid o_1 \dots o_{t-1})$, e
  $\ln P(o) = \sum_t \ln c_t$. Aqui $c = (0{,}4;\ 0{,}25;\ 0{,}244)$, cujo produto é $0{,}0244$. O backward
  divide pelas mesmas escalas.
- **Logaritmos.** Guardar $\ln \alpha$. Os produtos viram somas, e a soma sobre os estados anteriores vira
  $\ln \sum_i e^{x_i} = m + \ln \sum_i e^{x_i - m}$ com $m = \max_i x_i$, para que o maior termo seja sempre
  $e^0 = 1$.

### Custo

Cada uma das $T$ posições olha $N^2$ setas: tempo $O(N^2 T)$, e memória $O(NT)$ para a tabela. Três estados e
100 posições pedem cerca de 900 produtos, e não $3^{100}$ caminhos.

### No código

`hmm/inference.py`, `forward_scaled`; a soma sobre os estados anteriores é um vetor vezes uma matriz:

```python
predicted = initial if t == 0 else alpha[t - 1] @ transition
row = predicted * likelihoods[t]
```

A função recebe `likelihoods[t, i]` $= b_i(o_t)$ no lugar dos símbolos, então qualquer modelo de emissão pode
alimentá-la. `forward_log` e `backward_log` são as versões com logaritmos.

## Segundo problema: os estados ocultos

Que tempo explica o gato? A pergunta tem duas respostas, e elas podem ser diferentes.

### Como funciona: um estado por vez

Forward e backward juntos dão a **posteriori** de cada estado em cada posição, dada a sequência inteira:

```math
\gamma_t(i) = P(q_t = i \mid o) = \frac{\alpha_t(i)\, \beta_t(i)}{P(o)}.
```

Para Sir Pounce, $\gamma_1(S) = 0{,}35 \cdot 0{,}056 / 0{,}0244 = 0{,}8033$, $\gamma_2(S) = 0{,}4426$ e
$\gamma_3(S) = 0{,}2623$. A **decodificação pela posteriori** pega o melhor estado em cada posição, aqui S, R,
R. Ela faz o número esperado de estados certos ser o maior possível.

### Como funciona: o caminho inteiro

O **Viterbi** procura o caminho único com o maior $P(o, q)$. É o algoritmo forward com um máximo no lugar da
soma, e com a lembrança de onde veio cada máximo. Seja $\delta_t(j)$ a probabilidade do melhor caminho que
termina em $j$ em $t$:

```math
\delta_1(i) = \pi_i\, b_i(o_1), \qquad
\delta_t(j) = \max_i \big[\delta_{t-1}(i)\, a_{ij}\big]\, b_j(o_t), \qquad
\psi_t(j) = \arg\max_i \big[\delta_{t-1}(i)\, a_{ij}\big].
```

O melhor caminho termina em $q_T = \arg\max_i \delta_T(i)$ e é lido de trás para a frente:
$q_{t-1} = \psi_t(q_t)$. Pode-se esquecer os perdedores por causa da hipótese de Markov: o que vem depois de
$j$ não depende de como se chegou a $j$, então um jeito pior de chegar a $j$ nunca faz parte do melhor
caminho.

Com logaritmos os produtos viram somas e nada mais muda, porque o logaritmo mantém a ordem. Nenhuma soma de
probabilidades é necessária, então no espaço dos logaritmos o Viterbi é mais simples que o forward.

### Exemplo resolvido

| | dia 1, nap | dia 2, box | dia 3, splash |
|---|---|---|---|
| S | 0,35 | $\max(0{,}28;\ 0{,}02) \cdot 0{,}2 = 0{,}056$, de S | $\max(0{,}0448;\ 0{,}0112) \cdot 0{,}1 = 0{,}00448$, de S |
| R | 0,05 | $\max(0{,}07;\ 0{,}03) \cdot 0{,}4 = 0{,}028$, de S | $\max(0{,}0112;\ 0{,}0168) \cdot 0{,}5 = 0{,}0084$, de R |

O maior valor do dia 3 é 0,0084, em R, que veio de R, que veio de S: o caminho S, R, R da tabela. As setas que
sobrevivem, como `./run self-study/bayesian-and-stochastic/hidden-markov-models run trellis` as desenha, com o
caminho entre colchetes:

```text
         t = 1          t = 2          t = 3
          nap            box           splash
sunny    [0.35]  ==---  0.056   ----- 0.00448
                   \
rainy     0.05      == [0.028]  ===== [0.0084]
```

### Quando as duas respostas diferem

A máquina de café do escritório vai de fria (*cold*) a esquentando (*heating*) a pronta (*ready*), e volta a
fria, e nunca pula uma etapa.

| | inicial | para cold | para heating | para ready | silence | gurgle | beep |
|---|---|---|---|---|---|---|---|
| **cold** | 0,8 | 0,6 | 0,4 | 0 | 0,8 | 0,1 | 0,1 |
| **heating** | 0,2 | 0 | 0,5 | 0,5 | 0,2 | 0,7 | 0,1 |
| **ready** | 0 | 0,3 | 0 | 0,7 | 0,5 | 0,1 | 0,4 |

Alguém atrás da porta ouve silêncio, silêncio, bipe, bipe. No segundo momento as posterioris são 0,4952 para
cold, 0,4143 para heating e 0,0905 para ready; no terceiro, ready ganha. A decodificação pela posteriori diz
cold, cold, ready, ready: um salto de cold para ready, que tem probabilidade zero. O Viterbi diz cold,
heating, ready, ready, com probabilidade 0,0028672. Cada posição da primeira resposta é o melhor palpite para
aquela posição, e só a segunda é uma história que pode acontecer.

### No código

`hmm/decoding.py`, `viterbi`, trabalha com colunas inteiras: `arriving[i, j]` guarda
$\ln \delta_{t-1}(i) + \ln a_{ij}$.

```python
arriving = log_delta[t - 1][:, None] + log_transition
previous[t] = arriving.argmax(axis=0)
```

Ela também aceita `log_final`, a probabilidade de terminar depois de cada estado, para modelos de sequências
que terminam, como as frases.

## Terceiro problema: o aprendizado

Só os símbolos foram vistos. Que tabelas os tornam mais prováveis?

### Como funciona

Se os estados tivessem sido vistos, aprender seria contar: $a_{ij}$ é a parte das vezes em $i$ que foram
seguidas por $j$. Eles não foram vistos, mas um modelo dá a cada caminho uma probabilidade a posteriori, então
dá **contagens esperadas**. O **Baum-Welch** repete dois passos a partir de tabelas iniciais:

1. **Esperança.** Com as tabelas atuais, rodar o forward e o backward e calcular $\gamma_t(i)$ e a posteriori
   de cada passagem,

   $`\displaystyle \xi_t(i, j) = P(q_t = i, q_{t+1} = j \mid o) = \frac{\alpha_t(i)\, a_{ij}\, b_j(o_{t+1})\, \beta_{t+1}(j)}{P(o)}.`$
2. **Maximização.** Trocar cada tabela pelas proporções das contagens esperadas:

   $`\displaystyle \pi_i' = \gamma_1(i), \qquad a_{ij}' = \frac{\sum_{t=1}^{T-1} \xi_t(i, j)}{\sum_{t=1}^{T-1} \gamma_t(i)}, \qquad b_i'(k) = \frac{\sum_{t:\, o_t = k} \gamma_t(i)}{\sum_{t=1}^{T} \gamma_t(i)}.`$

Com várias sequências, as contagens de todas são somadas antes de dividir.

### Por que a verossimilhança nunca diminui

É o argumento da esperança-maximização. Seja $\theta$ o conjunto das tabelas atuais e $\theta'$ outro
qualquer. O logaritmo é côncavo, então a desigualdade de Jensen dá

```math
\ln \frac{P(o \mid \theta')}{P(o \mid \theta)}
= \ln \sum_q P(q \mid o, \theta)\, \frac{P(o, q \mid \theta')}{P(o, q \mid \theta)}
\;\ge\; \sum_q P(q \mid o, \theta)\, \ln \frac{P(o, q \mid \theta')}{P(o, q \mid \theta)}.
```

O lado direito é zero para $\theta' = \theta$, então o $\theta'$ que o torna máximo o torna no mínimo zero. E
esse $\theta'$ é fácil de achar: $\ln P(o, q \mid \theta')$ é uma soma de logaritmos de entradas das tabelas,
cada um com o peso da sua contagem esperada, e o maior valor de $\sum_k n_k \ln p_k$ entre as distribuições
$p$ está em $p_k = n_k / \sum n$. São as proporções do passo 2. Logo, todo passo cumpre
$P(o \mid \theta') \ge P(o \mid \theta)$, e os testes conferem isso em cada iteração.

### Exemplo resolvido

Um passo a partir das tabelas de Sir Pounce, com nap, box, splash. Contam-se as transições nos oito caminhos,
cada caminho com o seu peso. S S S tem duas passagens de S para S; S S R e R S S têm uma cada:

$$
0{,}0244 \cdot \textstyle\sum_t \xi_t(S, S) = 2 \cdot 0{,}00448 + 0{,}0056 + 0{,}00032 = 0{,}01488,
$$

e do mesmo jeito $0{,}01552$ de S para R, $0{,}00232$ de R para S e $0{,}01608$ de R para R. O fator
$0{,}0244$ se cancela nas proporções:

| | inicial | para S | para R | nap | box | splash |
|---|---|---|---|---|---|---|
| **S** | 0,8033 | 0,4895 | 0,5105 | 0,5326 | 0,2935 | 0,1739 |
| **R** | 0,1967 | 0,1261 | 0,8739 | 0,1319 | 0,3736 | 0,4945 |

A verossimilhança dos três dias vai de 0,0244 a 0,0620. Repetir o passo a leva a 0,25, com um modelo que
começa em S, sempre faz a soneca em S, e depois fica em R para sempre, onde box e splash são igualmente
prováveis. Três símbolos foram decorados: a verossimilhança está no máximo, e o modelo diz pouco sobre o
tempo. Aprender pede sequências muito mais longas que o número de parâmetros.

### O que ele acha, e o que não pode achar

- **Um máximo local.** O resultado depende das tabelas iniciais. O remédio de costume é começar de várias
  tabelas sorteadas e ficar com a melhor verossimilhança.
- **Os estados sem os nomes.** Trocar dois estados, com as linhas e colunas deles, dá a mesma probabilidade a
  tudo. Para comparar um modelo aprendido com um conhecido, é preciso antes casar os estados; `aligned`, em
  `hmm/learning.py`, tenta todas as ordens e fica com a de emissões mais próximas.
- **Zeros continuam zero.** Uma transição com probabilidade zero tem contagem esperada zero. É assim que se
  impõe uma forma, como as etapas da máquina de café.
- **Estados iguais continuam iguais.** Se todas as tabelas começam uniformes, todos os estados recebem as
  mesmas contagens e nenhum fica diferente dos outros. As tabelas iniciais têm de ser sorteadas, não
  uniformes.

Em 2.000 lançamentos sorteados de um dado honesto e um viciado conhecidos, o melhor de quatro começos chegou a
$\ln P = -3437{,}95$, acima dos $-3443{,}02$ das tabelas verdadeiras, com erro máximo de 0,0509 numa transição
e de 0,0998 numa emissão. O modelo aprendido ganha do verdadeiro nos dados de que aprendeu porque também se
ajusta ao acaso que há neles.

### Custo

Cada iteração é um forward e um backward: $O(N^2 T)$. As transições esperadas também são um produto de
matrizes, então não somam mais que isso.

## Erros comuns

- Multiplicar probabilidades sem escala nem logaritmos: tudo funciona nos exemplos curtos, e as sequências
  longas dão zero.
- Ler os estados do caminho de Viterbi como o estado mais provável em cada posição, ou o contrário.
- No Baum-Welch, dividir as transições esperadas por $\sum_{t=1}^{T} \gamma_t(i)$: a última posição não tem
  transição, então a soma para em $T - 1$, enquanto para as emissões ela vai até $T$.
- Começar o Baum-Welch de tabelas uniformes: depois de um passo todo estado emite os símbolos com as
  frequências gerais deles, e nada mais muda.
- Comparar tabelas aprendidas com as conhecidas linha a linha, sem casar os estados.

## Confira o que aprendeu

1. No exemplo, qual é a probabilidade de ter chovido no dia 2, dados só os dias 1 e 2? (Resposta:
   $0{,}04 / (0{,}06 + 0{,}04) = 0{,}4$. Dados os três dias, é 0,5574: a sacudida do dia 3 muda o que se
   pensa do dia 2.)
2. Que caminho ganha para o dia único "box"? (Resposta: chuva, $0{,}5 \cdot 0{,}4 = 0{,}2$ contra $0{,}1$.)
3. Rode `./run self-study/bayesian-and-stochastic/hidden-markov-models run decode box nap splash` e explique,
   pela tabela, por que as duas decodificações discordam no dia 1.
4. Rode `run learn --length 200` e `run learn --length 5000` e compare os maiores erros.

## Referências

- RABINER, L. R. A tutorial on hidden Markov models and selected applications in speech recognition.
  Proceedings of the IEEE, 77(2), 257–286, 1989. Os três problemas, as recorrências e a escala, na notação
  deste texto.
- BAUM, L. E. et al. A Maximization Technique Occurring in the Statistical Analysis of Probabilistic Functions
  of Markov Chains. The Annals of Mathematical Statistics, 41(1), 164–171, 1970. O algoritmo de aprendizado e
  por que a verossimilhança cresce.
- VITERBI, A. Error bounds for convolutional codes and an asymptotically optimum decoding algorithm. IEEE
  Transactions on Information Theory, 13(2), 260–269, 1967. O algoritmo de decodificação, para códigos.
- FORNEY, G. D. The Viterbi algorithm. Proceedings of the IEEE, 61(3), 268–278, 1973. O algoritmo como um
  caminho mínimo numa treliça.
- DEMPSTER, A. P.; LAIRD, N. M.; RUBIN, D. B. Maximum Likelihood from Incomplete Data via the EM Algorithm.
  Journal of the Royal Statistical Society, Series B, 39(1), 1–22, 1977. A esperança-maximização em geral.
- JURAFSKY, D.; MARTIN, J. H. Speech and Language Processing. 2. ed. Prentice Hall, 2009. Modelos ocultos de
  Markov para fala e para etiquetagem.

Onde e quando cada entrada foi conferida está nas
[referências de estudo por conta própria](../../docs/references/self-study.md).
