[English](README.md) · **Português**

# Máquinas de vetores de suporte e kernels

Duas máquinas de vetores de suporte escritas do zero com o NumPy: uma linear, que desce a perda hinge por
subgradientes, e uma com kernels polinomial e RBF, que resolve o problema dual dois multiplicadores por vez. As duas
dizem a que distância a sua resposta pode estar da melhor. A estrada entre os gansos da Dona Zulmira e os tomates do
Seu Anselmo mostra a margem, e o scikit-learn resolve os mesmos problemas ao lado delas.

| | |
|---|---|
| Área | [Estudo por conta própria](../../README.pt-BR.md), [aprendizado de máquina clássico](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo com o NumPy; o scikit-learn como referência e para os datasets públicos; o matplotlib para os gráficos; HTML e JavaScript para a página com controles deslizantes; ruff; unittest |
| Roda em | `python` |

O Python deixa este trabalho ao lado dos vizinhos: os dados públicos vêm de
[regressão logística e Naive Bayes](../logistic-and-naive-bayes/README.pt-BR.md), e os folds, o pipeline e a validação
cruzada aninhada vêm da [validação de modelos](../model-validation/README.pt-BR.md).

## O que pede

Um estudo de máquinas de vetores de suporte:

- uma máquina linear com a perda hinge e uma penalidade L2, treinada por descida de subgradiente;
- gráficos da fronteira, da margem e dos vetores de suporte no plano;
- uma máquina na forma dual, com um solucionador simples e com kernels polinomial e RBF;
- dados que nenhuma reta separa, resolvidos com um kernel;
- as duas comparadas com o scikit-learn nos mesmos dados;
- o primal, o dual e o truque do kernel deduzidos com fórmulas.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run self-study/machine-learning/support-vector-machines test             # ruff e os 62 testes
./run self-study/machine-learning/support-vector-machines run datasets     # sete datasets inventados e dois públicos
./run self-study/machine-learning/support-vector-machines run hand         # uma estrada para lápis e papel, em frações
./run self-study/machine-learning/support-vector-machines run road         # a estrada mais larga, desenhada com letras
./run self-study/machine-learning/support-vector-machines run road --dataset pond --kernel rbf --gamma 0.05    # uma estrada que faz curva
./run self-study/machine-learning/support-vector-machines run knobs        # o que C e gama fazem
./run self-study/machine-learning/support-vector-machines run kernels      # quatro kernels num lago redondo
./run self-study/machine-learning/support-vector-machines run race         # a descida e o SMO, passo a passo
./run self-study/machine-learning/support-vector-machines run compare      # cada kernel contra o SVC
./run self-study/machine-learning/support-vector-machines run problems     # que problema cada classe linear resolve
./run self-study/machine-learning/support-vector-machines run validate     # validação cruzada aninhada, cerca de 20 segundos
./run self-study/machine-learning/support-vector-machines run page         # build/road.html, uma página com controles deslizantes
./run self-study/machine-learning/support-vector-machines run plot         # cinco gráficos SVG em build/plots
./run self-study/machine-learning/support-vector-machines demo             # oito cenas, cada uma conferida
./run self-study/machine-learning/support-vector-machines shell            # um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. `--no-color` (antes do comando) ou a variável
`NO_COLOR` desliga as cores, e `python -m svm <comando> --help` lista as opções de um comando.

### Nativamente

| Sistema | Requisitos | Comandos, desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo; `pip install numpy scikit-learn matplotlib`; ruff para as checagens de formato e lint | `python3 -m svm road`, `python3 -m svm demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | o mesmo | o mesmo |
| Windows | o mesmo, no PowerShell | `python -m svm road`, `python -m svm demo`, `python -m unittest discover -s tests -v` |

O trabalho acha sozinho os vizinhos no repositório (`svm/siblings.py`), então precisa do clone inteiro, não só desta
pasta. O teste inteiro rodou no contêiner (Python 3.14.10, NumPy 2.5.5, scikit-learn 1.9.1, matplotlib 3.11.2, ruff
0.17.6). Nada rodou nativamente no Linux, no macOS nem no Windows.

### Exemplo

Três gansos e três pés de tomate, poucos o bastante para resolver à mão, e a estrada mais larga de um dia calmo na
Vila Sossego:

```text
$ ./run self-study/machine-learning/support-vector-machines run hand
six-stakes: 3 geese and 3 tomato plants, for a road by hand. C = 1
kernel: linear

sample     x     y  class     alpha      f
     1     2     0  goose       1/8     -1  support vector
     2     0     2  goose       1/8     -1  support vector
     3     1     0  goose         0   -3/2
     4     3     3  tomato      1/4      1  support vector
     5     4     3  tomato        0    3/2
     6     3     5  tomato        0      2

primal 1/4, dual 1/4: equal, so no other line does better
|w|^2 = 1/2, the sum of the alphas
w = (1/2, 1/2), b = -2; from the middle of the road to its edge, 1 / |w| = 1.4142

$ ./run self-study/machine-learning/support-vector-machines run road
village, C = 1: invented: 60 geese and tomato plants, with a straight road between them
|      ::::::===::::                                                     |
|     g   :::::====::::                           t         t            |
|    g       :::::====::::      t                                        |
|       g      ::::::===::::   tt  t                                t    |
|        g        :::::====::::                                          |
|            g       :::::====::::  t        t    t      t  t            |
|            g      g  ::::::===::::                                     |
|     g                   :::::====::::                                  |
|                    g       :::::====::::             t t  t            |
|                              ::::::===::::     t   t                   |
|                                 :::::====::::                   t      |
|                g                   :::::====::::          t            |
|         g                            ::::::===:::T             t       |
|                                         :::::====::::            t     |
|   g                                 g     G:::::====::::    tt         |
|      g                                     g ::::::===::::             |
|    g                g   g                  g    :::::====::::          |
|                 g                                  :::::====::::       |
|                      g      gg            g          ::::::===:::: t   |
|                                           g             :::::====::::  |
|                                             g              :::::====:::|
|                g                                    g        ::::::===:|
|                                       g      g     gg          G:::::==|
|                                                                    ::::|
g goose, t tomato plant; a capital letter is a support vector. '=' the middle of the road, where f = 0; ':' the
road, where f is between -1 and 1.

linear; SMO, 75 pair steps, 3 support vectors, 0 of them with alpha = C
primal 0.246232, dual 0.246209, largest violation 1.4e-05
right on 1.0000 of its samples
the road is 2.8502 m wide
```

## Dados

| Dataset | O que é | Licença | Usado para |
|---|---|---|---|
| `six-stakes`, `four-corners` | inventados: seis e quatro amostras com números redondos | nenhuma | duas máquinas à mão, uma delas com um kernel |
| `village` | inventado: 60 gansos e pés de tomate, ninguém a menos de um metro de uma reta | nenhuma, feito de uma semente | uma estrada sem ninguém em cima |
| `windy` | inventado: 120 deles, cada um movido alguns metros | nenhuma, feito de uma semente | o preço $C$, a corrida dos solucionadores, os problemas da biblioteca |
| `pond` | inventado: 160, os gansos num círculo de 5 m, e 5% do lado errado | nenhuma, feito de uma semente | os kernels |
| `ditches` | inventado: 120 ao longo de duas curvas que entram uma na outra | nenhuma, feito de uma semente | $C$ e $\gamma$ juntos |
| `sourdough` | inventado, do trabalho de classificadores | nenhuma, feito de uma semente | mais uma comparação |
| `breast-cancer` | Breast Cancer Wisconsin (Diagnostic): 569 amostras, 30 medidas de núcleos de células, malignos ou benignos | CC BY 4.0 | a comparação e a validação aninhada |
| `three-or-eight` | os 357 três e oitos do Optical Recognition of Handwritten Digits, como contagens de 8 por 8 | CC BY 4.0 | a comparação, com mais variáveis |

Os datasets da vila estão em metros a partir do poço, e 4.000 amostras novas da mesma receita e de outra semente
julgam cada máquina. Os dois públicos vêm do UCI Machine Learning Repository e fazem parte do pacote do scikit-learn,
então nada é baixado. O carregador do trabalho de classificadores confere o SHA-256 de cada arquivo antes de lê-lo e
recusa outro arquivo. As licenças, as somas e as citações estão na
[lista de datasets](../../../docs/datasets.md#datasets-that-come-with-a-library).

## Resultados

**As mesmas estradas do scikit-learn.** No dia calmo o `SVC`, o nosso solucionador do dual e a nossa descida acham uma
estrada de 2,85 m, com os mesmos três vetores de suporte nos dois que os têm, e dão a mesma resposta para todas as
4.000 amostras novas. Com kernels, em 427 amostras de treino e 142 de teste de `breast-cancer`, padronizadas, $C = 1$
(`run compare`):

| Kernel | Valor, nosso | Valor, `SVC` | Maior diferença de $f$ | Vetores de suporte, nossos e do `SVC` | Acerta nas novas |
|---|---:|---:|---:|---:|---:|
| linear | 15,21982 | 15,21982 | 1,5e−05 | 30, 30 | 0,958 |
| polinomial, grau 2 | 29,17112 | 29,17112 | 3,9e−06 | 55, 55 | 0,965 |
| polinomial, grau 3 | 21,74390 | 21,74390 | 2,7e−06 | 52, 52 | 0,965 |
| RBF | 44,86446 | 44,86446 | 6,1e−07 | 102, 102 | 0,965 |

O valor é o que a máquina minimiza, $`\tfrac12 \lVert w \rVert^2 + C \sum h_i`$ com as perdas hinge $h_i$. Nenhuma
resposta para uma amostra nova é diferente.

**O que nenhuma reta separa.** Na vila com um lago redondo, o acerto em amostras novas com $C = 1$ (`run kernels`): a
máquina linear 0,765, os polinômios de grau 2 e 3 0,911 e 0,925, o RBF 0,924. Com 5% das amostras do lado errado
ninguém consegue mais que 0,95.

**Cinco retas, três problemas.** O `SVC` e o `LinearSVC` do scikit-learn ajustam ambos uma máquina linear, o segundo
de duas maneiras, e cada um minimiza outra coisa. Cada reta da manhã depois do vento, com o seu valor em cada problema
(`run problems`; toda coluna também tem $`\tfrac12 \lVert w \rVert^2`$):

| Modelo | $`C \sum h`$ | $`C \sum h + \tfrac12 b^2`$ | $`C \sum h^2 + \tfrac12 b^2`$ |
|---|---:|---:|---:|
| `LinearSVM` | **14,731** | 17,366 | 29,296 |
| `SVC(kernel="linear")` | **14,730** | 17,360 | 29,287 |
| `LinearSVM(intercept="penalised")` | 15,108 | **16,542** | 22,074 |
| `LinearSVC(loss="hinge")` | 15,108 | **16,542** | 22,074 |
| `LinearSVC()` | 18,561 | 19,012 | **18,456** |

**Os dois solucionadores.** Na manhã depois do vento a descida precisa de 10.000 passos para ter certeza de estar a
0,04% do melhor valor, e cada passo custa um produto com os dados. O SMO precisa de 829 pares para levar a maior
violação das condições a 1e−4, e precisa da matriz do kernel (`run race`).

**Ao lado da regressão logística**, por validação cruzada aninhada nas 427 amostras da parte de desenvolvimento do
[estudo de caso da validação de modelos](../model-validation/README.pt-BR.md#o-estudo-de-caso), com os seus folds
(`run validate`):

| Família | Configurações procuradas | Estimativa | Espalhamento entre os folds externos |
|---|---:|---:|---:|
| máquina de vetores de suporte, linear | 5 | 0,9718 | 0,014 |
| máquina de vetores de suporte, RBF | 12 | 0,9625 | 0,013 |
| regressão logística, daquele estudo | 6 | **0,9766** | 0,008 |

O que os números sustentam: nessas medidas uma estrada curva não é melhor que uma reta, e as diferenças entre as três
têm mais ou menos o tamanho dos espalhamentos. A parte guardada naquele estudo não é lida aqui, porque foi feita para
ser lida uma vez só.

## Conceitos

- **Margem.** Com $f(x) = w^\top x + b$ e as beiras em $f = -1$ e $f = 1$, a estrada tem $`2 / \lVert w \rVert`$ de
  largura. A mais larga tem o menor $w$.
- **Perda hinge.** $h = \max(0, 1 - y f(x))$: o que paga uma amostra na estrada ou do lado errado, ao preço $C$. Ela
  tem uma quina, então a descida segue um subgradiente.
- **Dual.** Um multiplicador $`0 \le \alpha_i \le C`$ por amostra, e $w = \sum_i \alpha_i y_i x_i$. Toda escolha
  permitida dá um valor abaixo do de qualquer reta, então a distância entre os dois diz o quanto a resposta pode estar
  longe da melhor.
- **Vetores de suporte.** As amostras com $\alpha_i > 0$: as das beiras, as da estrada e as do lado errado. Sem as
  outras a máquina seria a mesma.
- **Truque do kernel.** O dual só precisa dos produtos entre amostras. $K(x, z)$ no lugar deles trabalha noutro espaço
  sem ir até lá: $\binom{d + p}{p}$ variáveis no kernel polinomial e infinitas no RBF.
- **SMO.** Dois multiplicadores por vez ao longo de uma parábola cujo pico se conhece: $O(n)$ por passo, nenhum
  programa para problemas quadráticos, e $O(n^2)$ de memória para o kernel.

As deduções, com exemplos, estão em
[Máquinas de vetores de suporte e kernels](../../notes/support-vector-machines.pt-BR.md).

## Testes

`tests/run-tests.sh` roda três checagens: `ruff format --check`, `ruff check` com as regras do `ruff.toml`, e os 62
testes de `tests/` com o unittest, cada um com uma frase que diz o que mostra, em cerca de 40 segundos:

- `test_objective.py`: o subgradiente contra diferenças finitas longe da quina da hinge, e a sua definição em cima
  dela; o melhor intercepto contra todas as quinas; o certificado à mão, e quatro respostas erradas que ele pega; a
  dualidade fraca;
- `test_kernels.py`: cada kernel à mão; o kernel polinomial contra as suas variáveis escritas por extenso; nenhum
  autovalor negativo;
- `test_linear.py`: a estrada à mão; os dois limites da descida em volta do valor verdadeiro em todos os passos; os
  dois tratamentos do intercepto;
- `test_smo.py`: 60 problemas pequenos contra o seu valor exato em frações; o melhor passo ao longo de um par; o dual
  cresce a cada passo e fica dentro dos limites; as condições em nove datasets com quatro kernels e três preços;
  amostras iguais de classes diferentes; a máquina treinada de novo só com os seus vetores de suporte;
- `test_reference.py`: a estrada do `SVC` em dados separáveis; quatro kernels em cinco datasets; os multiplicadores;
  que problema cada classe linear resolve;
- `test_cli.py`: cada comando, as mensagens para pedidos errados, a demonstração, os gráficos e os números da página.

```sh
./run self-study/machine-learning/support-vector-machines test
```

## Limitações

- Só duas classes. Não há um-contra-um nem um-contra-o-resto, nem regressão, nem probabilidades; o
  [trabalho de classificadores](../logistic-and-naive-bayes/README.pt-BR.md) tem a calibração que transformaria $f$
  numa.
- O solucionador do dual guarda a matriz inteira do kernel, então serve para alguns milhares de amostras. Não tem
  encolhimento nem cache, e em NumPy é muito mais lento que a libsvm.
- A descida ganha um algarismo com dez vezes mais passos. O `LinearSVM` para a 0,1% do valor por padrão, e diz em
  `converged_` se chegou lá.
- Com o kernel linear e o maior $C$ em amostras que nenhuma reta separa, o SMO pode precisar de dezenas de milhares de
  passos. A página para em 50.000, e avisa nas três máquinas que não se acomodam.
- A comparação usa a mesma tolerância dos dois lados. Com amostras repetidas os multiplicadores não são únicos, e só
  $f$ e o valor são comparados.
- A página foi vista num navegador só, o Chromium. A sua conferência dos números roda toda vez que ela abre.
- A validação aninhada usa um dataset e um conjunto de folds. Não diz nada sobre qual família é melhor em outros
  lugares.

## Além do pedido

- **Uma página com controles deslizantes**, `build/road.html` por `run page`: a estrada, os vetores de suporte e os
  números para quatro dias, quatro kernels e cada posição de $C$ e $\gamma$. É um arquivo só, que não precisa de rede;
  as máquinas lá dentro foram ajustadas por este programa, e a página calcula $f$ a partir dos vetores de suporte
  delas.
- **O SMO como solucionador do dual**, com duas maneiras de escolher o par: `run race` conta os passos de cada uma.
- **Um certificado em cada resposta**: o gap entre o primal e o dual, e a maior violação das condições. A descida
  também carrega um ponto do dual, então sabe quando parar.
- **Que problema cada classe da biblioteca resolve**, numa tabela: `run problems`.
- **Respostas exatas em frações** para dois problemas pequenos: `run hand`, e `run hand --dataset four-corners`.
- **Validação cruzada aninhada** de duas famílias ao lado da regressão logística: `run validate`.
- **Uma demonstração roteirizada** de oito cenas, cada uma conferida: `demo`.

## Para outros trabalhos

Os modelos têm `fit`, `predict` e `decision_function`, então entram nos pipelines da
[validação de modelos](../model-validation/README.pt-BR.md):

```python
import sys

sys.path.insert(0, "/work/self-study/machine-learning/support-vector-machines")
from svm import KernelSVM, LinearSVM

# X_train, y_train, X_test: arrays, com dois rótulos quaisquer; padronize antes as variáveis
model = KernelSVM(C=1.0, kernel="rbf").fit(X_train, y_train)
model.predict(X_test)
model.support_, model.certificate_.gap
```

`svm.objective.certificate` julga os multiplicadores de qualquer outro solucionador. A
[competição Titanic](../../../machine-learning/titanic-competition/README.pt-BR.md) usa a máquina RBF do scikit-learn
em passageiros, e o
[aprendizado supervisionado](../../../machine-learning/notes/supervised-learning.pt-BR.md#máquinas-de-vetores-de-suporte)
põe a hinge ao lado das outras perdas.

## Referências

- CORTES, C.; VAPNIK, V. Support-vector networks. Machine Learning, 20(3), 273–297, 1995.
- BOSER, B. E.; GUYON, I. M.; VAPNIK, V. N. A training algorithm for optimal margin classifiers. In: Proceedings of
  the Fifth Annual Workshop on Computational Learning Theory. ACM, 144–152, 1992.
- BOYD, S.; VANDENBERGHE, L. Convex Optimization. Cambridge University Press, 2004.
- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009.
- SHALEV-SHWARTZ, S.; SINGER, Y.; SREBRO, N.; COTTER, A. Pegasos: primal estimated sub-gradient solver for SVM.
  Mathematical Programming, 127(1), 3–30, 2011.
- BACH, F. Duality between subgradient and conditional gradient methods. SIAM Journal on Optimization, 25(1), 115–129,
  2015.
- KEERTHI, S. S.; SHEVADE, S. K.; BHATTACHARYYA, C.; MURTHY, K. R. K. Improvements to Platt's SMO algorithm for SVM
  classifier design. Neural Computation, 13(3), 637–649, 2001.
- CHANG, C.-C.; LIN, C.-J. LIBSVM: a library for support vector machines. ACM Transactions on Intelligent Systems and
  Technology, 2(3), 1–27, 2011.
- scikit-learn 1.9.1, os modelos de referência e os datasets públicos.

Onde e quando cada entrada foi conferida está nas
[referências do estudo por conta própria](../../../docs/references/self-study.md).
