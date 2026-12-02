[English](model-validation.md) · **Português**

# Validação de modelos e o compromisso entre viés e variância

Um modelo é ajustado nos dados que existem e usado em dados que ainda não chegaram. O erro dele nos primeiros
diz pouco sobre o erro nos segundos, e quase todas as maneiras de estimar o segundo podem ser enganadas, muitas
vezes por quem as usa. Este texto explica de onde vem o erro em dados novos, como a validação cruzada o estima,
como ler as curvas que diagnosticam um modelo, e como escolher entre muitos modelos sem acreditar na própria
sorte.

**Antes de ler:** os mínimos quadrados e a Ridge (veja
[Regressão linear de três maneiras](linear-regression.pt-BR.md)), a acurácia de um classificador (veja
[Regressão logística e Naive Bayes](logistic-regression-and-naive-bayes.pt-BR.md)), e a média e a variância de
uma variável aleatória.
**Neste repositório:** [validação de modelos do zero](../machine-learning/model-validation/README.pt-BR.md), de
onde vêm todos os exemplos abaixo, e a
[competição do Titanic no Kaggle](../../machine-learning/titanic-competition/README.pt-BR.md), que aplica a mesma
prática com o scikit-learn.

## Viés, variância e ruído

Meça uma quantidade nos pontos $x_1, \dots, x_n$: $y_i = f(x_i) + \varepsilon_i$, com ruído de média 0 e
variância $\sigma^2$. Ajuste um modelo $\hat f$ a estes $y$. Se o ruído fosse outro, o modelo seria outro, então
$\hat f(x)$ é uma variável aleatória, e o erro numa medida nova $y = f(x) + \varepsilon$ é uma média sobre os dois
ruídos.

### Como funciona

Escreva $\bar f = \mathbb E \hat f(x)$ para o modelo que sairia em média, e divida o erro em $x$ em três:

$$
y - \hat f = \underbrace{\varepsilon}_{\text{ruído novo}} + \underbrace{(f - \bar f)}_{\text{constante}} + \underbrace{(\bar f - \hat f)}_{\text{média } 0} .
$$

Eleve ao quadrado e tire a média. O ruído novo é independente de $\hat f$, e o último termo tem média 0, então os
três produtos cruzados somem:

```math
\mathbb E\,(y - \hat f)^2 = \underbrace{(\bar f - f)^2}_{\text{viés}^2} + \underbrace{\mathbb E\,(\hat f - \bar f)^2}_{\text{variância}} + \underbrace{\sigma^2}_{\text{ruído}} .
```

- O **viés** é errar do mesmo jeito todas as vezes: uma reta não consegue seguir uma curva.
- A **variância** é errar de um jeito novo a cada vez: um modelo flexível segue o ruído que recebeu.
- O **ruído** é dos dados, e nenhum modelo o tira.

Os mínimos quadrados e a Ridge são **lineares em $y$**: as previsões nos $n$ pontos são $\hat y = Hy$ para uma
matriz $H$ que só depende dos $x_i$. Então $\mathbb E \hat y = Hf$, a covariância de $\hat y$ é
$\sigma^2 H H^\top$, e as médias sobre os pontos são exatas:

$$
\text{viés}^2 = \frac{1}{n} \lVert Hf - f \rVert^2, \qquad \text{variância} = \frac{\sigma^2}{n} \lVert H \rVert_F^2 .
$$

Para os mínimos quadrados com $p$ coeficientes, $H$ é a projeção sobre as colunas de $X$, então $H H^\top = H$, o
traço dela é $p$, e a variância é $\sigma^2 p / n$: cada coeficiente custa o mesmo, ajude ou não. A Ridge encolhe
$H$, o que baixa a variância e sobe o viés.

### Exemplo resolvido

Três pontos $x = -1, 0, 1$, a verdade $f = (0, 2, 4)$, ruído de variância 1.

| Modelo | $p$ | Previsão média | Viés² | Variância | Ruído | Erro em dados novos |
|---|---:|---|---:|---:|---:|---:|
| constante | 1 | $(2, 2, 2)$ | $(4 + 0 + 4)/3 = 8/3$ | $1/3$ | 1 | $4$ |
| reta | 2 | $(0, 2, 4)$ | $0$ | $2/3$ | 1 | $5/3$ |
| parábola | 3 | $(0, 2, 4)$ | $0$ | $1$ | 1 | $2$ |

A parábola passa por quaisquer três pontos, então o erro dela nos dados de treino é sempre 0, o melhor dos três, e
em dados novos ela perde para a reta. Em geral o erro de treino dos mínimos quadrados é, em média,
$\text{viés}^2 + \sigma^2 (1 - p/n)$: ele é bom demais por $2 \sigma^2 p / n$, e mais ainda quanto mais complexo o
modelo.

### Um galo

O Maestro Percival canta 25 vezes em horas fixas entre 4:00 e 8:00. A verdade é
$f(x) = 72 + 10 \sin(3{,}5 x) + 4x$ dB, e o aparelho erra por $\sigma = 3$ dB. O `run tradeoff` ajusta polinômios
a 500 manhãs imaginadas, que só diferem no ruído:

| Grau | Viés² (exato) | Variância (exata, $9(d+1)/25$) | Ruído | Soma | Medido em cantos novos |
|---:|---:|---:|---:|---:|---:|
| 1 | 31,51 | 0,72 | 9 | 41,23 | 40,98 |
| 3 | 1,38 | 1,44 | 9 | 11,82 | 11,71 |
| **5** | 0,01 | 2,16 | 9 | **11,17** | 11,16 |
| 12 | 0,00 | 4,68 | 9 | 13,68 | 13,61 |

```mermaid
flowchart LR
    A[grau 1: rígido demais] -->|mais termos| B[grau 5: menor erro] -->|mais termos| C[grau 12: segue o ruído]
    A -.- A1[viés alto, variância baixa]
    B -.- B1[os dois pequenos]
    C -.- C1[sem viés, variância alta]
```

O melhor grau depende do ruído e de $n$, não só da verdade: com mais ruído ganha um modelo mais simples, porque um
viés de 1,38 sai mais barato que uma variância que cresceu.

### No código

[tradeoff.py](../machine-learning/model-validation/validation/tradeoff.py): `simulate` sorteia as manhãs,
`smoother` acha $H$ ajustando o modelo aos alvos $(1, 0, \dots)$, $(0, 1, 0, \dots)$ e assim por diante, e `exact`
a usa.

## Validação cruzada

A decomposição precisa da verdade. Com dados reais há uma amostra só, e o erro em dados novos tem de ser estimado
a partir dela: esconda uma parte, ajuste no resto, meça na parte escondida. A **validação cruzada em k folds**
esconde cada amostra exatamente uma vez.

### Como funciona

```text
embaralhe as amostras com uma semente fixa e corte-as em k folds
para j = 1..k:
    ajuste todos os passos do modelo nas amostras fora do fold j
    s_j = a métrica no fold j
informe a média de s_1..s_k e a dispersão deles
```

Duas propriedades fazem isso funcionar: os folds são **disjuntos** e **cobrem** os dados. Cada modelo é treinado em
$n(k-1)/k$ amostras, um pouco menos que o final, então a estimativa costuma ser um pouco pessimista; um $k$ maior
diminui isso e custa mais ajustes.

Os folds **estratificados** mantêm a proporção de cada classe. Ordene os rótulos por classe e distribua-os aos
folds um de cada vez, como cartas: o fold $j$ recebe os rótulos $j, j+k, j+2k, \dots$. Os tamanhos de dois folds
diferem em no máximo um, e as contagens de cada classe também.

### Exemplo resolvido

Alvos $0, 2, 4, 6$, o modelo que prevê a média da sua parte de treino, e dois folds em ordem. O modelo que não vê
$0$ e $2$ prevê $5$, com erros quadráticos $25$ e $9$, então $s_1 = 17$. O que não vê $4$ e $6$ prevê $1$, e
$s_2 = 17$. Na própria parte de treino cada um erra por $1$. Dezessete vezes pior: estes folds foram cortados de
dados ordenados pelo alvo, e é por isso que se embaralha.

Agora distribua os rótulos `a a b a a b b` a três folds. Ordenados eles são `a a a a b b b`; o fold 1 recebe as
cartas 1, 4 e 7 (a, a, b), o fold 2 as cartas 2 e 5 (a, b) e o fold 3 as cartas 3 e 6 (a, b). Sem distribuir, 23
pães em que os 6 primeiros estão queimados, cortados em ordem em cinco folds, dão folds com 5, 1, 0, 0 e 0 pães
queimados, e três deles não conseguem dizer nada sobre pães queimados (`run folds --ordered`).

### Custo

$k$ ajustes. O estudo de caso abaixo usa $k = 5$.

### O que a dispersão diz, e o que não diz

O desvio padrão dos $s_j$ mostra quanto um fold está longe de outro. Dividi-lo por $\sqrt k$ como se os $s_j$ fossem
independentes é tentador e errado em princípio: duas partes de treino quaisquer de 5 folds têm três quartos das
amostras em comum. O **bootstrap** pega o resultado de cada amostra quando ela não estava no treino (1 para acerto, 0 para
erro), sorteia $n$ deles com reposição, tira a média, e repete; o intervalo vai do quantil de 2,5% ao de 97,5% das
médias. Ele não ajusta os modelos de novo, então não vê o que outro conjunto de treino mudaria.

Quão bons são estes intervalos? Com pães inventados dá para calcular a acurácia verdadeira de cada modelo ajustado,
e o `run intervals` conta com que frequência o intervalo a contém. Em 300 fornadas de 120 pães, o intervalo
bootstrap a contém em 93,0% e o dos folds em 92,3%, os dois prometendo 95%, com um erro de cerca de 2,5 pontos na
própria contagem. Neste problema os dois servem; nenhum é uma garantia.

## Curvas de aprendizado

Uma **curva de aprendizado** traça os resultados de treino e de validação enquanto a parte de treino cresce. Ela
responde se mais dados ajudariam.

### Como ler

| Forma | O que diz | O que fazer |
|---|---|---|
| as duas curvas se encontram cedo, num valor ruim | viés: o modelo não consegue dizer o que os dados dizem | um modelo mais rico, variáveis melhores; mais dados não ajudam |
| o resultado de treino é muito melhor que o de validação, e a distância se fecha | variância: o modelo decora | mais dados, uma penalidade mais forte, um modelo mais simples |
| as duas curvas se encontram num valor bom | nenhum dos dois | pare; o resto é ruído |

### Exemplo resolvido

`run learning-curve`, em dB², com 5 folds de 200 cantos; o ruído é 9:

| Cantos na parte de treino | 20 | 30 | 50 | 80 | 160 |
|---|---:|---:|---:|---:|---:|
| grau 1, treino | 39,41 | 42,23 | 41,29 | 41,80 | 43,89 |
| grau 1, validação | 47,61 | 47,29 | 50,02 | 46,94 | 45,57 |
| grau 9, treino | 4,51 | 5,41 | 6,21 | 6,47 | 7,94 |
| grau 9, validação | 1103,85 | 11,58 | 11,73 | 9,31 | 8,94 |

A reta para em cerca de 45 qualquer que seja o número de cantos: 36 deles são viés. O grau 9 começa com um erro de
treino de 4,51, metade do ruído, que é sinal de memória e não de habilidade, e termina com os dois erros perto de 9.
O erro de treino *sobe* com os dados nos dois casos: mais pontos são mais difíceis de seguir.

## Curvas de validação

Uma **curva de validação** traça os mesmos dois resultados contra uma configuração: um grau, uma penalidade, um
número de vizinhos. O resultado de treino sempre prefere a ponta complexa. O de validação melhora enquanto o viés
cai e volta atrás quando a variância toma conta, e essa virada é a configuração a usar.

Com 40 cantos, o erro de treino cai a cada grau, de 95,70 para uma constante a 7,75 para o grau 12; o erro de
validação é 12,29 no grau 5, o menor valor, e 3543,88 no grau 12. O risco verdadeiro em cantos novos é 12,54 no
grau 5 e fica entre 12,54 e 12,56 do 5 ao 8: a validação cruzada achou um grau bom, mas não conseguiria separar
estes quatro. Nos graus altos a estimativa fica muito acima do risco (17,84 no grau 12), e um único canto faz isso:
num dos folds o canto reservado é às 4:00 e o primeiro canto de treino às 4:18. Antes do seu primeiro ponto o
polinômio dispara, e aquele canto sozinho tem um erro quadrático de 140.896.

## Vazamento

**Vazamento** é informação que o modelo não vai ter quando for usado, presente enquanto ele é medido. A forma mais
comum numa validação é um passo que aprende, como um padronizador, o preenchimento de campos vazios ou uma escolha de
variáveis, ajustado em todas as amostras *antes* de cortar os folds. Cada fold reservado já participou então do
treino.

```mermaid
flowchart TB
    subgraph errado [Vaza]
        A1[todas as amostras] --> S1[escolher variáveis] --> F1[cortar os folds] --> M1[ajustar e medir]
    end
    subgraph certo [Não vaza]
        A2[todas as amostras] --> F2[cortar os folds] --> S2["escolher variáveis na parte de treino"] --> M2[ajustar e medir]
    end
```

### Exemplo resolvido

Madame Zuleika tem 2000 presságios de cada um dos 60 padeiros, e uma moeda honesta decide as fitas. A correlação de
um presságio inútil com as fitas não é 0 em 60 padeiros: o desvio padrão dela é $1/\sqrt{59} \approx 0{,}13$. Entre
2000, os 20 melhores, um em cada cem, estão além de $2{,}58$ desvios, $|r| > 0{,}34$. Esses 20 descrevem muito bem
*estes* 60 padeiros, inclusive os de cada fold, e a validação cruzada de um classificador sobre eles dá 0,908 em
média em 20 concursos. Com a escolha repetida dentro de cada fold a média é 0,496, e em 1000 padeiros novos 0,498
(`run leakage`).

Quanto um passo vaza depende do que ele lê. Escolher variáveis lê os rótulos, e é o que mais vaza. Um padronizador só
lê as médias e os desvios, que um fold mal move: em 427 amostras do breast-cancer a diferença é de 0,0024, e neste
caso o resultado que vaza é o mais baixo. A regra não depende do tamanho: ponha cada passo que aprende no
**pipeline**, e dê o pipeline à validação cruzada.

### No código

O `Pipeline` em [pipeline.py](../machine-learning/model-validation/validation/pipeline.py) ajusta cada passo na saída
do anterior. A validação cruzada recebe uma função que faz um pipeline novo, então nada passa de um fold para o
outro. Um teste confere isso com um modelo que anota as amostras em que foi ajustado.

## Escolher entre modelos: validação cruzada aninhada

Uma busca mede $m$ configurações nos mesmos folds e fica com a melhor. O resultado da vencedora é favorecido: uma
parte é mérito e outra é que os erros dela caíram bem nestes folds. Se todas as configurações são igualmente boas,
tudo é sorte.

### Exemplo resolvido

Cinquenta modelos que leem um presságio cada valem todos 0,5. Cada resultado em 60 padeiros tem um desvio padrão de
cerca de $\sqrt{0{,}25/60} \approx 0{,}065$, e o maior de 50 sorteios normais independentes fica, em média, 2,25
desvios acima da média, então a vencedora deveria mostrar cerca de $0{,}5 + 2{,}25 \times 0{,}065 \approx 0{,}65$. A
simulação dá 0,653, e nenhum concurso abaixo de 0,617.

### Como funciona

A **validação cruzada aninhada** mede o procedimento em vez da vencedora:

```text
para cada fold externo i:
    rode a busca inteira, com os folds internos dela, nas amostras fora do fold i
    reajuste a vencedora em todas essas amostras
    meça-a uma vez no fold i
informe a média sobre os folds externos
```

```mermaid
flowchart TB
    O["fold externo i, guardado à parte"] --> E["medir uma vez"]
    R["as outras amostras"] --> I["folds internos: busca entre m configurações"] --> W["a vencedora, reajustada"] --> E
```

Cada fold externo pode escolher outra configuração, e isso é informação: os dados não separam configurações que mudam
de fold para fold. A estimativa aninhada é a estimativa de *"busque assim, depois reajuste"*, o modelo que sai de
rodar a busca uma vez em tudo. Nos cinquenta presságios ela é 0,476 em média nos 20 concursos, com um erro padrão de
0,016: um meio, dentro do ruído. Em outros 150 concursos ela é 0,498, e a vencedora continua dizendo 0,661.

### Custo

$K(km + 1)$ ajustes para $K$ folds externos, $k$ folds internos e $m$ configurações. Guardar o resultado externo de
todas as configurações custa $K(km + m)$, e então uma rodada dá a estimativa aninhada da busca em qualquer família de
configurações: a escolha é lida na tabela interna e o valor na externa (`Nested.estimate` em
[crossval.py](../machine-learning/model-validation/validation/crossval.py)).

### Que configurações tentar

Uma **malha** tenta todas as combinações de alguns valores por configuração; uma **busca aleatória** sorteia as
configurações. Com $b$ tentativas em duas configurações, a malha vê $\sqrt b$ valores de cada uma e os sorteios veem
$b$, o que ajuda quando só uma delas importa. No galo, com o grau e a penalidade da Ridge, nenhuma ganha: de 4 a 25
tentativas o risco verdadeiro médio da escolha vai de 11,89 a 11,18 com a malha e de 11,80 a 11,28 com os sorteios
(`run budget`).

## O estudo inteiro, em ordem

1. Corte uma parte, por classe, e não a leia.
2. Fixe a métrica, e meça uma linha de base: a classe majoritária, ou uma regra simples.
3. Escreva os candidatos, cada um um pipeline, do mais simples ao mais complexo.
4. Na parte de desenvolvimento, estime o procedimento inteiro por validação cruzada aninhada. Rode a busca uma vez, e
   reajuste a vencedora.
5. Meça-a na parte reservada, **uma vez**, com um intervalo. Se o resultado manda você de volta ao passo 3, a parte
   não está mais reservada: ela virou mais um fold de validação.

No Breast Cancer Wisconsin (Diagnostic) isto dá uma estimativa aninhada de 0,9765 em 427 amostras e 140 acertos em 142
na parte reservada, 0,986, com um intervalo de Wilson de 95% de 0,950 a 0,996. Os dois concordam, e o intervalo é o
que se deve citar. O que os números sustentam, e o que não sustentam, está nas
[conclusões do estudo de caso](../machine-learning/model-validation/README.pt-BR.md#conclusões-e-até-onde-elas-vão).

## Erros comuns

- Julgar um modelo pelo erro de treino. Ele cai com a complexidade mesmo quando o modelo só decora.
- Padronizar, preencher ou escolher variáveis em todas as amostras antes de cortar os folds.
- Informar o melhor resultado de uma busca como o resultado esperado. Use uma estimativa aninhada ou uma parte
  reservada.
- Voltar a mudar o modelo depois de ler a parte reservada, e lê-la de novo.
- Ordenar modelos cuja diferença é menor que a dispersão dos folds.
- Cortar folds ao acaso quando as amostras vêm em grupos (várias fotografias de uma pessoa) ou no tempo. A mesma
  pessoa, ou o futuro, fica então dos dois lados; dados assim precisam de folds por grupo ou por data, que este
  trabalho não tem.
- Procurar remédio em mais dados quando a curva de aprendizado já se encontrou: aquilo é viés.

## Confira

1. No exemplo resolvido com três pontos, para que $\sigma^2$ a constante e a reta custam o mesmo?
   ($8/3 + \sigma^2/3 = 2\sigma^2/3$, então 8; com mais ruído, ganha a constante.)
2. Por que o erro de treino do grau 1 *sobe* de 39 para 44 quando entram mais cantos?
3. Rode `./run self-study/machine-learning/model-validation run tradeoff --sigma 12`. Que grau ganha agora, e qual das
   duas partes mudou?
4. Rode o `run tradeoff` com `--alpha 0.01` e com `--alpha 0`. Nos valores exatos, a penalidade piora o grau 5 e
   melhora os graus de 6 em diante. Por quê?
5. Com $K = k = 5$ e 21 configurações, de quantos ajustes uma rodada aninhada precisa, sem e com o resultado externo de
   todas as configurações? (530 e 630.)

## Referências

- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009. Capítulo 7,
  Model Assessment and Selection: a decomposição, o otimismo do erro de treino, a validação cruzada, e o jeito errado
  e o certo de fazê-la.
- STONE, M. Cross-validatory choice and assessment of statistical predictions. Journal of the Royal Statistical
  Society, Series B, 36(2), 1974. A validação cruzada para escolher um modelo e para medir a escolha.
- GEMAN, S.; BIENENSTOCK, E.; DOURSAT, R. Neural networks and the bias/variance dilemma. Neural Computation, 4(1),
  1992. O compromisso em modelos flexíveis.
- AMBROISE, C.; MCLACHLAN, G. J. Selection bias in gene extraction on the basis of microarray gene-expression data.
  Proceedings of the National Academy of Sciences, 99(10), 2002. Variáveis escolhidas fora dos folds, em dados reais.
- VARMA, S.; SIMON, R. Bias in error estimation when using cross-validation for model selection. BMC Bioinformatics,
  7, 2006. O otimismo da vencedora, e a validação cruzada aninhada.
- KAUFMAN, S.; ROSSET, S.; PERLICH, C.; STITELMAN, O. Leakage in data mining. ACM Transactions on Knowledge Discovery
  from Data, 6(4), 2012. O vazamento como problema geral, e como evitá-lo.
- EFRON, B. Bootstrap methods: another look at the jackknife. The Annals of Statistics, 7(1), 1979. O bootstrap.
- BATES, S.; HASTIE, T.; TIBSHIRANI, R. Cross-validation: what does it estimate and how well does it do it? Journal of
  the American Statistical Association, 119(546), 2024. O que os intervalos feitos dos folds não veem.

O ISBN, os DOIs e onde cada um foi conferido estão nas
[referências de estudo por conta própria](../../docs/references/self-study.md).
