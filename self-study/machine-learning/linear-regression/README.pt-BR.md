[English](README.md) · **Português**

# Regressão linear de três maneiras

Regressão linear escrita do zero com o NumPy e resolvida de três maneiras: pela equação normal, com as
rotinas de Cholesky e QR da [álgebra linear](../../../mathematics-for-computing/linear-algebra/README.pt-BR.md)
deste repositório; pela descida do gradiente, em lote, em mini-lotes e linha a linha, com um cronograma da
taxa de aprendizado; e, para o Lasso, pela descida por coordenadas. O Ridge é resolvido em forma fechada e
por descida. Cada método é posto ao lado do scikit-learn em dois conjuntos de dados inventados e no Airfoil
Self-Noise, um público, e os gráficos mostram a perda, os caminhos de regularização e o que a escala das
variáveis faz com a convergência.

| | |
|---|---|
| Área | [Estudo por conta própria](../../README.pt-BR.md), [aprendizado de máquina clássico](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo com NumPy; a [álgebra linear](../../../mathematics-for-computing/linear-algebra/README.pt-BR.md) deste repositório para as fatorações e os autovalores; scikit-learn como referência; matplotlib para os gráficos; ruff; unittest |
| Roda em | `python` |

Python com NumPy deixa cada atualização numa linha de código de arrays, e o scikit-learn, que minimiza os
mesmos objetivos, é a referência com que os testes comparam. Este trabalho é o primeiro da trilha de
aprendizado de máquina; o seguinte, [regressão logística e Naive Bayes](../logistic-and-naive-bayes/README.pt-BR.md),
passa da regressão à classificação com a mesma descida do gradiente.

## O que pede

Um estudo da reta de mínimos quadrados e das suas versões penalizadas, alcançadas pela forma fechada e por
iteração, e conferidas com uma biblioteca de referência.

- resolver os mínimos quadrados pela equação normal, com as rotinas de álgebra linear deste repositório;
- resolvê-los pela descida do gradiente em lote e estocástica, com um cronograma da taxa de aprendizado, e
  desenhar a perda;
- resolver o Ridge em forma fechada e pela descida do gradiente, e o Lasso pela descida por coordenadas;
- comparar os coeficientes e os erros com o scikit-learn em dados sintéticos e num conjunto público cuja
  licença foi conferida, baixado por um script que confere um checksum;
- desenhar os caminhos de regularização do Ridge e do Lasso;
- derivar cada solução em LaTeX;
- conferir o gradiente com diferenças finitas.

## Como rodar

### Num contêiner

A partir da raiz do repositório (veja o [guia de execução](../../../docs/running.md) para a primeira
configuração). O conjunto público é baixado uma vez, para `data/`, que o Git ignora:

```sh
uv run tools/fetch_dataset.py airfoil-self-noise                         # 60 KB do repositório da UCI, com checksum conferido
./run self-study/machine-learning/linear-regression test                 # ruff e os 63 testes
./run self-study/machine-learning/linear-regression run datasets         # os três conjuntos de dados
./run self-study/machine-learning/linear-regression run compare --dataset airfoil   # cada método contra o scikit-learn
./run self-study/machine-learning/linear-regression run descent          # J - J* época a época, três tamanhos de lote
./run self-study/machine-learning/linear-regression run path --kind lasso   # o caminho do Lasso da feira de abóboras
./run self-study/machine-learning/linear-regression run scaling          # variáveis brutas, mín-máx e padronizadas
./run self-study/machine-learning/linear-regression run timing           # o tempo de cada tamanho de lote
./run self-study/machine-learning/linear-regression run plot             # sete gráficos SVG em build/plots
./run self-study/machine-learning/linear-regression demo                 # sete cenas, cada uma conferida
./run self-study/machine-learning/linear-regression shell                # um shell na imagem python
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. `--seed` muda a divisão, `--ridge-alpha` e
`--lasso-alpha` as penalidades do `compare`, e o `descent` aceita `--batch`, `--schedule` (`constant`,
`inverse` ou `exponential`), `--eta0`, `--decay` e `--epochs`. `--no-color` (antes do comando) ou a variável
`NO_COLOR` desliga as cores, e `python -m regression --help` lista as opções. Sem o arquivo baixado, tudo
funciona com os dados inventados; os comandos sobre o `airfoil` dizem como baixá-lo, os testes sobre ele são
pulados, e a demo pula a cena dele.

### Nativamente

O trabalho importa `linear_algebra` de `mathematics-for-computing/linear-algebra`, então essa pasta vai no
`PYTHONPATH`; o `work.toml` faz o mesmo no contêiner.

| Sistema | Requisitos | Comandos, a partir desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo; `pip install numpy scikit-learn matplotlib`; ruff para as conferências de formato e lint | `export PYTHONPATH=../../../mathematics-for-computing/linear-algebra`, depois `python3 -m regression compare`, `python3 -m regression demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | os mesmos | os mesmos |
| Windows | os mesmos, no PowerShell | `$env:PYTHONPATH = "..\..\..\mathematics-for-computing\linear-algebra"`, depois `python -m regression compare`, `python -m regression demo`, `python -m unittest discover -s tests -v` |

O teste inteiro rodou no contêiner (Python 3.14.10, NumPy 2.5.5, scikit-learn 1.9.1, matplotlib 3.11.2, o
ruff da imagem). Nada rodou nativamente no Linux, no macOS nem no Windows: o Python da máquina Windows não
tem nenhuma dessas bibliotecas.

### Exemplo

```text
$ ./run self-study/machine-learning/linear-regression run compare --dataset airfoil
airfoil: 1127 training and 376 test rows (seed 2026), standardised; ridge alpha 10, lasso alpha 1
solver                        reference           coef gap  test RMSE   sklearn      R2  updates       ms
normal equation, Cholesky     LinearRegression     3.0e-15     4.7615    4.7615  0.5178        -      0.4
normal equation, QR           LinearRegression     2.2e-15     4.7615    4.7615  0.5178        -    292.7
batch gradient descent        LinearRegression     1.1e-10     4.7615    4.7615  0.5178      257    108.0
mini-batch descent, 32        LinearRegression     5.3e-03     4.7626    4.7615  0.5175    10800    494.7
stochastic descent            LinearRegression     2.7e-03     4.7623    4.7615  0.5176   112700   3469.5
ridge, Cholesky               Ridge                1.1e-16     4.7614    4.7614  0.5178        -      0.4
ridge, QR of [X; sqrt(a) I]   Ridge                3.0e-15     4.7614    4.7614  0.5178        -    130.8
ridge, gradient descent       Ridge                1.0e-10     4.7614    4.7614  0.5178      245     24.5
lasso, coordinate descent     Lasso                1.5e-12     5.4567    5.4567  0.3666       12      1.1

coef gap: max |w - w_sklearn| / max |w_sklearn|. Green when within the tolerance of its kind:
1e-8 for a closed form and coordinate descent, 1e-6 for batch descent, 1e-2 for the stochastic ones
(100 epochs with one row, 300 with 32, inverse-time schedule and Polyak-Ruppert averaging).
Lasso set 1 of 5 coefficients to exactly 0.
```

As formas fechadas concordam com o scikit-learn até o arredondamento, a descida em lote até $10^{-10}$ e a
descida por coordenadas até $10^{-12}$; os métodos estocásticos param a poucos milésimos, e o erro de teste
deles difere na quarta casa. Os tempos da última coluna mudam de uma execução para outra. As linhas de QR são
lentas porque o QR do trabalho de álgebra linear monta a matriz $Q$ inteira, $n \times n$, antes de ficar
com as primeiras colunas.

A demo conta uma história com dados inventados antes de chegar aos reais: o carrinho Gelato Galactico quer
saber quantas casquinhas vai vender na praia de Vila Sossego, e se as gaivotas na areia importam; a feira de
abóboras de Vila Sossego mede doze coisas de cada abóbora, das quais quatro são fatos e oito são folclore
(músicas cantadas para ela, gnomos no canteiro, luas cheias vistas), e o Lasso descobre quais.

## Dados

| Conjunto | O que é | Licença |
|---|---|---|
| `ice-cream` | inventado: 200 dias do carrinho Gelato Galactico; temperatura, horas de sol, preço da casquinha, distância da água e gaivotas na areia contra as casquinhas vendidas | nenhuma, feito a partir de uma semente |
| `pumpkin-fair` | inventado: 120 abóboras e doze medidas, quatro das quais definem o peso; a água e a chuva são correlacionadas | nenhuma, feito a partir de uma semente |
| `airfoil` | Airfoil Self-Noise: 1503 medidas em túnel de vento de seções de pás; frequência, ângulo de ataque, comprimento da corda, velocidade do escoamento livre e espessura de deslocamento do lado de sucção contra o nível de pressão sonora escalado, em dB | CC BY 4.0 |

O Airfoil Self-Noise vem do UCI Machine Learning Repository. Ele está registrado no `datasets.toml` como
`airfoil-self-noise`, e o `tools/fetch_dataset.py` baixa o zip da página da UCI e confere o SHA-256 dele; o
`regression/data.py` confere de novo o zip e o arquivo de dados dentro dele antes de ler. A licença e a
citação estão na [lista de conjuntos de dados](../../../docs/datasets.md). Os conjuntos inventados têm
coeficientes conhecidos, então os testes podem dizer quais variáveis o Lasso deve manter.

## Conceitos

- **Mínimos quadrados.** $\min \lVert Xw + b\mathbf 1 - y\rVert^2$. A centralização dá
  $b = \bar y - \bar x^\top w$, e $w$ resolve as equações normais $X_c^\top X_c w = X_c^\top y_c$: pelo
  Cholesky, $X_c^\top X_c = LL^\top$, ou pelo QR, $X_c = QR$ e $Rw = Q^\top y_c$, que mantém $\kappa(X)$ em vez
  de $\kappa(X)^2$.
- **Ridge.** $\min \lVert Xw + b\mathbf 1 - y\rVert^2 + \alpha\lVert w\rVert^2$, resolvido por
  $(X_c^\top X_c + \alpha I)w = X_c^\top y_c$ ou como os mínimos quadrados de $`[X_c; \sqrt\alpha\, I]\,w \approx [y_c; 0]`$.
- **Descida do gradiente.** Sobre $J = \frac{1}{2n}\lVert r\rVert^2 + \frac{\alpha}{2n}\lVert w\rVert^2$, com
  $\nabla_w J = \frac1n X^\top r + \frac{\alpha}{n}w$ e $\partial J/\partial b = \bar r$. O passo $1/L$, com $L$ o
  maior autovalor da hessiana pelo método das potências, nunca aumenta $J$; o erro encolhe cerca de
  $1 - 1/\kappa$ por passo.
- **Mini-lotes e cronogramas.** Um lote de $m$ linhas dá um gradiente não enviesado e ruidoso. A taxa
  $\eta_0/(1 + t/\tau)$ atende às condições de Robbins e Monro, e a média dos iterados (Polyak e Juditsky)
  tira a maior parte do ruído que sobra.
- **Lasso.** $\min \frac{1}{2n}\lVert y_c - X_c w\rVert^2 + \alpha\lVert w\rVert_1$, pela descida por
  coordenadas com o limiar suave $w_j = S(\rho_j, \alpha)/z_j$, parada pelo gap de dualidade. Todo coeficiente é
  zero a partir de $\alpha_{\max} = \lVert X_c^\top y_c\rVert_\infty / n$.
- **Caminhos.** O Ridge encolhe todos os coeficientes suavemente; o Lasso deixa as variáveis entrarem uma a
  uma conforme $\alpha$ cai.

A explicação completa, com as derivações e exemplos resolvidos à mão, está em
[Regressão linear de três maneiras](../../notes/linear-regression.pt-BR.md).

## Testes

O `tests/run-tests.sh` roda três conferências: `ruff format --check`, `ruff check` com as regras do
`ruff.toml`, e os 63 testes de `tests/` com unittest, cada um com o nome do que mostra:

- `test_closed_form.py`: uma reta por três pontos e um ajuste de quatro pontos resolvidos à mão; o resíduo
  ortogonal a cada coluna; o QR sobrevivendo a duas colunas que diferem em $10^{-9}$ onde o Cholesky quebra;
  o Ridge de uma variável à mão, os dois métodos do Ridge concordando, o intercepto sem penalidade, o caminho
  encolhendo;
- `test_descent.py`: o gradiente contra diferenças centrais, simples, com Ridge e num mini-lote; a perda à
  mão; a média dos gradientes de mini-lote igual ao gradiente completo; $L$ contra os autovalores do NumPy; os
  cronogramas; a perda nunca subindo com passo $1/L$, um passo de $2{,}5/L$ divergindo; a descida em lote
  chegando à equação normal; a descida estocástica com média chegando perto; a semente fixando a execução;
- `test_lasso.py`: o limiar suave; uma variável à mão; $\alpha_{\max}$; as condições de otimalidade; o gap de
  dualidade; nenhum movimento pequeno baixando o objetivo; colunas ortogonais dando o limiar suave dos mínimos
  quadrados; inícios aquecidos iguais a execuções do zero;
- `test_reference.py`: a comparação com o scikit-learn em problemas aleatórios de vários formatos e sementes
  (`LinearRegression`, `Ridge` com três penalidades e os dois métodos, `Lasso` com os mesmos zeros,
  `lasso_path`, descida em dados padronizados), e as linhas do `compare` nos três conjuntos;
- `test_cli.py`: os conjuntos, a divisão e os escalonadores, as mensagens para um arquivo do airfoil ausente
  ou diferente, cada comando de ponta a ponta, as mensagens para pedidos errados, os gráficos e a demo.

```sh
./run self-study/machine-learning/linear-regression test
```

## Limitações

- A descida estocástica é um laço em Python com uma chamada ao NumPy por atualização: 100 épocas sobre as
  1127 linhas de treino do `airfoil` levam cerca de 3 segundos, e o teste inteiro cerca de 35 segundos no
  contêiner.
- Os métodos estocásticos concordam com o scikit-learn até cerca de $10^{-3}$ do maior coeficiente, não até
  o arredondamento; os testes aceitam $10^{-2}$.
- O caminho por QR passa pelo trabalho de álgebra linear, que forma o $Q$ inteiro; é exato mas lento para
  milhares de linhas.
- Um alvo por vez, sem pesos de amostra, sem Elastic Net e sem validação cruzada: cada resultado vem de uma
  divisão, escolhida por `--seed`, e as penalidades são dadas, não ajustadas.
- O Lasso é resolvido só pela descida por coordenadas; o Ridge e os mínimos quadrados não são resolvidos por
  ela.
- Os tempos do `timing` vêm de uma execução cada e mudam com a máquina.
- Os gráficos são arquivos, não uma visão interativa.

## Além do pedido

- **Escala das variáveis e convergência**, com o número de condição da hessiana em três escalas achado pelo
  método das potências e pela iteração inversa do trabalho de álgebra linear: `run scaling` e
  `scaling-airfoil.svg`.
- **Descida em mini-lotes com comparação de tempo** dos lotes de 1, 8, 32, 128 e todas as linhas: `run timing`.
- **Média de Polyak-Ruppert** para os métodos estocásticos, e três cronogramas da taxa de aprendizado.
- **Ridge de duas maneiras em forma fechada**, pelo Cholesky e pelo QR do sistema aumentado.
- **O gap de dualidade** como teste de parada do Lasso, e caminhos do Lasso com inícios aquecidos.
- **Uma demo roteirizada** de sete cenas, cada uma conferida: `demo`.

## Para outros trabalhos

Os métodos não dependem da interface. Outro trabalho deste repositório pode pôr esta pasta e a álgebra linear
no seu caminho; dentro de um contêiner do `./run`, o repositório está em `/work`:

```python
import sys

sys.path[:0] = [
    "/work/self-study/machine-learning/linear-regression",
    "/work/mathematics-for-computing/linear-algebra",
]
from regression import descend, lasso, normal_equation, ridge

model = normal_equation(X, y, "qr")  # ou ridge(X, y, alpha), lasso(X, y, alpha).model
model.coef_, model.intercept_, model.predict(X_new)
```

A [validação de modelos](../model-validation/README.pt-BR.md) ajusta os seus polinômios assim, e mostra o viés e a
variância dos mínimos quadrados e da Ridge. O trabalho de
[séries temporais](../time-series/README.pt-BR.md) prevê com uma reta sobre valores passados.

## Referências

- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009.
- BISHOP, C. M. Pattern Recognition and Machine Learning. Springer, 2006.
- MURPHY, K. P. Machine Learning: A Probabilistic Perspective. MIT Press, 2012.
- BOYD, S.; VANDENBERGHE, L. Convex Optimization. Cambridge University Press, 2004.
- HOERL, A. E.; KENNARD, R. W. Ridge regression: biased estimation for nonorthogonal problems.
  Technometrics, 12(1), 55–67, 1970.
- TIBSHIRANI, R. Regression shrinkage and selection via the lasso. Journal of the Royal Statistical Society,
  Series B, 58(1), 267–288, 1996.
- FRIEDMAN, J.; HASTIE, T.; TIBSHIRANI, R. Regularization paths for generalized linear models via coordinate
  descent. Journal of Statistical Software, 33(1), 2010.
- ROBBINS, H.; MONRO, S. A stochastic approximation method. The Annals of Mathematical Statistics, 22(3),
  400–407, 1951.
- POLYAK, B. T.; JUDITSKY, A. B. Acceleration of stochastic approximation by averaging. SIAM Journal on
  Control and Optimization, 30(4), 838–855, 1992.
- scikit-learn 1.9.1, os modelos de referência.

Onde e quando cada entrada foi conferida está nas [referências de estudo por conta própria](../../../docs/references/self-study.md).
