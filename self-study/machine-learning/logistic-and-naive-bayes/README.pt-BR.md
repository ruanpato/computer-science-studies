[English](README.md) · **Português**

# Regressão logística e Naive Bayes do zero

Dois classificadores escritos com o NumPy: a regressão logística, binária e multiclasse (softmax), ajustada
por descida do gradiente, e o Naive Bayes, gaussiano e multinomial, com suavização. Em volta deles ficam as
métricas que julgam um classificador (a matriz de confusão, precisão, revocação, F1, a curva ROC e a sua
área), os diagramas de confiabilidade e dois métodos de calibração. Cada modelo é posto ao lado do modelo do
scikit-learn na mesma divisão, em dois datasets públicos e três inventados.

| | |
|---|---|
| Área | [Estudo por conta própria](../../README.pt-BR.md), [aprendizado de máquina clássico](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo com o NumPy; o scikit-learn como referência e para os dois datasets públicos; o SciPy para matrizes esparsas nos testes; o matplotlib para os gráficos; ruff; unittest |
| Roda em | `python` |

Python com o NumPy deixa cada fórmula numa linha de código com arrays, e o scikit-learn, que minimiza os
mesmos objetivos, é a referência com que os testes comparam. O trabalho anterior a este na trilha de
aprendizado de máquina, a [regressão linear de três maneiras](../linear-regression/README.pt-BR.md), roda a
mesma descida do gradiente sobre os mínimos quadrados.

## O que pede

Um estudo de classificação por dois modelos que partem de pontas opostas: a regressão logística modela
$P(y \mid x)$ diretamente, e o Naive Bayes modela $P(x \mid y)$ e inverte com a regra de Bayes.

- implementar a regressão logística binária por descida do gradiente, e a sua extensão multiclasse com a
  softmax;
- implementar o Naive Bayes gaussiano e o multinomial, com suavização;
- implementar a matriz de confusão, precisão, revocação, F1, a curva ROC e a sua área;
- desenhar diagramas de confiabilidade, e calibrar os dois modelos;
- comparar os dois modelos com o scikit-learn nas mesmas divisões: probabilidades e métricas têm de
  concordar dentro de uma tolerância em divisões com semente fixa, e as métricas têm de bater com matrizes
  de confusão calculadas à mão;
- derivar a perda, o seu gradiente e a regra de decisão do Naive Bayes em LaTeX;
- usar um dataset público com a licença conferida.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../../docs/running.md) para a primeira configuração):

```sh
./run self-study/machine-learning/logistic-and-naive-bayes test                          # ruff e os 65 testes
./run self-study/machine-learning/logistic-and-naive-bayes run datasets                  # os cinco datasets
./run self-study/machine-learning/logistic-and-naive-bayes run compare --dataset digits  # os nossos contra o scikit-learn
./run self-study/machine-learning/logistic-and-naive-bayes run report --dataset breast-cancer --model gaussian-nb
./run self-study/machine-learning/logistic-and-naive-bayes run calibrate                 # Platt e isotônica, tabelas de confiabilidade
./run self-study/machine-learning/logistic-and-naive-bayes run plot                      # cinco gráficos SVG em build/plots
./run self-study/machine-learning/logistic-and-naive-bayes demo                          # sete cenas, cada uma conferida
./run self-study/machine-learning/logistic-and-naive-bayes shell                         # um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. `--seed` muda a divisão, `--C` a força
da penalidade L2 e `--alpha` a pseudocontagem do modelo multinomial; `--no-color` (antes do comando) ou a
variável `NO_COLOR` desliga as cores, e `python -m classifiers --help` lista as opções.

### Nativamente

| Sistema | Requisitos | Comandos, desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo; `pip install numpy scipy scikit-learn matplotlib`; ruff para as checagens de formato e lint | `python3 -m classifiers compare`, `python3 -m classifiers demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | o mesmo | o mesmo |
| Windows | o mesmo, no PowerShell | `python -m classifiers compare`, `python -m classifiers demo`, `python -m unittest discover -s tests -v` |

O teste inteiro rodou no contêiner (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, scikit-learn 1.9.1,
matplotlib 3.11.2, ruff 0.17.6). Nada rodou nativamente no Linux, no macOS nem no Windows: o Python da
máquina Windows não tem nenhuma dessas bibliotecas.

### Exemplo

```text
$ ./run self-study/machine-learning/logistic-and-naive-bayes run report --dataset breast-cancer
logistic on breast-cancer: 142 test samples (seed 2026)

true \ predicted   malignant    benign
malignant                 49         4
benign                     0        89

class              precision    recall        F1  support
malignant             1.0000    0.9245    0.9608       53
benign                0.9570    1.0000    0.9780       89
macro average         0.9785    0.9623    0.9694      142
weighted average      0.9730    0.9718    0.9716      142

accuracy 0.9718   log loss 0.0976   ROC AUC 0.9949 (positive: benign)   Brier 0.0288
```

O `compare` põe cada modelo ao lado do modelo do scikit-learn. Na mesma divisão do `breast-cancer`, as
probabilidades da regressão logística diferem das do scikit-learn em no máximo $1{,}1 \times 10^{-6}$ e as do
Naive Bayes gaussiano em $5 \times 10^{-15}$; no `digits`, com dez classes, em $1{,}3 \times 10^{-6}$ para a
softmax e $10^{-13}$ para o modelo multinomial. As acurácias são iguais em todas as linhas.

A demo conta uma história com dados inventados antes de chegar aos reais: a padaria Leaven & Forget quer
saber se o seu pão de fermentação natural vai crescer, o alarme de fumaça da padaria é avaliado à mão, Dona
Quitéria separa moonplums, grumbleberries e fizzpears pelo peso e pela efervescência, e o correio da Vila
Sossego separa cartas sobre um gato perdido, o concurso de tortas e uma queixa de barulho pelas suas palavras.

## Dados

| Dataset | O que é | Licença | Modelos |
|---|---|---|---|
| `breast-cancer` | Breast Cancer Wisconsin (Diagnostic): 569 núcleos de células, 30 medidas, maligno ou benigno | CC BY 4.0 | logística, gaussiano |
| `digits` | Optical Recognition of Handwritten Digits: 1797 dígitos como matrizes 8 por 8 de contagens de 0 a 16 | CC BY 4.0 | os três |
| `sourdough` | inventado: 240 pães, horas de fermentação e temperatura da cozinha, murcho ou crescido | nenhuma, feito de uma semente | logística, gaussiano |
| `fruit-stall` | inventado: 300 frutas, peso e efervescência, três tipos | nenhuma, feito de uma semente | logística, gaussiano |
| `village-mail` | inventado: 180 cartas como contagens de nove palavras, três assuntos | nenhuma, feito de uma semente | os três |

Os dois datasets públicos vêm do UCI Machine Learning Repository e fazem parte do pacote scikit-learn, como
`breast_cancer.csv` e `digits.csv.gz`; nada é baixado. O `classifiers/data.py` confere o SHA-256 de cada
arquivo antes de lê-lo, e recusa outro arquivo. O `digits` do scikit-learn é a parte de teste do dataset do
UCI, 1797 dos seus 5620 dígitos. A licença e a citação deles estão na
[lista de datasets](../../../docs/datasets.md). Os testes usam só os dados inventados e os sintéticos, fora um
teste que confere a forma e o checksum dos datasets públicos.

## Conceitos

- **Regressão logística.** $P(y = 1 \mid x) = \sigma(w^\top x + b)$ com $\sigma(z) = 1/(1 + e^{-z})$. A
  perda é a log-verossimilhança negativa com uma penalidade L2, o objetivo do scikit-learn dividido por $Cn$:
  $J(w, b) = \frac{1}{n}\sum_i \big[\log(1 + e^{z_i}) - y_i z_i\big] + \frac{\lVert w \rVert^2}{2Cn}$.
  O seu gradiente é $\nabla_w J = \frac{1}{n} X^\top(p - y) + \frac{w}{Cn}$ e
  $\partial J/\partial b = \frac{1}{n}\sum_i (p_i - y_i)$.
- **Softmax.** Para $K$ classes, $P(y = k \mid x) = e^{z_k}/\sum_j e^{z_j}$ com $z = W^\top x + b$, e o
  mesmo gradiente com alvos one-hot: $\frac{1}{n} X^\top(P - Y) + \frac{W}{Cn}$.
- **Descida do gradiente.** O passo é $1/L$, com $L$ o maior autovalor de $\tilde X^\top \tilde X / n$
  vezes $1/4$ (sigmoide) ou $1/2$ (softmax), mais $1/(Cn)$; $\tilde X$ é $X$ com uma coluna de uns. O momento
  de Nesterov, reiniciado quando a perda sobe, leva o gradiente abaixo de $10^{-9}$ no `breast-cancer` em 760
  iterações, onde passos simples precisam de 17754.
- **Checagem do gradiente.** Cada coordenada do gradiente contra $(J(w + h e_j) - J(w - h e_j))/2h$.
- **Naive Bayes.** Escolha $\arg\max_c \big[\log P(c) + \sum_j \log P(x_j \mid c)\big]$. Gaussiano:
  $x_j \mid c \sim \mathcal N(\theta_{cj}, \sigma^2_{cj})$, com uma pequena fração da maior variância somada.
  Multinomial: $\hat\theta_{cj} = (N_{cj} + \alpha)/(N_c + \alpha d)$.
- **Métricas.** Precisão $TP/(TP + FP)$, revocação $TP/(TP + FN)$, $F_1 = 2TP/(2TP + FP + FN)$; a curva ROC
  marca a taxa de verdadeiros positivos contra a de falsos positivos para cada limiar, e a sua área é
  $P(s^+ > s^-)$.
- **Calibração.** Um diagrama de confiabilidade separa as previsões em faixas e põe a frequência observada ao
  lado da previsão média. O escalonamento de Platt ajusta $1/(1 + e^{Af + B})$ aos escores; a regressão
  isotônica ajusta uma função em degraus não decrescente por pool-adjacent-violators.

A explicação completa, com as derivações e exemplos feitos à mão, está em
[regressão logística e Naive Bayes](../../notes/logistic-regression-and-naive-bayes.pt-BR.md).

## Testes

O `tests/run-tests.sh` roda três checagens: `ruff format --check`, `ruff check` com as regras do
`ruff.toml`, e os 65 testes de `tests/` com o unittest, cada um com o nome do que mostra:

- `test_metrics.py`: a matriz de confusão, precisão, revocação, F1 e as suas médias num exemplo de três
  classes feito em frações; uma curva ROC com escores empatados; a área por trapézios contra a probabilidade
  de ordem; log loss, o escore de Brier, as faixas de confiabilidade e o erro de calibração esperado à mão;
- `test_logistic.py`: o gradiente contra diferenças centrais para a sigmoide e a softmax; a descida simples
  nunca subindo a perda com passo $1/L$; a simples e a de Nesterov chegando ao mesmo mínimo; a softmax de
  duas classes igual à sigmoide com o dobro do $C$; entrada esparsa dando a resposta densa;
- `test_naive_bayes.py`: a suavização de Laplace e uma posteriori de $5/7$ à mão; uma classe descartada sem
  suavização; a log-verossimilhança conjunta gaussiana num ponto; a fronteira no ponto médio de duas
  variâncias iguais;
- `test_calibration.py`: pool-adjacent-violators à mão; o escalonamento de Platt recuperando uma sigmoide
  conhecida a partir de 20000 amostras; probabilidades calibradas subindo com o escore;
- `test_reference.py`: a comparação com o scikit-learn em dados com semente fixa: `LogisticRegression` com
  três penalidades e três ou cinco classes (coeficientes dentro de $10^{-5}$, probabilidades dentro de
  $10^{-6}$), `GaussianNB`, `MultinomialNB` em contagens densas e esparsas, `confusion_matrix`,
  `precision_recall_fscore_support`, `roc_curve`, `roc_auc_score`, `log_loss`, `brier_score_loss`,
  `calibration_curve`, e `CalibratedClassifierCV` com `sigmoid` e `isotonic` nos mesmos escores;
- `test_cli.py`: a interface de ponta a ponta: os checksums e as formas dos datasets públicos, a divisão
  estratificada, cada comando, as mensagens para pedidos errados, a demo e os cinco gráficos.

```sh
./run self-study/machine-learning/logistic-and-naive-bayes test
```

## Limitações

- A descida do gradiente com passo fixo é lenta perto do método quase-Newton do scikit-learn: a softmax no
  `digits` leva 2530 iterações, e o `compare --dataset digits` inteiro cerca de 6 segundos no contêiner.
- Só a penalidade L2; sem L1, sem pesos de classe ou de amostra, e sem validação cruzada: cada resultado vem
  de uma divisão, escolhida por `--seed`.
- A calibração é feita só para duas classes, numa parte de calibração de 113 amostras do `breast-cancer`. Com
  tão poucas amostras os diagramas de confiabilidade são ruidosos, a regressão isotônica dá probabilidades de
  exatamente 0 ou 1 e por isso um log loss grande, e o escalonamento de Platt deixa a regressão logística, já
  bem calibrada, um pouco pior nesta divisão.
- O Naive Bayes gaussiano só aceita arrays densos; o modelo multinomial e a regressão logística também
  aceitam matrizes esparsas do SciPy.
- Os datasets públicos precisam do scikit-learn, e os seus checksums são os dos arquivos do scikit-learn
  1.9.1: outra versão pode trazer outros arquivos, e então o programa para e diz isso.
- Os gráficos são arquivos, não uma visão interativa.

## Além do pedido

- **Fronteiras de decisão em duas variáveis**, retas para a regressão logística e quádricas para o Naive
  Bayes gaussiano: `boundaries-fruit-stall.svg` e `boundaries-sourdough.svg` do `run plot`.
- **Dois métodos de calibração comparados**, o escalonamento de Platt e a regressão isotônica, por log loss,
  escore de Brier e erro de calibração esperado: `run calibrate`.
- **O momento de Nesterov com reinício** ao lado da descida do gradiente simples, e um gráfico da perda das
  duas: `loss-breast-cancer.svg`.
- **A área da ROC contada duas vezes**, por trapézios e como a probabilidade de um positivo ter escore maior
  que um negativo.
- **Entrada esparsa e as variáveis mais informativas** do modelo multinomial, para texto: veja
  [para outros trabalhos](#para-outros-trabalhos).
- **Uma demo roteirizada** de sete cenas, cada uma conferida: `demo`.

## Para outros trabalhos

Os modelos não dependem da interface. Outro trabalho deste repositório pode pôr esta pasta no seu caminho e
importá-los; dentro de um contêiner do `./run`, o repositório fica em `/work`:

```python
import sys

sys.path.insert(0, "/work/self-study/machine-learning/logistic-and-naive-bayes")
from classifiers import LogisticRegression, MultinomialNB
from classifiers.metrics import class_scores, confusion_matrix

# counts: um array do NumPy ou uma matriz esparsa do SciPy
model = MultinomialNB(alpha=1.0).fit(counts, labels)
# as palavras que mais apontam para cada classe
model.most_informative_features(vocabulary, top=10)
```

`fit`, `predict`, `predict_proba` e `decision_function` seguem os nomes do scikit-learn, então os dois podem
ser trocados numa comparação.

O trabalho de [classificação de texto](../../nlp/text-classification/README.pt-BR.md) importa os dois modelos
assim e os treina em features de saco de palavras e TF-IDF de frases, ao lado do scikit-learn nas mesmas
matrizes esparsas. A [validação de modelos](../model-validation/README.pt-BR.md) faz a validação cruzada da
regressão logística e do modelo gaussiano, e os leva por um estudo de caso completo no `breast-cancer`.

## Referências

- BISHOP, C. M. Pattern Recognition and Machine Learning. Springer, 2006.
- MURPHY, K. P. Machine Learning: A Probabilistic Perspective. MIT Press, 2012.
- MANNING, C. D.; RAGHAVAN, P.; SCHÜTZE, H. Introduction to Information Retrieval. Cambridge University
  Press, 2008.
- FAWCETT, T. An introduction to ROC analysis. Pattern Recognition Letters, 27(8), 861–874, 2006.
- BRIER, G. W. Verification of forecasts expressed in terms of probability. Monthly Weather Review, 78(1),
  1–3, 1950.
- ZADROZNY, B.; ELKAN, C. Transforming classifier scores into accurate multiclass probability estimates.
  KDD 2002, 694–699.
- NICULESCU-MIZIL, A.; CARUANA, R. Predicting good probabilities with supervised learning. ICML 2005,
  625–632.
- scikit-learn 1.9.1, os modelos de referência e os datasets de brinquedo.

Onde e quando cada entrada foi conferida está nas [referências de estudo por conta própria](../../../docs/references/self-study.md).
