[English](unsupervised-learning.md) · **Português**

# Aprendizado não supervisionado

Sem respostas para imitar, o que há para aprender? Uma descrição mais curta. Dizer em que grupo uma amostra está
em vez de todos os seus números, ou onde ela está ao longo de duas direções em vez de sessenta e quatro, ou
quanto de cada assunto uma carta tem em vez de todas as suas palavras. Este texto põe os grupos, as componentes
e os tópicos lado a lado, como três maneiras de escrever uma tabela como o produto de duas menores, nas seis
capivaras do texto supervisionado e em seis cartas sobre cachorros e árvores.

**Antes de ler:** médias, variâncias, matrizes e a regra de Bayes, e
[aprendizado supervisionado](supervised-learning.pt-BR.md), cuja tabela e cujo esqueleto continuam aqui.
**Neste repositório:** [seis capivaras por todos os modelos](../six-capybaras/README.pt-BR.md), que calcula cada
número abaixo;
[k-means, PCA e misturas de gaussianas](../../self-study/machine-learning/clustering-and-mixtures/README.pt-BR.md),
escritos do zero e deduzidos em
[Grupos, componentes e misturas](../../self-study/notes/clusters-components-and-mixtures.pt-BR.md); e o
[pré-processamento de uma coleção de notícias](../covid-news-preprocessing/README.pt-BR.md), que faz a entrada
de um modelo de tópicos.

## O mesmo esqueleto, com a amostra como a sua própria resposta

O aprendizado supervisionado compara $f(x)$ com $y$. Aqui não há $y$, e a perda compara a amostra com o que
sobra dela depois da descrição:

$$
\hat\theta = \arg\min_\theta \frac1n \sum_{i=1}^{n} \ell\bigl(x_i, \text{o } x_i \text{ reconstruído}\bigr) .
$$

Ponha as amostras nas linhas de $X$, $n \times d$. A maioria dos métodos abaixo procura um produto de duas
matrizes finas,

$$
X \approx Z W, \qquad Z \text{ é } n \times k, \quad W \text{ é } k \times d, \quad k \ll d :
$$

$W$ tem $k$ linhas típicas (centros, direções, tópicos), e a linha $i$ de $Z$ diz quanto de cada uma entra na
amostra $i$. O que muda é o que $Z$ e $W$ podem ser:

| Método | Uma linha de $Z$ | Uma linha de $W$ | Perda |
|---|---|---|---|
| k-means | um 1 e o resto 0: a amostra está em um grupo | um centro | erro quadrático |
| mistura de gaussianas | probabilidades: a amostra pode estar em cada grupo | a média de uma componente, que também tem uma covariância | $-\ln p(x)$ |
| componentes principais | quaisquer números | direções de comprimento 1, perpendiculares | erro quadrático, em dados centrados |
| NMF | nenhum número negativo | nenhum número negativo | erro quadrático, ou uma divergência |
| alocação latente de Dirichlet | probabilidades: quanto de cada tópico | probabilidades: com que frequência cada palavra | $-\ln p(x)$, com prioris |

## Grupos

### k-means

Esqueça quem dormiu e fique com dois números de cada capivara, as horas de sol e as fatias: $(1, 3)$, $(2, 2)$,
$(3, 3)$, $(4, 6)$, $(5, 6)$, $(6, 7)$. Escolha centros, dê cada amostra ao mais próximo, leve cada centro para
a média das suas amostras, e repita. Nenhum dos dois passos pode aumentar a **inércia**,
$J = \sum_i \lVert x_i - \mu_{z_i} \rVert^2$.

Com Amora e Bento como primeiros centros, $(1, 3)$ e $(2, 2)$:

| Passo | Centros | Grupos | $J$ |
|---|---|---|---:|
| atribuir | $(1, 3)$ e $(2, 2)$ | Amora, Dalva, Eusebio, Farofa; Bento, Cacau | 86,000 |
| atualizar, atribuir | $(4, 5{,}5)$ e $(2{,}5, 2{,}5)$ | Dalva, Eusebio, Farofa; Amora, Bento, Cacau | 11,250 |
| atualizar, atribuir | $(5, 6{,}333)$ e $(2, 2{,}667)$ | os mesmos | 5,333 |

Um começo ruim foi consertado em duas rodadas. Nem sempre é assim: o algoritmo para num vale e não no mais
fundo, então ele é iniciado várias vezes, com centros sorteados longe uns dos outros (k-means++). Dedução,
começos e custo: [k-means](../../self-study/notes/clusters-components-and-mixtures.pt-BR.md#k-means). Código:
`lloyd` e `plus_plus` em
[kmeans.py](../../self-study/machine-learning/clustering-and-mixtures/clusters/kmeans.py).

### Grupos suaves

Cacau, com 3 horas, é a mais próxima do outro lado, e o k-means não diz nada sobre isso. Uma **mistura de
gaussianas** diz. Ponha em cada centro uma gaussiana redonda com variância 4 e pesos iguais. Pela regra de Bayes
a parte do primeiro grupo em Cacau é

$$
r = \frac{e^{-d_1^2 / 8}}{e^{-d_1^2 / 8} + e^{-d_2^2 / 8}} = \frac{1}{1 + e^{-(15{,}11 - 1{,}11)/8}} = \frac{1}{1 + e^{-1{,}75}} = 0{,}852 ,
$$

com $d_1^2 = 1{,}11$ e $d_2^2 = 15{,}11$, as distâncias ao quadrado até os dois centros. Amora tem $0{,}963$.
Essas partes são o **passo E** da maximização da esperança (EM). O **passo M** estima de novo os pesos, as
médias e as covariâncias, com cada amostra contada nas partes que tem, e os dois se alternam até a
verossimilhança parar de crescer. Com a variância indo para 0 as partes viram 0 e 1, e é o k-means.

A mistura também tem uma covariância para cada grupo, então ela segue grupos compridos, e dá uma probabilidade a
uma amostra nova, o que o k-means não faz. A dedução dos dois passos e a demonstração de que a verossimilhança
nunca cai:
[Misturas de gaussianas](../../self-study/notes/clusters-components-and-mixtures.pt-BR.md#misturas-de-gaussianas).
Código: `expectation` e `maximisation` em
[mixture.py](../../self-study/machine-learning/clustering-and-mixtures/clusters/mixture.py). Quando o grupo de
uma amostra depende do anterior, é um
[modelo oculto de Markov](../../self-study/notes/hidden-markov-models.pt-BR.md).

### Quantos grupos, e eles estão lá?

$J$ sempre cai com mais grupos, então ela não pode escolher o número deles. A **silhueta** de uma amostra
compara a distância média até o próprio grupo, $a$, com a distância até o outro grupo mais próximo, $b$:
$s = (b - a)/\max(a, b)$. Para as capivaras a média dela é 0,665 com dois grupos, 0,446 com três e 0,190 com
quatro. Dois é o melhor *destes*. Todo critério diz um número, também para pontos espalhados ao acaso. O
cotovelo, o BIC e um exemplo sem grupo nenhum:
[Quantos grupos?](../../self-study/notes/clusters-components-and-mixtures.pt-BR.md#quantos-grupos).

Se alguém sabe a resposta, os grupos podem ser comparados com ela. Os nomes não importam, então se contam pares.
Seja $n_{ij}$ o número de amostras da classe $i$ no grupo $j$, $a_i$ e $b_j$ os totais, e $\binom{n}{2}$ o
número de pares entre $n$. O **índice de Rand ajustado** é

$$
\mathrm{ARI} = \frac{\sum_{ij} \binom{n_{ij}}{2} - E}{\frac12 \Bigl( \sum_i \binom{a_i}{2} + \sum_j \binom{b_j}{2} \Bigr) - E}, \qquad
E = \sum_i \binom{a_i}{2} \sum_j \binom{b_j}{2} \Big/ \binom{n}{2} ,
$$

em que $E$ é o que o acaso daria: 1 para os mesmos grupos, 0 em média para grupos ao acaso.

Os dois grupos das capivaras dizem quem dormiu? O primeiro tem 3 acordadas, e o segundo 1 acordada e 2 que
dormiram. Os pares juntos nos dois são $3 + 1 = 4$; nas classes, de tamanhos 4 e 2, há $6 + 1 = 7$, e nos grupos
$3 + 3 = 6$. Então $E = 42/15 = 2{,}8$ e $\mathrm{ARI} = (4 - 2{,}8)/(6{,}5 - 2{,}8) = 0{,}324$. São grupos de
sol e melancia. O algoritmo nunca soube de cochilos, e um agrupamento responde à pergunta das suas variáveis,
não à nossa. Código: `silhouettes` e `agreement` em
[selection.py](../../self-study/machine-learning/clustering-and-mixtures/clusters/selection.py).

## Menos dimensões

### Componentes principais

Ache a direção $v$, de comprimento 1, ao longo da qual as amostras mais variam. Com $S$ a matriz de covariância,
a variância ao longo de $v$ é $v^\top S v$, e o melhor $v$ é o autovetor do maior autovalor: $Sv = \lambda v$.
Para as capivaras

```math
S = \begin{pmatrix} 3{,}5 & 3{,}5 \\ 3{,}5 & 4{,}3 \end{pmatrix}, \qquad
\lambda = \frac{7{,}8 \pm \sqrt{7{,}8^2 - 4 \cdot 2{,}8}}{2} = 7{,}423 \text{ e } 0{,}377 ,
```

com 7,8 o traço e 2,8 o determinante. A primeira componente tem $7{,}423/7{,}8 = 95{,}2$% da variância, e a
direção dela é $(0{,}666, 0{,}746)$: "um dia de sol e melancia", num só número. Manter $q$ componentes é a
reconstrução com o menor erro quadrático entre todos os planos de dimensão $q$.

### Não é uma regressão

A inclinação da primeira componente é $0{,}746/0{,}666 = 1{,}121$. Prever as fatias pelo sol deu uma inclinação
de 1, e prever o sol pelas fatias dá, desenhada nos mesmos eixos, 1,229. A regressão mede os erros na direção da
resposta. A componente não tem resposta, e os mede na perpendicular à reta, então fica entre as duas.

Mais duas diferenças importam na prática. As componentes dependem das unidades, então padronize, a menos que
todas as variáveis tenham a mesma. E uma direção com pouca variância pode ser a que separa as classes: as
componentes são escolhidas sem olhar nenhuma resposta. Os dois caminhos até elas, pela covariância e pela
decomposição em valores singulares (SVD):
[Componentes principais](../../self-study/notes/clusters-components-and-mixtures.pt-BR.md#componentes-principais).
Código: [pca.py](../../self-study/machine-learning/clustering-and-mixtures/clusters/pca.py) e
[svd.py](../../self-study/machine-learning/clustering-and-mixtures/clusters/svd.py).

## Tópicos

Uma coleção de textos também vira uma tabela, com uma linha para cada texto, uma coluna para cada palavra e as
contagens dentro
([De um texto a um vetor](../../self-study/notes/text-classification.pt-BR.md#de-um-texto-a-um-vetor)). As
colunas são milhares, e o [pré-processamento](text-preprocessing.pt-BR.md) decide quais são. Seis cartas e cinco
palavras, em inglês, porque nessa língua *bark* é o latido do cachorro e a casca da árvore:

| Carta | tail (rabo) | walk (passeio) | bark | leaf (folha) | root (raiz) |
|---|---:|---:|---:|---:|---:|
| 1. tail bark walk tail | 2 | 1 | 1 | 0 | 0 |
| 2. walk tail bark | 1 | 1 | 1 | 0 | 0 |
| 3. bark tail walk walk | 1 | 2 | 1 | 0 | 0 |
| 4. leaf bark root leaf | 0 | 0 | 1 | 2 | 1 |
| 5. root leaf bark | 0 | 0 | 1 | 1 | 1 |
| 6. leaf root tail walk | 1 | 1 | 0 | 1 | 1 |

O k-means acha dois grupos, as cartas 1 a 3 e as cartas 4 a 6, e tem que pôr a carta 6 em um deles, embora ela
seja metade de cada um. Um **modelo de tópicos** deixa um texto ter vários assuntos e uma palavra ter vários
sentidos.

### A SVD das contagens

A decomposição em valores singulares de $X$, cortada em $k$ valores, é o $ZW$ de posto $k$ com o menor erro
quadrático (Eckart e Young), e em textos se chama **análise semântica latente**. A primeira direção,
$(0{,}56, 0{,}56, 0{,}47, 0{,}31, 0{,}23)$, é "uma carta qualquer", e a segunda,
$(0{,}34, 0{,}34, -0{,}12, -0{,}72, -0{,}47)$, é "cachorros contra árvores". É uma boa descrição, e é difícil de
ler: o que é uma carta com $-0{,}72$ de *leaf*?

### Fatoração de matrizes não negativas

A NMF pede $Z \ge 0$ e $W \ge 0$. As partes só podem ser somadas, então cada linha de $W$ tem que se parecer com
uma parte. Com o erro quadrático, as duas matrizes podem ser achadas multiplicando cada entrada por uma razão
que vale 1 num mínimo (Lee e Seung):

$$
W \leftarrow W \odot \frac{Z^\top X}{Z^\top Z W}, \qquad Z \leftarrow Z \odot \frac{X W^\top}{Z W W^\top} ,
$$

com $\odot$ e a divisão entrada por entrada. O que não era negativo continua assim, e o erro nunca sobe. Como no
k-means, o mínimo achado depende do começo. Com $k = 2$, cada linha de $W$ dividida pela sua soma, e ao lado os
tópicos da LDA, o próximo método, com $\alpha = \beta = \frac12$:

| | tail | walk | bark | leaf | root |
|---|---:|---:|---:|---:|---:|
| NMF, tópico 1 | 0,38 | 0,38 | 0,23 | 0,00 | 0,02 |
| NMF, tópico 2 | 0,01 | 0,01 | 0,21 | 0,46 | 0,31 |
| LDA, tópico 1 | 0,35 | 0,35 | 0,23 | 0,03 | 0,04 |
| LDA, tópico 2 | 0,05 | 0,05 | 0,22 | 0,39 | 0,30 |

A palavra *bark* está nos dois tópicos, com mais ou menos o mesmo peso, e a carta 6 tem 0,51 do primeiro. De uma
soma de quadrados de 28, os dois centros do k-means deixam 4,000, e a NMF deixa 2,504, as mesmas três casas da
SVD de posto 2, que deixa o mínimo possível. Nesta tabela a restrição não custa quase nada; em geral a NMF chega
perto da SVD e nunca ganha dela.

### Alocação latente de Dirichlet

A LDA conta como as cartas foram escritas. Com $K$ tópicos e $V$ palavras:

1. cada tópico $k$ tem as suas probabilidades de palavras, $\phi_k \sim \mathrm{Dirichlet}(\beta)$;
2. cada texto $d$ tem as suas probabilidades de tópicos, $\theta_d \sim \mathrm{Dirichlet}(\alpha)$;
3. cada palavra do texto sorteia um tópico $z \sim \theta_d$, e depois a palavra de $\phi_z$.

Uma Dirichlet sorteia uma lista de probabilidades, como a
[Beta](../../self-study/notes/bayesian-updating.pt-BR.md) sorteia uma, e $\alpha$ e $\beta$ pequenos preferem
listas com poucas entradas grandes: textos com poucos tópicos, e tópicos com poucas palavras. É a mistura outra
vez, com um passo a mais: numa mistura um texto inteiro tem uma componente, e aqui cada palavra tem a sua.

```mermaid
flowchart LR
    A["alpha"] --> T["tópicos do texto, theta"]
    T --> Z["tópico da palavra, z"]
    Z --> W["palavra"]
    P["palavras do tópico, phi"] --> W
    B["beta"] --> P
```

Só as palavras são vistas. A posterior não tem forma fechada, e dois caminhos levam para perto dela. A
**inferência variacional** é um EM com uma família de distribuições mais simples, e é a do scikit-learn, com a
qual a tabela foi feita. O **amostrador de Gibbs colapsado** (Griffiths e Steyvers) integra $\theta$ e $\phi$ e
sorteia o tópico de uma palavra por vez, dados os tópicos de todas as outras:

```math
P(z_i = k \mid \text{o resto}) \;\propto\; (n_{dk} + \alpha) \, \frac{n_{kw} + \beta}{n_k + V\beta} ,
```

em que $n_{dk}$ conta as outras palavras do texto no tópico $k$, $n_{kw}$ as outras cópias desta palavra no
tópico $k$, e $n_k$ todas as outras palavras no tópico $k$. O primeiro fator pergunta de que o texto fala, e o
segundo o que a palavra costuma querer dizer. É a
[amostragem de Gibbs](../../self-study/notes/markov-chain-monte-carlo.pt-BR.md#amostragem-de-gibbs) de outro
texto, em variáveis discretas.

### Exemplo resolvido: um bark

Todas as palavras estão decididas, menos o *bark* da carta 4, "leaf bark root leaf". Os das cartas 1 a 3 estão
com os cachorros e o da carta 5 com as árvores, e $\alpha = \beta = \frac12$. O tópico dos cachorros tem 13
palavras, 3 delas *bark*, e nenhuma nesta carta. O das árvores tem 8, com 1 *bark*, e 3 nesta carta. Então

$$
\text{cachorros: } \bigl(0 + \tfrac12\bigr) \frac{3 + \frac12}{13 + \frac52} = 0{,}113, \qquad
\text{árvores: } \bigl(3 + \tfrac12\bigr) \frac{1 + \frac12}{8 + \frac52} = 0{,}500 ,
$$

e a probabilidade das árvores é $0{,}500/0{,}613 = 0{,}816$. A palavra diz cachorros, a companhia dela diz
árvores, e a companhia ganha.

Os [tópicos da coleção de notícias](../covid-news-topics/README.pt-BR.md) vêm deste amostrador, escrito lá e rodado em
milhares de artigos. [Modelos de tópicos](topic-models.pt-BR.md) tem os detalhes, dos bigramas ao mapa dos tópicos.

### Um tópico presta?

A verossimilhança de textos fora do ajuste pode ser estimada, e ela não diz se uma pessoa entenderia os tópicos.
A **coerência** tenta: as palavras principais de um bom tópico aparecem juntas. A medida chamada UMass as toma
em ordem, com $D(w)$ o número de textos com a palavra $w$ e $D(w, u)$ com as duas:

$$
C = \sum_{i=2}^{M} \sum_{j=1}^{i-1} \ln \frac{D(w_i, w_j) + 1}{D(w_j)} .
$$

Para *tail, walk, bark*: *tail* está em 4 cartas e as 4 têm *walk*, 3 têm *bark*, e das 4 com *walk* 3 têm
*bark*, então $C = \ln\frac54 + \ln\frac44 + \ln\frac44 = 0{,}223$. Para a mistura *tail, leaf, bark* ela é
$\ln\frac24 + \ln\frac44 + \ln\frac33 = -0{,}693$. Há várias medidas, com outras escalas, e números de duas
diferentes não se comparam. Os nomes dos tópicos são dados por uma pessoa que lê as palavras e os textos, e isso
é uma interpretação.

## Dos dados a uma descrição que se sustenta

```mermaid
flowchart TB
    D[dados sem respostas] --> Q["diga para que serve a descrição"]
    Q --> P["variáveis em unidades comparáveis, ou texto pré-processado"]
    P --> M["ajuste para vários k, com vários começos"]
    M --> I["por dentro: inércia, silhueta, BIC, coerência"]
    M --> S["estabilidade: os mesmos grupos com outros começos e outras amostras?"]
    M --> O["por fora: rótulos conhecidos, ou a tarefa que a usa"]
    I --> C{"eles concordam?"}
    S --> C
    O --> C
    C -->|não| P
    C -->|sim| N["leia exemplos de cada grupo, dê um nome, e diga como foi escolhido"]
```

Quando a descrição alimenta um classificador, a escolha volta a ser fácil: componentes e tópicos são mais um
passo do pipeline, ajustado dentro das partes, e a
[validação cruzada](supervised-learning.pt-BR.md#dos-dados-a-um-modelo-validado) escolhe o $k$ pela pontuação do
classificador.

## Qual deles, e quando

| Método | Use quando | Cuidado com |
|---|---|---|
| [k-means](../../self-study/machine-learning/clustering-and-mixtures/README.pt-BR.md) | muitas amostras, grupos redondos de largura parecida, velocidade | escalas, o começo, um só grupo por amostra |
| [Mistura de gaussianas](../../self-study/machine-learning/clustering-and-mixtures/README.pt-BR.md) | grupos compridos ou sobrepostos, probabilidades, uma densidade | muitos parâmetros em muitas dimensões, componentes que colapsam |
| [Componentes principais](../../self-study/machine-learning/clustering-and-mixtures/README.pt-BR.md) | muitos números correlacionados, um desenho em duas dimensões, um passo antes de outro modelo | unidades, e variância que não é significado |
| NMF | contagens, espectros, pixels: coisas que se somam; um modelo de tópicos rápido | o começo, e a escala repartida entre $Z$ e $W$ |
| LDA | textos longos com vários assuntos, e probabilidades deles | textos curtos, a escolha de $K$, $\alpha$ e $\beta$, execuções diferentes |
| [Modelo oculto de Markov](../../self-study/bayesian-and-stochastic/hidden-markov-models/README.pt-BR.md) | grupos que se seguem no tempo | o número de estados, e o começo |

## Erros comuns

- **Acreditar nos grupos porque o algoritmo deu alguns.** Ele sempre dá.
- **Comparar grupos pelos números.** O grupo 1 de uma execução pode ser o grupo 2 da seguinte. Compare pares, ou
  case os centros.
- **Esquecer as unidades.** Fatias em gramas decidiriam tudo.
- **Tomar uma componente por uma causa.** Ela é uma direção em que as coisas variam juntas.
- **Ler uma só execução de um modelo de tópicos.** Tente outras sementes, e fique com o que volta.
- **Escolher o $k$ pelos rótulos e depois informar a concordância com os mesmos rótulos.**

## Confira o que aprendeu

1. Comece o k-means em Dalva e Farofa. Em que grupos ele termina, e com que $J$?
2. Com variância 1 em vez de 4, qual é a parte do primeiro grupo em Cacau?
3. Por que o determinante de $S$ é igual ao produto das duas variâncias das componentes?
4. No passo de Gibbs, mais ou menos quantas palavras da carta 4 teriam que estar com os cachorros para *bark* ir
   com eles?
5. Calcule a coerência UMass de *leaf, root, bark*. Confira com `unsupervised.coherence`.
6. Acrescente a carta "bark bark bark". O que o k-means, a NMF e a LDA diriam dela?

## Referências

- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009. Capítulo
  14: grupos, componentes principais e NMF.
- BISHOP, C. M. Pattern Recognition and Machine Learning. Springer, 2006. Capítulo 9 para misturas e EM, e 12
  para componentes principais.
- MURPHY, K. P. Machine Learning: A Probabilistic Perspective. MIT Press, 2012. Misturas, e modelos de tópicos
  com os seus amostradores.
- MANNING, C. D.; RAGHAVAN, P.; SCHÜTZE, H. Introduction to Information Retrieval. Cambridge University Press,
  2008. Capítulos 16 e 18: grupos de textos e indexação semântica latente.
- ECKART, C.; YOUNG, G. The approximation of one matrix by another of lower rank. Psychometrika, 1(3), 211–218,
  1936.
- DEERWESTER, S. et al. Indexing by latent semantic analysis. Journal of the American Society for Information
  Science, 41(6), 391–407, 1990.
- LEE, D. D.; SEUNG, H. S. Learning the parts of objects by non-negative matrix factorization. Nature, 401,
  788–791, 1999.
- GRIFFITHS, T. L.; STEYVERS, M. Finding scientific topics. Proceedings of the National Academy of Sciences,
  101(suppl. 1), 5228–5235, 2004. O amostrador de Gibbs colapsado da LDA.
- BLEI, D. M. Probabilistic topic models. Communications of the ACM, 55(4), 77–84, 2012. Uma introdução à LDA
  por um dos seus autores.
- RÖDER, M.; BOTH, A.; HINNEBURG, A. Exploring the Space of Topic Coherence Measures. WSDM 2015, 399–408. A
  UMass e as outras, comparadas com pessoas.
- HUBERT, L.; ARABIE, P. Comparing partitions. Journal of Classification, 2, 193–218, 1985. O índice de Rand
  ajustado.
- scikit-learn 1.9: Decomposing signals in components. A NMF e a inferência variacional da LDA.

Os ISBNs, DOIs e links estão nas
[referências de aprendizado de máquina](../../docs/references/machine-learning.md).
