[English](text-classification.md) · **Português**

# Classificação de texto

Um classificador de texto lê um trecho de texto e diz a sua classe: positivo ou negativo, spam ou não,
esporte ou política. A receita clássica tem duas metades. A primeira transforma cada texto num vetor de
números, aqui um saco de palavras ou TF-IDF; a segunda é um modelo linear sobre esses vetores, aqui um Naive
Bayes multinomial ou uma regressão logística. Este texto monta as duas metades num corpus de quatro textos,
mostra que os dois modelos decidem somando um peso por palavra, e diz como medir o resultado com honestidade.

**Antes de ler:** [Regressão logística e Naive Bayes](logistic-regression-and-naive-bayes.pt-BR.md), que
deduz os dois modelos, a suavização e o treino deles, e logaritmos.
**Neste repositório:** o trabalho de [classificação de texto](../nlp/text-classification/README.pt-BR.md),
cujos testes conferem cada número deste texto.

## De um texto a um vetor

### Tokens e n-gramas

Um **tokenizador** corta o texto em tokens. Aqui um token é uma sequência de letras, que pode ter um
apóstrofo ou um hífen ("don't", "diz-lhe"), um número, ou um dos sinais `!` e `?`; tudo vai para minúsculas,
e a outra pontuação é descartada. Um **n-grama** é uma sequência de $n$ tokens seguidos; unigramas e bigramas
juntos são os **termos** de um texto:

```text
texto:    O café é ótimo!
tokens:   o  café  é  ótimo  !
termos:   o  café  é  ótimo  !  "o café"  "café é"  "é ótimo"  "ótimo !"
```

Os bigramas guardam um pouco da ordem das palavras que um saco de palavras soltas joga fora: "not good" é
um termo próprio.

### O saco de palavras

O **vocabulário** é o conjunto de termos dos textos de treino, numa ordem fixa, aqui alfabética. Um texto
vira um vetor $x$ com uma entrada por termo do vocabulário: $x_t$ é quantas vezes o termo $t$ aparece nele.
Termos que o treino nunca viu são descartados. Quase todas as entradas são zero, então os vetores de um
corpus ficam numa **matriz esparsa**, que guarda só as entradas diferentes de zero.

### TF-IDF

Um termo que aparece em quase todo texto, como "o" ou "the", diz pouco sobre qualquer um deles. O **TF-IDF**
pesa cada contagem $\mathrm{tf}$ pela frequência inversa de documentos do termo,

$$
\mathrm{idf}(t) = \ln \frac{1 + n}{1 + \mathrm{df}(t)} + 1,
$$

em que $n$ é o número de textos de treino e $\mathrm{df}(t)$ o número dos que contêm $t$. Os uns dentro da
fração funcionam como um texto a mais que contém todos os termos, então nenhuma divisão é por zero; o $+1$
final impede que um termo presente em todos os textos desapareça. Depois, cada linha é dividida pelo seu
comprimento euclidiano, então um texto longo e um curto com as mesmas proporções ficam com o mesmo vetor.
Esses são os padrões do `TfidfVectorizer` do scikit-learn.

### Exemplo resolvido

Quatro textos de treino, só unigramas:

| Texto | Classe |
|---|---|
| pão bom | positivo |
| café bom bom | positivo |
| pão ruim | negativo |
| café frio | negativo |

O vocabulário, em ordem alfabética, é *bom, café, frio, pão, ruim*, e o saco de palavras é

$$
X = \begin{pmatrix}
1 & 0 & 0 & 1 & 0 \\
2 & 1 & 0 & 0 & 0 \\
0 & 0 & 0 & 1 & 1 \\
0 & 1 & 1 & 0 & 0
\end{pmatrix}.
$$

Com $n = 4$, os termos que estão em dois textos (*bom, café, pão*) ganham $\mathrm{idf} = \ln(5/3) + 1 = 1{,}5108$
e os que estão em um (*frio, ruim*) ganham $\ln(5/2) + 1 = 1{,}9163$. A linha de "pão ruim" é
$(1{,}5108;\ 1{,}9163)$ em *pão* e *ruim*; o comprimento dela é $\sqrt{1{,}5108^2 + 1{,}9163^2} = 2{,}4402$,
então a sua linha de TF-IDF é $(0{,}6191;\ 0{,}7853)$. O termo mais raro pesa mais.

```mermaid
flowchart LR
    A[texto] --> B[tokens]
    B --> C[unigramas e bigramas]
    C --> D["contagens x_t<br/>(vocabulário dos textos de treino)"]
    D --> E["TF-IDF<br/>(idf dos textos de treino, linhas unitárias)"]
    E --> F[modelo linear]
    D --> F
    F --> G[classe e probabilidade]
```

## Naive Bayes multinomial em palavras

O Naive Bayes lê um texto como palavras sorteadas uma a uma, de forma independente, de uma distribuição
$P(t \mid c)$ própria da sua classe, e escolhe a classe com a maior posterior:

$$
\hat c = \arg\max_c \Big[\log P(c) + \sum_t x_t \log P(t \mid c)\Big],
\qquad
P(t \mid c) = \frac{N_{ct} + \alpha}{N_c + \alpha |V|},
$$

em que $N_{ct}$ é a contagem de $t$ nos textos de treino da classe $c$, $N_c$ a contagem de todos os termos
deles, e $\alpha = 1$ é a suavização de Laplace, que impede que um par de termo e classe nunca visto dê
probabilidade zero. A dedução está em [Regressão logística e Naive Bayes](logistic-regression-and-naive-bayes.pt-BR.md).

### Exemplo resolvido

Nos quatro textos, a classe positiva tem *bom* 3 vezes, *café* uma vez e *pão* uma vez ($N_+ = 5$), e a classe
negativa tem *café, frio, pão, ruim* uma vez cada ($N_- = 4$). Com $|V| = 5$:

| Termo | $P(t \mid +)$ | $P(t \mid -)$ | $w_t = \ln\frac{P(t \mid +)}{P(t \mid -)}$ |
|---|---|---|---|
| bom | $4/10$ | $1/9$ | $\ln 3{,}6 = 1{,}2809$ |
| café | $2/10$ | $2/9$ | $\ln 0{,}9 = -0{,}1054$ |
| frio | $1/10$ | $2/9$ | $\ln 0{,}45 = -0{,}7985$ |
| pão | $2/10$ | $2/9$ | $\ln 0{,}9 = -0{,}1054$ |
| ruim | $1/10$ | $2/9$ | $\ln 0{,}45 = -0{,}7985$ |

As classes têm dois textos cada, então as prioris se cancelam. Para "café bom" o log-odds de positivo é
$-0{,}1054 + 1{,}2809 = 1{,}1756$, e $P(+ \mid \text{café bom}) = 1/(1 + e^{-1{,}1756}) = 0{,}7642$. Para "pão
frio" é $-0{,}1054 - 0{,}7985 = -0{,}9039$, e $P(+) = 0{,}2883$: negativo. *café* e *pão* aparecem uma vez em
cada classe e mesmo assim pendem um pouco para negativo, porque os textos negativos têm menos palavras ao
todo e cada palavra deles fica com uma fatia maior.

## Regressão logística em palavras

A regressão logística modela a posterior diretamente,
$P(+ \mid x) = \sigma(w \cdot x + b) = 1/(1 + e^{-(w \cdot x + b)})$, e escolhe $w$ e $b$ que minimizam a entropia
cruzada dos rótulos de treino mais a penalidade $\lVert w \rVert^2 / 2C$. Ela não tem forma fechada: os pesos
vêm da descida do gradiente. Um $C$ pequeno puxa todos os pesos para zero; um grande deixa o modelo seguir
de perto os textos de treino.

## Os dois modelos somam um peso por termo

Para duas classes, o log-odds do Naive Bayes é

$$
\log \frac{P(+ \mid x)}{P(- \mid x)}
= \underbrace{\log \frac{P(+)}{P(-)}}_{b}
+ \sum_t x_t \underbrace{\log \frac{P(t \mid +)}{P(t \mid -)}}_{w_t},
$$

a mesma forma linear $w \cdot x + b$ da regressão logística. Os dois diferem no jeito de escolher $w$: o
Naive Bayes conta cada termo sozinho, como se os outros não existissem (um modelo **gerativo**, de como os
textos são escritos); a regressão logística ajusta todos os pesos juntos para separar as classes (um modelo
**discriminativo**). Quando dois termos sempre vêm juntos, como "não" e "não gostei", o Naive Bayes conta a
evidência duas vezes; a regressão logística a divide entre eles.

A forma linear dá uma **explicação** de cada decisão: a contribuição do termo $t$ para um texto é $x_t w_t$,
e as contribuições mais $b$ somam o log-odds. Os termos com o maior $w_t$ são as **features mais
informativas** da classe positiva, e os com o $w_t$ mais negativo, as da classe negativa.

## Negação

Um saco de palavras lê "not good" como *not* e *good*, e *good* continua empurrando para positivo. Os
bigramas ajudam um pouco. Uma regra simples ajuda mais: pôr o prefixo `not_` em cada palavra entre uma
negação e o próximo sinal de pontuação, de modo que "not good, but cheap" vira *not, not_good, but, cheap*.
*not_good* passa a ser um termo próprio e aprende o seu próprio peso. Pang, Lee e Vaithyanathan (2002)
usaram essa marcação nos seus experimentos de sentimento.

## Medindo com honestidade

### A linha de base

Um classificador só é útil se vence a regra que sempre responde a classe maior dos dados de treino. Com
classes equilibradas essa regra acerta 50 %; um modelo que acerta 52 % aprendeu muito pouco.

### Precisão, revocação e F1

Da matriz de confusão, com TP, FP e FN os verdadeiros positivos, falsos positivos e falsos negativos de uma
classe: precisão $P = \mathrm{TP}/(\mathrm{TP} + \mathrm{FP})$, revocação $R = \mathrm{TP}/(\mathrm{TP} + \mathrm{FN})$ e
$F_1 = 2PR/(P + R)$. A média **macro** tira a média entre as classes, então cada classe conta igual.

Para 4 textos positivos e 6 negativos, com 3 positivos encontrados, 1 perdido, e 2 negativos chamados de
positivos: positivo $P = 3/5$, $R = 3/4$, $F_1 = 2/3$; negativo $P = 4/5$, $R = 4/6$, $F_1 = 8/11$; $F_1$ macro
$= 0{,}6970$; acurácia $7/10$.

### Texto separado e validação cruzada

O resultado nos textos de treino diz o quanto um modelo lembra, não o quanto ele generaliza, então os
resultados vêm de textos que o modelo nunca viu. Divisões **estratificadas** mantêm a fatia de cada classe
em todas as partes. Na **validação cruzada em $k$ dobras** os textos são cortados em $k$ dobras; cada dobra é
medida uma vez por um modelo treinado nas outras $k - 1$, e a média e o desvio padrão dos $k$ resultados
são relatados.

```mermaid
flowchart TB
    D[todos os textos] --> S["k dobras estratificadas"]
    S --> R1["dobra 1 separada, treino em 2..k"]
    S --> R2["dobra 2 separada, treino em 1, 3..k"]
    S --> Rk["dobra k separada, treino em 1..k-1"]
    R1 --> M[média e desvio padrão]
    R2 --> M
    Rk --> M
```

O vocabulário e o idf fazem parte do modelo: são ajustados na parte de treino de cada divisão. Um
vocabulário montado com todos os textos deixaria os textos de teste decidirem quais termos existem, um
vazamento silencioso.

## Erros comuns

- **Ajustar as features em tudo.** Montar o vocabulário ou o idf antes de dividir vaza os textos de teste
  para o treino. Ajuste as features dentro de cada dobra.
- **Ler uma divisão como a verdade.** Em algumas centenas de textos de teste, um ponto de acurácia é um
  punhado de textos; a variação entre dobras costuma ser maior que a diferença entre dois modelos.
- **Ajustar na parte de teste.** Escolher $C$ ou $\alpha$ pelo resultado no teste deixa esse resultado
  otimista. Escolha-os por validação cruzada na parte de treino, ou diga que o resultado de teste foi usado.
- **Ler pesos como significados.** Um peso grande em *battery* diz que as resenhas de treino sobre baterias
  eram quase todas reclamações, não que a palavra é negativa.
- **Esquecer a linha de base**, e chamar 70 % de bom em dados em que uma classe é 70 % dos textos.

## Confira

1. No exemplo resolvido, por que *café*, que aparece uma vez em cada classe, pende para negativo? O que
   acontece com o seu peso se um quinto texto, positivo, "bolo" for acrescentado?
2. Calcule a linha de TF-IDF de "café bom bom" no exemplo resolvido. Por que ela é igual às contagens
   divididas pelo seu comprimento? (Resposta: $(0{,}8944;\ 0{,}4472)$, porque *bom* e *café* têm o mesmo idf.)
3. Mostre que, para duas classes, a decisão do Naive Bayes é $\operatorname{sign}(w \cdot x + b)$, e escreva $b$.
4. Rode `./run self-study/nlp/text-classification run evaluate --sample` e depois com `--negation`. Qual
   modelo ganha, e quais frases da amostra explicam isso?
5. Por que o idf precisa ser ajustado dentro de cada dobra da validação cruzada?

## Referências

- MANNING, C. D.; RAGHAVAN, P.; SCHÜTZE, H. Introduction to Information Retrieval. Cambridge University Press,
  2008. Capítulo 6 para os pesos dos termos e o TF-IDF, capítulo 13 para o Naive Bayes em texto e a medição
  de classificadores.
- BISHOP, C. M. Pattern Recognition and Machine Learning. Springer, 2006. Capítulo 4 para classificadores
  lineares gerativos e discriminativos.
- SALTON, G.; WONG, A.; YANG, C. S. A vector space model for automatic indexing. Communications of the ACM,
  18(11), 613–620, 1975. Textos como vetores de termos com pesos.
- SPARCK JONES, K. A statistical interpretation of term specificity and its application in retrieval.
  Journal of Documentation, 28(1), 11–21, 1972. A ideia por trás da frequência inversa de documentos.
- PANG, B.; LEE, L.; VAITHYANATHAN, S. Thumbs up? Sentiment classification using machine learning
  techniques. EMNLP 2002, 79–86. Naive Bayes e outros classificadores em unigramas e bigramas de resenhas
  de filmes, com marcação de negação.

Onde e quando cada entrada foi conferida está nas [referências de estudo por conta própria](../../docs/references/self-study.md).
