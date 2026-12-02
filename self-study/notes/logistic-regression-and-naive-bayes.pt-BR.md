[English](logistic-regression-and-naive-bayes.md) · **Português**

# Regressão logística e Naive Bayes

Um classificador lê as variáveis $x$ de uma amostra e responde com uma classe, e um bom classificador também
diz o quanto tem certeza. A regressão logística e o Naive Bayes são as duas maneiras clássicas de chegar a
essa probabilidade: a primeira modela $P(y \mid x)$ diretamente e a aprende por descida do gradiente; o
segundo modela como cada classe produz as suas variáveis, $P(x \mid y)$, e inverte com a regra de Bayes. Este
texto deriva os dois, as métricas que os julgam e a calibração que torna as suas probabilidades honestas.

**Antes de ler:** a regra de Bayes (veja [atualização bayesiana de uma proporção](bayesian-updating.pt-BR.md)),
a derivada de uma função de várias variáveis, e vetores e matrizes.
**Neste repositório:** [regressão logística e Naive Bayes do zero](../machine-learning/logistic-and-naive-bayes/README.pt-BR.md).

## Regressão logística

Um escore linear $z = w^\top x + b$ pode ser qualquer número real; uma probabilidade vive em $[0, 1]$. A
**sigmoide** $\sigma(z) = 1/(1 + e^{-z})$ leva um no outro, e o modelo é

$$
P(y = 1 \mid x) = \sigma(w^\top x + b), \qquad \log\frac{P(y = 1 \mid x)}{P(y = 0 \mid x)} = w^\top x + b,
$$

então o escore é o **log da razão de chances** da classe positiva, e a fronteira $P = 1/2$ é o hiperplano
$z = 0$.

### A perda

A verossimilhança de $n$ rótulos independentes $`y_i \in \{0, 1\}`$ é $\prod_i p_i^{y_i}(1 - p_i)^{1 - y_i}$
com $p_i = \sigma(z_i)$. O seu logaritmo negativo, em média, é a **entropia cruzada**. Com
$\log \sigma(z) = z - \log(1 + e^{z})$ e $\log(1 - \sigma(z)) = -\log(1 + e^{z})$, cada termo simplifica:

$$
\ell_i = -y_i \log p_i - (1 - y_i)\log(1 - p_i) = \log(1 + e^{z_i}) - y_i z_i .
$$

Uma penalidade L2 mantém os pesos finitos quando as classes podem ser separadas. O trabalho minimiza o
objetivo do scikit-learn, $\tfrac12\lVert w\rVert^2 + C\sum_i \ell_i$, dividido por $Cn$, que tem o mesmo
mínimo e se lê como uma média:

$$
J(w, b) = \frac{1}{n}\sum_{i=1}^{n} \big[\log(1 + e^{z_i}) - y_i z_i\big] + \frac{\lVert w \rVert^2}{2Cn}.
$$

O intercepto $b$ não é penalizado. Um $C$ pequeno quer dizer uma penalidade forte.

### O gradiente

A sigmoide tem a derivada $\sigma'(z) = \sigma(z)(1 - \sigma(z))$, então
$\frac{d}{dz}\log(1 + e^{z}) = \sigma(z)$ e $\partial \ell_i / \partial z_i = p_i - y_i$: o resíduo. Como
$\partial z_i / \partial w = x_i$ e $\partial z_i / \partial b = 1$, a regra da cadeia dá

$$
\nabla_w J = \frac{1}{n} X^\top (p - y) + \frac{w}{Cn}, \qquad \frac{\partial J}{\partial b} = \frac{1}{n}\sum_i (p_i - y_i).
$$

A segunda derivada de $\ell_i$ em $z_i$ é $p_i(1 - p_i) \le 1/4$, então a hessiana de $J$ é semidefinida
positiva (mais $`I/(Cn)`$): $J$ é convexa e tem um único mínimo.

### A softmax, para mais classes

Com $K$ classes há um escore por classe, $z_k = w_k^\top x + b_k$, e a **softmax**
$P(y = k \mid x) = e^{z_k} / \sum_j e^{z_j}$. Com alvos one-hot $Y$ (a linha $i$ tem um 1 na coluna de
$y_i$), a perda de uma amostra é $-\log P(y_i \mid x_i) = \log\sum_j e^{z_{ij}} - z_{i,y_i}$, e os mesmos
passos dão a mesma forma de gradiente:

$$
\nabla_W J = \frac{1}{n} X^\top (P - Y) + \frac{W}{Cn}, \qquad \nabla_b J = \frac{1}{n}\sum_i (P_i - Y_i).
$$

Com duas classes, só $w_1 - w_0$ importa para as probabilidades, e a penalidade
$\lVert w_0\rVert^2 + \lVert w_1\rVert^2$ é mínima em $w_0 = -w_1$, onde vale
$\tfrac12\lVert w_1 - w_0\rVert^2$: a softmax de duas classes é a sigmoide com o dobro do $C$.

## Descida do gradiente

### Como funciona

```text
params <- 0
repita até o maior componente do gradiente ficar abaixo de tol:
    params <- params - eta * gradiente(params)
```

Um passo $\eta = 1/L$ nunca sobe a perda quando $L$ limita a curvatura. Para a sigmoide,
$L = \tfrac14 \lambda_{\max}(\tilde X^\top \tilde X / n) + \tfrac{1}{Cn}$, onde $\tilde X$ é $X$ com uma
coluna de uns para o intercepto; a softmax usa $\tfrac12$ no lugar de $\tfrac14$. O maior autovalor vem do
método da potência, que só multiplica por $\tilde X$ e $\tilde X^\top$.

O **momento de Nesterov** calcula o gradiente num ponto empurrado à frente ao longo do último passo,
$v = w_t + \frac{t_k - 1}{t_{k+1}}(w_t - w_{t-1})$ com $t_{k+1} = (1 + \sqrt{1 + 4t_k^2})/2$, e dá o passo
de lá. Quando a perda sobe, o momento é descartado e um passo simples é dado (um reinício).

### Exemplo resolvido

Quatro amostras com uma variável: $x = (0, 1, 2, 3)$, $y = (0, 0, 1, 1)$, sem penalidade. Em $w = b = 0$
todo $p_i = 1/2$ e $J = \log 2 \approx 0{,}6931$. Os resíduos são
$p - y = (\tfrac12, \tfrac12, -\tfrac12, -\tfrac12)$, então

$$
\frac{\partial J}{\partial w} = \tfrac14\big(0 + \tfrac12 - 1 - \tfrac32\big) = -\tfrac12, \qquad \frac{\partial J}{\partial b} = 0 .
$$

Aqui $`\tilde X^\top \tilde X / 4 = \begin{pmatrix} 3{,}5 & 1{,}5 \\ 1{,}5 & 1 \end{pmatrix}`$ tem
$\lambda_{\max} \approx 4{,}203$, então $L \approx 1{,}051$ e qualquer passo até $1/L \approx 0{,}952$ é
seguro. Um passo $\eta = 1/2$ dá $w = 1/4$, $b = 0$, e $J$ cai para $0{,}5950$.

### Conferindo o gradiente

Um sinal trocado ou um $1/n$ esquecido num gradiente ainda deixa a descida rodar, só que para o lugar
errado. A **checagem do gradiente** compara cada componente com uma diferença central,

$$
\frac{\partial J}{\partial w_j} \approx \frac{J(w + h e_j) - J(w - h e_j)}{2h}, \qquad \text{erro } O(h^2),
$$

num ponto aleatório. Com $h = 10^{-6}$ o maior erro relativo dos gradientes corretos do trabalho fica em
cerca de $2 \times 10^{-9}$ para a sigmoide e $2 \times 10^{-8}$ para a softmax; um gradiente errado erra
por muito mais.

### Custo

Um passo custa dois produtos por $X$: $O(nd)$ para a sigmoide, $O(ndK)$ para a softmax. A descida simples
precisa de um número de passos que cresce com o número de condição $L/\mu$; com momento, com a raiz dele.
Nos dados de câncer de mama, 760 passos com momento contra 17754 sem.

## Naive Bayes

A regra de Bayes dá $`P(c \mid x) = P(c)\,P(x \mid c) / P(x)`$. O denominador é o mesmo para toda classe,
então a classe com a maior posteriori é a que tem o maior $`P(c)\,P(x \mid c)`$. Modelar $P(x \mid c)$ para as
$d$ variáveis juntas é difícil; a hipótese **ingênua** é que as variáveis são independentes dada a classe,
$P(x \mid c) = \prod_j P(x_j \mid c)$. Em logaritmos, a **regra de decisão** é

$$
\hat c = \arg\max_c \Big[\log P(c) + \sum_{j=1}^{d} \log P(x_j \mid c)\Big].
$$

O colchete é a **log-verossimilhança conjunta**; a posteriori é a softmax dela sobre as classes. $P(c)$ é a
fração da classe $c$ nos dados de treino.

### Gaussiano

Para variáveis reais, $x_j \mid c \sim \mathcal N(\theta_{cj}, \sigma^2_{cj})$, com a média e a variância da
variável $j$ na classe $c$:

$$
\log P(x_j \mid c) = -\tfrac12 \log(2\pi\sigma^2_{cj}) - \frac{(x_j - \theta_{cj})^2}{2\sigma^2_{cj}} .
$$

Uma variável constante dentro de uma classe tem variância 0, então uma fração da maior variância, $10^{-9}$
por padrão, é somada a todo $\sigma^2_{cj}$. A log-verossimilhança conjunta é quadrática em $x$, então as
fronteiras são quádricas; quando duas classes têm as mesmas variâncias, os termos quadrados se cancelam e a
fronteira é um hiperplano. Com uma variável, médias 0 e 4 e variância 1, a fronteira é o ponto médio 2.

### Multinomial, com suavização

Para contagens (palavras num texto, tinta num pixel de uma imagem pequena), a amostra é um sorteio de
$\sum_j x_j$ itens da distribuição $\theta_c$ da classe sobre as $d$ variáveis, e
$\log P(x \mid c) = \sum_j x_j \log\theta_{cj}$ mais um termo que não depende de $c$. O
$\theta_{cj} = N_{cj}/N_c$ de máxima verossimilhança, a fração da variável $j$ entre todas as contagens da
classe $c$, dá probabilidade 0 a uma variável nunca vista numa classe, e uma só dessas descarta a classe. A
**suavização** soma $\alpha$ pseudocontagens a cada variável (a regra de Laplace para $\alpha = 1$):

$$
\hat\theta_{cj} = \frac{N_{cj} + \alpha}{N_c + \alpha d}.
$$

A regra fica então linear em $x$: $\log P(c) + x^\top \log\hat\theta_c$.

### Exemplo resolvido

Duas palavras, *whiskers* (bigodes) e *crust* (massa). As cartas de "gato perdido" têm contagens $(3, 1)$ e
$(1, 1)$, então $N_{\text{cat}} = (4, 2)$; a única carta de "torta" tem $(0, 2)$. Com $\alpha = 1$ e $d = 2$:

| | $\hat\theta_{\cdot,\text{whiskers}}$ | $\hat\theta_{\cdot,\text{crust}}$ | $P(c)$ |
|---|---|---|---|
| cat | $(4 + 1)/(6 + 2) = 5/8$ | $(2 + 1)/8 = 3/8$ | $2/3$ |
| pie | $(0 + 1)/(2 + 2) = 1/4$ | $(2 + 1)/4 = 3/4$ | $1/3$ |

Uma carta nova com uma de cada palavra pontua $\tfrac23 \cdot \tfrac58 \cdot \tfrac38 = \tfrac{5}{32}$ para
gato e $\tfrac13 \cdot \tfrac14 \cdot \tfrac34 = \tfrac{2}{32}$ para torta, então
$P(\text{cat} \mid x) = 5/7$. Sem suavização, $\hat\theta_{\text{pie},\text{whiskers}} = 0$ e a carta nunca
poderia ser sobre torta.

### Duas pontas de uma reta

O Naive Bayes multinomial e a regressão logística terminam ambos num escore linear. O Naive Bayes fixa os
pesos a partir de contagens numa passada, sem olhar como as variáveis interagem; a regressão logística ajusta
os pesos aos rótulos e paga com um ajuste iterativo. O Naive Bayes conta duas vezes variáveis correlacionadas,
o que deixa as suas probabilidades perto demais de 0 e 1, a razão da calibração abaixo.

## Medindo um classificador

### A matriz de confusão e o que vem dela

A **matriz de confusão** $C_{ij}$ conta as amostras da classe verdadeira $i$ previstas como $j$. Para uma
classe, $TP$ é a sua célula da diagonal, $FP$ o resto da sua coluna e $FN$ o resto da sua linha:

```math
\text{precisão} = \frac{TP}{TP + FP}, \qquad \text{revocação} = \frac{TP}{TP + FN}, \qquad
F_1 = \frac{2\,\text{precisão}\cdot\text{revocação}}{\text{precisão} + \text{revocação}} = \frac{2TP}{2TP + FP + FN}.
```

A média **macro** dá o mesmo peso a cada classe, a média **ponderada** pesa pelo número de amostras, e a
média **micro** junta todas as decisões, o que, com um rótulo por amostra, é igual à acurácia.

Exemplo resolvido: em dez manhãs um alarme de fumaça tocou em 2, 3, 5, 8 e 9, e houve fumaça em 2, 3, 4 e 9.
Então $TP = 3$ (2, 3, 9), $FP = 2$ (5, 8), $FN = 1$ (4): precisão $3/5$, revocação $3/4$, $F_1 = 6/9 = 2/3$.

### A curva ROC e a sua área

Um classificador que dá um escore $s$ só decide quando um limiar $t$ é fixado: positivo quando $s \ge t$.
Cada limiar dá uma **taxa de verdadeiros positivos** $TP/(TP + FN)$ e uma **taxa de falsos positivos**
$FP/(FP + TN)$; a **curva ROC** liga esses pontos de $t = +\infty$, em $(0, 0)$, até o menor escore, em
$(1, 1)$. Amostras com o mesmo escore cruzam o limiar juntas, então empates fazem degraus diagonais.

```mermaid
flowchart LR
    A["ordene os escores,<br/>o maior primeiro"] --> B["para cada escore distinto:<br/>conte TP e FP nele ou acima"]
    B --> C["ponto (FP/N, TP/P)"]
    C --> D["área por trapézios"]
```

A área sob a curva tem um sentido próprio: é a probabilidade de um positivo ao acaso ter escore maior que um
negativo ao acaso, com empates valendo $1/2$. Exemplo resolvido: os positivos têm escores $0{,}9$, $0{,}5$ e
$0{,}3$, e os negativos $0{,}9$ e $0{,}3$. Os seis pares dão $\tfrac12, 1, 0, 1, 0, \tfrac12$, então a área
é $3/6 = 0{,}5$; a curva passa por $(0, 0), (\tfrac12, \tfrac13), (\tfrac12, \tfrac23), (1, 1)$, e os seus
trapézios também somam $0{,}5$.

## Calibração

Um modelo é **calibrado** quando, entre as amostras a que dá probabilidade $0{,}8$, cerca de 80% são
positivas. O **diagrama de confiabilidade** corta $[0, 1]$ em faixas e, para cada faixa, marca a frequência
observada de positivos contra a probabilidade prevista média; um modelo calibrado fica na diagonal. O **erro
de calibração esperado** soma as distâncias, pesadas pela fração de amostras em cada faixa:
$`\mathrm{ECE} = \sum_b \frac{n_b}{n}\,\lvert \bar y_b - \bar p_b \rvert`$. O **escore de Brier**
$\frac1n\sum_i (p_i - y_i)^2$ e o log loss medem calibração e nitidez juntos.

Um calibrador é ajustado em dados que o modelo não viu no treino, uma **parte de calibração**, e leva o escore
$f$ do modelo a uma nova probabilidade.

- O **escalonamento de Platt** ajusta $P(y = 1 \mid f) = 1/(1 + e^{Af + B})$: uma regressão logística com
  uma variável, resolvida aqui pelo método de Newton. Os seus alvos não são 0 e 1 mas $(N_+ + 1)/(N_+ + 2)$ e
  $1/(N_- + 2)$, para que uma separação perfeita ainda dê um $A$ finito.
- A **regressão isotônica** ajusta a função não decrescente de $f$ mais perto dos rótulos em erro
  quadrático. O **pool-adjacent-violators** percorre os rótulos em ordem de escore e, sempre que um valor
  fica abaixo do bloco anterior, junta os dois na sua média ponderada, juntando para trás enquanto a ordem
  continua quebrada. Para $1, 3, 2, 4, 3, 5$: $3 > 2$ vira $2{,}5, 2{,}5$ e $4 > 3$ vira $3{,}5, 3{,}5$, dando
  $1;\ 2{,}5;\ 2{,}5;\ 3{,}5;\ 3{,}5;\ 5$. Entre os pontos ajustados o trabalho interpola linearmente.

O escalonamento de Platt tem dois parâmetros e só consegue dobrar os escores ao longo de uma sigmoide; a
regressão isotônica segue qualquer forma monótona mas precisa de mais dados, e numa parte de calibração
pequena dá probabilidades de exatamente 0 ou 1.

```mermaid
flowchart LR
    D[dataset] --> S{divisão estratificada}
    S -->|60%| T[ajusta o modelo]
    S -->|20%| K[ajusta o calibrador nos escores do modelo]
    S -->|20%| E[mede na parte de teste]
    T --> K --> E
```

## Erros comuns

- Padronizar com a média e o desvio-padrão de todos os dados: a parte de teste vaza para o treino. Ajuste o
  padronizador só na parte de treino.
- Calcular $\log(1 + e^z)$ ou a softmax diretamente: $e^{1000}$ estoura. Use $\log(1 + e^{z})$ como
  `logaddexp(0, z)` e subtraia o máximo da linha antes da softmax.
- Esquecer a suavização no modelo multinomial, e uma palavra não vista numa classe zera a probabilidade dela.
- Ajustar o calibrador na parte de treino, onde o modelo é confiante demais: calibre em dados separados.
- Ler só a acurácia com classes desbalanceadas: um modelo que sempre responde "benigno" acerta 63% nos dados
  de câncer de mama. Olhe a matriz de confusão e a revocação de cada classe.

## Confira

1. Por que o gradiente da entropia cruzada em $z$ é só $p - y$? Derive a partir de $\sigma' = \sigma(1 - \sigma)$.
2. Duas classes gaussianas com as mesmas variâncias dão uma fronteira reta; o que a curva? Rode `run plot` e
   compare os dois painéis de `boundaries-fruit-stall.svg`.
3. No exemplo resolvido do modelo multinomial, quanto vale $P(\text{cat} \mid x)$ para uma carta com duas
   *crust* e nada mais?
4. Rode `run compare --dataset breast-cancer --C 0.01` e `--C 100`. Como mudam as iterações, e por quê?
5. Por que a regressão isotônica sobe o log loss no `breast-cancer` enquanto baixa o escore de Brier? Olhe a
   tabela de confiabilidade do `run calibrate`.

## Referências

- BISHOP, C. M. Pattern Recognition and Machine Learning. Springer, 2006. Capítulo 4, modelos lineares para
  classificação: a regressão logística, a softmax e os seus gradientes, e os modelos generativos.
- MURPHY, K. P. Machine Learning: A Probabilistic Perspective. MIT Press, 2012. Capítulo 3 para o Naive Bayes
  e a sua suavização, capítulo 8 para a regressão logística e a sua otimização.
- MANNING, C. D.; RAGHAVAN, P.; SCHÜTZE, H. Introduction to Information Retrieval. Cambridge University
  Press, 2008. Capítulo 13, o Naive Bayes multinomial para texto, e as métricas do capítulo 8.
- FAWCETT, T. An introduction to ROC analysis. Pattern Recognition Letters, 27(8), 861–874, 2006. A curva
  ROC, a sua construção com empates e o sentido da sua área.
- BRIER, G. W. Verification of forecasts expressed in terms of probability. Monthly Weather Review, 78(1),
  1–3, 1950. O escore de Brier.
- ZADROZNY, B.; ELKAN, C. Transforming classifier scores into accurate multiclass probability estimates.
  KDD 2002, 694–699. A regressão isotônica como calibrador.
- NICULESCU-MIZIL, A.; CARUANA, R. Predicting good probabilities with supervised learning. ICML 2005,
  625–632. O escalonamento de Platt e a regressão isotônica comparados, e por que o Naive Bayes empurra as
  probabilidades para as pontas.

Onde e quando cada entrada foi conferida está nas [referências de estudo por conta própria](../../docs/references/self-study.md).
