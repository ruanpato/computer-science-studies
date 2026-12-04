[English](time-series.md) · **Português**

# Séries temporais: da tabela à previsão

Uma série temporal é uma lista de valores na ordem em que aconteceram: a carga de um sistema elétrico hora a hora, o pão
vendido dia a dia. A ordem é o que a distingue de outros dados. Valores próximos se parecem, a mesma hora de outro dia
se parece com esta, e o passado pode explicar o futuro, mas não o contrário. Este texto segue uma série da tabela onde
ela está guardada até uma previsão com intervalo, e até o teste que diz se a previsão valeu o trabalho.

**Antes de ler:** a média, a variância e o desvio padrão; `GROUP BY` em SQL; os mínimos quadrados, de
[Regressão linear de três maneiras](linear-regression.pt-BR.md); e a ideia de vazamento, de
[Validação de modelos](model-validation.pt-BR.md#vazamento).
**Neste repositório:** [séries temporais guardadas num banco de dados](../machine-learning/time-series/README.pt-BR.md);
as tabelas e os índices que estão por baixo ficam na [área de bancos de dados](../../databases/README.pt-BR.md).

```mermaid
flowchart LR
    F[arquivos] -->|carregar, de novo e de novo| H[(hypertable)]
    H --> W[consultas com janela]
    H --> A[(agregado contínuo)]
    H -->|lacunas preenchidas com o passado| S[série horária]
    S --> D[decomposição]
    S --> M[modelos]
    M --> B[backtest com origem móvel]
    B --> V{melhor que copiar a semana passada?}
```

## Uma série numa tabela

Uma linha por medida: qual série, quando, quanto. Três decisões são tomadas aqui, e cada uma evita um problema mais
tarde.

**O instante fica em UTC, e o relógio da parede serve para mostrar.** Onde o relógio muda duas vezes por ano, uma hora
da parede pode acontecer duas vezes, ou nenhuma. "23:00 de 17 de fevereiro de 2018" são duas horas diferentes em São
Paulo, e "00:00 de 4 de novembro de 2018" não é nenhuma. Em UTC cada hora é uma só, e a diferença entre duas linhas é o
tempo que passou. A parede importa quando há gente envolvida, porque as pessoas jantam às sete da parede. Por isso um
dia da tabela diária vai de uma meia-noite local à seguinte, e tem 23, 24 ou 25 horas.

**A chave é a série e o instante.** Carregar um arquivo outra vez encontra as chaves lá, e não acrescenta nada; um valor
corrigido encontra a sua chave com outro número, e o substitui:

```sql
INSERT INTO load_reading AS kept (region_code, instant, megawatts)
SELECT region_code, instant, megawatts
FROM incoming
ON CONFLICT (region_code, instant) DO UPDATE
SET megawatts = excluded.megawatts
WHERE kept.megawatts IS DISTINCT FROM excluded.megawatts;
```

Uma carga que pode ser repetida não precisa lembrar o que já foi carregado: na dúvida, carregue de novo.

**Uma hora sem medida não tem linha.** Não é uma linha com zero, que diz que ninguém usou eletricidade, nem uma linha
com o valor da vizinha, que diz que alguém mediu. O preenchimento vem depois, onde ele é visto.

### Uma tabela em pedaços

Uma **hypertable** do TimescaleDB é uma tabela só para quem consulta, e muitas para quem guarda: cada pedaço, um
*chunk*, tem um trecho do tempo, de 90 dias no trabalho. As linhas novas vão para o pedaço mais recente, cujo índice é
pequeno. Uma consulta com condição no instante lê só os pedaços que toca: uma semana de uma série de dois anos lê um
pedaço ou dois.

## Janelas

`GROUP BY` transforma muitas linhas em uma. Uma **janela** mantém todas as linhas, e acrescenta a cada uma algo sobre as
vizinhas: a média das últimas 24 horas, o valor de uma semana antes.

### Exemplo resolvido: o que quer dizer "as últimas 24"

Um medidor lê 10 MW durante 24 horas, quebra por 24 horas, e volta com 50 MW. Qual é a média das últimas 24 horas nessa
leitura?

| Moldura | As leituras que estão nela | Média |
|---|---|---:|
| `ROWS BETWEEN 23 PRECEDING AND CURRENT ROW` | 23 de anteontem, e esta | (23 · 10 + 50) / 24 = 11,67 |
| `RANGE BETWEEN INTERVAL '23 hours' PRECEDING AND CURRENT ROW` | esta | 50 |

As duas respostas são certas, para perguntas diferentes. `ROWS` conta linhas, e depois de uma lacuna elas vêm de mais
longe que um dia. `RANGE` mede tempo, e depois de uma lacuna tem menos leituras. A contagem ao lado da média diz
quantas, e a média de uma leitura não é média nenhuma.

`lag(megawatts, 168)` tem a mesma armadilha: é a linha que está 168 lugares antes. Ela é a mesma hora da semana anterior
só quando existe uma linha para cada hora, e por isso as lacunas são preenchidas primeiro.

### Preencher lacunas, e quem pode usar o resultado

`time_bucket_gapfill` faz uma linha para cada hora, com um valor vazio onde nada foi medido. O que escrever ali depende
de quem vai ler.

| Preenchimento | Como | Usa o futuro |
|---|---|---|
| levar adiante (`locf`) | o último valor antes da lacuna | não |
| a semana anterior (`lag(…, 168)`) | a mesma hora, 7 dias antes | não |
| interpolação (`interpolate`) | uma reta entre as duas pontas da lacuna | **sim** |

Tome 10, 10, –, –, 40. A reta dá 20 e 30, e fica melhor num gráfico. Agora fique na primeira hora que falta e preveja as
seguintes. O 20 foi calculado com o 40, que ainda não aconteceu: o modelo recebe um pedaço da resposta. Uma previsão só
pode partir dos dois primeiros tipos.

### Um agregado contínuo

A tabela diária de quatro anos é pedida muitas vezes e muda pouco. Um **agregado contínuo** guarda as linhas dela, e
sabe quais trechos da hypertable mudaram desde que elas foram calculadas. Uma atualização calcula esses outra vez e não
mexe nos demais.

Entre uma mudança e a atualização, a linha guardada é antiga. Na demonstração do trabalho, a maior carga de um dia é
758,8 MW. Uma correção escreve 9.999 MW numa das horas dele, e o agregado continua a dizer 758,8 até ser atualizado. Um
resultado guardado sempre traz a pergunta de quando ele era verdade.

### No código

As consultas são os arquivos de `sql/`, e `timeseries/windows.py` calcula cada uma de novo com o pandas a partir das
mesmas linhas. As duas têm de concordar até o arredondamento, com lacunas e nos dias de 23 e de 25 horas.

## Desmontar uma série

Muitas séries são um movimento lento, ciclos, e o resto:

```math
y_t = T_t + S_t + R_t .
```

As partes se somam quando os ciclos têm o mesmo tamanho do começo ao fim. Quando eles crescem com o nível, como em
vendas que dobram todo ano, o que se soma são os logaritmos.

### O jeito clássico

1. A **tendência** é uma média móvel do comprimento do período, centrada: num ciclo inteiro, a sazonalidade se cancela.
2. A **sazonalidade** é a média, em cada lugar do ciclo, do que sobra sem a tendência, deslocada para somar zero.
3. O **resto** é o que nenhuma das duas explica.

### Exemplo resolvido

A série é 1, 1, 1, 4, 4, 4, 7, 7, 7, e o período é 3. Parece uma escada.

| t | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| $y$ | 1 | 1 | 1 | 4 | 4 | 4 | 7 | 7 | 7 |
| $T$, a média de três | – | 1 | 2 | 3 | 4 | 5 | 6 | 7 | – |
| $y - T$ | – | 0 | −1 | 1 | 0 | −1 | 1 | 0 | – |

O primeiro lugar do ciclo tem as diferenças 1 e 1, o segundo tem 0, 0 e 0, o terceiro tem −1 e −1. A sazonalidade é
(1, 0, −1), a tendência é a reta $t$, e o resto é zero. A escada era uma rampa com uma onda.

Com um período par nenhuma janela fica centrada, então ela pega um valor a mais, e conta os dois das pontas como
metades.

O jeito clássico tem dois pontos fracos. Não há tendência nas pontas, de onde uma previsão parte, e a sazonalidade é a
mesma do primeiro ciclo ao último.

### STL: a mesma ideia com retas locais

O **loess**, regressão local, suaviza traçando em cada lugar uma reta pelos valores mais próximos, e os próximos pesam
mais. O peso de um valor à distância $d$, com o mais distante em $h$, é

```math
w(d) = \left(1 - (d/h)^3\right)^3 .
```

Tome os cinco valores 4, 1, 7, 1, 4 e o do meio. Os vizinhos à distância 1 pesam $(1 - 1/8)^3 = 0{,}67$, e os da
distância 2 pesam 0. Os dois lados são iguais, então a reta é horizontal, e o valor dela é
$(0{,}67 + 7 + 0{,}67) / (0{,}67 + 1 + 0{,}67) = 3{,}56$. Nas pontas também existe uma reta, com os vizinhos de um lado
só.

O **STL** usa o loess nos dois lugares do jeito clássico, várias vezes:

```mermaid
flowchart TD
    A["série − tendência"] --> B["suavizar cada lugar do ciclo ao longo dos anos"]
    B --> C["tirar o que há de lento no resultado"]
    C --> D[sazonalidade]
    D --> E["série − sazonalidade"]
    E --> F[suavizar]
    F --> G[tendência]
    G --> A
```

Cada lugar do ciclo, como todos os janeiros, é uma pequena série, suavizada ao longo dos anos: a sazonalidade pode mudar
devagar. A forma **robusta** olha para o resto, dá menos peso aos valores que nada explica, e repete. Uma hora maluca
fica então no resto, e não entorta a tendência em volta dela.

**Vários ciclos.** Uma carga horária tem um dia e uma semana, e a carga diária tem uma semana e um ano. O trabalho tira
um ciclo por vez, começando pelo mais curto, com o STL sobre a série sem os outros, e dá duas voltas (MSTL).

**Quão forte é um ciclo?** Compare o resto com ele e sem ele:

```math
F_S = \max\left(0,\ 1 - \frac{\mathrm{Var}(R)}{\mathrm{Var}(S + R)}\right) .
```

Perto de 1, quase tudo o que se mexe ali é o ciclo. Perto de 0, é ruído que caiu na forma de um.

### No código

`timeseries/decomposition.py` tem `classical`, `loess`, `stl`, `mstl` e `strength`. A série sintética do trabalho foi
feita de partes conhecidas, e por isso a demonstração consegue dizer a que distância delas a decomposição chegou.

## Suavização exponencial

O jeito mais simples de seguir um nível: depois de cada valor, mover o nível por uma parte do erro,
$\ell \leftarrow \ell + \alpha e$. Com $\alpha = 1$ o nível é o último valor. Com um $\alpha$ pequeno ele é uma memória
longa, em que o valor de $j$ passos atrás ainda pesa $\alpha(1-\alpha)^j$. **Holt-Winters** faz o mesmo com uma
inclinação e com uma sazonalidade de $m$ lugares. A cada valor:

```math
\begin{aligned}
e_t &= y_t - (\ell + b + s_t) \cr
\ell &\leftarrow \ell + b + \alpha e_t \cr
b &\leftarrow b + \alpha\beta e_t \cr
s_t &\leftarrow s_t + \gamma e_t
\end{aligned}
```

A previsão $h$ passos à frente é o nível, $h$ inclinações, e a sazonalidade daquele lugar. Os pesos $\alpha$, $\beta$ e
$\gamma$ são os que dão o menor erro quadrático um passo à frente no histórico.

### Exemplo resolvido

Nível 10, inclinação 1, e uma sazonalidade de dois lugares, $(2, -2)$. Os pesos são $\alpha = 0{,}5$, $\beta = 0{,}2$ e
$\gamma = 0{,}1$. A previsão é $10 + 1 + 2 = 13$, e chega 17, então $e = 4$.

| Parte | Antes | Depois |
|---|---:|---:|
| nível | 10 | $10 + 1 + 0{,}5 \cdot 4 = 13$ |
| inclinação | 1 | $1 + 0{,}5 \cdot 0{,}2 \cdot 4 = 1{,}4$ |
| sazonalidade deste lugar | 2 | $2 + 0{,}1 \cdot 4 = 2{,}4$ |
| sazonalidade do outro lugar | −2 | −2 |

As duas previsões seguintes são $13 + 1{,}4 - 2 = 12{,}4$ e $13 + 2{,}8 + 2{,}4 = 18{,}2$.

### Qual é a largura do intervalo?

Seja $\sigma$ o tamanho dos erros um passo à frente. Dois passos à frente há o erro daquele passo, e o que o erro do
primeiro fez com o nível, a inclinação e a sazonalidade. Um erro deixa isto $j$ passos depois:

```math
c_j = \alpha(1 + \beta j) + \gamma\ [\, j \text{ é múltiplo de } m \,],
\qquad
\sigma_h^2 = \sigma^2 \left(1 + \sum_{j=1}^{h-1} c_j^2\right) .
```

No exemplo, $c_1 = 0{,}5 \cdot 1{,}2 = 0{,}6$ e $c_2 = 0{,}5 \cdot 1{,}4 + 0{,}1 = 0{,}8$, então
$`\sigma_2^2 = 1{,}36\,\sigma^2`$ e $`\sigma_3^2 = 2\,\sigma^2`$. Se os erros seguem a curva normal, 95% dos valores
caem a até $`1{,}96\,\sigma_h`$ da previsão.

### Custo

Uma passada pelo histórico para cada conjunto de pesos, com poucas operações por valor qualquer que seja o período, e
algumas dezenas de passadas na busca.

## ARIMA

Uma **autorregressão** diz que um valor se lembra do anterior: $d_t = \varphi d_{t-1} + e_t$, com
$\lvert\varphi\rvert < 1$. Isso serve para uma série que fica em torno de uma constante, e uma carga com os seus dias e
semanas não fica. O **I** de ARIMA é o remédio: tomar diferenças até que o que sobra fique em torno de zero. Para uma
carga horária a diferença útil é a da semana anterior, $d_t = y_t - y_{t-168}$, que diz quão fora do comum é esta hora.

O fora do comum dura. Se esta hora está acima da semana passada, a próxima provavelmente também está, e a mesma hora de
amanhã também. O modelo que o trabalho usa tem essas duas memórias, e se escreve ARIMA $(1, 0, 0)(1, 0, 0)_{24}$ sobre
$d$:

```math
(1 - \varphi B)(1 - \Phi B^{24})\, d_t = e_t
\quad\Longleftrightarrow\quad
d_t = \varphi d_{t-1} + \Phi d_{t-24} - \varphi\Phi d_{t-25} + e_t ,
```

em que $B$ quer dizer "um passo atrás". As outras duas letras do nome contam memórias dos erros, os termos de média
móvel, que o trabalho compara e dos quais não precisou. Os pesos são achados por máxima verossimilhança, e este é o
único modelo que o trabalho toma pronto de uma biblioteca.

### Exemplo resolvido

Sejam $\varphi = 0{,}5$ e $\Phi = 0$. Esta hora teve 8 MW a mais que a da semana passada. As três diferenças seguintes
são previstas como 4, 2 e 1, então a previsão é a semana passada mais 4, mais 2 e mais 1: ela volta para a semana de
sempre pela metade a cada hora. A variância é $1$, depois $1 + 0{,}5^2 = 1{,}25$, depois $1{,}25 + 0{,}25^2 = 1{,}3125$
vezes $\sigma^2$, e nunca passa de $1 / (1 - 0{,}25) = 1{,}33$: lá na frente, a incerteza é a das diferenças comuns
entre duas semanas.

## Uma regressão sobre o passado

Os mínimos quadrados da [regressão linear](linear-regression.pt-BR.md) viram um modelo de previsão com uma tabela. Cada
linha é uma hora, as colunas são os valores de 1, 2, 24, 168… horas antes, as **defasagens**, e o alvo é o valor dela:

```math
\hat y_t = w_0 + w_1 y_{t-1} + w_2 y_{t-2} + w_{24}\, y_{t-24} + \dots
```

Um passo à frente, tudo o que está à direita é conhecido. Dois passos à frente falta $y_{t-1}$, e a previsão do primeiro
passo toma o lugar dele, e assim por diante: o modelo continua com as próprias palavras.

O ARIMA de antes é uma dessas retas. Escreva $d_t$ como $y_t - y_{t-168}$, e passe tudo para um lado:

```math
y_t = y_{t-168} + \varphi\,(y_{t-1} - y_{t-169}) + \Phi\,(y_{t-24} - y_{t-192}) - \varphi\Phi\,(y_{t-25} - y_{t-193}) + e_t .
```

É uma regressão sobre sete defasagens em que dois números decidem os sete pesos. A regressão do trabalho usa essas sete
e mais cinco, e cada uma tem um peso próprio. Ela consegue dizer mais, e com um histórico curto também pode aprender
mais do que não vai se repetir.

### Exemplo resolvido

Com $\hat y_t = 1 + 0{,}5 y_{t-1} + 0{,}25 y_{t-2}$ e o histórico que termina em 8, 4: as previsões são $1 + 2 + 2 = 5$,
depois $1 + 2{,}5 + 1 = 4{,}5$, depois $1 + 2{,}25 + 1{,}25 = 4{,}5$. Um erro de 1 no primeiro passo deixa $0{,}5$ no
segundo, e $0{,}5 \cdot 0{,}5 + 0{,}25 = 0{,}5$ no terceiro, então as variâncias são $1$, $1{,}25$ e $1{,}5$ vezes
$\sigma^2$.

## Serve para alguma coisa?

### Contra quem

Uma previsão é comparada com as que não custam nada:

- a **ingênua**: as próximas horas são como esta;
- a **ingênua sazonal**: as próximas horas são como as mesmas horas da semana anterior.

Muitos modelos com nome perdem para a segunda, inclusive no trabalho. Quando isso acontece, a cópia da semana passada é
o modelo a usar.

### De onde: a origem móvel

Cortar as linhas ao acaso, como na [validação cruzada](model-validation.pt-BR.md), põe horas do futuro no conjunto de
treino. Uma hora é tão próxima das vizinhas que o modelo só teria de achá-las. O teste de uma previsão repete o que será
feito com ela: ficar num momento do passado, a **origem**, aprender com o que veio antes, prever, comparar com o que
veio depois, e ir para a próxima origem.

```text
origem 1   [====== histórico =====][previsão]
origem 2           [====== histórico =====][previsão]
origem 3                   [====== histórico =====][previsão]
           ------------------------------------------------> tempo
```

Uma origem é um dia de sorte. O trabalho usa 45 delas, a oito dias uma da outra, para que cada dia da semana apareça, ao
longo de um ano com as suas estações.

**O futuro vaza por buracos pequenos**: uma lacuna preenchida por interpolação, uma média ou uma escala tomada da série
inteira, defasagens escolhidas olhando para o trecho que é relatado. O trabalho soma 1000 MW a tudo a partir de uma
origem, e nenhum dígito de uma previsão pode mudar. Ele também muda os valores depois de uma lacuna, e o que a preenche
tem de ficar. Contra o terceiro buraco, as ordens e as defasagens são escolhidas no ano anterior.

### A que distância: MAE, RMSE, MASE

O erro absoluto médio, **MAE**, é em megawatts. O **RMSE** eleva os erros ao quadrado antes, e um erro grande conta
mais. Nenhum dos dois diz se 100 MW é muito. O **MASE** divide o MAE pelo MAE que a ingênua sazonal teve dentro do
histórico:

```math
\mathrm{MASE} = \frac{\text{média de } \lvert y_{t} - \hat y_{t}\rvert \text{ na previsão}}
{\text{média de } \lvert y_t - y_{t-168}\rvert \text{ no histórico}} .
```

Com previsões que erram por 100, 150 e 50 MW, e semanas que diferem 200 MW de uma para a outra, o MASE é
$100 / 200 = 0{,}5$. Ele pode ser comparado entre uma região grande e uma pequena. A própria ingênua sazonal não tem
exatamente 1: os dias depois da origem podem ser mais difíceis que os de antes.

### Com que certeza: a cobertura

Um intervalo de 80% promete conter 80% do que acontece. Dá para conferir a promessa: conte. No trabalho ela é quebrada
muitas vezes, por razões que se repetem:

- a largura vem dos erros de dentro do histórico, onde o modelo foi ajustado, e esses são menores;
- a curva normal tem caudas finas, e um feriado não cabe nelas;
- os erros de um dia vêm juntos: quando as primeiras horas erram, as outras também erram.

Um intervalo largo é fácil de cumprir e diz pouco, e por isso a cobertura é lida ao lado da largura média. E 1.080 horas
de 45 dias não são 1.080 respostas independentes. Estão mais perto de 45, então uma diferença de poucos pontos entre
dois modelos diz pouco.

## Erros comuns

- Guardar o relógio da parede, e descobrir em fevereiro que duas linhas têm a mesma hora.
- Contar linhas quando se queria tempo: `ROWS`, ou `lag`, sobre uma série com lacunas.
- Preencher lacunas com uma reta, e prever a partir delas.
- Cortar uma série ao acaso para testar um modelo.
- Comparar um modelo só com a previsão ingênua, que é fácil de vencer em tudo o que tem um ciclo diário.
- Escolher a ordem de um modelo no mesmo trecho que é relatado.
- Relatar a previsão sem intervalo, ou um intervalo sem a cobertura dele.
- Ler o último ponto de uma tendência como a direção do futuro. É o lugar com menos vizinhos.

## Confira se entendeu

1. Num dia de 25 horas, quantas linhas `time_bucket('1 day', instant)` sem fuso horário dá a cada intervalo? (24: os
   dias dele são os de UTC. O dia local precisa do fuso no terceiro argumento.)
2. A série é 2, 4, 6, 2, 4, 6, e o período é 3. Quais são a tendência, a sazonalidade e o resto? (4; −2, 0, 2; 0.)
3. Com $\alpha = 1$, $\beta = 0$, $\gamma = 0$ e uma sazonalidade de zeros, em que previsão o Holt-Winters se
   transforma, e como o intervalo dela cresce? (Na ingênua com uma deriva, a inclinação; a variância é $h\sigma^2$.)
4. Quais dois pesos fazem do ARIMA deste texto a previsão ingênua sazonal? ($\varphi = \Phi = 0$.)
5. Um modelo tem MAE de 90 MW, a ingênua sazonal tem 100, e o modelo vence em 22 de 45 origens. Você trocaria? (Ele
   perde mais vezes do que vence, e vence por mais quando vence. Veja quais dias são esses.)
6. Rode `./run self-study/machine-learning/time-series run load`, e depois `run query moving_averages --limit 30`. Em
   quais linhas `day_readings` é menor que 24, e por quê?

## Referências

- HYNDMAN, R. J.; ATHANASOPOULOS, G. Forecasting: Principles and Practice. 3. ed. OTexts, 2021. O capítulo 3 sobre a
  decomposição, o 5 sobre as previsões simples e as medidas, o 8 sobre a suavização exponencial e o 9 sobre o ARIMA.
- HYNDMAN, R. J.; KOEHLER, A. B.; ORD, J. K.; SNYDER, R. D. Forecasting with Exponential Smoothing: The State Space
  Approach. Springer, 2008. A forma com o erro, e de onde vêm os intervalos.
- BOX, G. E. P.; JENKINS, G. M.; REINSEL, G. C. Time Series Analysis. Wiley, 2008. O ARIMA e a forma sazonal dele.
- HOLT, C. C. Forecasting seasonals and trends by exponentially weighted moving averages. International Journal of
  Forecasting, 20(1), 2004. A inclinação e a sazonalidade.
- WINTERS, P. R. Forecasting sales by exponentially weighted moving averages. Management Science, 6(3), 1960.
- CLEVELAND, W. S. Robust locally weighted regression and smoothing scatterplots. Journal of the American Statistical
  Association, 74(368), 1979. O loess e a forma robusta dele.
- TAYLOR, J. W. Short-term electricity demand forecasting using double seasonal exponential smoothing. Journal of the
  Operational Research Society, 54(8), 2003. A suavização com um dia e uma semana ao mesmo tempo, que o trabalho não
  faz.
- TASHMAN, L. J. Out-of-sample tests of forecasting accuracy: an analysis and review. International Journal of
  Forecasting, 16(4), 2000. A origem móvel.
- HYNDMAN, R. J.; KOEHLER, A. B. Another look at measures of forecast accuracy. International Journal of Forecasting,
  22(4), 2006. O MASE.

Os ISBNs, os DOIs, os manuais do TimescaleDB, do PostgreSQL, do pandas e do statsmodels, e onde cada um foi conferido,
estão nas [referências de estudo por conta própria](../../docs/references/self-study.md).
