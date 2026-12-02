[English](word-embeddings.md) · **Português**

# Vetores de palavras

Um vetor de palavra (*word embedding*) dá a cada palavra uma centena de números, postos de modo que palavras usadas do
mesmo jeito fiquem próximas. Ninguém escreve esses números: eles saem de uma pequena tarefa de previsão sobre um texto
grande. Este texto constrói a tarefa (skip-gram e CBOW com amostragem negativa, os dois modelos do word2vec), deduz os
gradientes, mostra para onde os vetores convergem e diz como interrogá-los sem se enganar.

**Antes de ler:** [Regressão logística e Naive Bayes](logistic-regression-and-naive-bayes.pt-BR.md), para a sigmoide, a
entropia cruzada e a descida do gradiente; [Modelos de linguagem de n-gramas](ngram-language-models.pt-BR.md), para tokens
e contagens; as componentes principais, em
[Grupos, componentes e misturas](clusters-components-and-mixtures.pt-BR.md).
**Neste repositório:** o trabalho de [vetores de palavras](../nlp/word-embeddings/README.pt-BR.md), cujos testes conferem
cada número deste texto.

## As palavras pela companhia

### De um símbolo a um ponto

Um programa que numera as suas palavras sabe que *pato* é a palavra 4 e *ganso* a 918, e nada mais. Um
[saco de palavras](text-classification.pt-BR.md) tem o mesmo problema: *pato* e *ganso* são duas colunas sem relação, e o
que se aprende sobre uma não ajuda a outra.

A saída é a **hipótese distribucional**: palavras que aparecem em contextos parecidos têm significados parecidos. Em

```text
o pato nada na lagoa        o ganso nada na lagoa
o pato canta de manhã       o ganso canta de manhã
```

as duas aves são intercambiáveis, e um modelo que precise adivinhar as palavras em volta delas faz melhor em dar às duas os
mesmos números. O truque todo é esse. Cada palavra tem um **vetor de entrada** $v_w$, usado quando a palavra é dada, e um
**vetor de saída** $u_w$, usado quando a palavra é prevista. Depois do treino, os vetores de entrada são os que se guardam.

### Exemplos tirados de um texto

Tome uma palavra como centro e, como **contexto**, as palavras a até $m$ posições dela na mesma frase. O **skip-gram** prevê
cada palavra do contexto a partir do centro, uma por vez; o **CBOW** (*continuous bag of words*) prevê o centro a partir da
média do contexto. Com $m = 1$:

```text
o pato nada na lagoa

skip-gram   (o → pato) (pato → o) (pato → nada) (nada → pato) (nada → na) (na → nada) (na → lagoa) (lagoa → na)
CBOW        ({pato} → o) ({o, nada} → pato) ({pato, na} → nada) ({nada, lagoa} → na) ({na} → lagoa)
```

Numa janela maior, o alcance de cada centro é sorteado de 1 a $m$. Um vizinho à distância $j$ é então usado com
probabilidade $(m - j + 1)/m$, e as palavras próximas contam mais do que as distantes.

```mermaid
flowchart LR
    T[frases] --> V["vocabulário<br/>(palavras vistas o bastante)"]
    V --> S["subamostragem<br/>das frequentes"]
    S --> P["pares<br/>(centro, vizinha)"]
    P --> G["passo do gradiente em<br/>1 verdadeira + k negativas"]
    N["tabela de<br/>palavras negativas"] --> G
    G --> E["vetores de entrada =<br/>vetores das palavras"]
```

## Amostragem negativa

### Por que não o softmax

O modelo natural de "a palavra $o$ perto da palavra $c$" é um softmax sobre o vocabulário $V$:

$$
P(o \mid c) = \frac{\exp(u_o \cdot v_c)}{\sum_{w \in V} \exp(u_w \cdot v_c)}.
$$

O gradiente dele mexe no vetor de saída de todas as palavras de $V$, a cada par do texto: com 30 mil palavras e 100 milhões
de pares, está fora de questão. A **amostragem negativa** faz uma pergunta mais fácil. Dado o par $(c, o)$, sorteie $k$
outras palavras $n_1, \dots, n_k$ de uma distribuição de ruído $Q$ e treine uma regressão logística para distinguir a vizinha
verdadeira das sorteadas.

### O objetivo

Com $\sigma(x) = 1/(1 + e^{-x})$ e $h = v_c$, a perda de um exemplo é

$$
\ell = -\ln \sigma(u_o \cdot h) - \sum_{i=1}^{k} \ln \sigma(-u_{n_i} \cdot h).
$$

Escreva $t_0 = 1$ para a palavra verdadeira e $t_i = 0$ para as negativas, e $x_i = u_i \cdot h$ para as $k + 1$ pontuações.
Como $\sigma(-x) = 1 - \sigma(x)$, a perda é a soma de $k + 1$ entropias cruzadas,

$$
\ell = -\sum_{i=0}^{k} \big[ t_i \ln \sigma(x_i) + (1 - t_i) \ln (1 - \sigma(x_i)) \big].
$$

No CBOW só o $h$ muda: é a média dos vetores de entrada do contexto, e $o$ é o centro.

### Os gradientes

A derivada da sigmoide é $\sigma'(x) = \sigma(x)(1 - \sigma(x))$, logo

```math
\frac{\partial \ell}{\partial x_i}
= -t_i \,(1 - \sigma(x_i)) + (1 - t_i)\,\sigma(x_i)
= \sigma(x_i) - t_i = e_i .
```

O **erro** $e_i$ é a probabilidade prevista menos o rótulo. Pela regra da cadeia, com $\partial x_i / \partial u_i = h$ e
$\partial x_i / \partial h = u_i$,

```math
\frac{\partial \ell}{\partial u_i} = e_i\, h,
\qquad
\frac{\partial \ell}{\partial h} = \sum_{i=0}^{k} e_i\, u_i .
```

No CBOW, $h = \frac{1}{|C|} \sum_{w \in C} v_w$, e cada palavra do contexto recebe
$`\frac{1}{|C|}\,\partial \ell / \partial h`$. Um passo de descida com taxa $\eta$ subtrai $\eta$ vezes cada gradiente: aproxima
$u_o$ e $h$ e afasta $h$ das palavras negativas, e quanto mais certa já está uma previsão, menor é o passo.

### Exemplo resolvido

Vetores de dois números e uma palavra negativa: $h = (1, 0)$, $u_0 = (\ln 3, 0)$ para a palavra verdadeira e $u_1 = (0, 1)$
para a negativa.

1. Pontuações: $x_0 = \ln 3 = 1{,}0986$ e $x_1 = 0$.
2. Probabilidades: $\sigma(x_0) = 3/4$ e $\sigma(x_1) = 1/2$.
3. Perda: $-\ln \tfrac34 - \ln \tfrac12 = 0{,}2877 + 0{,}6931 = 0{,}9808$.
4. Erros: $e_0 = \tfrac34 - 1 = -0{,}25$ e $e_1 = \tfrac12 - 0 = 0{,}5$.
5. Gradientes: $\partial \ell/\partial u_0 = (-0{,}25;\ 0)$, $\partial \ell/\partial u_1 = (0{,}5;\ 0)$ e
   $`\partial \ell/\partial h = -0{,}25\,(1{,}0986;\ 0) + 0{,}5\,(0;\ 1) = (-0{,}2747;\ 0{,}5)`$.
6. Um passo com $\eta = 0{,}4$ dá $h = (1{,}1099;\ -0{,}2)$, $u_0 = (1{,}1986;\ 0)$ e $u_1 = (-0{,}2;\ 1)$.

As pontuações agora são $1{,}3303$ e $-0{,}4220$, e a perda é $0{,}2346 + 0{,}5043 = 0{,}7389$: a palavra verdadeira ficou mais
provável e a negativa, menos.

### Custo

Um exemplo custa $O(kd)$ operações para vetores de $d$ números, qualquer que seja o tamanho do vocabulário. O texto dá cerca
de $m + 1$ pares por palavra que sobrevive à subamostragem.

### No código

`wordvec/model.py` tem `losses` e `gradients`, linha por linha como acima para um lote inteiro, e `descend`, que subtrai os
gradientes das linhas a que pertencem. Uma palavra pode aparecer muitas vezes num lote, e a linha dela tem que receber a
**soma** dos gradientes: `matrix[rows] -= step` no NumPy guardaria só um deles.

### Como saber se os gradientes estão certos

Mova um elemento de uma matriz por um $\varepsilon$ pequeno para cada lado e compare:

$$
\frac{\partial L}{\partial \theta} \approx \frac{L(\theta + \varepsilon) - L(\theta - \varepsilon)}{2\varepsilon}.
$$

Num vocabulário de sete palavras há 28 elementos em cada matriz, e dá para testar todos. `python -m wordvec gradients` faz
isso para os dois modelos, com palavras repetidas no lote, que é onde os erros se escondem.

## Palavras frequentes

### Subamostragem

Em português, *de*, *a* e *o* estão perto de tudo, e estar perto delas diz pouco. Cada ocorrência de uma palavra que é a
fração $f(w)$ do texto fica com probabilidade

```math
P_{\text{fica}}(w) = \min\!\left(1, \sqrt{t / f(w)}\right),
```

com um limiar $t$ como $10^{-4}$. Uma palavra que é 4% do texto fica uma vez em 20 ($\sqrt{0{,}0001/0{,}04} = 0{,}05$), e uma
com fração de $10^{-4}$ ou menos fica sempre. As palavras saem antes de as janelas serem cortadas, e por isso a janela das
que ficam alcança mais longe.

### A tabela de palavras negativas

A distribuição de ruído eleva as contagens a $3/4$:

$$
Q(w) = \frac{\mathrm{cont}(w)^{3/4}}{\sum_{w'} \mathrm{cont}(w')^{3/4}} .
$$

A potência achata a distribuição. De duas palavras com as contagens 16 e 1, a primeira seria sorteada 94,1% das vezes pela
contagem, e é sorteada $16^{3/4}/(16^{3/4} + 1) = 8/9 = 88{,}9$% das vezes. O valor $3/4$ vem de experimentos, e não de uma
dedução.

O sorteio acontece $k$ vezes por par e precisa ser rápido. O **método do alias** monta, para $n$ palavras, uma tabela de $n$
casas de mesma probabilidade, cada uma dividida por no máximo duas palavras:

1. multiplique cada probabilidade por $n$; as palavras abaixo de 1 são *pequenas*, e as outras, *grandes*;
2. tome uma pequena; a casa dela é dela até o seu valor, e uma grande preenche o resto e perde esse tanto;
3. a grande pode virar pequena; repita até não sobrar nada.

Para $Q = (1/2, 1/3, 1/6)$ os valores são $1{,}5$, $1$ e $0{,}5$. A terceira casa é metade da palavra 3 e metade da palavra 2,
que fica com $0{,}5$ e vira pequena. A segunda casa é então metade da palavra 2 e metade da palavra 1, que fica com 1 e tem a
primeira casa só para si. A primeira palavra tem $(1 + 0{,}5)/3 = 1/2$, como devia. Um sorteio escolhe uma casa e depois
compara um número aleatório com o corte: dois passos para qualquer vocabulário. A tabela é a `NoiseTable`, em
`wordvec/vocabulary.py`.

## Para onde os vetores convergem

O mesmo par ocorre muitas vezes, e a perda esperada dele só depende da pontuação $x = u_o \cdot v_c$. Por exemplo de treino,
ele é em média $P(c, o)$ vezes o par verdadeiro e $`k\,P(c)\,Q(o)`$ vezes um par negativo:

```math
\mathbb{E}[\ell](x) = -P(c, o) \ln \sigma(x) - k\,P(c)\,Q(o) \ln \sigma(-x).
```

A derivada é $`-P(c,o)\,(1 - \sigma(x)) + k\,P(c)\,Q(o)\,\sigma(x)`$, e ela é zero quando
$`\sigma(x)/(1 - \sigma(x)) = e^x = P(c,o) / (k\,P(c)\,Q(o))`$, isto é,

```math
u_o \cdot v_c = \ln \frac{P(c, o)}{P(c)\,Q(o)} - \ln k .
```

Quando $Q$ é a própria distribuição das palavras, o primeiro termo é a **informação mútua pontual** (PMI) das duas palavras:
quantas vezes mais elas se encontram do que se encontrariam ao acaso, em logaritmo. Se *pato* é o centro de 5% dos pares,
*lagoa* é a vizinha em 4% e as duas se encontram em 2%, o acaso daria 0,2%; a PMI é $\ln 10 = 2{,}3026$, e com $k = 5$ a melhor
pontuação é $\ln 10 - \ln 5 = \ln 2 = 0{,}6931$.

O word2vec, portanto, fatora uma tabela. $V^2$ números, um por par de palavras, são espremidos em duas matrizes de $d$
colunas, e é o aperto que faz palavras com linhas parecidas caírem perto umas das outras. Com $d = |V|$ não há aperto, e o
teste `OptimumTest` vê os produtos chegarem à fórmula.

## Perguntas aos vetores

### Vizinhas

O **cosseno** compara direções e ignora os comprimentos, que dependem de quantas vezes a palavra foi vista:

```math
\cos(a, b) = \frac{v_a \cdot v_b}{\lVert v_a \rVert\,\lVert v_b \rVert} .
```

Com cada vetor dividido pelo seu comprimento, um produto de matriz por vetor dá os cossenos de uma palavra com todas as
outras.

### Analogias

Se dois pares de palavras têm a mesma relação, as diferenças dos vetores devem ser parecidas:
$v_{\text{gatinho}} - v_{\text{gato}} \approx v_{\text{patinho}} - v_{\text{pato}}$. Para responder "*gato* está para *gatinho*
como *pato* está para quê?", procure a palavra mais próxima de
$v_{\text{gatinho}} - v_{\text{gato}} + v_{\text{pato}}$, com vetores de comprimento 1.

| Palavra | Vetor | Comprimento 1 |
|---|---|---|
| pato | $(0;\ 1)$ | $(0;\ 1)$ |
| patinho | $(1;\ 1)$ | $(0{,}7071;\ 0{,}7071)$ |
| gato | $(0;\ 2)$ | $(0;\ 1)$ |
| gatinho | $(1;\ 2)$ | $(0{,}4472;\ 0{,}8944)$ |
| lagoa | $(0{,}1;\ 1)$ | $(0{,}0995;\ 0{,}9950)$ |

A busca é por $(0{,}4472;\ 0{,}8944) - (0;\ 1) + (0;\ 1) = (0{,}4472;\ 0{,}8944)$. O cosseno dela com *patinho* é $0{,}9487$ e
com *lagoa*, $0{,}9345$: a resposta é *patinho*. As três palavras da pergunta nunca são candidatas, e essa regra importa.
Aqui a própria *gatinho* tem cosseno 1 e ganharia.

### A linha de base de que as analogias precisam

Como as palavras da pergunta não concorrem, um sistema pode acertar sem usar a relação: nos vetores treinados na
Wikipédia, a palavra mais próxima de *superior* é *inferior*, sem analogia nenhuma. A linha de base responde com a vizinha de $c$ e ignora $a$ e $b$. Na
tabela, a mais próxima de *pato* é *lagoa* ($0{,}9950$), e a linha de base erra. A fração de perguntas resolvidas só quer
dizer algo ao lado da fração que a linha de base resolve.

### Um mapa

Ninguém enxerga cem dimensões. As [componentes principais](clusters-components-and-mixtures.pt-BR.md) dão o plano que guarda
mais variância das palavras escolhidas. O plano de cinquenta palavras de alguns grupos costuma guardar um terço dela, ou
menos: palavras distantes no mapa estão distantes, mas duas desenhadas lado a lado podem diferir nas direções que saíram.

## O que os vetores também aprendem

Os vetores repetem o texto, com as suas lacunas e os seus preconceitos. Se um corpus escreve sobre um grupo de pessoas quase
sempre em certos papéis ou com certos adjetivos, os vetores os põem juntos, e o que for construído em cima herda isso. Já foi
medido: vetores treinados em texto comum reproduzem os vieses que a psicologia encontra nas pessoas. O tamanho do corpus e a
fração de analogias resolvidas não dizem nada sobre isso, e um sistema que ordena pessoas não deve se apoiar nesses vetores
sem conferir.

## Erros comuns

- **Perder gradientes repetidos.** `matrix[rows] -= step` com uma linha repetida aplica um dos passos. As diferenças finitas
  só pegam isso se o lote da conferência repetir palavras.
- **Dar o gradiente inteiro da média a cada palavra do CBOW.** A derivada tem o fator $1/|C|$, e o programa original não o usa,
  nem o gensim. As diferenças finitas mostram o erro. Com o gradiente correto, cada palavra dá um passo $|C|$ vezes menor, e a taxa
  de aprendizado precisa crescer: a que serve ao skip-gram é baixa demais.
- **Um lote grande demais.** Os gradientes de um lote são calculados no mesmo ponto e somados. Uma palavra frequente pode
  aparecer centenas de vezes num lote grande e pular por cima do mínimo; a perda então sobe.
- **Comparar pelo produto escalar.** Ele favorece vetores longos, e as vizinhas de tudo viram as mesmas poucas palavras.
- **Analogias sem linha de base**, ou sem dizer quantas perguntas tinham uma palavra fora do vocabulário.
- **Ler um mapa como evidência.** Escolha as palavras antes de olhar e diga quanta variância o plano guarda.
- **Um texto pequeno.** Com cem mil palavras, a maioria dos pares é vista uma ou duas vezes, e as vizinhas são acidentes.

## Confira o que aprendeu

1. Por que a perda começa em $(k + 1) \ln 2$ quando os vetores de saída começam em zero?
2. No exemplo resolvido, qual seria o gradiente de $h$ com a mesma palavra negativa sorteada duas vezes?
3. Com $k = 1$ e $Q$ igual à distribuição das palavras, qual é a melhor pontuação de duas palavras que se encontram
   exatamente tanto quanto o acaso diz?
4. Monte à mão a tabela do alias de $(0{,}7;\ 0{,}2;\ 0{,}1)$ e confira com a `NoiseTable`.
5. Rode `./run self-study/nlp/word-embeddings run train --corpus village --subsample 0` e compare as analogias e o tempo com
   os do limiar padrão.

## Referências

- MIKOLOV, T.; CHEN, K.; CORRADO, G.; DEAN, J. Efficient Estimation of Word Representations in Vector Space. arXiv, 2013. Os
  dois modelos e as analogias.
- MIKOLOV, T.; SUTSKEVER, I.; CHEN, K.; CORRADO, G.; DEAN, J. Distributed Representations of Words and Phrases and their
  Compositionality. arXiv, 2013. A amostragem negativa, a subamostragem e a potência $3/4$.
- GOLDBERG, Y.; LEVY, O. word2vec Explained: deriving Mikolov et al.'s negative-sampling word-embedding method. arXiv, 2014.
  O objetivo, passo a passo.
- LEVY, O.; GOLDBERG, Y.; DAGAN, I. Improving Distributional Similarity with Lessons Learned from Word Embeddings.
  Transactions of the Association for Computational Linguistics, 3, 211–225, 2015. A informação mútua deslocada, e quanto
  vale cada ajuste.
- LINZEN, T. Issues in evaluating semantic spaces using word analogies. Proceedings of the 1st Workshop on Evaluating
  Vector-Space Representations for NLP, 13–18, 2016. As linhas de base das analogias.
- IRSOY, O.; BENTON, A.; STRATOS, K. Corrected CBOW Performs as well as Skip-gram. Proceedings of the Second Workshop on Insights
  from Negative Results in NLP, 1–8, 2021. O fator que falta no CBOW.
- CALISKAN, A.; BRYSON, J. J.; NARAYANAN, A. Semantics derived automatically from language corpora contain human-like biases.
  Science, 356(6334), 183–186, 2017. Os vieses, medidos.
- WALKER, A. J. An Efficient Method for Generating Discrete Random Variables with General Distributions. ACM Transactions on
  Mathematical Software, 3(3), 253–256, 1977. O método do alias.

Onde e quando cada item foi conferido está nas [referências de estudo por conta própria](../../docs/references/self-study.md).
