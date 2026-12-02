[English](README.md) · **Português**

# Cadeias de Markov e passeios aleatórios

Cadeias de Markov finitas, PageRank, a ruína do jogador, passeios aleatórios numa malha e processos de Poisson, cada um
simulado ao lado do seu resultado exato. O gato do escritório cochila conforme uma distribuição estacionária, um elevador
nunca se acomoda, um formulário se perde na prefeitura, o Capitão Quindim aposta as últimas moedas, e capivaras atravessam
a Avenida Central em instantes ao acaso.

| | |
|---|---|
| Área | [Estudo por conta própria](../../README.pt-BR.md), estatística bayesiana e processos estocásticos |
| Linguagem e ferramentas | Python 3.12 ou mais novo com NumPy; os [modelos de recuperação](../../../information-retrieval/retrieval-models/README.pt-BR.md) deste repositório para a busca; SciPy como referência dos testes e matplotlib para os gráficos; ruff; unittest |
| Roda em | `python` |

Está escrito em Python com NumPy, como os [modelos ocultos de Markov](../hidden-markov-models/README.pt-BR.md) ao lado: um
passo de uma cadeia é um vetor vezes uma matriz.

## O que pede

Um estudo de cadeias de Markov em código, em que toda simulação tem um resultado analítico com que concordar.

- representar cadeias finitas e simular trajetórias a partir de uma semente;
- achar a distribuição estacionária por um sistema linear e pelo método da potência, e compará-la com as frequências de
  uma execução longa;
- implementar o PageRank com um fator de amortecimento num pequeno grafo de links, e compará-lo com uma referência;
- simular a ruína do jogador, e comparar a probabilidade de ruína e a duração com as fórmulas;
- simular um processo de Poisson, e conferir os intervalos e as contagens com a teoria;
- explicar cada tema com fórmulas e diagramas de transição.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run self-study/bayesian-and-stochastic/markov-chains test                          # ruff e os 84 testes
./run self-study/bayesian-and-stochastic/markov-chains run chains                    # as quatro cadeias e as suas classes
./run self-study/bayesian-and-stochastic/markov-chains run stationary cat            # resolve, itera, simula
./run self-study/bayesian-and-stochastic/markov-chains run pagerank brejo            # o PageRank e um surfista
./run self-study/bayesian-and-stochastic/markov-chains run search capivaras no lago  # o BM25 com os links somados
./run self-study/bayesian-and-stochastic/markov-chains run ruin --start 8 --goal 20 --p 0.47
./run self-study/bayesian-and-stochastic/markov-chains run absorb paperwork          # onde um formulário termina, e quando
./run self-study/bayesian-and-stochastic/markov-chains run walk --dimension 3        # voltas à origem
./run self-study/bayesian-and-stochastic/markov-chains run poisson --rate 4          # intervalos, contagens e esperas
./run self-study/bayesian-and-stochastic/markov-chains run plot                      # cinco gráficos SVG em build/plots
./run self-study/bayesian-and-stochastic/markov-chains demo                          # oito cenas, cada uma conferida
./run self-study/bayesian-and-stochastic/markov-chains shell                         # um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. `--seed` muda os sorteios, `--no-color` (antes do
comando) ou a variável `NO_COLOR` desliga as cores, e `python -m markov --help` lista os comandos. Uma cadeia é um nome ou
um arquivo `.json` como os de [chains/](chains/cat.json), e um grafo é um nome ou um arquivo de texto como os de
[graphs/](graphs/trap.txt).

### Nativamente

| Sistema | Requisitos | Comandos, a partir desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo e `pip install numpy`; `pip install scipy` para os testes de comparação e `matplotlib` para o `plot`; ruff para as checagens de formato e de lint | `python3 -m markov stationary`, `python3 -m markov demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | os mesmos | os mesmos |
| Windows | os mesmos, no PowerShell, ou `uv` | `uv run --no-project --with numpy python -m markov demo` e `uv run --no-project --with numpy --with scipy --with matplotlib python -m unittest discover -s tests -v` |

Os testes e todos os comandos deste README rodaram no contêiner (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, matplotlib
3.11.2, ruff 0.17.6). Nada rodou nativamente: a máquina Windows deste trabalho só tem Python pelo `uv`, sem o NumPy.

### Exemplo

Sir Pounce, o gato do escritório, hora a hora (`run stationary cat`, sem a tabela das primeiras horas):

```text
Power iteration stops after 23 steps, 6.5e-14 from the linear solve.
Second largest modulus of an eigenvalue: 0.28284.
Detailed balance: no.

The share of 100,000 steps in each state, with seed 2026
nnbnnnbhnbnhmnbbhhhbnnnbnnnnnnnnhmnnhhhmnbnnbnnnnbbbnnnnbbnn...

         exact  simulated  std. error  apart
nap    0.50567    0.51116    0.001829   3.00
box    0.20862    0.20615   0.0014259   1.73
hunt   0.20408    0.20097   0.0013261   2.35
mug   0.081633    0.08172  0.00070092   0.12
All within 4.5 standard errors.
```

O Capitão Quindim tem 8 moedas e quer 20, num jogo que ele ganha 47 vezes em 100 (`run ruin --start 8 --goal 20 --p 0.47`):

```text
20,000 games, with seed 2026
           exact  simulated  std. error  apart
P(ruin)  0.83941    0.83865   0.0025961   0.29
bets      79.804      80.15     0.49116   0.70
All within 4.5 standard errors.
```

A mesma busca com as citações entre os atos de um diário inventado somadas ao BM25 (`run search capivaras no lago`):

```text
act    BM25  PageRank   links  score  place by BM25
B-01  3.954    0.1724  +0.881  4.835              2
B-11  4.539    0.0886  +0.215  4.754              1
B-09  2.034    0.0886  +0.215  2.250              3
```

## Conceitos

- **Distribuição estacionária.** $\pi = \pi P$: por um sistema linear, multiplicando até nada mudar, e como a parte do
  tempo em cada estado. As classes e os períodos dizem quando ela existe, é uma só e é alcançada.
- **PageRank.** A distribuição estacionária de um leitor que segue um link com probabilidade $d$ e abre qualquer página no
  outro caso: $x_j = \frac{1 - d}{N} + d \sum_{i \to j} x_i / L_i$, mais o que as páginas sem links devolvem.
- **Cadeias absorventes.** A matriz fundamental $N = (I - Q)^{-1}$ dá os passos esperados $N\mathbf 1$, a variância deles e
  a probabilidade $NR$ de cada fim. A ruína do jogador é uma, com forma fechada.
- **Voltas à origem.** $u_k = \sum_j f_j u_{k-j}$ liga estar na origem a voltar pela primeira vez. Um passeio volta com
  certeza numa reta e num plano, e com probabilidade 0,3405 no espaço.
- **Processo de Poisson.** Intervalos exponenciais, contagens de Poisson e nenhuma memória: quem chega ao acaso espera um
  intervalo médio inteiro.
- **Concordância.** A tolerância é de 4,5 erros padrão, calculados da variância exata. Para as frequências de uma cadeia,
  cujos passos não são independentes, a variância vem de $(I - P + \mathbf 1 \pi)^{-1}$.

A explicação completa, com as deduções, os diagramas e cada exemplo resolvido à mão, está em
[Cadeias de Markov e passeios aleatórios](../../notes/markov-chains.pt-BR.md).

## A tolerância

| Comparação | Sorteios | Erro padrão |
|---|---|---|
| parte do tempo num estado | 100.000 passos, não independentes | $\sqrt{(2\pi_i z_{ii} - \pi_i - \pi_i^2)/n}$, com $Z = (I - P + \mathbf 1 \pi)^{-1}$ |
| probabilidade de ruína, de um fim, de uma volta | 20.000 jogos ou viagens, 10.000 passeios | $\sqrt{p(1 - p)/n}$, com o $p$ exato |
| número de apostas ou de passos | os mesmos | $\sigma/\sqrt n$, com o $\sigma$ da matriz fundamental |
| voltas de um passeio | 10.000 passeios | $s/\sqrt n$, da amostra |
| contagens e intervalos de um processo de Poisson | 1.000 horas a 4 por hora | das variâncias $\lambda t$ e $1/\lambda^2$ |

Um erro normal passa de 4,5 erros padrão cerca de 7 vezes em um milhão, então um programa certo passa com praticamente
qualquer semente. As sementes são fixas, e um teste que passa uma vez passa sempre. Dois testes repetem as simulações
centenas de vezes e conferem que os erros estão certos: o quadrado da distância, em erros padrão, tem de dar 1 na média.

## Testes

O `tests/run-tests.sh` roda três checagens: `ruff format --check`, `ruff check` com as regras de `ruff.toml`, e os 84 testes
de `tests/` com o unittest, cada um com o nome do que mostra:

- `test_chain.py`: o que uma cadeia aceita e recusa, trajetórias que nunca usam um movimento impossível, e as classes e os
  períodos de 300 cadeias sorteadas contra as potências das matrizes delas;
- `test_stationary.py`: o sistema linear e o método da potência em 300 cadeias sorteadas, o elevador periódico, as
  frequências de 200.000 passos, e os erros padrão contra a dispersão de 400 trajetórias;
- `test_pagerank.py`: três páginas resolvidas à mão, 200 grafos sorteados contra frações exatas, armadilhas, páginas sem
  links e um surfista de 100.000 cliques;
- `test_ruin_and_absorption.py`: as fórmulas contra as equações de uma aposta, contra a matriz fundamental e contra 20.000
  jogos; uma tolerância que pega uma fórmula errada;
- `test_walks.py`: as probabilidades exatas contra todos os caminhos de até 8 passos, a constante de Pólya, e 10.000
  passeios;
- `test_poisson.py`: intervalos, contagens e esperas; dois jeitos de fazer o processo, cujos valores p são uniformes;
  chegadas regulares, que reprovam;
- `test_reference.py`: a comparação com o SciPy: a distribuição estacionária e o PageRank contra o autovetor à esquerda de
  `scipy.linalg.eig` em 200 cadeias sorteadas e 202 grafos, e de `scipy.sparse.linalg.eigs` em 3.000 páginas, até $10^{-10}$
  ou melhor; as distribuições e os dois testes de ajuste contra o `scipy.stats`;
- `test_note.py`: todos os números dos exemplos resolvidos do texto de conceitos, nos dois idiomas;
- `test_cli.py`: a interface de ponta a ponta, cada relatório com três sementes, as mensagens para valores errados, as
  cores, a demonstração e os gráficos.

O SciPy não tem um PageRank pronto, então a referência é a definição: o autovetor da matriz inteira do surfista. O NetworkX,
que tem um, não está na imagem.

```sh
./run self-study/bayesian-and-stochastic/markov-chains test
```

## Limitações

- As cadeias são finitas, em tempo discreto, e escritas como matrizes inteiras: algumas centenas de estados, e não milhões.
  Só o `pagerank` trabalha na lista de links, em memória.
- A distribuição estacionária é recusada quando há mais de uma classe fechada; nada aqui descreve todas elas.
- Uma trajetória é percorrida num laço de Python, a alguns milhões de passos por segundo no máximo.
- O grafo de links do diário foi inventado junto com os atos, então a busca mostra como os sinais se combinam e não diz
  nada sobre links melhorarem uma busca. O peso dos links não foi ajustado em consultas com
  julgamentos.
- O processo de Poisson tem taxa constante.
- Os passeios são em malhas de uma a três dimensões, com a mesma probabilidade para toda direção.
- O NumPy não promete os mesmos sorteios do `default_rng` em toda versão futura. Se eles mudarem, é preciso gerar de novo os
  arquivos esperados de `tests/expected/`; as comparações devem continuar a passar.

## Além do enunciado

- **Cadeias absorventes**, com a matriz fundamental, a variância dos passos e o fim de cada viagem: `run absorb`.
- **Passeios aleatórios numa malha** em uma, duas e três dimensões, com a probabilidade exata de uma volta até cada passo
  ao lado da simulada, e um gráfico: `run walk` e `run plot`.
- **O PageRank numa busca**: o índice e o BM25 da área de recuperação de informação, com os links somados à pontuação:
  `run search`.
- **O PageRank de um ponto de vista**, com o teletransporte em páginas escolhidas: `run pagerank brejo --to B-13`.
- **Erros padrão exatos** para uma cadeia cujos passos não são independentes, conferidos por repetição.
- **A espera num instante ao acaso**, duas vezes o que a intuição diz: `run poisson`.
- **Diagramas de transição em Mermaid** de qualquer cadeia: `run chains cat --mermaid`.
- **Cinco gráficos** e **uma demonstração roteirizada** em oito cenas: `run plot` e `demo`.

## Para outros trabalhos

Com a pasta no caminho (dentro de um contêiner do `./run`, o repositório está em `/work`):

```python
import sys

sys.path.insert(0, "/work/self-study/bayesian-and-stochastic/markov-chains")
from markov.pagerank import make_graph, pagerank
from markov.stationary import balance_gap, by_linear_solve, frequency_errors

pagerank(make_graph([("home", ["shop"]), ("shop", ["home"])])).scores
```

- O [Monte Carlo via cadeias de Markov](../mcmc/README.pt-BR.md) vai no outro sentido, de uma distribuição estacionária a
  uma cadeia que a tem. Ele confere os amostradores em poucos estados com `by_linear_solve` e `balance_gap`, e tira as
  tolerâncias do `compare`.
- Os [modelos ocultos de Markov](../hidden-markov-models/README.pt-BR.md) escondem uma cadeia como as deste trabalho:
  `weather` é a cadeia por trás do gato do primeiro exemplo deles.
- Os [modelos de recuperação](../../../information-retrieval/retrieval-models/README.pt-BR.md) ordenam pelas palavras da
  consulta, e o `markov/search.py` soma o PageRank ao BM25 deles.

## Referências

- NORRIS, J. R. Markov Chains. Cambridge University Press, 1998.
- LEVIN, D. A.; PERES, Y. Markov Chains and Mixing Times. 2. ed. American Mathematical Society, 2017.
- KEMENY, J. G.; SNELL, J. L. Finite Markov Chains. Springer, 1983.
- FELLER, W. An Introduction to Probability Theory and Its Applications. 3. ed. New York: Wiley, 1968. v. 1.
- KINGMAN, J. F. C. Poisson Processes. Oxford: Clarendon Press, 1993.
- BRIN, S.; PAGE, L. The anatomy of a large-scale hypertextual Web search engine. Computer Networks and ISDN Systems,
  30(1–7), 107–117, 1998.
- LANGVILLE, A.; MEYER, C. Deeper Inside PageRank. Internet Mathematics, 1(3), 335–380, 2004.
- CRASWELL, N. et al. Relevance weighting for query independent evidence. In: SIGIR '05, 416–423. ACM, 2005.
- PÓLYA, G. Über eine Aufgabe der Wahrscheinlichkeitsrechnung betreffend die Irrfahrt im Straßennetz. Mathematische
  Annalen, 84(1–2), 149–160, 1921.
- SciPy 1.18, `scipy.linalg`, `scipy.sparse.linalg` e `scipy.stats`.

Onde e quando cada entrada foi conferida está nas [referências de estudo por conta própria](../../../docs/references/self-study.md).
