[English](topic-models.md) · **Português**

# Modelos de tópicos

Um modelo de tópicos lê uma coleção de documentos e acha grupos de palavras que costumam vir juntas: *school,
student, teacher, class* num, *market, price, oil* noutro. Ele também diz quanto de cada documento vem de cada grupo.
Ninguém rotula os documentos antes: os grupos saem das contagens. É um jeito de ver do que trata uma coleção de
milhares de textos sem ler todos, e é fácil confiar demais nele. Por isso este texto também mostra como escolher o
número de tópicos e como conferir o que saiu.

**Antes de ler:** tokens, stopwords e lemas, em [Pré-processamento de texto](text-preprocessing.pt-BR.md); bigramas, em
[Modelos de linguagem de n-gramas](../../self-study/notes/ngram-language-models.pt-BR.md).
**Neste repositório:** [tópicos da coleção de notícias sobre COVID-19](../covid-news-topics/README.pt-BR.md), cujo
código roda cada exemplo abaixo.

## Palavras que andam juntas

Os tópicos enxergam um token de cada vez. *Public health* são dois tokens, e separados eles dizem menos do que juntos.
Uma **colocação** é um par de palavras que aparecem lado a lado muito mais vezes do que o acaso as poria ali.

Seja uma coleção de $N$ tokens, em que a palavra $a$ ocorre $n_a$ vezes, $b$ ocorre $n_b$ vezes e o par $ab$ ocorre
$n_{ab}$ vezes. A **informação mútua pontual** (PMI) compara o par com o que duas palavras independentes dariam:

```math
\mathrm{PMI}(a, b) = \log \frac{P(a, b)}{P(a)\,P(b)} = \log \frac{n_{ab}\,N}{n_a\,n_b}
```

Ela é 0 no acaso. Não tem um teto fixo, e é maior para palavras raras: duas palavras que ocorrem uma vez cada, lado a
lado, têm o maior valor de todos. Dividida pelo maior valor que ela pode ter para aquela contagem, ela vira a PMI
**normalizada**, de $-1$ a $1$:

$$
\mathrm{NPMI}(a, b) = \frac{\mathrm{PMI}(a, b)}{-\log P(a, b)}
$$

Ela é 1 quando as duas palavras só aparecem juntas, 0 no acaso, e $-1$ é o seu limite para um par que nunca ocorre. Uma
contagem mínima tira os pares raros e sortudos.

### Exemplo resolvido

Em 16 tokens, *hot* ocorre 2 vezes, *spring* 4 vezes e *hot spring* 2 vezes. Com logaritmos de base 2:

- $\mathrm{PMI} = \log_2 \frac{2 \cdot 16}{2 \cdot 4} = \log_2 4 = 2$: quatro vezes mais do que no acaso;
- $-\log_2 P = \log_2 \frac{16}{2} = 3$;
- $\mathrm{NPMI} = 2 / 3 \approx 0{,}667$. Não é 1, porque *spring* também ocorre duas vezes sem *hot*.

### No código

`find_phrases`, em [phrases.py](../covid-news-topics/newstopics/phrases.py), conta as palavras e os pares numa passada,
e `join` transforma os pares escolhidos num token só, `hot_spring`. Quando dois pares se sobrepõem, como em *a b c* com
*ab* e *bc* escolhidos, vence o de maior NPMI. Contar e juntar custam $O(N)$.

## A matriz documento-palavra

Um modelo de tópicos esquece a ordem das palavras. Tudo o que ele lê é uma matriz $X$ com uma linha por documento e uma
coluna por palavra, em que $x_{dw}$ é quantas vezes a palavra $w$ ocorre no documento $d$: um **saco de palavras**.

As colunas são o **dicionário**. Uma palavra presente em meia dúzia de documentos não tem como mostrar que vem junto
com outras, e uma presente na maioria deles não distingue um tópico de outro, então os dois limites valem para o número
de documentos que têm a palavra. Na coleção de notícias, 2,2% das células não são zero, e por isso a matriz é guardada
só pelas células que não são.

## Alocação latente de Dirichlet

A **alocação latente de Dirichlet** (LDA) é uma história sobre como os documentos são escritos. Ela é falsa, e útil:

1. cada um dos $K$ tópicos é uma distribuição sobre o dicionário, $\phi_k$, sorteada de uma distribuição de Dirichlet
   com parâmetro $\beta$;
2. cada documento tem a sua própria mistura de tópicos, $\theta_d$, sorteada de uma Dirichlet com parâmetro $\alpha$;
3. para cada token do documento, sorteia-se um tópico $z$ de $\theta_d$ e depois uma palavra de $\phi_z$.

```mermaid
flowchart LR
    A(["α"]) --> T["θ: os tópicos de um documento"]
    T --> Z["z: o tópico de um token"]
    Z --> W["w: a palavra"]
    B(["β"]) --> P["φ: as palavras de um tópico"]
    P --> W
```

Só as palavras são vistas. Ajustar o modelo é contar a história de trás para a frente: a partir de $w$, achar os $z$,
os $\theta$ e os $\phi$ que o tornam provável. Um $\alpha$ pequeno diz que um documento trata de poucos tópicos, e um
$\beta$ pequeno que um tópico usa poucas palavras.

Um documento é uma *mistura*, e essa é a diferença para o agrupamento: um artigo sobre uma escola que fecha a cozinha
pode ser metade sobre escolas e metade sobre restaurantes.

### Como funciona: amostragem de Gibbs colapsada

$\theta$ e $\phi$ podem ser integrados para fora das equações, o que deixa só o tópico $z_i$ de cada token. A
**amostragem de Gibbs** então visita os tokens um a um. Ela esquece o tópico do token e o sorteia de novo, dados os
tópicos de todos os outros:

```math
P(z_i = k \mid z_{-i}, w) \;\propto\; (n_{dk} + \alpha)\;\frac{n_{kw} + \beta}{n_k + V\beta}
```

em que, sem contar o próprio token, $n_{dk}$ é o número de tokens do documento no tópico $k$, $n_{kw}$ o número de vezes
que a palavra está no tópico $k$ na coleção inteira, $n_k$ o número de tokens no tópico $k$ e $V$ o tamanho do
dicionário. Os dois fatores fazem duas perguntas: quanto este documento gosta do tópico, e quanto o tópico gosta desta
palavra?

```text
dê a cada token um tópico ao acaso, e conte n_dk, n_kw e n_k
repita por S varreduras:
    para cada token i, com documento d, palavra w e tópico k:
        tire-o das contagens: n_dk, n_kw e n_k perdem 1
        sorteie um novo tópico k com as probabilidades acima
        devolva-o às contagens: n_dk, n_kw e n_k ganham 1
    depois do aquecimento, de tantas em tantas varreduras, some as contagens a uma média
phi_kw   = (n_kw + beta)  / (n_k + V beta)         a partir das médias
theta_dk = (n_dk + alpha) / (n_d + K alpha)
```

As primeiras varreduras ainda lembram o começo ao acaso, e são jogadas fora: são o **aquecimento** (*burn-in*). O
logaritmo de $P(w, z)$ mostra quando ele acabou, porque no começo sobe e depois só oscila.

### Exemplo resolvido

Dois tópicos, um dicionário com as duas palavras *towel* e *rind*, $\alpha = 0{,}5$ e $\beta = 0{,}1$. O token a sortear
é um *towel*. Sem ele, o seu documento tem 2 tokens no tópico 1 e 1 no tópico 2. Na coleção inteira, *towel* está 3
vezes no tópico 1 e nenhuma no tópico 2, e os tópicos têm 5 e 3 tokens.

| Tópico | Documento | Palavra | Peso | Probabilidade |
|---|---|---|---|---|
| 1 | 2 + 0,5 = 2,5 | (3 + 0,1) / (5 + 0,2) = 0,5962 | 1,4904 | 0,9695 |
| 2 | 1 + 0,5 = 1,5 | (0 + 0,1) / (3 + 0,2) = 0,0313 | 0,0469 | 0,0305 |

O token vai quase sempre para o tópico 1. Ainda pode ir para o tópico 2, por causa do $\beta$, e é assim que a cadeia
sai de um começo ruim.

### Custo

Uma varredura calcula $K$ pesos para cada um dos $N$ tokens, $O(NK)$, e guarda $O(N + DK + VK)$ números. Com os
1.554.434 tokens da coleção de notícias, 60 tópicos e 600 varreduras, são 56 bilhões de pesos, e por isso o laço de
dentro é compilado.

### No código

`sweep`, em [gibbs.py](../covid-news-topics/newstopics/gibbs.py), é o laço de dentro, compilado pelo numba, e
`log_joint` é a curva a acompanhar. Todos os números aleatórios vêm de um gerador só, com uma semente. Os testes
sorteiam documentos de tópicos conhecidos, as linhas e as colunas de um quadrado de 25 palavras, e conferem que o
amostrador os encontra.

## Das proporções a um tópico só

O **tópico dominante** de um documento é o de maior proporção. Ele põe cada documento num lugar só, então os tamanhos
dos tópicos somam o número de documentos e os tópicos podem ser postos em ordem. Ele também joga informação fora: com 60
tópicos, o tópico dominante tem menos de um terço do documento em 62% dos artigos da coleção.

## Quantos tópicos

O número $K$ é dado ao modelo, e o modelo aceita qualquer um. O jeito usual de escolhê-lo é ajustar vários e medir se as
palavras de cada tópico andam juntas nos textos: a sua **coerência**.

### Como funciona

Pegue as 10 palavras de maior peso de um tópico. Deslize uma janela de 10 tokens sobre os textos, um token de cada vez, e
seja $P(a)$ a proporção de janelas que têm $a$ e $P(a, b)$ a proporção das que têm as duas palavras. A **coerência
NPMI** do tópico é a média da mesma NPMI de antes sobre os seus 45 pares de palavras. A coerência de um modelo é a média
sobre os seus tópicos.

Outra medida, a **UMass**, conta documentos em vez de janelas. Com as palavras em ordem de peso, ela é a média sobre os
pares, com $a$ antes de $b$, de

$$
\log \frac{D(a, b) + 1}{D(a)}
$$

em que $D$ conta os documentos que têm as palavras. Duas medidas podem discordar: a UMass tende a preferir poucos
tópicos feitos de palavras frequentes, porque essas estão juntas em muitos documentos.

### Exemplo resolvido

Quatro textos curtos, cada um deles uma janela: *a b*, *a b*, *c d*, *a c*. Então $P(a) = 3/4$, $P(b) = P(c) = 1/2$,
$P(a, b) = 1/2$, $P(a, c) = 1/4$ e $P(b, c) = 0$. Para um tópico com as palavras *a, b, c*:

| Par | Razão | NPMI |
|---|---|---|
| a b | 0,5 / (0,75 · 0,5) = 1,3333 | 0,4150 |
| a c | 0,25 / (0,75 · 0,5) = 0,6667 | -0,2925 |
| b c | 0 | -1,0000 |

A coerência é a média, $-0{,}2925$. O par que nunca se encontra a puxa para baixo, como deve ser.

### Como ler a curva

A coerência muda com $K$, e também muda com a semente. Por isso cada $K$ precisa de mais de uma execução, e uma diferença
menor do que a que existe entre sementes não é motivo para preferir um modelo. Quando a curva é plana no topo, uma regra
comum é ficar com o modelo mais simples a até um **erro padrão** do melhor: aqui, o de menos tópicos.

A coerência diz que as palavras andam juntas. Não diz que o tópico é útil, que os tópicos são diferentes entre si nem que
outra semente acharia os mesmos.

## Outro jeito: fatoração em matrizes não negativas

A **fatoração em matrizes não negativas** (NMF) não tem história. Ela procura duas matrizes sem números negativos cujo
produto fique perto de $X$:

```math
X \approx W H, \qquad W \ge 0,\; H \ge 0
```

As $K$ linhas de $H$ são os tópicos, sobre as palavras, e as linhas de $W$ são os documentos, sobre os tópicos. Como nada
pode ser negativo, as partes só se somam, e cada parte tende a ser um grupo reconhecível de palavras. Ela costuma ser
aplicada a pesos TF-IDF, que diminuem as palavras presentes em muitos documentos. Isso a leva a palavras raras e
específicas, enquanto a LDA, que lê as contagens puras, tem mais palavras de uso geral.

## Ler e nomear tópicos

As dez palavras de maior peso são o resumo usual de um tópico, e as palavras mais frequentes da coleção se amontoam
nelas. A **relevância** de uma palavra mistura o seu peso no tópico com quanto ela pesa mais ali do que na coleção
inteira, com $\lambda$ entre 0 e 1:

$$
r(w, k) = \lambda \log \phi_{kw} + (1 - \lambda) \log \frac{\phi_{kw}}{P(w)}
$$

Com $\lambda = 1$ a ordem é a do peso, e com $\lambda = 0$ é a das palavras quase exclusivas do tópico.

Um rótulo é escrito por alguém que lê as palavras *e* alguns documentos com uma proporção alta do tópico. Só as palavras
enganam: um tópico com *just, like, think, really* não tem assunto nas palavras, e os documentos mostram que ele é feito
de gente falando dos seus dias.

Um **mapa de tópicos** põe cada tópico num ponto, de modo que tópicos com palavras parecidas fiquem perto. A distância
entre duas distribuições é a de Jensen-Shannon, 0 quando elas são iguais e 1 quando não têm palavra em comum, e o
escalonamento multidimensional procura pontos no plano que mantenham as distâncias. Sessenta tópicos não cabem em duas
dimensões, então o mapa diz quanto das distâncias ele mantém.

## Erros comuns

- **Confiar numa execução só.** Ajuste outra semente e case os tópicos. Na coleção de notícias, só cerca de metade dos
  documentos fica no tópico casado; os assuntos voltam, e as fronteiras deles mudam de lugar.
- **Escolher $K$ na ponta da faixa testada.** Se o melhor é o maior, a faixa era curta.
- **Rotular pela primeira palavra.** Leia também os documentos, e registre o critério.
- **Contar o mesmo texto duas vezes.** Artigos repetidos e um resumo que repete a primeira frase fazem as palavras virem
  juntas mais do que vêm.
- **Ler a proporção de um tópico no tempo como interesse dos leitores.** Ela é o que foi publicado e coletado.

## Confira o que entendeu

1. Por que um modelo de tópicos não precisa de rótulos, e do que ele precisa no lugar deles?
2. No exemplo resolvido da amostragem de Gibbs, quais são as probabilidades se $\beta = 1$? O sorteio fica mais ou menos
   certo? (Pesos $2{,}5 \cdot 4/7$ e $1{,}5 \cdot 1/5$.)
3. Um par ocorre 3 vezes em 81 tokens, e cada uma das suas palavras ocorre 9 vezes. Qual é a sua NPMI?
4. Rode `./run machine-learning/covid-news-topics run choose --sample`. Por que a coerência cai depois de 2 tópicos?

## Referências

- BLEI, D. M. Probabilistic topic models. Communications of the ACM, 55(4), 2012. A introdução para ler primeiro: a
  história da LDA e para que ela serve.
- GRIFFITHS, T. L.; STEYVERS, M. Finding scientific topics. PNAS, 101(suppl. 1), 2004. O amostrador de Gibbs colapsado e
  o exemplo das barras.
- RÖDER, M.; BOTH, A.; HINNEBURG, A. Exploring the Space of Topic Coherence Measures. WSDM, 2015. Medidas de coerência
  num esquema só, comparadas com o julgamento de pessoas.
- LAU, J. H.; NEWMAN, D.; BALDWIN, T. Machine Reading Tea Leaves. EACL, 2014. A coerência por NPMI no lugar de pessoas
  que julgam tópicos.
- LEE, D. D.; SEUNG, H. S. Learning the parts of objects by non-negative matrix factorization. Nature, 401, 1999.
- SIEVERT, C.; SHIRLEY, K. LDAvis: A method for visualizing and interpreting topics. 2014. A relevância de uma palavra e
  o mapa de tópicos.
- MANNING, C. D.; SCHÜTZE, H. Foundations of Statistical Natural Language Processing. MIT Press, 1999. Sobre colocações e
  informação mútua.

Veja as [referências de aprendizado de máquina](../../docs/references/machine-learning.md) para os ISBNs, DOIs e links.
