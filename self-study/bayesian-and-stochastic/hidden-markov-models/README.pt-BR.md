[English](README.md) · **Português**

# Modelos ocultos de Markov

Os três problemas de um modelo oculto de Markov, resolvidos do zero em modelos pequenos o bastante para
conferir à mão: quão provável é uma sequência (forward e backward, com escala e com logaritmos), que estados
ocultos a explicam (Viterbi e decodificação pela posteriori), e como aprender o modelo só a partir da
sequência (Baum-Welch). O tempo é adivinhado pelo gato do escritório, um dado viciado pelos seus lançamentos,
e uma máquina de café pelos seus barulhos.

| | |
|---|---|
| Área | [Estudo por conta própria](../../README.pt-BR.md), estatística bayesiana e processos estocásticos |
| Linguagem e ferramentas | Python 3.12 ou mais novo com NumPy; NLTK como referência dos testes e matplotlib para os gráficos; ruff; unittest |
| Roda em | `python` |

Python com NumPy deixa cada recorrência em uma ou duas linhas, como um vetor vezes uma matriz.

## O que pede

Um estudo de modelos ocultos de Markov, com todos os algoritmos escritos do zero.

- representar um modelo pelas probabilidades iniciais, de transição e de emissão;
- calcular as probabilidades forward e backward sem chegar a zero em sequências longas;
- decodificar o caminho mais provável de estados ocultos com o Viterbi;
- aprender as probabilidades com o Baum-Welch e acompanhar a log-verossimilhança de cada iteração;
- mostrar a verossimilhança, a decodificação e o aprendizado num modelo pequeno do tempo;
- explicar cada algoritmo com as suas recorrências em LaTeX e uma treliça;
- comparar os resultados com a enumeração de todos os caminhos em sequências curtas e com uma biblioteca de
  referência, e conferir que a log-verossimilhança do Baum-Welch nunca diminui.

## Como rodar

### Em contêiner

Da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run self-study/bayesian-and-stochastic/hidden-markov-models test                                 # ruff e os 41 testes
./run self-study/bayesian-and-stochastic/hidden-markov-models run models                           # os três modelos
./run self-study/bayesian-and-stochastic/hidden-markov-models run likelihood nap box splash        # forward e backward
./run self-study/bayesian-and-stochastic/hidden-markov-models run decode --model coffee            # Viterbi e posterioris
./run self-study/bayesian-and-stochastic/hidden-markov-models run decode --model dice --sample 120 # palpites ao lado da verdade
./run self-study/bayesian-and-stochastic/hidden-markov-models run trellis nap box splash           # o Viterbi passo a passo
./run self-study/bayesian-and-stochastic/hidden-markov-models run learn --model dice --length 2000 # Baum-Welch num modelo conhecido
./run self-study/bayesian-and-stochastic/hidden-markov-models run plot                             # dois gráficos SVG em build/plots
./run self-study/bayesian-and-stochastic/hidden-markov-models demo                                 # seis cenas, cada uma conferida
./run self-study/bayesian-and-stochastic/hidden-markov-models shell                                # um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. `--model` aceita `weather`, `dice`,
`coffee` ou um arquivo `.json` como os de [models/](models/weather.json). `--seed` muda os sorteios,
`--no-color` (antes do comando) ou a variável `NO_COLOR` desliga as cores, e `python -m hmm --help` lista os
comandos. Num terminal, `trellis` redesenha a figura no lugar, um passo a cada `--delay` segundos.

### Nativamente

| Sistema | Requisitos | Comandos, desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo e `pip install numpy`; `pip install nltk` para os testes de comparação e `matplotlib` para o `plot`; ruff para as conferências de formato e lint | `python3 -m hmm decode`, `python3 -m hmm demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | o mesmo | o mesmo |
| Windows | o mesmo, no PowerShell, ou o `uv` | `uv run --no-project --with numpy python -m hmm decode` e `uv run --no-project --with numpy --with nltk --with matplotlib python -m unittest discover -s tests -v` |

Os testes e todos os comandos deste README rodaram no contêiner (Python 3.14.10, NumPy 2.5.5, NLTK 3.10.4,
matplotlib 3.11.2, ruff 0.17.6). Nada rodou nativamente: a máquina Windows deste trabalho tem Python só pelo
`uv`, sem NumPy.

### Exemplo

O escritório não tem janelas, mas tem um gato. Sir Pounce tira uma soneca junto à claraboia (*nap*), se
esconde numa caixa (*box*), ou entra molhado e se sacode em cima da impressora (*splash*):

```text
$ ./run self-study/bayesian-and-stochastic/hidden-markov-models run likelihood nap box splash
                 alpha, forward        beta, backward
  t sees           sunny     rainy       sunny     rainy
  1 nap             0.35      0.05       0.056     0.096
  2 box             0.06      0.04        0.18      0.34
  3 splash        0.0064     0.018           1         1

forward, last row added up    0.0244  (ln -3.713172)
forward with scaling          0.0244  (ln -3.713172)
backward, first row           0.0244  (ln -3.713172)
all 8 paths, one by one       0.0244  (ln -3.713172)
```

O último quadro de `run trellis nap box splash`, em que cada nó mostra o melhor caminho que chega nele, e o
melhor caminho de todos tem os nós entre colchetes:

```text
         t = 1          t = 2          t = 3
          nap            box           splash
sunny    [0.35]  ==---  0.056   ----- 0.00448
                   \
rainy     0.05      == [0.028]  ===== [0.0084]

Read backwards from the best last node: sunny rainy rainy
```

O capitão Quindim lança um dado honesto, e o papagaio o troca por um viciado quando ninguém está olhando. Só
com 2.000 lançamentos, e quatro começos sorteados, `run learn` termina em $\ln P = -3437{,}95$, acima dos
$-3443{,}02$ do modelo verdadeiro, e acha os dois dados:

```text
True model:
        initial  |      fair   loaded  |         1        2        3        4        5        6
fair     1.0000  |    0.9000   0.1000  |    0.1667   0.1667   0.1667   0.1667   0.1667   0.1667
loaded   0.0000  |    0.2000   0.8000  |    0.0500   0.0500   0.0500   0.1500   0.2000   0.5000

Learned model, states matched by their emissions:
        initial  |      fair   loaded  |         1        2        3        4        5        6
fair     1.0000  |    0.8765   0.1235  |    0.1621   0.1599   0.1727   0.1914   0.1723   0.1414
loaded   0.0000  |    0.2509   0.7491  |    0.0419   0.0327   0.0477   0.1158   0.1622   0.5998

Largest error: 0.0509 in a transition, 0.0998 in an emission.
```

## Conceitos

- **O modelo.** Estados ocultos seguem uma cadeia de Markov, e cada um emite um símbolo visível:
  $P(o, q) = \pi_{q_1} b_{q_1}(o_1) \prod_{t \ge 2} a_{q_{t-1} q_t} b_{q_t}(o_t)$.
- **Forward e backward.** $`\alpha_t(j) = \big[\sum_i \alpha_{t-1}(i)\, a_{ij}\big] b_j(o_t)`$ soma todos os jeitos
  de chegar a um estado, e $`\beta_t(i) = \sum_j a_{ij}\, b_j(o_{t+1})\, \beta_{t+1}(j)`$ tudo o que pode vir
  depois dele. Os dois custam $O(N^2 T)$, contra os $N^T$ caminhos da definição.
- **Escala e logaritmos.** Dois jeitos de impedir que os produtos virem zero: dividir cada linha pela sua soma
  e somar os logaritmos das somas, ou somar logaritmos com $\ln \sum_i e^{x_i}$.
- **Viterbi.** A mesma recorrência com um máximo no lugar da soma, e o caminho lido de trás para a frente:
  $`\delta_t(j) = \max_i \big[\delta_{t-1}(i)\, a_{ij}\big] b_j(o_t)`$.
- **Decodificação pela posteriori.** O melhor estado em cada posição, a partir de
  $\gamma_t(i) = \alpha_t(i)\beta_t(i)/P(o)$. Acerta mais estados em média, e pode dar um caminho impossível; a
  máquina de café mostra um.
- **Baum-Welch.** As contagens esperadas sob o modelo atual viram o próximo modelo. A verossimilhança nunca
  diminui, e o ponto final é um máximo local que depende do começo.

A explicação completa, com as recorrências, a treliça e todos os números acima resolvidos à mão, está em
[modelos ocultos de Markov](../../notes/hidden-markov-models.pt-BR.md).

## Testes

O `tests/run-tests.sh` roda três conferências: `ruff format --check`, `ruff check` com as regras do
`ruff.toml`, e os 41 testes de `tests/` com unittest, cada um com o nome do que mostra:

- `test_brute_force.py`: 200 modelos sorteados de 1 a 4 estados e 1 a 6 posições, alguns com transições
  impossíveis ou com uma probabilidade de terminar, contra a soma e o máximo sobre todos os caminhos: a
  verossimilhança em três formas, o caminho de Viterbi, as posterioris e as transições esperadas; e 5.000
  símbolos, cuja probabilidade é zero como double e tem o mesmo logaritmo nas duas formas;
- `test_learning.py`: 40 começos sorteados cuja log-verossimilhança nunca diminui em 60 iterações, além do
  arredondamento; as contagens esperadas contra a enumeração; zeros que continuam zero; um modelo conhecido
  achado de novo;
- `test_reference.py`: a comparação com o `nltk.tag.hmm` nas mesmas tabelas e sequências: $\ln \alpha$,
  $\ln \beta$ e $\ln P$ até $10^{-9}$, o caminho de Viterbi, e as tabelas depois de dez iterações de Baum-Welch
  até $10^{-8}$;
- `test_note.py`: todos os números dos exemplos resolvidos do texto de conceito;
- `test_model.py`: o que um modelo aceita e recusa, e as frequências de uma amostra longa;
- `test_cli.py`: a interface de ponta a ponta, os relatórios contra `tests/expected/`, as mensagens para
  valores errados, as cores, o demo e os gráficos.

O Baum-Welch do NLTK não atualiza as probabilidades iniciais, então a comparação desliga isso aqui também
(`update_initial=False`).

```sh
./run self-study/bayesian-and-stochastic/hidden-markov-models test
```

## Limitações

- As emissões de `Model` são tabelas sobre um conjunto finito de símbolos. Para observações contínuas, ou
  palavras nunca vistas, `forward_scaled`, `posteriors` e `viterbi` recebem de fora as probabilidades
  $b_i(o_t)$, mas o Baum-Welch só aprende tabelas.
- O Baum-Welch maximiza a verossimilhança e mais nada: sem priori e sem suavização, então uma sequência curta é
  decorada, e um símbolo que um estado nunca emitiu fica com probabilidade zero.
- Ele acha um máximo local. Com 3.000 lançamentos, semente 2026 e cinco começos, quatro ainda estavam cerca de
  37 abaixo do melhor em $\ln P$ depois de 300 iterações.
- O número de estados é dado. Nada aqui o escolhe.
- A sequência é percorrida num laço em Python: 2.000 lançamentos, quatro começos e até 200 iterações levam
  cerca de seis segundos no contêiner.
- Casar os estados aprendidos com os conhecidos tenta todas as ordens, o que só é prático para poucos estados.
- A treliça é desenhada para no máximo 12 posições, e onde duas setas se cruzam entre as linhas elas dividem um
  caractere.

## Além do enunciado

- **A treliça do Viterbi como animação** no terminal, com os sobreviventes de cada passo e o caminho no fim:
  `run trellis`.
- **Aprender de um modelo conhecido**: a sequência é sorteada de tabelas verdadeiras, e as aprendidas são
  casadas com elas e medidas: `run learn`.
- **Decodificação pela posteriori ao lado do Viterbi**, com um exemplo em que o caminho dela é impossível:
  `run decode --model coffee`.
- **Modelos de um arquivo**: escreva as três tabelas num arquivo `.json` e passe para `--model`.
- **Dois gráficos**, a verossimilhança de cada começo e a posteriori do dado viciado ao lado da verdade:
  `run plot`.
- **Um demo roteirizado** em seis cenas, cada uma conferida: `demo`.

## Para outros trabalhos

Os algoritmos recebem vetores e matrizes, então outro trabalho pode trazer as suas próprias emissões. Com a
pasta no caminho (dentro de um contêiner do `./run`, o repositório fica em `/work`):

```python
import sys

sys.path.insert(0, "/work/self-study/bayesian-and-stochastic/hidden-markov-models")
from hmm import forward_log, viterbi

# log_emissions[t, i] = ln b_i(o_t), calculado pelo outro trabalho; log_final[i] = ln P(fim | estado i), opcional
best = viterbi(log_initial, log_transition, log_emissions, log_final)
best.path, best.log_probability
```

O [etiquetador morfossintático](../../nlp/pos-tagging/README.pt-BR.md) decodifica frases deste jeito, com as
etiquetas como estados, a sua própria pontuação para palavras nunca vistas, e pares de etiquetas como os estados
de um modelo de trigramas.

A parte oculta sozinha, uma cadeia que se pode ver, é o assunto das
[cadeias de Markov](../markov-chains/README.pt-BR.md): a cadeia `weather` de lá é a do modelo `weather` daqui.

[k-means, PCA e misturas de gaussianas](../../machine-learning/clustering-and-mixtures/README.pt-BR.md) entrega a
`posteriors` as densidades das suas gaussianas: com linhas iguais na matriz de transição, o modelo é uma mistura, e as
posterioris são as do passo E dela.

As características do [processamento de sinais de fala](../../speech/signal-processing/README.pt-BR.md) são o
tipo de observação que um reconhecedor com modelos ocultos de Markov pontuaria deste jeito.

## Referências

- RABINER, L. R. A tutorial on hidden Markov models and selected applications in speech recognition.
  Proceedings of the IEEE, 77(2), 257–286, 1989.
- BAUM, L. E. et al. A Maximization Technique Occurring in the Statistical Analysis of Probabilistic Functions
  of Markov Chains. The Annals of Mathematical Statistics, 41(1), 164–171, 1970.
- VITERBI, A. Error bounds for convolutional codes and an asymptotically optimum decoding algorithm. IEEE
  Transactions on Information Theory, 13(2), 260–269, 1967.
- FORNEY, G. D. The Viterbi algorithm. Proceedings of the IEEE, 61(3), 268–278, 1973.
- DEMPSTER, A. P.; LAIRD, N. M.; RUBIN, D. B. Maximum Likelihood from Incomplete Data via the EM Algorithm.
  Journal of the Royal Statistical Society, Series B, 39(1), 1–22, 1977.
- JURAFSKY, D.; MARTIN, J. H. Speech and Language Processing. 2. ed. Prentice Hall, 2009.
- NLTK 3.10, `nltk.tag.hmm`.

Onde e quando cada entrada foi conferida está nas
[referências de estudo por conta própria](../../../docs/references/self-study.md).
