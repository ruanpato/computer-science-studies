[English](supervised-learning.md) · **Português**

# Aprendizado supervisionado

O aprendizado supervisionado ajusta uma função a exemplos com resposta conhecida, e a usa em casos sem ela. Os
modelos parecem muito diferentes, de uma reta a cem árvores, e têm um só esqueleto: uma família de funções, uma
perda que diz quanto custa um erro, e um freio na complexidade. Este texto põe os modelos deste repositório
nesse esqueleto, numa tabela de seis capivaras que cabe na cabeça, e diz onde cada um é deduzido e implementado.

**Antes de ler:** derivadas, matrizes, probabilidade e a regra de Bayes. Cada seção tem um link para o texto que
deduz o seu modelo desde o começo.
**Neste repositório:** [seis capivaras por todos os modelos](../six-capybaras/README.pt-BR.md), que calcula cada
número abaixo com o código dos trabalhos ligados; os modelos estão em
[aprendizado de máquina clássico](../../self-study/machine-learning/README.pt-BR.md), e o uso deles em dados
reais na [competição do Titanic](../titanic-competition/README.pt-BR.md) e em
[classificação de textos](../../self-study/nlp/text-classification/README.pt-BR.md). A outra metade é o
[aprendizado não supervisionado](unsupervised-learning.pt-BR.md).

```mermaid
flowchart TD
    Q{O que se sabe?} -->|"um número para cada exemplo"| R[regressão]
    Q -->|"uma classe para cada exemplo"| C[classificação]
    Q -->|"só os exemplos"| U[aprendizado não supervisionado]
    R --> R1["reta, Ridge, Lasso"]
    R --> R2["árvores com boosting"]
    C --> C1["lineares: regressão logística, Naive Bayes, SVM"]
    C --> C2["por exemplos: vizinhos mais próximos"]
    C --> C3["por perguntas: árvores, florestas, boosting"]
    U --> U1["grupos: k-means, misturas"]
    U --> U2["menos dimensões: componentes principais"]
    U --> U3["tópicos: NMF, LDA"]
```

## A tabela

Seis capivaras da Lagoa do Cochilo tomaram sol, comeram melancia, e algumas dormiram no carrinho de mão:

| | Amora | Bento | Cacau | Dalva | Eusebio | Farofa |
|---|---:|---:|---:|---:|---:|---:|
| horas de sol, $x$ | 1 | 2 | 3 | 4 | 5 | 6 |
| fatias de melancia | 3 | 2 | 3 | 6 | 6 | 7 |
| dormiu | não | não | não | sim | não | sim |

Prever as fatias a partir do sol é **regressão**: a resposta é um número. Prever o cochilo é **classificação**:
a resposta é uma classe e, melhor ainda, uma probabilidade.

## Um esqueleto para todos os modelos

Um modelo é uma família de funções $f_\theta$. Aprender é escolher os parâmetros $\theta$ que tornam pequena a
perda média nos $n$ exemplos, mais uma penalidade:

```math
\hat\theta = \arg\min_\theta \; \frac1n \sum_{i=1}^{n} \ell\bigl(y_i, f_\theta(x_i)\bigr) + \lambda\, \Omega(\theta) .
```

A primeira parte é o **risco empírico**. O que queremos pequeno é a perda média em exemplos que ainda não
chegaram, o **risco**, e ele não pode ser calculado. Toda a dificuldade do assunto está na distância entre os
dois.

Quatro escolhas fazem um modelo: a família $f_\theta$, a perda $\ell$, a penalidade $\Omega$ com o seu peso
$\lambda$, e o jeito de achar o mínimo. Uma fórmula fechada, a descida do gradiente, a descida por coordenadas e
o crescimento guloso de uma árvore estão todos neste repositório.

### De onde vêm as perdas

Uma perda pode ser uma tabela de preços, e pode ser uma probabilidade. Se o modelo diz quão provável é cada
resposta, $p_\theta(y \mid x)$, e os exemplos são independentes, a probabilidade de todas as respostas é
$\prod_i p_\theta(y_i \mid x_i)$. Torná-la grande é o mesmo que tornar pequeno
$-\frac1n\sum_i \ln p_\theta(y_i \mid x_i)$: a **máxima verossimilhança** é o risco empírico com a perda
$-\ln p$.

- Um número com ruído normal, $y = f(x) + \varepsilon$ com $\varepsilon \sim \mathcal N(0, \sigma^2)$, dá
  $-\ln p = \frac{(y - f)^2}{2\sigma^2}$ mais uma constante: o **erro quadrático**.
- Uma classe com probabilidade $p$ dá $-\ln p$ para a classe que veio: a **perda logarítmica**, ou entropia
  cruzada.

## Regressão

### A reta

Os mínimos quadrados escolhem $w$ e $b$ para tornar pequeno $\sum_i (w x_i + b - y_i)^2$. Com uma variável, e
com $\bar x = 3{,}5$ e $\bar y = 4{,}5$,

$$
w = \frac{\sum_i (x_i - \bar x)(y_i - \bar y)}{\sum_i (x_i - \bar x)^2} = \frac{17{,}5}{17{,}5} = 1, \qquad b = \bar y - w \bar x = 1 :
$$

cada hora de sol vale uma fatia, e há mais uma só por estar lá. Os resíduos $\hat y - y$ são
$-1, 1, 1, -1, 0, 0$.

A dedução com muitas variáveis, pelas equações normais, por QR e por três tipos de descida do gradiente:
[Regressão linear de três jeitos](../../self-study/notes/linear-regression.pt-BR.md). Código: `normal_equation`
em [closed_form.py](../../self-study/machine-learning/linear-regression/regression/closed_form.py) e `descend`
em [descent.py](../../self-study/machine-learning/linear-regression/regression/descent.py).

### Que perda?

A melhor constante sob o erro quadrático é a **média**, e sob o erro absoluto $|y - f|$ é a **mediana**. Suponha
que Farofa tivesse comido 70 fatias em vez de 7. A média vai de 4,5 para 15, e a mediana fica em 4,5. O erro
quadrático cobra por um erro de 10 cem vezes o que cobra por um erro de 1, então ele dá ouvidos aos extremos:
isso é certo quando são reais, e errado quando são erros de digitação.

### Como medir uma regressão

Com os resíduos $r_i = \hat y_i - y_i$:

$$
\text{MSE} = \frac1n \sum_i r_i^2, \quad \text{RMSE} = \sqrt{\text{MSE}}, \quad \text{MAE} = \frac1n \sum_i |r_i|, \quad
R^2 = 1 - \frac{\sum_i r_i^2}{\sum_i (y_i - \bar y)^2} .
$$

Para a reta, o MSE é $4/6 = 0{,}667$, o RMSE é $0{,}816$ fatia, o MAE é $0{,}667$ fatia e
$R^2 = 1 - 4/21{,}5 = 0{,}814$. O RMSE e o MAE estão na unidade de $y$, e uma distância grande entre eles quer
dizer poucos erros grandes. O $R^2$ compara com o modelo que sempre responde a média; em dados novos ele pode
ser negativo, o que quer dizer que a média teria sido melhor.

## Sobreajuste

Um polinômio de grau 5 tem seis coeficientes e passa por todas as seis capivaras. O erro de treino é zero.
`run degrees` mede cada grau nas capivaras em que foi ajustado, e em cada capivara quando as outras cinco
fizeram o ajuste (deixando uma fora por vez):

| Grau | MSE, treino | MSE, fora do ajuste | Fatias sem sol | Com 7 horas |
|---:|---:|---:|---:|---:|
| 0 | 3,583 | 5,160 | 4,5 | 4,5 |
| **1** | 0,667 | **1,567** | 1,0 | 8,0 |
| 2 | 0,595 | 4,040 | 2,0 | 9,0 |
| 3 | 0,225 | 5,911 | 6,7 | 4,3 |
| 4 | 0,130 | 68,600 | 12,7 | 10,3 |
| 5 | 0,000 | nenhum | −13,0 | 36,0 |

O erro de treino cai a cada grau, e o erro fora do ajuste dá a volta na reta. O polinômio perfeito diz que uma
capivara sem sol *devolve* treze fatias. É o polinômio da
[interpolação](../../mathematics-for-computing/notes/numerical-methods.pt-BR.md#interpolação-polinomial), e a
interpolação está certa: foi o ruído que ele aprendeu.

- **Viés** é o erro de um modelo simples demais: a constante erra do mesmo jeito qualquer que seja a amostra.
- **Variância** é o erro de um modelo que segue a sua amostra: com outras seis capivaras o grau 5 seria outra
  curva.
- O erro de treino só vê o viés.

A decomposição em viés, variância e ruído, e as curvas que mostram qual deles pesa, estão em
[Validação de modelos](../../self-study/notes/model-validation.pt-BR.md). Código: `Polynomial` em
[models.py](../../self-study/machine-learning/model-validation/validation/models.py), `cross_validate` em
[crossval.py](../../self-study/machine-learning/model-validation/validation/crossval.py) e a decomposição em
[tradeoff.py](../../self-study/machine-learning/model-validation/validation/tradeoff.py).

## Regularização

Três maneiras de segurar um modelo: uma família menor (grau 1, uma árvore de profundidade 3), uma penalidade
sobre os parâmetros, ou a média de muitos modelos (as florestas, mais abaixo).

### Ridge e o Lasso

O **Ridge** soma $\alpha w^2$ à soma dos quadrados, e o **Lasso** soma $\alpha |w|$ à média dos quadrados
dividida por 2, as duas convenções do scikit-learn, que o código deste repositório segue. Com uma variável os
dois têm fórmula, com $S_{xx} = S_{xy} = 17{,}5$ e $n = 6$:

```math
w_{\text{Ridge}} = \frac{S_{xy}}{S_{xx} + \alpha}, \qquad
w_{\text{Lasso}} = \frac{\max\bigl(S_{xy}/n - \alpha,\; 0\bigr)}{S_{xx}/n} \quad \text{para } S_{xy} \ge 0 .
```

| Ridge, $\alpha$ | $w$ | Lasso, $\alpha$ | $w$ |
|---:|---:|---:|---:|
| 1 | 0,946 | 0,5 | 0,829 |
| 5 | 0,778 | 1 | 0,657 |
| 17,5 | 0,500 | 2 | 0,314 |
| 100 | 0,149 | 3 | 0,000 |

O Ridge divide e nunca chega a zero; o Lasso subtrai, e de $\alpha = 2{,}917$ em diante a inclinação é
exatamente zero. Com muitas variáveis isso quer dizer que o Ridge reparte o peso entre as que dizem o mesmo, e o
Lasso descarta algumas. A dedução dos dois, com os caminhos de todos os coeficientes:
[Ridge](../../self-study/notes/linear-regression.pt-BR.md#ridge) e
[Lasso](../../self-study/notes/linear-regression.pt-BR.md#lasso). Código: `ridge` em
[closed_form.py](../../self-study/machine-learning/linear-regression/regression/closed_form.py) e
[lasso.py](../../self-study/machine-learning/linear-regression/regression/lasso.py).

### A penalidade é uma opinião

Diga, antes de ver as capivaras, que $w$ provavelmente está perto de zero: $w \sim \mathcal N(0, \tau^2)$. Pela
regra de Bayes a posterior de $w$ é proporcional à verossimilhança vezes essa priori, e o logaritmo negativo
dela é, a menos de uma constante,

$$
\frac{1}{2\sigma^2} \sum_i (w x_i + b - y_i)^2 + \frac{w^2}{2\tau^2} .
$$

Multiplique por $2\sigma^2$, e é o Ridge com $\alpha = \sigma^2 / \tau^2$: a penalidade é forte quando os dados
são ruidosos ($\sigma$ grande) ou a opinião é firme ($\tau$ pequeno). Uma priori $\propto e^{-|w|/s}$, com o
pico em zero, dá o Lasso do mesmo jeito. Os parâmetros mais prováveis são a estimativa **MAP**, e a suavização
do Naive Bayes também é uma. Prioris e posteriores desde o começo:
[Atualização bayesiana](../../self-study/notes/bayesian-updating.pt-BR.md).

Daí vêm duas regras. Padronize as variáveis, já que um só $\alpha$ para todos os pesos supõe unidades
comparáveis. E escolha o $\alpha$ por validação cruzada, já que o erro de treino sempre prefere $\alpha = 0$.

## Classificação

Ponha a classe como $`y \in \{-1, 1\}`$ e deixe o modelo dar um escore $z = f(x)$, cujo sinal é a resposta. A
**margem** $m = yz$ é positiva quando a resposta está certa, e grande quando está certa com folga. O que
contamos no fim são erros, a perda $[m \le 0]$. Ela é plana em quase toda parte, então nenhum gradiente pode
melhorá-la, e os classificadores minimizam no lugar dela algo que se curva:

| Margem $m$ | −2 | −1 | 0 | 1 | 3 | Quem usa |
|---|---:|---:|---:|---:|---:|---|
| erro, $[m \le 0]$ | 1 | 1 | 1 | 0 | 0 | a acurácia |
| hinge, $\max(0, 1 - m)$ | 3 | 2 | 1 | 0 | 0 | máquinas de vetores de suporte |
| perda logarítmica, $\ln(1 + e^{-m})$ | 2,127 | 1,313 | 0,693 | 0,313 | 0,049 | regressão logística, boosting |

A hinge é zero de $m = 1$ em diante, então só os exemplos perto da fronteira, os **vetores de suporte**,
sustentam o modelo. A perda logarítmica nunca chega a zero, cada exemplo puxa um pouco e, em troca, o escore é
uma probabilidade.

### Regressão logística e Naive Bayes

A **regressão logística** dá $P(y = 1 \mid x) = \sigma(wx + b)$ com $\sigma(z) = 1/(1 + e^{-z})$, e minimiza a
perda logarítmica por descida do gradiente. Nas capivaras o log das chances de um cochilo é
$`1{,}145\, x - 5{,}243`$: cresce 1,145 por hora, e $P = 1/2$ em $x = 4{,}58$ horas.

O **Naive Bayes** vai pelo outro lado. Descreve o sol de cada classe, aqui por uma distribuição normal, e a
inverte com a regra de Bayes. As acordadas têm média 2,75 e variância 2,1875, as que dormiram média 5 e
variância 1. Para Dalva, com 4 horas,

```math
P(\text{cochilo} \mid 4) = \frac{\frac26\, \mathcal N(4 \mid 5, 1)}{\frac26\, \mathcal N(4 \mid 5, 1) + \frac46\, \mathcal N(4 \mid 2{,}75, 2{,}1875)}
= \frac{0{,}0807}{0{,}0807 + 0{,}1258} = 0{,}391 .
```

| | Amora | Bento | Cacau | Dalva | Eusebio | Farofa |
|---|---:|---:|---:|---:|---:|---:|
| horas de sol | 1 | 2 | 3 | 4 | 5 | 6 |
| $P(\text{cochilo})$, regressão logística | 0,016 | 0,050 | 0,141 | 0,340 | 0,618 | 0,836 |
| $P(\text{cochilo})$, Naive Bayes | 0,000 | 0,009 | 0,092 | 0,391 | 0,702 | 0,834 |

A primeira é **discriminativa**: só aprende a fronteira. O segundo é **generativo**: aprende como é cada classe,
precisa de menos exemplos quando a descrição está certa, e é enganado quando está errada. As deduções, o softmax
para mais classes, e a versão multinomial para palavras:
[Regressão logística e Naive Bayes](../../self-study/notes/logistic-regression-and-naive-bayes.pt-BR.md).
Código: [logistic.py](../../self-study/machine-learning/logistic-and-naive-bayes/classifiers/logistic.py) e
[naive_bayes.py](../../self-study/machine-learning/logistic-and-naive-bayes/classifiers/naive_bayes.py). Um
neurônio com uma sigmoide é uma regressão logística, e empilhá-los dá as
[redes neurais](../../artificial-intelligence/notes/neural-networks.pt-BR.md) de outra área.

### Máquinas de vetores de suporte

Uma máquina de vetores de suporte linear minimiza
$\tfrac12 \lVert w \rVert^2 + C \sum_i \max(0, 1 - y_i (w^\top x_i + b))$: a hinge, com a penalidade do Ridge. A
distância da fronteira à reta $m = 1$ é $1/\lVert w \rVert$, então um $\lVert w \rVert$ pequeno é uma rua larga
entre as classes. A solução só precisa dos produtos $x_i^\top x_j$. Troque-os por um **kernel** $K(x_i, x_j)$,
como $e^{-\gamma \lVert x_i - x_j \rVert^2}$, e a fronteira se curva enquanto o algoritmo continua o mesmo. O
primal, o dual e os kernels, deduzidos:
[Máquinas de vetores de suporte e kernels](../../self-study/notes/support-vector-machines.pt-BR.md). Código:
[linear.py](../../self-study/machine-learning/support-vector-machines/svm/linear.py) e
[smo.py](../../self-study/machine-learning/support-vector-machines/svm/smo.py). A competição do Titanic usa a do
scikit-learn ([models.py](../titanic-competition/titanic/models.py)).

### Vizinhos mais próximos

Guarde os exemplos, e responda com a classe da maioria entre os $k$ mais próximos. Não há perda nem treino; $k$
é o freio. Para Eusebio, com 5 horas, $k = 3$ olha para 4, 5 e 6 horas, encontra duas que dormiram, e diz que
ele dorme. Não dormiu. Distâncias, a escolha de $k$ e o problema das muitas dimensões:
[Vizinhos](../../self-study/notes/neighbours-trees-and-forests.pt-BR.md#os-vizinhos-mais-próximos). Código:
[knn.py](../../self-study/machine-learning/trees-and-forests/trees/knn.py).

### Árvores

Uma árvore pergunta "$`x_j \le t`$?", e escolhe a pergunta que deixa os dois grupos mais puros. A impureza de Gini
das proporções $p_c$ é $1 - \sum_c p_c^2$, e a entropia é $-\sum_c p_c \log_2 p_c$. O bando tem 4 acordadas e 2
que dormiram, então o seu Gini é $1 - \frac{16}{36} - \frac{4}{36} = \frac49$. A pergunta "sol $\le 3{,}5$?"
deixa $[3, 0]$ de um lado, que é puro, e $[1, 2]$ do outro, também com $\frac49$. O ganho é

$$
\frac49 - \frac36 \cdot 0 - \frac36 \cdot \frac49 = \frac29 = 0{,}222 ,
$$

o maior das cinco perguntas possíveis (a seguinte é "sol $\le 5{,}5$?", com 0,178), e com a entropia a mesma
pergunta ganha, com 0,459 bit. Mais duas perguntas terminam a árvore, e ela acerta as seis. Crescimento, limites
e custo:
[Uma árvore de decisão](../../self-study/notes/neighbours-trees-and-forests.pt-BR.md#uma-árvore-de-decisão).
Código: [tree.py](../../self-study/machine-learning/trees-and-forests/trees/tree.py).

### Florestas e boosting: muitas árvores

Os dois somam árvores, contra defeitos opostos.

- Uma **floresta aleatória** faz crescer árvores profundas, que têm pouco viés e muita variância, cada uma numa
  amostra sorteada com reposição e com um sorteio de variáveis em cada pergunta, e tira a média delas. A média
  baixa a variância. As árvores podem crescer em qualquer ordem, e mais árvores não sobreajustam. Dedução:
  [Bagging](../../self-study/notes/neighbours-trees-and-forests.pt-BR.md#bagging-por-que-a-média-funciona).
  Código: [forest.py](../../self-study/machine-learning/trees-and-forests/trees/forest.py).
- O **boosting** soma árvores rasas, que têm muito viés e pouca variância, uma depois da outra, cada uma
  ajustada ao que a soma ainda erra. As árvores dependem da ordem, e árvores demais sobreajustam.

Uma rodada de boosting para o erro quadrático, à mão. Comece com a média, 4,5. Os erros que restam são
$y - 4{,}5 = (-1{,}5, -2{,}5, -1{,}5, 1{,}5, 1{,}5, 2{,}5)$, com soma de quadrados 21,5. Uma árvore de uma
pergunta os ajusta melhor em "sol $\le 3{,}5$?", com as médias $-1{,}833$ e $1{,}833$. Somada à média, a
previsão é 2,667 para as três primeiras e 6,333 para as outras, e a soma de quadrados que resta é 1,333. A
segunda árvore deixa 0,800, a terceira 0,539.

Em geral cada árvore é ajustada ao gradiente negativo da perda na previsão atual, que para $\frac12 (y - F)^2$ é
o erro $y - F$, e é somada com uma **taxa de aprendizado** $\nu$ pequena:

```math
F_m(x) = F_{m-1}(x) + \nu\, h_m(x), \qquad h_m \approx -\frac{\partial \ell(y, F)}{\partial F}\Big|_{F = F_{m-1}} .
```

É uma descida do gradiente em que o parâmetro é a própria função. Este repositório não implementa o boosting; a
[competição do Titanic](supervised-learning-on-a-table.pt-BR.md#os-modelos-comparados) compara o do scikit-learn
com outros sete modelos.

## Como medir um classificador

### O que as respostas dizem

Para uma classe, conte os verdadeiros e os falsos positivos e negativos:

$$
\text{acurácia} = \frac{TP + TN}{n}, \quad \text{precisão} = \frac{TP}{TP + FP}, \quad \text{revocação} = \frac{TP}{TP + FN}, \quad
F_1 = \frac{2TP}{2TP + FP + FN} .
$$

As probabilidades da regressão logística acima, cortadas em dois limiares:

| Limiar | TP | FP | FN | TN | Acurácia | Precisão | Revocação | $F_1$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0,5 | 1 | 1 | 1 | 3 | 0,667 | 0,500 | 0,500 | 0,500 |
| 0,25 | 2 | 1 | 0 | 3 | 0,833 | 0,667 | 1,000 | 0,800 |

Com o limiar de costume, a acurácia é a de alguém que sempre diz "acordada". Compare sempre com a classe
majoritária.

### O limiar é uma decisão

O modelo dá uma probabilidade e o custo de um erro decide o que fazer com ela. Digamos que mover um carrinho com
uma capivara dormindo custe $c_{FN} = 3$, e conferir uma que está acordada custe $c_{FP} = 1$. Dizer "dormindo"
custa $`(1 - p)\, c_{FP}`$ em média, e dizer "acordada" custa $`p\, c_{FN}`$. O primeiro é mais barato quando

$$
p \ge \frac{c_{FP}}{c_{FP} + c_{FN}} = \frac14 ,
$$

a segunda linha da tabela. Isso precisa de probabilidades honestas, e é o que a
[calibração](../../self-study/notes/logistic-regression-and-naive-bayes.pt-BR.md#calibração) confere e conserta.

### Sem um limiar

A **curva ROC** mostra a revocação contra a proporção de alarmes falsos, $FP/(FP + TN)$, para todos os limiares.
A área embaixo dela é a probabilidade de um positivo ter um escore maior que o de um negativo. Há
$2 \cdot 4 = 8$ pares de uma que dormiu e uma acordada. Só Dalva, abaixo de Eusebio, está na ordem errada, então
a área é $7/8 = 0{,}875$.

A ROC não vê quão raros são os positivos, e a precisão vê. Um detector com revocação de 0,9 e 5 alarmes falsos
em 100 tem, para uma proporção $\pi$ de positivos,

```math
\text{precisão} = \frac{0{,}9\, \pi}{0{,}9\, \pi + 0{,}05\, (1 - \pi)} ,
```

0,947 quando metade é positiva e 0,154 quando uma em cem é: a mesma ROC, e cinco alarmes em seis são falsos. Com
positivos raros, olhe a precisão e a revocação.

A matriz de confusão, as médias entre classes e a ROC em detalhe:
[Como medir um classificador](../../self-study/notes/logistic-regression-and-naive-bayes.pt-BR.md#medindo-um-classificador).
Código: [metrics.py](../../self-study/machine-learning/logistic-and-naive-bayes/classifiers/metrics.py).

## Dos dados a um modelo validado

```mermaid
flowchart TB
    D[dados com respostas] --> H["separe uma parte, e não a leia"]
    D --> V[a outra parte]
    V --> B["linha de base: a média, ou a classe majoritária"]
    V --> F["corte em k partes"]
    F --> P["nas partes de treino: preencher, escalar, escolher variáveis, ajustar"]
    P --> S["pontuar na parte que sobrou"]
    S -->|"próxima parte, próxima configuração"| P
    S --> C["escolha as configurações pela média"]
    C --> R["ajuste-as uma vez no conjunto todo"]
    R --> T["meça uma vez na parte separada, com um intervalo"]
    H --> T
    T --> U["use, e observe se os dados mudam"]
```

Todo passo que aprende com os dados, até uma média para escalar, fica dentro das partes da validação cruzada;
senão a pontuação já viu as próprias respostas. A melhor pontuação de uma busca favorece a vencedora, e a
[validação cruzada aninhada](../../self-study/notes/model-validation.pt-BR.md#escolher-entre-modelos-validação-cruzada-aninhada)
mede a própria busca. [Aprendizado supervisionado numa tabela](supervised-learning-on-a-table.pt-BR.md) percorre
esses passos numa lista de passageiros, com os vazamentos mostrados um a um, e
[Validação de modelos](../../self-study/notes/model-validation.pt-BR.md) os deduz.

O que as seis capivaras dizem no fim? `run classifiers` deixa uma fora por vez:

| Classificador | Acertos, treino | Acertos, fora do ajuste |
|---|---:|---:|
| classe majoritária | 0,667 | **0,667** |
| regressão logística, $C = 1$ | 0,667 | 0,500 |
| Naive Bayes | 0,667 | 0,500 |
| 1 vizinho | 1,000 | 0,500 |
| 3 vizinhos | 0,667 | 0,500 |
| árvore sem limites | 1,000 | 0,500 |

Os dois que são perfeitos no treino não são melhores que os outros, e ninguém ganha de "acordada". Seis exemplos
bastam para mostrar como um modelo funciona, e não para mostrar que ele funciona.

## Qual deles, e quando

| Modelo | Perda e freio | Use quando | Cuidado com |
|---|---|---|---|
| [Regressão linear, Ridge, Lasso](../../self-study/machine-learning/linear-regression/README.pt-BR.md) | erro quadrático; $\alpha$ | o efeito de cada variável tem que ser lido; poucos exemplos | curvas e interações que ninguém lhe deu; escalas |
| [Regressão logística](../../self-study/machine-learning/logistic-and-naive-bayes/README.pt-BR.md) | perda logarítmica; $C$ | um primeiro classificador, probabilidades, muitas variáveis esparsas como palavras | o mesmo que a reta |
| [Naive Bayes](../../self-study/machine-learning/logistic-and-naive-bayes/README.pt-BR.md) | verossimilhança de cada classe; suavização | pouquíssimos exemplos, texto, uma só passada nos dados | variáveis correlacionadas contadas duas vezes: probabilidades seguras demais |
| [Máquina de vetores de suporte](../../self-study/machine-learning/support-vector-machines/README.pt-BR.md) | hinge; $C$ e o kernel | fronteiras que se curvam, até alguns milhares de exemplos | escalas, a escolha de $\gamma$, sem probabilidades diretas |
| [Vizinhos mais próximos](../../self-study/machine-learning/trees-and-forests/README.pt-BR.md) | nenhuma; $k$ | poucas dimensões, e uma distância que significa algo | respostas lentas, escalas, muitas dimensões |
| [Árvore](../../self-study/machine-learning/trees-and-forests/README.pt-BR.md) | impureza; profundidade, tamanho da folha | a resposta tem que ser explicada como perguntas | uma pequena mudança nos dados dá outra árvore |
| [Floresta aleatória](../../self-study/machine-learning/trees-and-forests/README.pt-BR.md) | impureza; o número de variáveis por pergunta | uma tabela de colunas variadas, com pouco ajuste | tamanho, não extrapola |
| Boosting (scikit-learn) | qualquer uma com gradiente; rodadas, $\nu$, profundidade | uma tabela, e tempo para ajustar | sobreajusta com rodadas demais |
| [Rede neural](../../artificial-intelligence/neural-networks/README.pt-BR.md) | qualquer uma com gradiente; tamanho, penalidade | imagens, som, texto, muitos dados | muitas configurações, e muitos dados |

Comece pela linha de base e pelo modelo linear. Um modelo complexo tem que ganhar o seu lugar em dados fora do
ajuste.

## Erros comuns

- **Ler o erro de treino como resultado.** Ele é 0 para o grau 5, o vizinho único e a árvore, e nenhum deles é
  bom.
- **Informar a acurácia sem a classe majoritária ao lado.**
- **Manter o limiar em 0,5 quando os dois erros custam diferente.**
- **Comparar penalidades entre modelos.** O $\alpha$ multiplica outra coisa no Ridge e no Lasso, e o $C$ é o
  inverso de uma penalidade.
- **Escalar, preencher ou escolher variáveis antes de cortar as partes.**
- **Extrapolar.** Nada nas seis capivaras fala de 12 horas de sol. Uma reta responde 13 fatias sem piscar, e uma
  árvore responde o mesmo que para 6.

## Confira o que aprendeu

1. Acrescente uma sétima capivara com 7 horas e 8 fatias. O $w$ e o $b$ mudam? Responda sem calcular.
2. Que $\alpha$ faz a inclinação do Ridge ser $0{,}25$? E a do Lasso?
3. Com $c_{FN} = 1$ e $c_{FP} = 9$, qual é o limiar? O que viram as duas capivaras acima de 0,5?
4. Por que a área sob a curva ROC é a mesma para as probabilidades do Naive Bayes?
5. Rode `./run machine-learning/six-capybaras run cuts` e calcule a linha de "sol $\le 5{,}5$" à mão, com as
   duas impurezas.
6. Em `run degrees`, por que o grau 5 não pode ser medido fora do ajuste?

## Referências

- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009.
  Capítulos 2 e 3 para o esqueleto e os modelos lineares, 7 para medir modelos, 10 para boosting, 12 para
  máquinas de vetores de suporte e 15 para florestas.
- BISHOP, C. M. Pattern Recognition and Machine Learning. Springer, 2006. A leitura das perdas e das penalidades
  como probabilidade.
- MURPHY, K. P. Machine Learning: A Probabilistic Perspective. MIT Press, 2012. O mesmo, com mais modelos.
- JAMES, G.; WITTEN, D.; HASTIE, T.; TIBSHIRANI, R. An Introduction to Statistical Learning. 2. ed. Springer,
  2021. Os mesmos assuntos com menos matemática.
- FRIEDMAN, J. H. Greedy function approximation: a gradient boosting machine. The Annals of Statistics, 29(5),
  2001. O boosting como uma descida no espaço das funções.
- CORTES, C.; VAPNIK, V. Support-vector networks. Machine Learning, 20(3), 1995.
- SAITO, T.; REHMSMEIER, M. The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating
  Binary Classifiers on Imbalanced Datasets. PLOS ONE, 10(3), e0118432, 2015.

Os ISBNs, DOIs e links estão nas
[referências de aprendizado de máquina](../../docs/references/machine-learning.md). Cada texto ligado tem as
referências dos seus modelos.
