[English](README.md) · **Português**

# Monte Carlo via cadeias de Markov do zero

Sorteios de uma posteriori cuja constante ninguém consegue calcular: Metropolis-Hastings de passeio aleatório, amostragem de
Gibbs e Monte Carlo hamiltoniano (HMC), com os traços, a autocorrelação, o tamanho efetivo da amostra e o R-hat que dizem se
dá para acreditar neles. Sir Pounce quebra canecas com uma probabilidade que já se conhece, e assim o primeiro amostrador
pode ser corrigido; depois vêm doze pastéis numa balança, uma prateleira sem forma fechada, um cume estreito, e dois morros
onde as cadeias nunca se encontram.

| | |
|---|---|
| Área | [Estudo por conta própria](../../README.pt-BR.md), estatística bayesiana e processos estocásticos |
| Linguagem e ferramentas | Python 3.12 ou mais novo com NumPy; o [modelo Beta-Binomial](../beta-binomial/README.pt-BR.md) e as [cadeias de Markov](../markov-chains/README.pt-BR.md) deste repositório; SciPy nos testes e matplotlib para os gráficos; resumos do PyMC e do ArviZ, guardados; ruff; unittest |
| Roda em | `python` |

Está escrito em Python com NumPy, como os trabalhos que ele importa. Várias cadeias avançam juntas, uma linha de um array para
cada uma, e um passo custa poucas operações de array.

## O que pede

Um estudo dos dois amostradores clássicos e dos diagnósticos deles, conferido com respostas que se conhecem.

- implementar o Metropolis-Hastings de passeio aleatório com uma proposta de tamanho ajustável, e informar a parte aceita;
- implementar um amostrador de Gibbs para um modelo de condicionais conhecidas, uma normal com média e variância
  desconhecidas;
- implementar traços, autocorrelação, tamanho efetivo da amostra e R-hat sobre várias cadeias;
- amostrar a posteriori Beta-Binomial e compará-la com a forma fechada;
- ajustar os mesmos modelos no PyMC e comparar os resumos das posterioris;
- explicar o balanço detalhado, e por que cada amostrador funciona.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run self-study/bayesian-and-stochastic/mcmc test                              # ruff e os 68 testes
./run self-study/bayesian-and-stochastic/mcmc run models                        # as cinco posterioris, com as respostas exatas
./run self-study/bayesian-and-stochastic/mcmc run sample mugs                   # o Metropolis contra a Beta(17, 13)
./run self-study/bayesian-and-stochastic/mcmc run sample pastel --sampler gibbs # o Gibbs numa média e numa variância
./run self-study/bayesian-and-stochastic/mcmc run sample hills --scale 0.3      # cadeias que nunca se encontram
./run self-study/bayesian-and-stochastic/mcmc run tune mugs                     # o que o tamanho de um passo faz
./run self-study/bayesian-and-stochastic/mcmc run compare ridge                 # três amostradores, sorteios efetivos por cálculo
./run self-study/bayesian-and-stochastic/mcmc run pymc                          # ao lado dos resumos guardados do PyMC
./run self-study/bayesian-and-stochastic/mcmc run explore ridge --sampler hmc   # ver uma cadeia andar, num terminal
./run self-study/bayesian-and-stochastic/mcmc run balance                       # o balanço detalhado em três estados
./run self-study/bayesian-and-stochastic/mcmc run plot                          # cinco gráficos SVG em build/plots
./run self-study/bayesian-and-stochastic/mcmc demo                              # sete cenas, cada uma conferida
./run self-study/bayesian-and-stochastic/mcmc shell                             # um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. `--sampler` aceita `metropolis`, `gibbs` ou `hmc`;
`--chains`, `--draws`, `--warmup` e `--seed` dão o tamanho de uma execução; `--scale` fixa o tamanho dos passos em vez de
ajustá-lo. `--no-color` (antes do comando) ou a variável `NO_COLOR` desliga as cores, e `python -m mcmc --help` lista os
comandos. Num terminal, o `explore` redesenha o mapa no lugar, um sorteio a cada `--delay` segundos.

### Nativamente

| Sistema | Requisitos | Comandos, a partir desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo e `pip install numpy`; `pip install scipy` para os testes das respostas exatas e `matplotlib` para o `plot`; ruff para as checagens de formato e de lint | `python3 -m mcmc sample`, `python3 -m mcmc demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | os mesmos | os mesmos |
| Windows | os mesmos, no PowerShell, ou `uv` | `uv run --no-project --with numpy python -m mcmc demo` e `uv run --no-project --with numpy --with scipy --with matplotlib python -m unittest discover -s tests -v` |

Os testes e todos os comandos deste README rodaram no contêiner (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, matplotlib
3.11.2, ruff 0.17.6). Nada rodou nativamente: a máquina Windows deste trabalho só tem Python pelo `uv`, sem o NumPy.

### Exemplo

13 canecas em 20 passeios, depois de uma priori de 4 em 10 (`run sample mugs`, o fim do relatório):

```text
metropolis, 4 chains of 5,000 draws after 1,000 of warm-up, seed 2026; scale 2.22, 47.1% accepted

   effective draws   R-hat  rank R-hat  lag 1
p            4,784  1.0009      1.0009  0.619
R-hat is below 1.01 and there are 400 effective draws or more.

                       exact  simulated  std. error  apart
mean of p            0.56667    0.56561   0.0012695   0.83
variance of p      0.0079211  0.0077115  0.00015195   1.38
p below its 2.5%       0.025    0.02225   0.0019742   1.39
p below its 97.5%      0.975     0.9732   0.0022273   0.81
All within 4.5 standard errors.
```

Dois morros e passos pequenos, do `run sample hills --scale 0.3`. Cada dígito é uma cadeia, e nenhuma delas atravessa:

```text
Trace of x
    8.018 |   2         42      4   2 44    *     44 42 2 444   *2      4
          |22 4*4**4*42*24*244*4 2**42 24 *2 2*22*2242 242222 4*  *4*224 42 44*242*
          |44*  2  2 24    42  224   42 2* 4   44   2 44 4   *2  4 2 442224*22 424
          |                  2               4
          |
  -0.2491 |
          |
          |             1   1                1   1
          |31***1*  *3* 333  3*133  33 **3* 33 1 3*311***3*3 1 1331*1  13  1* *3**1
          |13   3 ** 1 1 11131 311**11*  1 *  *3*  133   1 113*3113 3**31**  * 1  3
   -8.516 |            3   3                1               3              3
     draw  1                                                                  5,000

   effective draws   R-hat  rank R-hat  lag 1
x                4  6.5368      1.7345  0.795
R-hat is 1.01 or more, or the effective draws are below 400: do not use these draws.
```

## Os modelos

| Modelo | O que é | Resposta exata | Amostradores |
|---|---|---|---|
| `mugs` | a parte dos passeios com uma caneca quebrada: priori $\mathrm{Beta}(4, 6)$, 13 em 20 | $\mathrm{Beta}(17, 13)$, do [modelo Beta-Binomial](../beta-binomial/README.pt-BR.md) | Metropolis, HMC |
| `pastel` | média e variância de doze pesos, com a priori conjugada | t de Student e gama inversa | os três |
| `shelf` | regressão logística das canecas quebradas na distância da borda, dois coeficientes | uma soma sobre $401 \times 401$ pontos | Metropolis, HMC |
| `ridge` | duas normais padrão com correlação 0,95 | a própria normal | os três |
| `hills` | metade $N(-6, 1)$ e metade $N(6, 1)$ | média 0 e variância 37 | Metropolis, HMC |

Os amostradores só recebem o logaritmo da priori vezes a verossimilhança, a menos de uma constante, e o gradiente dele no
caso do HMC.

## Conceitos

- **Metropolis-Hastings.** Proponha $y$ perto de $x$ e aceite com probabilidade
  $`\min\big(1, \frac{p(y)\, q(y, x)}{p(x)\, q(x, y)}\big)`$. A constante de $p$ se cancela, e $p(x) P(x, y)$ é igual nos dois
  sentidos: o balanço detalhado, que torna $p$ estacionária.
- **Amostragem de Gibbs.** Sorteie cada bloco de parâmetros dados os outros. Cada atualização é um passo de
  Metropolis-Hastings que é sempre aceito.
- **Monte Carlo hamiltoniano.** Um empurrão ao acaso e uma trajetória que conserva a energia, seguida pelo leapfrog, fazem uma
  proposta distante que é quase sempre aceita.
- **Ajuste.** A escala muda durante o aquecimento, em direção a 44% de propostas aceitas com um parâmetro e 35% com dois (80%
  no HMC), e depois fica fixa.
- **Tamanho efetivo da amostra.** $n/\tau$, com $\tau = 1 + 2\sum_k \rho_k$ cortada onde a soma de dois vizinhos deixa de ser
  positiva.
- **R-hat.** Quanto todas as cadeias juntas são mais largas que cada uma sozinha, em meias cadeias, com os sorteios e com os
  postos deles.
- **Erro de Monte Carlo.** $\sigma / \sqrt{n/\tau}$, a unidade de toda tolerância daqui.

A explicação completa, com as demonstrações e cada exemplo resolvido à mão, está em
[Monte Carlo via cadeias de Markov](../../notes/markov-chain-monte-carlo.pt-BR.md).

## Resultados

### Três amostradores na mesma posteriori

20.000 sorteios de cada um (`run compare`), com os sorteios efetivos da pior quantidade. Um cálculo é um da densidade, do
gradiente dela ou de uma condicional:

| Modelo | Amostrador | Aceitos | Sorteios efetivos | Sorteios efetivos por 1.000 cálculos |
|---|---|---:|---:|---:|
| `pastel` | Metropolis | 32,6% | 2.268 | 94,2 |
| | Gibbs | 100% | 18.046 | 376,0 |
| | HMC | 82,1% | 8.087 | 30,6 |
| `shelf` | Metropolis | 36,2% | 1.586 | 65,8 |
| | HMC | 80,2% | 7.318 | 27,7 |
| `ridge` | Metropolis | 34,0% | 266 | 11,0 |
| | Gibbs | 100% | 963 | 20,1 |
| | HMC | 85,0% | 51.094 | 193,5 |

Em posterioris fáceis de dois parâmetros um passeio aleatório é barato e basta. No cume, onde os parâmetros são muito
correlacionados, o HMC vale o que custa. Toda trajetória do HMC aqui tem dez saltos, que ninguém ajustou.

### PyMC

Os mesmos quatro modelos, escritos de novo no PyMC 5.28.5 e amostrados com o NUTS, em quatro cadeias de 5.000 sorteios. O PyMC
não está na imagem: o [reference/run_pymc.py](reference/run_pymc.py) rodou uma vez, com os pacotes de
[reference/requirements.txt](reference/requirements.txt) numa pasta temporária, e guardou só os resumos em
[reference/pymc.json](reference/pymc.json). As primeiras linhas dele têm o comando que o repete, que precisa da rede e baixa
cerca de 26 MB. O `run pymc` os põe ao lado de 80.000 sorteios do Metropolis:

| Quantidade | Média exata | Este trabalho | PyMC | Intervalo exato de 95% | Este trabalho | PyMC |
|---|---:|---:|---:|---|---|---|
| `mugs`, $p$ | 0,56667 | 0,56746 | 0,56592 | 0,389 a 0,736 | 0,392 a 0,738 | 0,389 a 0,735 |
| `pastel`, média | 117,23 | 117,21 | 117,23 | 111,4 a 123,0 | 111,4 a 123,0 | 111,4 a 123,0 |
| `pastel`, variância | 111,31 | 110,79 | 110,47 | 54,0 a 225,6 | 54,3 a 220,6 | 53,6 a 221,7 |
| `shelf`, $a$ | -0,6325 | -0,6377 | -0,6376 | -1,603 a 0,240 | -1,610 a 0,219 | -1,615 a 0,224 |
| `shelf`, $b$ | -2,871 | -2,875 | -2,877 | -4,464 a -1,595 | -4,475 a -1,594 | -4,472 a -1,602 |
| `ridge`, $x$ | 0 | 0,0023 | -0,0037 | -1,96 a 1,96 | -1,94 a 1,96 | -2,00 a 2,00 |

Os 28 números comparados (média, desvio padrão e as duas pontas de cada intervalo) ficam a no máximo 1,4 erro padrão da
diferença entre eles.

Os diagnósticos também foram comparados. O ArviZ 0.23.4, que o PyMC usa, recebeu os sorteios de sete execuções deste trabalho,
a dos dois morros entre elas. As duas versões do R-hat concordam até doze casas decimais ou mais, e os tamanhos efetivos, até
0,2%.

## Testes

O `tests/run-tests.sh` roda três checagens: `ruff format --check`, `ruff check` com as regras de `ruff.toml`, e os 68 testes
de `tests/` com o unittest, cada um com o nome do que mostra:

- `test_samplers.py`: todo amostrador em toda posteriori de um morro só, a até 4,5 erros de Monte Carlo da média, da variância
  e do intervalo exatos, com R-hat abaixo de 1,01; os erros contra a dispersão de 300 execuções; a correção de Hastings, com
  ela e sem ela; a parte exata de propostas aceitas para uma normal; o ajuste a partir de escalas 100 vezes menores e maiores;
  a autocorrelação do Gibbs no cume, $\rho^{2k}$; uma pequena rede de variáveis discretas; os gradientes contra diferenças;
- `test_finite.py`: a matriz de transição do Metropolis para 200 alvos e propostas sorteados, e de toda atualização de Gibbs,
  com o alvo como a distribuição estacionária que as [cadeias de Markov](../markov-chains/README.pt-BR.md) acham;
- `test_diagnostics.py`: a autocorrelação contra a definição, tamanhos efetivos contra processos em que são conhecidos, o R-hat
  à mão, e cadeias com uma deriva, uma dispersão diferente ou caudas pesadas;
- `test_exact.py`: as formas fechadas e a quadratura contra o `scipy.stats` e o `scipy.integrate`;
- `test_pymc.py`: a comparação com os resumos guardados do PyMC, e com o ArviZ nos mesmos sorteios;
- `test_note.py`: todos os números dos exemplos resolvidos do texto de conceitos, e as tabelas de resultados deste README, nos
  dois idiomas;
- `test_cli.py`: a interface de ponta a ponta, os relatórios contra `tests/expected/`, as mensagens para valores errados, as
  cores, a demonstração e os gráficos.

```sh
./run self-study/bayesian-and-stochastic/mcmc test
```

## Limitações

- O PyMC não roda nos testes. Os números dele foram calculados uma vez e guardados, então uma mudança do PyMC não seria notada,
  e uma mudança dos modelos tem de ser feita em dois lugares, com uma nova execução do script.
- Os modelos têm um ou dois parâmetros, para que exista uma resposta exata. Nada aqui foi tentado em muitas dimensões.
- O passeio aleatório e o HMC usam uma largura fixa para cada coordenada, escrita com o modelo. Eles não aprendem a
  covariância, como o PyMC faz no aquecimento.
- O HMC tem um número fixo de saltos. O amostrador do PyMC, o NUTS, escolhe esse número a cada passo.
- O amostrador de Gibbs precisa das condicionais escritas à mão, e só `pastel`, `ridge` e as tabelas dos testes as têm.
- Os diagnósticos só veem as cadeias. Se todas tivessem começado no mesmo morro, o R-hat ficaria perto de 1 e estaria errado;
  os começos são três vezes mais largos que a posteriori para tornar isso improvável.
- O tamanho efetivo da amostra é o da média de uma quantidade. As pontas de um intervalo têm um menor, e os relatórios usam os
  erros próprios delas.
- Os testes recalculam sorteios a partir de sementes e os comparam com números guardados. O NumPy não promete os mesmos sorteios
  em toda versão futura; se eles mudarem, é preciso gerar de novo `tests/expected/`, alguns números do texto de conceitos e os
  diagnósticos guardados.

## Além do enunciado

- **O Monte Carlo hamiltoniano** nos mesmos alvos, comparado pelos sorteios efetivos: `run compare`.
- **Uma cadeia que anda no mapa** de uma densidade de dois parâmetros, redesenhada no terminal: `run explore`.
- **O R-hat com postos**, que também vê cadeias de dispersões diferentes e distribuições sem variância.
- **Os amostradores como matrizes** em poucos estados, onde o balanço detalhado se lê numa tabela: `run balance`.
- **A amostragem de Gibbs para variáveis discretas**, pronta para outros trabalhos.
- **O que o tamanho de um passo faz**, numa tabela e num gráfico: `run tune` e `run plot`.
- **Os diagnósticos comparados com o ArviZ** nos mesmos sorteios, além das posterioris com o PyMC.
- **Uma demonstração roteirizada** em sete cenas, cada uma conferida com uma resposta exata: `demo`.

## Para outros trabalhos

A função `gibbs` recebe qualquer lista de atualizações, e a `categorical` sorteia uma variável discreta a partir dos logaritmos
dos pesos dela. É disso que um amostrador para uma rede bayesiana precisa. Com a pasta no caminho (dentro de um contêiner do
`./run`, o repositório está em `/work`):

```python
import sys

import numpy as np

sys.path.insert(0, "/work/self-study/bayesian-and-stochastic/mcmc")
from mcmc.diagnostics import effective_size, rhat
from mcmc.samplers import categorical, gibbs


def update_rain(state, rng):
    """Uma coluna para cada variável, uma linha para cada cadeia: valores novos da coluna 0, dadas as outras."""
    log_weights = log_weights_of_rain(state)  # uma coluna para cada valor da chuva
    state[:, 0] = categorical(log_weights, rng)


run = gibbs(
    [update_rain, update_window],
    start,
    draws=20_000,
    rng=np.random.default_rng(1),
    warmup=500,
)
run.draws[..., 0].mean(), rhat(run.draws[..., 0]), effective_size(run.draws[..., 0])
```

Uma variável observada fica fixa quando a atualização dela não está na lista. O teste
`test_discrete_variables_of_a_small_network` faz isso com a chuva, uma janela e um gato molhado. As
[redes bayesianas](../../../artificial-intelligence/bayesian-networks/README.pt-BR.md) usam o `gibbs`, o `categorical` e os
diagnósticos, em redes de qualquer forma, e mostram uma em que a amostragem de Gibbs nunca sai do lugar.

## Referências

- METROPOLIS, N. et al. Equation of State Calculations by Fast Computing Machines. The Journal of Chemical Physics, 21(6),
  1087–1092, 1953.
- HASTINGS, W. K. Monte Carlo sampling methods using Markov chains and their applications. Biometrika, 57(1), 97–109, 1970.
- GEMAN, S.; GEMAN, D. Stochastic Relaxation, Gibbs Distributions, and the Bayesian Restoration of Images. IEEE
  Transactions on Pattern Analysis and Machine Intelligence, PAMI-6(6), 721–741, 1984.
- GELFAND, A. E.; SMITH, A. F. M. Sampling-Based Approaches to Calculating Marginal Densities. Journal of the American
  Statistical Association, 85(410), 398–409, 1990.
- DUANE, S. et al. Hybrid Monte Carlo. Physics Letters B, 195(2), 216–222, 1987.
- GELMAN, A.; RUBIN, D. B. Inference from Iterative Simulation Using Multiple Sequences. Statistical Science, 7(4), 457–472,
  1992.
- GEYER, C. J. Practical Markov Chain Monte Carlo. Statistical Science, 7(4), 473–483, 1992.
- ROBERTS, G. O.; GELMAN, A.; GILKS, W. R. Weak convergence and optimal scaling of random walk Metropolis algorithms. The
  Annals of Applied Probability, 7(1), 110–120, 1997.
- VEHTARI, A. et al. Rank-Normalization, Folding, and Localization: An Improved $\hat R$ for Assessing Convergence of MCMC.
  Bayesian Analysis, 16(2), 667–718, 2021.
- ABRIL-PLA, O. et al. PyMC: a modern, and comprehensive probabilistic programming framework in Python. PeerJ Computer
  Science, 9, e1516, 2023.
- GELMAN, A. et al. Bayesian Data Analysis. 3. ed. CRC Press, 2013.

Onde e quando cada entrada foi conferida está nas [referências de estudo por conta própria](../../../docs/references/self-study.md).
