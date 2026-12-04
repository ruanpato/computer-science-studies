[English](README.md) · **Português**

# Da binomial ao modelo Beta-Binomial

O modelo binomial da [calculadora binomial](../../../probability-and-statistics/binomial-distribution/README.pt-BR.md)
com $p$ desconhecido: uma priori Beta sobre $p$, atualizada por $x$ sucessos em $n$ tentativas numa
posteriori Beta, com os intervalos de credibilidade dela ao lado dos intervalos de confiança de Wald, Wilson
e Clopper-Pearson, a cobertura de cada intervalo para amostras pequenas e a distribuição preditiva a
posteriori de tentativas futuras.

| | |
|---|---|
| Área | [Estudo por conta própria](../../README.pt-BR.md), estatística bayesiana e processos estocásticos |
| Linguagem e ferramentas | Python 3.12 ou mais novo com a biblioteca padrão; NumPy, SciPy e matplotlib para os testes de referência e os gráficos; ruff; unittest |
| Roda em | `python` |

O modelo é Python só com a biblioteca padrão, para que cada fórmula fique visível no código, e o SciPy serve
só de referência com que os testes o comparam.

## O que pede

Um estudo da atualização bayesiana de uma proporção binomial, comparada com intervalos frequentistas.

- deduzir a atualização conjugada de uma priori Beta por dados binomiais, em LaTeX;
- calcular a posteriori para uma priori Beta, dados os sucessos e as tentativas;
- calcular intervalos de credibilidade de caudas iguais e de maior densidade;
- calcular intervalos de confiança de Wald, Wilson e Clopper-Pearson para os mesmos dados;
- desenhar a priori, a verossimilhança e a posteriori, e os intervalos lado a lado;
- comparar a cobertura dos intervalos por simulação para amostras pequenas;
- dar a distribuição preditiva a posteriori de tentativas futuras;
- conferir a posteriori e os intervalos com formas fechadas e com o SciPy, com uma simulação reprodutível a
  partir de uma semente.

## Como rodar

### Em contêiner

Da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run self-study/bayesian-and-stochastic/beta-binomial test                                            # ruff e os 42 testes
./run self-study/bayesian-and-stochastic/beta-binomial run update --prior 4 6 -x 13 -n 20 --future 5   # posteriori, intervalos, preditiva
./run self-study/bayesian-and-stochastic/beta-binomial run coverage -n 10 --seed 2026                  # cobertura para n = 10
./run self-study/bayesian-and-stochastic/beta-binomial run plot --prior 4 6 -x 13 -n 20                # três gráficos SVG em build/plots
./run self-study/bayesian-and-stochastic/beta-binomial demo                                            # cinco cenas, cada uma conferida
./run self-study/bayesian-and-stochastic/beta-binomial shell                                           # um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. `--level 0.9` muda o nível dos
intervalos, `--no-color` (antes do comando) ou a variável `NO_COLOR` desliga as cores, e
`python -m beta_binomial --help` lista as opções.

### Nativamente

| Sistema | Requisitos | Comandos, desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo; `pip install numpy scipy matplotlib` para os testes de referência e o `plot`; ruff para as conferências de formato e lint | `python3 -m beta_binomial update --prior 4 6 -x 13 -n 20`, `python3 -m beta_binomial demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | o mesmo | o mesmo |
| Windows | o mesmo, no PowerShell | `uv run --no-project python -m beta_binomial ...` e `uv run --no-project python -m unittest discover -s tests -v` |

O teste completo rodou no contêiner (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, matplotlib 3.11.2, ruff
0.17.6). No Windows, com Python 3.12.15 e sem NumPy, SciPy nem matplotlib, `update`, `coverage` e `demo`
rodaram e imprimiram os mesmos números, e os testes de `test_special`, `test_beta`, `test_intervals` e
`test_coverage` passaram; o `plot` avisa que precisa do matplotlib. Nada rodou no Linux nem no macOS fora do
contêiner.

### Exemplo

```text
$ ./run self-study/bayesian-and-stochastic/beta-binomial run update --prior 4 6 -x 13 -n 20 --future 5
Prior      Beta(4, 6)          mean 0.400000
Data       13 successes in 20 trials
Posterior  Beta(17, 13)        mean 0.566667  mode 0.571429  sd 0.089001

Interval (95%)                  lower      upper      width
equal-tailed credible        0.389363   0.735545   0.346182
highest-density credible     0.392475   0.738453   0.345978
Wald confidence              0.440963   0.859037   0.418075
Wilson confidence            0.432854   0.818808   0.385954
Clopper-Pearson confidence   0.407811   0.846091   0.438279

Successes in the next 5 trials (posterior predictive, Beta-Binomial)
mean 2.8333, variance 1.3862
0  0.022239 ##
1  0.111193 ###########
2  0.250183 ########################
3  0.316899 ##############################
4  0.226356 #####################
5  0.073130 #######
```

Achava-se que Sir Pounce, o gato do escritório, quebrava uma caneca em 4 de 10 passagens, a priori
$\mathrm{Beta}(4, 6)$, e ele quebrou 13 em 20. O demo passa esta cena e mais quatro: uma goleira que não
defende nenhum de cinco pênaltis, um galo que cantou em 30 manhãs seguidas, as próximas 10 passagens do gato e
a cobertura de cada intervalo para $n = 10$.

## Conceitos

- **Atualização conjugada.** Uma priori $\mathrm{Beta}(a, b)$ e $x$ sucessos em $n$ tentativas dão a
  posteriori $\mathrm{Beta}(a + x, b + n - x)$; a priori vale como $a + b$ tentativas imaginadas.
- **Intervalos de credibilidade.** O de caudas iguais corta $\alpha/2$ de cada cauda; o de maior densidade é
  o mais curto com massa $1 - \alpha$, achado por busca pela seção áurea sobre a cauda inferior.
- **Intervalos de confiança.** Wald inverte a aproximação normal em $\hat p$, Wilson em $p$, e
  Clopper-Pearson as caudas exatas da binomial, cujas pontas são quantis da Beta.
- **Cobertura.** Para $n$ tentativas, a cobertura em $p$ é uma soma exata sobre os $n + 1$ resultados; a
  simulação a estima a partir de uma semente, com erro padrão $\sqrt{C(1 - C)/D}$. O trabalho de
  [simulação de Monte Carlo](../../../probability-and-statistics/monte-carlo/README.pt-BR.md) faz o mesmo para
  médias e para testes.
- **Preditiva a posteriori.** As próximas $m$ tentativas seguem uma distribuição Beta-Binomial,
  $\binom{m}{k} B(a' + k, b' + m - k)/B(a', b')$.
- **A função Beta do zero.** O `special.py` calcula $I_x(a, b)$ pela fração contínua dela com o método de
  Lentz modificado, e a inversa por bisseção.

A explicação completa, com a dedução em LaTeX e estes exemplos resolvidos, está em
[atualização bayesiana de uma proporção](../../notes/bayesian-updating.pt-BR.md).

## Testes

O `tests/run-tests.sh` roda três conferências: `ruff format --check`, `ruff check` com as regras do
`ruff.toml`, e os 42 testes de `tests/` com unittest, cada um com o nome do que mostra:

- `test_special.py`: $I_x(a, b)$ para $a, b$ inteiros contra a cauda binomial em frações exatas, para
  $a = b = 1/2$ contra a lei do arco-seno, a simetria dela, a inversa até o último double, e a verossimilhança
  binomial contra os 13 [casos comuns](../../../probability-and-statistics/binomial-distribution/README.pt-BR.md#casos-comuns)
  das calculadoras em C, Fortran e web;
- `test_beta.py`: a atualização, a média, a variância e a moda, a densidade integrada pela regra de Simpson,
  a forma fechada da $\mathrm{Beta}(1, b)$, a preditiva (uniforme para uma priori uniforme, a regra de
  Laplace, a média e a variância dela) e a evidência $1/(n + 1)$ de uma priori uniforme;
- `test_intervals.py`: cada intervalo conferido pela sua definição, como a massa do intervalo de maior
  densidade com a mesma densidade nas pontas, as pontas de Wilson resolvendo a equação do escore e as de
  Clopper-Pearson deixando 0,025 em cada cauda da binomial;
- `test_coverage.py`: Clopper-Pearson nunca abaixo do seu nível, Wald muito abaixo perto das pontas, a mesma
  semente dando a mesma simulação, e a simulação a menos de 4,5 erros padrão da cobertura exata;
- `test_reference.py`: a comparação com o SciPy nos mesmos dados, `stats.beta.cdf`, `ppf` e `interval`,
  `stats.binom.pmf`, `stats.betabinom.pmf`, `stats.binomtest(...).proportion_ci` com `exact` e `wilson`, e o
  intervalo de maior densidade contra uma minimização com `optimize.minimize_scalar`;
- `test_cli.py`: a interface de ponta a ponta, o relatório e a tabela de cobertura contra `tests/expected/`,
  as mensagens para valores errados, o demo, os três gráficos e a saída só em ASCII.

```sh
./run self-study/bayesian-and-stochastic/beta-binomial test
```

## Limitações

- Uma proporção só (o [teste A/B bayesiano](../ab-testing/README.pt-BR.md) compara duas): sem modelo
  hierárquico, sem priori que não seja a Beta e sem modelo sem posteriori em forma fechada. O [Monte Carlo via cadeias de Markov](../mcmc/README.pt-BR.md) começa por esta mesma
  posteriori e segue para uma sem forma fechada. Cortado em 200 valores da taxa, o modelo também é uma
  [rede bayesiana](../../../artificial-intelligence/bayesian-networks/README.pt-BR.md), que encontra a mesma média.
- O intervalo de maior densidade é recusado para uma priori ou posteriori em U, $a, b < 1$, cujo conjunto mais
  denso são dois pedaços.
- A inversa de $I_x(a, b)$ sai por bisseção, algumas centenas de cálculos da fração contínua, o que é lento
  perto do SciPy: a tabela de cobertura para $n = 200$ levou 1,6 s nativamente no Windows.
- O intervalo de Wald não é cortado em $[0, 1]$, para mostrar o comportamento dele como é.
- A simulação da cobertura usa `random.Random(seed).binomialvariate`; a mesma semente dá os mesmos sorteios nas
  versões do Python testadas, 3.12 e 3.14, mas o Python não promete isso entre versões.
- Os gráficos são arquivos, não uma visão interativa, e a calculadora web ainda não tem a atualização.

## Além do enunciado

- **Cobertura exata ao lado da simulação**, pela soma sobre os $n + 1$ resultados, para que a própria
  simulação seja conferida: `./run ... run coverage -n 20`.
- **Dois intervalos bayesianos no estudo de cobertura**, o da priori uniforme e o da priori de Jeffreys,
  lidos como regras frequentistas.
- **A evidência** $P(x)$ de uma priori, em `beta.log_marginal_likelihood`.
- **Um demo roteirizado**, cada cena conferida com uma forma fechada: `./run ... demo`.
- **A verossimilhança conferida com os casos comuns** da calculadora binomial em C, Fortran e TypeScript.

## Referências

- GELMAN, A. et al. Bayesian Data Analysis. 3. ed. CRC Press, 2013.
- BROWN, L. D.; CAI, T. T.; DASGUPTA, A. Interval Estimation for a Binomial Proportion. Statistical Science,
  16(2), 101–133, 2001.
- WILSON, E. B. Probable Inference, the Law of Succession, and Statistical Inference. Journal of the
  American Statistical Association, 22(158), 209–212, 1927.
- CLOPPER, C. J.; PEARSON, E. S. The Use of Confidence or Fiducial Limits Illustrated in the Case of the
  Binomial. Biometrika, 26(4), 404–413, 1934.
- NIST Digital Library of Mathematical Functions, §8.17; SciPy 1.18, `scipy.stats`.

Onde e quando cada entrada foi conferida está nas
[referências de estudo por conta própria](../../../docs/references/self-study.md).
