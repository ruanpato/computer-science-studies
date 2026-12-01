[English](README.md) · **Português**

# Classificação de texto com Naive Bayes e regressão logística

Classificadores de sentimento que transformam cada frase em features de saco de palavras ou TF-IDF de
unigramas e bigramas e decidem entre positivo e negativo com um Naive Bayes multinomial ou uma regressão
logística. Os modelos são os escritos do zero em [regressão logística e Naive Bayes](../../machine-learning/logistic-and-naive-bayes/README.pt-BR.md),
rodados ao lado do scikit-learn sobre a mesma matriz esparsa. O trabalho mede os dois contra a linha de base
da classe majoritária, lista os termos que mais pesam, agrupa os erros por causa e explica, termo a termo, por
que uma frase digitada recebeu o seu rótulo.

| | |
|---|---|
| Área | [Estudo por conta própria](../../README.pt-BR.md), [processamento de linguagem natural](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo com NumPy e SciPy; scikit-learn como referência da comparação; ruff; unittest |
| Roda em | `python` |

Python deixa o trabalho ao lado dos modelos que ele importa, que são código NumPy, e deixa o scikit-learn
ler as mesmas matrizes do SciPy, então a comparação não muda nada além do modelo.

## O que pede

Um estudo de classificação de texto num dataset público e rotulado, com a licença conferida.

- baixar o dataset com um script que confere o checksum, e registrar a licença;
- montar features de saco de palavras e TF-IDF de unigramas e bigramas;
- treinar um Naive Bayes multinomial e uma regressão logística;
- medir acurácia, precisão, revocação e F1 numa parte separada e com validação cruzada, e vencer a linha de
  base que sempre responde a classe maior;
- listar as features mais informativas de cada classe;
- ler uma amostra dos textos mal classificados e agrupá-los por causa;
- explicar as features e os dois modelos;
- conferir as features em textos curtos escritos à mão, manter cada resultado reproduzível a partir de
  sementes fixas, e comparar a implementação com uma biblioteca de referência nos mesmos dados.

## Como rodar

### O dataset

O dataset é o [Sentiment Labelled Sentences](https://archive.ics.uci.edu/dataset/331/sentiment+labelled+sentences)
do UCI Machine Learning Repository (DOI 10.24432/C57604): 3.000 frases tiradas de resenhas de produtos na
amazon.com, de filmes no imdb.com e de restaurantes no yelp.com, 500 positivas e 500 negativas de cada site,
em inglês, sob a licença CC BY 4.0. Ele não está no repositório: baixe-o uma vez, a partir da raiz, com o
script que confere o SHA-256 (veja [datasets](../../../docs/datasets.md)):

```sh
uv run tools/fetch_dataset.py uci-sentiment-labelled-sentences    # ou: python3 tools/fetch_dataset.py ...
```

O arquivo zip de 84.188 bytes vai para `data/uci-sentiment-labelled-sentences/`, que o Git ignora; o programa
o lê sem descompactar e confere o SHA-256 de novo. Sem ele, `--sample` usa as
[resenhas de exemplo](samples/vila-marreca-reviews.tsv) do trabalho: 120 resenhas inventadas, em
português, da padaria, do cinema e da pousada de Vila Marreca, uma vila de patos, 20 positivas e 20
negativas de cada lugar. Os testes e a demo leem só a amostra.

### Em contêiner

A partir da raiz do repositório (veja o [guia de execução](../../../docs/running.md) para a primeira
configuração):

```sh
./run self-study/nlp/text-classification test                       # ruff e os 63 testes
./run self-study/nlp/text-classification run evaluate --matrices    # os dois modelos, as duas features, a linha de base
./run self-study/nlp/text-classification run compare                # os modelos deste repositório contra o scikit-learn
./run self-study/nlp/text-classification run features --top 12      # os termos que mais pesam para cada classe
./run self-study/nlp/text-classification run errors --show 5        # os erros na parte separada, agrupados por causa
./run self-study/nlp/text-classification run domains                # treina em dois sites, testa no terceiro
./run self-study/nlp/text-classification run The food was not good  # classifica uma frase e a explica
./run self-study/nlp/text-classification run                        # um prompt que classifica cada linha
./run self-study/nlp/text-classification demo                       # oito cenas na amostra, cada uma conferida
./run self-study/nlp/text-classification shell                      # um shell na imagem python
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. Todo comando aceita `--sample` para as
resenhas de exemplo, `--data ARQUIVO` para o zip em outro caminho ou um `.tsv` de rótulo, origem e texto
(a variável `TEXTCLASS_DATA` faz o mesmo), `--seed` para as divisões (74 por padrão), `--test-fraction`
(0,2), `--folds` (5), `--features` (`counts`, `binary` ou `tfidf`), `--max-n` (2 para unigramas e bigramas, 1
só para unigramas), `--negation` para marcar as palavras depois de uma negação, `--min-df` e `--C` (10).
`errors`, `domains` e `classify` aceitam também `--model` (`nb` ou `lr`). `--no-color` (antes do comando) ou
a variável `NO_COLOR` desliga as cores, e `python -m textclass --help` lista as opções.

### Nativamente

| Sistema | Requisitos | Comandos, a partir desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo e `pip install numpy scipy scikit-learn`; ruff para as verificações de formato e lint | `python3 -m textclass evaluate`, `python3 -m textclass demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | o mesmo | o mesmo |
| Windows | o mesmo, no PowerShell, ou `uv` | `uv run --no-project --with numpy --with scipy --with scikit-learn python -m textclass evaluate` e o mesmo com `-m unittest discover -s tests -v` |

Os testes e todos os comandos deste README rodaram no contêiner (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1,
scikit-learn 1.9.1, ruff 0.17.6). Nada rodou nativamente: a máquina Windows deste trabalho tem Python só pelo
`uv`, sem essas bibliotecas.

### Exemplo

A medição no dataset, como `./run self-study/nlp/text-classification run evaluate` a imprimiu, em cerca de
meio minuto:

```text
Texts: the UCI Sentiment Labelled Sentences, 3,000 in all
  classes  negative 1,500   positive 1,500
  sources  amazon_cells, imdb, yelp
  split    seed 74, 20% held out; 5 folds; 1- to 2-grams

                                       held-out test           5-fold cross-validation
model                               acc      P      R     F1            acc           F1
majority class                     50.0   25.0   50.0   33.3    50.0 ±  0.0  33.3 ±  0.0
Naive Bayes on counts              82.0   82.1   82.0   82.0    83.5 ±  1.4  83.5 ±  1.4
logistic regression on counts      82.2   82.2   82.2   82.2    83.6 ±  1.5  83.6 ±  1.5
Naive Bayes on tfidf               81.3   81.4   81.3   81.3    83.5 ±  1.6  83.5 ±  1.6
logistic regression on tfidf       82.5   82.5   82.5   82.5    84.0 ±  1.3  84.0 ±  1.3

Percentages; P, R and F1 are averaged over the classes. The features are fitted on the training part of each split.
```

O que a tabela mostra:

- Todo modelo vence a linha de base por mais de 30 pontos, e os quatro ficam a menos de um ponto um do
  outro: em 2.400 frases de treino de uma dúzia de palavras, as próprias palavras levam quase tudo o que dá
  para aprender, qualquer que seja o peso.
- O desvio padrão nas cinco dobras, de 1,3 a 1,6 ponto, é maior que a maioria das diferenças entre as linhas;
  a parte separada de 600 frases é um sorteio entre esses.
- Os bigramas ajudam um pouco: com `--max-n 1` as quatro linhas caem para 82,5 a 83,4 na validação cruzada.
- A penalidade pesa mais para a regressão logística do que as features: em TF-IDF, $C = 1$ dá 81,4 na
  validação cruzada, $C = 10$ dá 84,0 e $C = 100$ dá 83,9.

`compare` ajusta cada modelo duas vezes na mesma matriz, uma deste repositório e uma do scikit-learn:

```text
model                             acc here   sklearn  same label   largest |Δp|
Naive Bayes on counts                 82.0      82.0      100.0%        2.8e-14
logistic regression on counts         82.2      82.2      100.0%        4.7e-06
Naive Bayes on tfidf                  81.3      81.3      100.0%        7.2e-15
logistic regression on tfidf          82.5      82.5      100.0%        1.1e-06
```

O Naive Bayes concorda até o erro de arredondamento, porque os dois calculam a mesma fórmula fechada. A
regressão logística concorda até a tolerância dos dois otimizadores: descida do gradiente com momento aqui,
L-BFGS lá.

Os termos de maior peso (`features`) são os esperados: *great*, *excellent*, *love*, *nice* para positivo e
*bad*, *worst*, *poor*, *awful*, *waste* para negativo. A regressão logística põe o seu maior peso negativo
em *not* (8,89), e o Naive Bayes põe *would not* e *not* entre os doze primeiros: a palavra que vira a frase
do avesso é aprendida como sinal de reclamação.

Uma frase, com os termos que mais pesaram:

```text
$ ./run self-study/nlp/text-classification run The food was not good at all
> The food was not good at all
  negative with probability 0.97  (log-odds of positive: -3.52)
    not                            -1.95  ████████████████  negative
    good                           +1.70  ██████████████  positive
    not good                       -1.20  ██████████  negative
    at                             -0.72  ██████  negative
    was not                        -0.47  ████  negative
    at all                         -0.40  ███  negative
    bias -0.30, 7 more terms
```

### Análise de erros

`errors` põe cada frase mal classificada da parte separada no primeiro grupo cuja regra ela cumpre. Para a
regressão logística em TF-IDF, 105 das 600 frases separadas saem erradas:

| Grupo | Regra | Frases |
|---|---|---|
| negation | uma palavra de negação, como *not*, *never*, *no* ou uma palavra em *n't* | 34 |
| contrast | *but*, *however*, *although*, *yet*, *except* | 7 |
| unknown words | pelo menos metade das palavras nunca vista no treino | 2 |
| short | três palavras ou menos | 1 |
| weak evidence | um escore perto da fronteira, $\lvert\text{log-odds}\rvert < 1$ | 44 |
| other | confiante e errado, sem nenhum dos casos acima | 17 |

Ler as frases de cada grupo (`errors --show 40`) mostrou o que as regras não mostram:

- **Negação.** A maioria é uma palavra negada de sinal contrário: um elogio dito negando uma reclamação,
  como em "not disappointed" ou "never had a problem", e reclamações que negam um elogio. O saco conta
  *disappointed* e *problem* como são, e o próprio *not* puxa para negativo. Marcar as palavras depois de uma
  negação com `--negation` transforma *disappointed* depois de *not* na feature *not_disappointed*: os erros
  na parte separada vão de 105 para 99 (acurácia 83,2) e a validação cruzada de 84,0 para 83,9 em TF-IDF e
  de 83,6 para 84,6 em contagens. O grupo quase não encolhe (34 para 32), porque *not* mantém o seu próprio
  peso: "I was not disappointed" continua classificada como negativa.
- **Evidência fraca.** Das 40 lidas, cerca de 17 levam o sentimento numa palavra que o treino viu uma vez ou
  nunca: um adjetivo raro, gíria, um composto ligado por hífens. Cerca de 16 não têm palavra de opinião
  nenhuma e contam um fato cujo sinal depende de conhecer o mundo: uma peça que falta, um telefone que parou
  de funcionar, o plano de voltar. Duas dependem de um contraste fora da lista (*while*, *despite*) e duas
  são irônicas.
- **Outros.** Erros confiantes: ironia que usa palavras de elogio para reclamar, intensificadores e
  superlativos como *absolutely* e *best*, que pendem para positivo no treino e aparecem dentro de
  reclamações ("far from the best"), expressões idiomáticas, e alguns rótulos que parecem discutíveis.
- **Contraste.** A oração depois de *but* decide a frase, e o saco pesa as duas orações igualmente.

Treinar em dois sites e testar no terceiro (`domains`) custa de 2 a 5 pontos contra a validação cruzada
dentro de um site: 79,0 contra 82,4 na amazon, 72,3 contra 76,9 no imdb, 78,4 contra 80,9 no yelp. Cada site
tem as suas palavras de opinião, e as suas palavras neutras que os outros aprendem como sinais: treinado nos
três, *the battery* pesa para negativo, porque as resenhas de telefones reclamam de baterias, e
`run The battery lasts for days` sai negativa com probabilidade 0,93.

## Conceitos

- **Saco de palavras.** Um texto vira um vetor de contagens, uma entrada por termo do vocabulário, os termos
  dos textos de treino em ordem alfabética; a ordem das palavras se perde, exceto dentro dos bigramas.
- **TF-IDF.** Cada contagem $\mathrm{tf}$ é multiplicada por $\mathrm{idf}(t) = \ln\frac{1 + n}{1 + \mathrm{df}(t)} + 1$,
  em que $n$ é o número de textos de treino e $\mathrm{df}(t)$ o número dos que contêm $t$, e cada linha é
  dividida pelo seu comprimento euclidiano. Termos que estão em toda parte contam menos, e textos longos e
  curtos contam igual.
- **Naive Bayes multinomial.** $\hat c = \arg\max_c \big[\log P(c) + \sum_t x_t \log P(t \mid c)\big]$, com
  $P(t \mid c) = (N_{ct} + \alpha)/(N_c + \alpha |V|)$, suavização de Laplace para $\alpha = 1$.
- **Regressão logística.** $P(\text{positivo} \mid x) = \sigma(w \cdot x + b)$, com $w$ e $b$ que minimizam a
  entropia cruzada mais $\lVert w\rVert^2 / 2C$.
- **Os dois são lineares.** Para duas classes, o log-odds do Naive Bayes também é $w \cdot x + b$, com
  $w_t = \log P(t \mid +) - \log P(t \mid -)$. Então os dois explicam uma decisão do mesmo jeito: a
  contribuição do termo $t$ para um texto é $x_t w_t$, e as contribuições mais $b$ somam o log-odds.
- **Medição.** Uma parte separada estratificada de 20 %, validação cruzada estratificada em 5 dobras com as
  features ajustadas dentro de cada dobra, a matriz de confusão, e precisão, revocação e F1 com média entre
  as classes.
- **Marcação de negação.** Toda palavra entre uma negação e o próximo sinal de pontuação ganha o prefixo
  `not_`.

A explicação completa, com um corpus de três textos resolvido à mão, está em
[Classificação de texto](../../notes/text-classification.pt-BR.md); os próprios modelos estão explicados em
[Regressão logística e Naive Bayes](../../notes/logistic-regression-and-naive-bayes.pt-BR.md).

## Testes

`tests/run-tests.sh` roda três verificações: `ruff format --check`, `ruff check` com as regras de `ruff.toml`,
e os 63 testes de `tests/` com unittest, cada um com o nome do que mostra. Todos menos um rodam sem o
dataset; esse um o lê quando ele foi baixado, e é pulado se não foi.

- `test_text.py`: tokens com apóstrofos, hífens, números e sinais; o alcance de uma negação, com e sem o
  apóstrofo; n-gramas;
- `test_features.py`: as contagens, o idf e uma linha de TF-IDF dos textos "pão bom", "pão ruim" e
  "café bom bom", calculados à mão; depois o vocabulário e cada entrada das matrizes de contagens e de TF-IDF
  da amostra contra `CountVectorizer` e `TfidfVectorizer` do scikit-learn com o mesmo analisador, com e sem
  `sublinear_tf`, `min_df` e marcação de negação;
- `test_models.py`: os modelos são as classes do outro trabalho; o Naive Bayes bate com o scikit-learn até
  $10^{-12}$ em features de contagem, binárias e TF-IDF, e a regressão logística chega aos pesos do
  scikit-learn até $10^{-5}$ para três penalidades; $x \cdot w + b$ é o log-odds dos dois; os mesmos ajustes
  dão as mesmas previsões;
- `test_evaluate.py`: as dobras cobrem cada texto uma vez com classes equilibradas; a semente fixa a divisão;
  precisão, revocação e F1 macro de uma matriz de confusão calculada à mão; todo modelo vence a linha de base
  majoritária; as duas implementações concordam em todo rótulo;
- `test_explain.py`: as contribuições e o viés somam o escore; as features do topo apontam para o lado certo;
  cada regra dos grupos de erro numa frase escrita à mão, e cada erro em exatamente um grupo;
- `test_note.py`: cada número dos exemplos resolvidos do texto de conceitos;
- `test_data.py`: a amostra e os leitores, um zip com outro checksum recusado, e o zip baixado, quando
  existe;
- `test_cli.py`: todos os comandos de ponta a ponta na amostra, o prompt com linhas vindas de um pipe, a
  mensagem de dataset ausente, `NO_COLOR`, e a demo.

```sh
./run self-study/nlp/text-classification test
```

## Limitações

- O dataset é em inglês. Os tokens e a lista de negações também cobrem o português, mas o único texto em
  português é a amostra inventada, pequena demais para dizer algo sobre a língua.
- O tokenizador é uma expressão regular: sem radicais nem lemas, então *love*, *loved* e *loves* são três
  termos, e o alcance de uma negação simplesmente termina no próximo sinal de pontuação.
- 18 frases aparecem duas vezes no dataset, cada vez com o mesmo rótulo, então no máximo 18 frases da parte
  separada podem ter a sua gêmea no treino.
- $C = 10$ foi escolhido depois de comparar 1, 10 e 100 na parte separada, então o resultado da regressão
  logística nessa parte é um pouco otimista; os resultados em 5 dobras de 10 e 100 diferem em 0,1 ponto.
  $\alpha$ fica em 1.
- As explicações e os grupos de erro precisam de duas classes; os modelos em si aceitam mais.
- Os grupos de erro são regras conferidas em ordem, e a primeira que casa vence: uma frase com negação e tom
  irônico conta como negação. As leituras da análise de erros são de uma divisão e de um modelo.
- O OpenBLAS, que o NumPy chama, começa uma thread por processador; num contêiner numa máquina com 16 deles,
  um produto escalar levou cerca de 4.000 vezes mais do que com uma thread. O pacote define
  `OPENBLAS_NUM_THREADS=1`, a não ser que a variável já esteja definida.

## Além do enunciado

- **Uma frase classificada e explicada**: `./run self-study/nlp/text-classification run Nice phone, terrible battery`
  mostra o rótulo, a probabilidade e os termos que o empurraram para cada lado, com barras; `run` sozinho
  abre um prompt.
- **Os modelos do zero contra o scikit-learn** nas mesmas features: `run compare`.
- **Marcação de negação**, como opção de todo comando: `run evaluate --negation`.
- **Treinar em alguns sites e testar em outro**: `run domains`.
- **Os grupos de erro como comando**, com a explicação de cada erro: `run errors --show 5`.
- **Uma demo roteirizada** em oito cenas nas resenhas de exemplo, cada uma conferida:
  `./run self-study/nlp/text-classification demo`.

## Referências

- MANNING, C. D.; RAGHAVAN, P.; SCHÜTZE, H. Introduction to Information Retrieval. Cambridge University Press,
  2008. Capítulo 6 para TF-IDF e capítulo 13 para o Naive Bayes em texto.
- BISHOP, C. M. Pattern Recognition and Machine Learning. Springer, 2006. Seção 4.3 para a regressão
  logística.
- SALTON, G.; WONG, A.; YANG, C. S. A vector space model for automatic indexing. Communications of the ACM,
  18(11), 613–620, 1975.
- SPARCK JONES, K. A statistical interpretation of term specificity and its application in retrieval.
  Journal of Documentation, 28(1), 11–21, 1972.
- PANG, B.; LEE, L.; VAITHYANATHAN, S. Thumbs up? Sentiment classification using machine learning
  techniques. EMNLP 2002, 79–86.
- KOTZIAS, D.; DENIL, M.; DE FREITAS, N.; SMYTH, P. From group to individual labels using deep features.
  KDD 2015, 597–606. O artigo para o qual o dataset foi feito.
- scikit-learn 1.9.1, `sklearn.feature_extraction.text`.

Onde e quando cada entrada foi conferida está nas [referências de estudo por conta própria](../../../docs/references/self-study.md).
