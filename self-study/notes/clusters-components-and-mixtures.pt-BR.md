[English](clusters-components-and-mixtures.md) · **Português**

# Grupos, componentes e misturas

O que se pode aprender de dados que ninguém rotulou? Três respostas que andam juntas. O k-means corta as amostras em
grupos em volta de centros; a análise de componentes principais acha as poucas direções em que elas diferem; e uma
mistura de gaussianas descreve de onde elas vêm, com probabilidades. Este texto deduz as atualizações do EM para a
mistura, e mostra que o k-means é um dos limites dela e que um modelo oculto de Markov é uma das extensões.

**Antes de ler:** médias, variâncias e covariâncias; a distribuição normal; a regra de Bayes (veja
[atualização bayesiana de uma proporção](bayesian-updating.pt-BR.md)); QR, Cholesky e autovalores (veja
[álgebra linear](../../mathematics-for-computing/notes/linear-algebra.pt-BR.md)).
**Neste repositório:**
[k-means, PCA e misturas do zero](../machine-learning/clustering-and-mixtures/README.pt-BR.md), de onde vem cada
exemplo abaixo, e os [modelos ocultos de Markov](hidden-markov-models.pt-BR.md), aprendidos pelo mesmo algoritmo.

## k-means

Escolha $k$ centros $\mu_1, \dots, \mu_k$ e entregue cada amostra a um deles, $`z_i \in \{1, \dots, k\}`$, de modo que a
**inércia** seja pequena:

$$
J(z, \mu) = \sum_{i=1}^{n} \lVert x_i - \mu_{z_i} \rVert^2 .
$$

Achar o melhor de todos os agrupamentos é difícil: há $k^n$ deles. Achar o melhor $z$ para centros dados é fácil, e
achar os melhores centros para um $z$ dado também. O algoritmo de Lloyd faz um e depois o outro.

### Como funciona

```text
escolher k centros
repetir até nenhuma amostra mudar de grupo:
    atribuir:  cada amostra vai para o centro mais próximo
    atualizar: cada centro vai para a média das suas amostras
```

Nenhum dos dois passos aumenta $J$. No primeiro, cada termo fica o menor possível. No segundo, a soma dos quadrados das
distâncias de um grupo a um ponto $c$ é
$\sum \lVert x_i - c \rVert^2 = \sum \lVert x_i - \bar x \rVert^2 + m \lVert \bar x - c \rVert^2$ para as suas $m$
amostras, que é mínima em $c = \bar x$. Há um número finito de agrupamentos, e nenhum volta com um $J$ maior, então o
algoritmo para. Ele para **num** vale, não no mais fundo.

### Exemplo resolvido

Seis caracóis num muro, em 1, 2, 3, 10, 11 e 12 cm, e dois centros que começam em 1 e 2.

| Passo | Centros | Grupos | $J$ |
|---|---|---|---:|
| atribuir | 1 e 2 | $`\{1\}`$ e $`\{2, 3, 10, 11, 12\}`$ | 246,00 |
| atualizar, atribuir | 1 e 7,6 | $`\{1, 2, 3\}`$ e $`\{10, 11, 12\}`$ | 41,68 |
| atualizar, atribuir | 2 e 11 | os mesmos | 4,00 |

### Onde começar

O **k-means++** sorteia os centros entre as amostras: o primeiro ao acaso, e cada um dos seguintes com probabilidade
proporcional a $D(x)^2$, o quadrado da distância de $x$ ao centro mais próximo até agora. Um grupo que ainda não tem
centro está longe de todos eles, então é provável que receba o próximo. Com esse começo a inércia fica, em média, no
máximo um fator da ordem de $\ln k$ acima da melhor possível, antes da primeira iteração.

De 200 começos de cada tipo em 300 abelhas de cinco colmeias (`run starts`):

| Começo | Chegou ao melhor agrupamento | Inércia média, dividida pela melhor | Iterações |
|---|---:|---:|---:|
| k-means++ | 94,5% | 1,096 | 3,1 |
| cinco abelhas ao acaso | 81,5% | 1,522 | 7,6 |

De um jeito ou de outro, comece várias vezes e fique com a menor inércia.

### Custo

$O(nkd)$ por iteração, e em geral poucas iterações.

### O que ele supõe

O centro mais próximo decide, seja qual for o aspecto do grupo. Então o k-means espera grupos redondos e mais ou menos
da mesma largura, e precisa de variáveis em unidades comparáveis. Em 400 meias que o vento espalhou ao longo de três
varais, ele corta as nuvens compridas ao meio (índice de Rand ajustado 0,42, em que 1 é a verdade e 0 é o acaso).

### No código

[kmeans.py](../machine-learning/clustering-and-mixtures/clusters/kmeans.py). Um centro que perde todas as amostras vai
para a amostra mais distante do seu próprio centro, o que também baixa $J$.

## Quantos grupos?

$J$ sempre cai quando $k$ cresce, até 0 com um grupo por amostra, então o mínimo dele não diz nada. Três maneiras de ler
um número nos dados:

- **O cotovelo.** Desenhe $J$ contra $k$ e procure o lugar em que a curva deixa de cair depressa. Uma regra comum toma o
  ponto mais distante abaixo da reta entre as duas pontas. Ela depende de onde estão as pontas.
- **A silhueta.** Para uma amostra, seja $a$ a distância média às outras do seu grupo e $b$ a distância média ao outro
  grupo mais próximo; então $s = (b - a)/\max(a, b)$, perto de 1 para uma amostra no seu lugar e perto de 0 numa
  fronteira. Fique com o $k$ de maior média.
- **O BIC**, para modelos com verossimilhança: $-2 \ln p(X) + q \ln n$, em que $q$ é o número de parâmetros livres. Menor
  é melhor: cada parâmetro tem de se pagar.

### Exemplo resolvido

Nos seis caracóis com os grupos verdadeiros, o caracol em 3 cm tem $a = (1 + 2)/2 = 1{,}5$ e $b = (7 + 8 + 9)/3 = 8$,
então $s = 1 - 1{,}5/8 = 0{,}81$.

A verdade e os três critérios em três datasets inventados (`run choose`), para $k$ de 1 a 8:

| Dados | Grupos | Cotovelo | Silhueta | BIC |
|---|---:|---:|---:|---:|
| abelhas de cinco colmeias, redondos | 5 | 4 | 5 (0,711) | 5, esféricas |
| meias de três varais, compridos | 3 | 3 | 2 (0,458) | 3, cheias |
| neblina: pontos uniformes | **nenhum** | 4 | 4 (0,441) | 4, esféricas |

A última linha é a que mais importa. Todo critério diz um número, também quando não há nada para contar, e quatro
gaussianas descrevem mesmo um quadrado de neblina melhor do que uma. A silhueta ali fica abaixo de 0,5. Um agrupamento é
uma descrição, e se os grupos existem é outra pergunta.

## Componentes principais

Sessenta e quatro pixels de um dígito manuscrito não são sessenta e quatro fatos independentes. Procure a direção $v$,
com $\lVert v \rVert = 1$, ao longo da qual as projeções $v^\top x$ mais variam.

Com $S = \frac{1}{n-1} \sum (x_i - \bar x)(x_i - \bar x)^\top$, a variância ao longo de $v$ é $v^\top S v$. Para
maximizá-la com $v^\top v = 1$, tome o lagrangiano $v^\top S v - \lambda (v^\top v - 1)$; o gradiente dele é zero quando

$$
S v = \lambda v, \qquad \text{e então } v^\top S v = \lambda .
$$

Os candidatos são portanto os autovetores, e a variância ao longo de cada um é o seu autovalor. A primeira **componente
principal** é o autovetor do maior autovalor $\lambda_1$; a seguinte é a melhor direção ortogonal a ela, o autovetor de
$\lambda_2$, e assim por diante. A fração $\lambda_j / \sum_l \lambda_l$ é a **razão de variância explicada**, em que a
soma é a variância total, o traço de $S$.

Guardar $q$ componentes é também o melhor desenho feito com $q$ números: entre todos os planos de dimensão $q$, o das
primeiras componentes é o mais próximo das amostras, e a distância quadrática média que resta é
$\lambda_{q+1} + \dots + \lambda_d$ (com o divisor $n - 1$).

### Como funciona: dois caminhos

1. **Pela covariância.** Forme $S$ e ache os maiores pares próprios. Aqui: o método da potência, uma componente por vez,
   com deflação. É barato quando $q$ e $d$ são pequenos.
2. **Pela decomposição em valores singulares.** Escreva os dados centrados como $X_c = U \Sigma V^\top$. Então
   $S = V \frac{\Sigma^2}{n-1} V^\top$: as componentes são as colunas de $V$, e $\lambda_j = \sigma_j^2 / (n-1)$. $S$
   nunca é formada.

Por que se dar ao trabalho do segundo caminho? Formar $X_c^\top X_c$ eleva os números ao quadrado. A matriz com as linhas
$(1, 1)$, $(10^{-9}, 0)$ e $(0, 10^{-9})$ tem os valores singulares $\sqrt 2$ e $10^{-9}$. No quadrado dela, o pequeno é
$10^{-18}$ ao lado de entradas de tamanho 1, que têm 16 dígitos, e some: o método da potência no quadrado responde cerca
de $3 \cdot 10^{-31}$, e a SVD dá o $10^{-9}$ com seis dígitos.

**A SVD por rotações de Jacobi.** Tome duas colunas $a$ e $b$ de uma matriz e gire-as no plano delas pelo ângulo $\theta$
que as torna ortogonais, com $`\tan 2\theta = 2\, a^\top b / (b^\top b - a^\top a)`$. Visite todos os pares, de novo e de
novo, até nenhum par precisar girar. As colunas são então $U\Sigma$, os comprimentos delas são os valores singulares, e
o produto das rotações é $V$. Uma fatoração QR antes deixa só um triângulo pequeno para trabalhar.

### Exemplo resolvido

Os pontos $(0, 0)$, $(1, 2)$, $(2, 4)$. As variâncias são 1 e 4 e a covariância é 2, então
$`S = \begin{pmatrix} 1 & 2 \\ 2 & 4 \end{pmatrix}`$, com os autovalores 5 e 0. A primeira componente é
$(1, 2)/\sqrt 5$, ela explica tudo, e as coordenadas dos pontos ao longo dela são $-\sqrt 5, 0, \sqrt 5$.

Os 1.797 dígitos (`run pca`): uma componente explica 14,9% da variância, duas 28,5%, dez 73,8% e quarenta 98,8%. Com 10
números em vez de 64, um 3 ainda é um 3.

### O que observar

- As componentes dependem das unidades. Uma variável em gramas vence a mesma em quilogramas. Padronize, a não ser que as
  unidades sejam as mesmas, como nos pixels.
- Uma componente e a sua oposta são o mesmo eixo. Dois programas podem discordar do sinal, e os dois estarem certos.
- Muita variância não quer dizer muito significado. Uma direção com pouca variância pode ser a que separa duas classes.

### No código

[pca.py](../machine-learning/clustering-and-mixtures/clusters/pca.py) e
[svd.py](../machine-learning/clustering-and-mixtures/clusters/svd.py); o método da potência, a deflação e a QR vêm da
[álgebra linear](../../mathematics-for-computing/linear-algebra/README.pt-BR.md) deste repositório.

## Misturas de gaussianas

Uma história de como os dados foram feitos: para cada amostra, sorteie uma componente $z_i$ com as probabilidades
$\pi_1, \dots, \pi_k$, e depois sorteie $x_i$ da gaussiana dessa componente. Só $x_i$ é visto. A densidade é

```math
p(x) = \sum_{k} \pi_k\, \mathcal N(x \mid \mu_k, \Sigma_k), \qquad
\mathcal N(x \mid \mu, \Sigma) = \frac{\exp\bigl(-\frac12 (x - \mu)^\top \Sigma^{-1} (x - \mu)\bigr)}{(2\pi)^{d/2} |\Sigma|^{1/2}} .
```

Se os $z_i$ fossem conhecidos, aprender seria uma média e uma covariância por grupo. Se os parâmetros fossem conhecidos,
a regra de Bayes daria a probabilidade de cada $z_i$. Nenhum dos dois é, e a maximização da expectativa, **EM**, alterna
entre os dois, como o k-means.

### Os dois passos, deduzidos

Escreva $\theta$ para todos os parâmetros. Queremos aumentar
$\ell(\theta) = \sum_i \ln \sum_k \pi_k \mathcal N(x_i \mid \mu_k, \Sigma_k)$. A soma dentro do logaritmo é o que impede
de resolver isso. Tome quaisquer probabilidades $r_{ik}$ com $\sum_k r_{ik} = 1$ e use a concavidade do logaritmo
(desigualdade de Jensen):

```math
\ell(\theta) = \sum_i \ln \sum_k r_{ik} \frac{\pi_k \mathcal N(x_i \mid \mu_k, \Sigma_k)}{r_{ik}}
\;\ge\; \sum_i \sum_k r_{ik} \ln \frac{\pi_k \mathcal N(x_i \mid \mu_k, \Sigma_k)}{r_{ik}} = F(r, \theta) .
```

**Passo E: aumentar $F$ em $r$.** A folga $\ell - F$ é zero quando a fração não depende de $k$, isto é, quando $r_{ik}$ é
proporcional a $\pi_k \mathcal N(x_i \mid \mu_k, \Sigma_k)$:

```math
r_{ik} = \frac{\pi_k\, \mathcal N(x_i \mid \mu_k, \Sigma_k)}{\sum_l \pi_l\, \mathcal N(x_i \mid \mu_l, \Sigma_l)} = P(z_i = k \mid x_i, \theta) .
```

São as **responsabilidades**, e são a regra de Bayes: $\pi_k$ é a priori, a densidade é a verossimilhança, e $r_{ik}$ é
a posteriori.

**Passo M: aumentar $F$ em $\theta$.** Com $r$ fixo, o logaritmo chega direto na gaussiana:

$$
F = \sum_{i,k} r_{ik} \Bigl( \ln \pi_k - \tfrac12 \ln |\Sigma_k| - \tfrac12 (x_i - \mu_k)^\top \Sigma_k^{-1} (x_i - \mu_k) \Bigr) + \text{constante} .
$$

Seja $N_k = \sum_i r_{ik}$, o número esperado de amostras da componente $k$.

- **Médias.** $\partial F / \partial \mu_k = \Sigma_k^{-1} \sum_i r_{ik} (x_i - \mu_k) = 0$ dá
  $`\mu_k = \frac{1}{N_k} \sum_i r_{ik}\, x_i`$.
- **Covariâncias.** Com $\Lambda = \Sigma_k^{-1}$, use $\partial \ln|\Lambda| / \partial \Lambda = \Lambda^{-1}$ e
  $\partial (u^\top \Lambda u)/\partial \Lambda = u u^\top$. Então
  $\frac12 \sum_i r_{ik} \bigl( \Sigma_k - (x_i - \mu_k)(x_i - \mu_k)^\top \bigr) = 0$ dá
  $\Sigma_k = \frac{1}{N_k} \sum_i r_{ik} (x_i - \mu_k)(x_i - \mu_k)^\top$.
- **Pesos.** Maximize $\sum_k N_k \ln \pi_k$ com $\sum_k \pi_k = 1$. O lagrangiano dá $N_k / \pi_k = \lambda$ para todo
  $k$, e somando, $\lambda = n$, então $\pi_k = N_k / n$.

Cada um é a estimativa que usaríamos se os grupos fossem conhecidos, com cada amostra contada como uma fração em cada
grupo.

### Por que a verossimilhança nunca cai

Depois do passo E, $F(r, \theta) = \ell(\theta)$. O passo M acha $\theta'$ com $F(r, \theta') \ge F(r, \theta)$. E $F$
está sempre abaixo de $\ell$. Então

$$
\ell(\theta') \ge F(r, \theta') \ge F(r, \theta) = \ell(\theta) .
$$

A verossimilhança sobe até um máximo local, como a inércia desce até um mínimo local, e o resultado depende do começo.
Uma queda no histórico, sem a crista descrita abaixo, é um defeito do código.

### Exemplo resolvido

Amostras em $-1$ e $1$; duas componentes com $\pi = \frac12$, médias $-1$ e $1$, e variância 1. Para a amostra em $-1$,
a densidade da componente distante é $e^{-2}$ vezes a da próxima, então $r = 1/(1 + e^{-2}) = 0{,}881$. Daí
$N_1 = N_2 = 1$, e os novos parâmetros são

$$
\mu_1 = -0{,}881 + 0{,}119 = -0{,}762, \qquad \mu_2 = 0{,}762, \qquad \sigma^2 = 1 - 0{,}762^2 = 0{,}420 .
$$

As médias se aproximaram, já que cada componente reivindica um pouco da outra amostra, e as componentes ficaram mais
estreitas.

Nas 400 meias, do melhor de cinco começos, $\ln p(X)$ vai de $-1658{,}08$ a $-1511{,}55$ em 25 iterações, e a componente
mais provável de cada meia é o varal dela em quase todos os casos (índice de Rand ajustado 0,955). Os parâmetros
aprendidos ao lado dos verdadeiros:

| | Peso | Média | Desvios | Correlação |
|---|---:|---|---|---:|
| aprendido | 0,490 | (4,06; 2,99) | 2,14; 0,71 | 0,69 |
| verdadeiro | 0,500 | (4,00; 3,00) | 2,13; 0,75 | 0,72 |
| aprendido | 0,326 | (5,20; 6,19) | 1,84; 0,68 | 0,74 |
| verdadeiro | 0,300 | (5,00; 6,20) | 1,74; 0,64 | 0,68 |
| aprendido | 0,185 | (10,00; 4,99) | 0,68; 1,52 | −0,48 |
| verdadeiro | 0,200 | (10,00; 5,00) | 0,71; 1,55 | −0,50 |

### Três questões práticas

- **Logaritmos.** Em 64 dimensões uma densidade é facilmente $e^{-1000}$, que é 0 em ponto flutuante. Trabalhe com
  $\ln(\pi_k \mathcal N)$, e some com $\ln \sum_k e^{a_k} = m + \ln \sum_k e^{a_k - m}$, em que $m = \max a_k$.
- **Nenhuma inversa.** Com $\Sigma = L L^\top$ por Cholesky, resolva $L y = x - \mu$; a forma quadrática é
  $\lVert y \rVert^2$, e $\ln |\Sigma| = 2 \sum_j \ln L_{jj}$.
- **Colapso.** Uma componente sobre uma única amostra pode encolher sem limite, e a densidade dela ali cresce sem limite.
  A verossimilhança de uma mistura com covariâncias livres não tem máximo! Uma crista pequena, um número somado à
  diagonal de cada covariância, impede isso. Com menos parâmetros, como em covariâncias diagonais ou esféricas, também é
  menos provável.

### Custo

Cada iteração fatora $k$ covariâncias e resolve para $n$ amostras: $O(k d^3 + n k d^2)$.

### No código

`expectation`, `maximisation` e `em`, em
[mixture.py](../machine-learning/clustering-and-mixtures/clusters/mixture.py).

## Dois parentes da mistura

### O k-means é um limite

Fixe pesos iguais e $\Sigma_k = \varepsilon I$ para todas as componentes. Então

```math
r_{ik} = \frac{\exp(-\lVert x_i - \mu_k \rVert^2 / 2\varepsilon)}{\sum_l \exp(-\lVert x_i - \mu_l \rVert^2 / 2\varepsilon)}
\;\xrightarrow{\;\varepsilon \to 0\;}\; \begin{cases} 1 & \text{se } \mu_k \text{ é o centro mais próximo} \\ 0 & \text{caso contrário,} \end{cases}
```

e o passo M das médias é a média de cada grupo. O algoritmo de Lloyd é o EM para grupos redondos da mesma largura, com
certeza no lugar de probabilidades. Isso explica tanto a rapidez dele quanto a cegueira para grupos compridos.

### Um modelo oculto de Markov é uma extensão

Numa mistura, a componente de cada amostra é sorteada de novo. Num
[modelo oculto de Markov](hidden-markov-models.pt-BR.md) ela depende da anterior, por uma matriz de transição $A$.

```mermaid
flowchart LR
    subgraph mixture [Mistura]
        z1((z1)) --> x1[x1]
        z2((z2)) --> x2[x2]
        z3((z3)) --> x3[x3]
    end
    subgraph markov [Modelo oculto de Markov]
        q1((q1)) --> q2((q2)) --> q3((q3))
        q1 --> o1[o1]
        q2 --> o2[o2]
        q3 --> o3[o3]
    end
```

Se toda linha de $A$ é $\pi$, o passado não diz nada e o modelo é a mistura. Então $\gamma_t(k)$ do forward-backward tem
de ser $r_{tk}$, $\ln P(o)$ tem de ser $\ell$, e os movimentos esperados $\xi_t(j, k)$ têm de ser
$`r_{tj}\, r_{t+1,k}`$. `run hmm` entrega a mistura das meias ao código daquele trabalho, e os dois concordam até o
arredondamento. O Baum-Welch também é EM: o passo E dele precisa das duas passadas porque os estados estão amarrados uns
aos outros, e o passo M é de novo uma fração de contagens esperadas.

### A visão bayesiana

O EM dá um valor só para os parâmetros, e é bayesiano apenas quanto aos $z_i$. Ponha também uma priori nos parâmetros, e
o passo M muda do jeito do [modelo Beta-Binomial](bayesian-updating.pt-BR.md), em que uma priori age como amostras vistas
antes: com uma priori de Dirichlet nos pesos, a versão da Beta para $k$ resultados, com parâmetros $\alpha_k \ge 1$, o
máximo da posteriori é

$$
\pi_k = \frac{N_k + \alpha_k - 1}{n + \sum_l (\alpha_l - 1)} .
$$

A crista nas covariâncias faz um papel parecido: algo em que se acreditava antes de ver os dados, que mantém no juízo uma
componente com poucas amostras.

## Os dígitos, sem os rótulos

Os 1.797 dígitos, cortados em dez grupos por dois métodos, depois de uma projeção em $q$ componentes. Os rótulos só
servem para julgar (`run digits`):

| Componentes | Variância explicada | k-means, Rand | Mistura com covariâncias cheias, Rand |
|---:|---:|---:|---:|
| 2 | 0,285 | 0,392 | 0,339 |
| 10 | 0,738 | 0,652 | 0,733 |
| 20 | 0,894 | 0,672 | **0,748** |
| 40 | 0,988 | 0,670 | 0,668 |
| todos os 64 pixels | 1 | 0,663 | – |

Dez componentes bastam para o k-means: o resto é ruído para ele. A mistura ganha com as formas dos grupos, até o ponto em
que uma covariância cheia em 40 dimensões, 820 números, pede demais de 180 amostras. A maioria dos grupos é um dígito, o
1 fica dividido em três, e o 3 e o 9 dividem um grupo: os grupos são sobre formas, e ninguém contou a eles sobre dígitos.

## Erros comuns

- Rodar o k-means uma vez. Comece de novo várias vezes, e fique com a menor inércia.
- Agrupar com variáveis em unidades diferentes.
- Tomar o número de grupos de um critério sem olhar. Todos eles acham grupos numa neblina.
- Ler os nomes dos grupos: o grupo 1 de uma execução pode ser o grupo 3 de outra. Compare agrupamentos com um índice que
  ignore os nomes, como o de Rand ajustado.
- Ajustar a PCA em todos os dados antes de cortar os folds de uma validação cruzada. Ela aprende com os folds
  reservados, como qualquer outro passo (veja
  [validação de modelos](model-validation.pt-BR.md)).
- Comparar verossimilhanças de misturas com números diferentes de componentes. Mais componentes sempre ajustam melhor;
  use o BIC, ou dados reservados.

## Confira se entendeu

1. Comece os seis caracóis com os centros 10 e 11. Onde os centros terminam? (Em 2 e 11, depois de passar por 4 e 11,5.)
2. Por que uma iteração do k-means pode deixar um centro sem amostras, e por que levá-lo a qualquer amostra que não seja
   um centro baixa $J$?
3. Uma matriz de covariância tem os autovalores 6, 3 e 1. Que fração duas componentes explicam, e qual é a distância
   quadrática média até o plano delas? (90%, e 1.)
4. No exemplo resolvido do EM, o que as responsabilidades viram se a variância for 0,01 em vez de 1? Compare com o
   k-means. (A componente distante tem $e^{-200}$ da próxima.)
5. Rode `./run self-study/machine-learning/clustering-and-mixtures run watch` num terminal, e depois com
   `--model kmeans`. Qual dos dois ainda se mexe quando o outro já parou?

## Referências

- BISHOP, C. M. Pattern Recognition and Machine Learning. Springer, 2006. O capítulo 9 sobre o k-means, as misturas e o
  EM, com o limite inferior usado aqui, e o 12 sobre as componentes principais.
- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009. O capítulo 14,
  Unsupervised Learning.
- LLOYD, S. Least squares quantization in PCM. IEEE Transactions on Information Theory, 28(2), 1982. Os dois passos do
  k-means.
- BAHMANI, B. et al. Scalable k-means++. Proceedings of the VLDB Endowment, 5(7), 2012. O começo k-means++, a garantia
  dele, e uma versão para dados grandes.
- ROUSSEEUW, P. J. Silhouettes: a graphical aid to the interpretation and validation of cluster analysis. Journal of
  Computational and Applied Mathematics, 20, 1987.
- HUBERT, L.; ARABIE, P. Comparing partitions. Journal of Classification, 2(1), 1985. O índice de Rand ajustado.
- HOTELLING, H. Analysis of a complex of statistical variables into principal components. Journal of Educational
  Psychology, 24(6), 1933.
- ECKART, C.; YOUNG, G. The approximation of one matrix by another of lower rank. Psychometrika, 1(3), 1936. Por que as
  primeiras componentes são o melhor desenho feito com poucos números.
- HESTENES, M. R. Inversion of matrices by biorthogonalization and related results. Journal of the Society for
  Industrial and Applied Mathematics, 6(1), 1958. As rotações que tornam as colunas ortogonais.
- DEMPSTER, A. P.; LAIRD, N. M.; RUBIN, D. B. Maximum likelihood from incomplete data via the EM algorithm. Journal of
  the Royal Statistical Society, Series B, 39(1), 1977.
- SCHWARZ, G. Estimating the dimension of a model. The Annals of Statistics, 6(2), 1978. O BIC.

Os ISBNs, os DOIs e onde cada um foi conferido estão nas
[referências de estudo por conta própria](../../docs/references/self-study.md).
