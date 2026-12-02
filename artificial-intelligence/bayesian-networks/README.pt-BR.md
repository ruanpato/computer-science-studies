[English](README.md) · **Português**

# Redes bayesianas

Uma biblioteca de redes bayesianas, com respostas exatas por enumeração e por eliminação de variáveis e respostas aproximadas
por amostragem por rejeição, ponderação por verossimilhança e amostragem de Gibbs. Um alarme contra ladrões, o gato do
escritório e as canecas dele, uma impressora que fareja prazos e a lâmpada de um corredor mostram o que cada método faz bem,
quanto custa e onde falha, ao lado da resposta exata.

| | |
|---|---|
| Área | [Inteligência artificial](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo com NumPy; os trabalhos de [MCMC](../../self-study/bayesian-and-stochastic/mcmc/README.pt-BR.md), de [cadeias de Markov](../../self-study/bayesian-and-stochastic/markov-chains/README.pt-BR.md) e do [modelo Beta-Binomial](../../self-study/bayesian-and-stochastic/beta-binomial/README.pt-BR.md) deste repositório; matplotlib para os gráficos; ruff; unittest |
| Roda em | `python` |

Está escrito em Python com NumPy, porque um fator é um array com um nome para cada eixo, e porque assim o laço e os diagnósticos do
amostrador de Gibbs vêm do trabalho sobre Monte Carlo via cadeias de Markov.

## O que pede

- representar uma rede como um grafo dirigido sem ciclos, com uma tabela de probabilidade condicional para cada variável, lida de um
  arquivo de texto;
- responder a uma pergunta por enumeração, somando sobre todas as combinações das variáveis ocultas;
- respondê-la por eliminação de variáveis, com fatores e uma ordem de eliminação;
- respondê-la por amostragem por rejeição, por ponderação por verossimilhança e por amostragem de Gibbs;
- comparar as respostas exatas e as aproximadas conforme o número de amostras cresce, com um gráfico;
- explicar a independência condicional e cada algoritmo, com uma rede pequena desenhada.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run artificial-intelligence/bayesian-networks test                      # ruff e os 71 testes
./run artificial-intelligence/bayesian-networks run networks              # as redes, e a pergunta habitual de cada uma
./run artificial-intelligence/bayesian-networks run query alarm           # uma pergunta, cinco métodos
./run artificial-intelligence/bayesian-networks run query cat Mood --given Rug=coffee Walk=floor
./run artificial-intelligence/bayesian-networks run steps alarm           # a eliminação de variáveis, fator por fator
./run artificial-intelligence/bayesian-networks run grow alarm            # o erro de cada amostrador conforme as amostras crescem
./run artificial-intelligence/bayesian-networks run orders printer        # o que a ordem de eliminação custa
./run artificial-intelligence/bayesian-networks run separated alarm Burglary Earthquake --given JohnCalls
./run artificial-intelligence/bayesian-networks run explore cat           # um prompt: observe coisas, veja cada crença mudar
./run artificial-intelligence/bayesian-networks run plot                  # três gráficos SVG em build/plots
./run artificial-intelligence/bayesian-networks demo                      # nove cenas, cada uma conferida
./run artificial-intelligence/bayesian-networks shell                     # um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. `--samples` e `--seed` dão o tamanho de uma execução dos
amostradores, `--method` escolhe um deles, e `--block One,Other` faz a amostragem de Gibbs sortear variáveis juntas. `--no-color`
(antes do comando) ou a variável `NO_COLOR` desliga as cores, e `python -m bayesnet --help` lista os comandos.

### Nativamente

| Sistema | Requisitos | Comandos, a partir desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo e `pip install numpy`; `matplotlib` para o `plot`; ruff para as checagens de formato e de lint | `python3 -m bayesnet query alarm`, `python3 -m bayesnet demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | os mesmos | os mesmos |
| Windows | os mesmos, no PowerShell, ou `uv` | `uv run --no-project --with numpy python -m bayesnet demo` e `uv run --no-project --with numpy --with matplotlib python -m unittest discover -s tests -v` |

Os testes e todos os comandos deste README rodaram no contêiner (Python 3.14.10, NumPy 2.5.5, matplotlib 3.11.2, ruff 0.17.6).
Nada rodou nativamente: a máquina Windows deste trabalho só tem Python pelo `uv`, sem o NumPy.

### Exemplo

Os dois vizinhos ligam. Há um ladrão? (`run query alarm`)

```text
P(Burglary | JohnCalls=yes, MaryCalls=yes)
P(evidence) = 0.0020841; 5 of the 5 variables matter
enumeration takes 30 multiplications and elimination 18; they agree within 1e-15

state    exact  rejection  weighting    gibbs
yes    0.28417    0.35897    0.35296  0.27765
no     0.71583    0.64103    0.64704  0.72235

method      drawn    used  effective  std. error  apart   R-hat
rejection  20,000      39         39    0.069859   1.07       -
weighting  20,000  20,000         91     0.05275   1.30       -
gibbs      20,000  20,000     12,210   0.0041155   1.58  1.0001
rejection: it has only 39 effective draws.
weighting: it has only 91 effective draws.
```

"Apart" é a distância até a resposta exata, em erros padrão. Dois dos três amostradores avisam que tiveram poucos mundos úteis, e
têm razão.

## As redes

| Rede | O que é | O que mostra |
|---|---|---|
| `alarm` | o alarme, o ladrão, o terremoto e os dois vizinhos de Russell e Norvig | um clássico, com evidência rara no fundo da rede |
| `cat` | Sir Pounce, o humor dele, a caneca na prateleira, o tapete e o comunicado que diz de quem foi a culpa | variáveis com três estados e trilhas que se reencontram |
| `printer` | uma impressora que fareja prazos, com 13 variáveis, uma lua cheia e um bolo | uma rede em que a ordem de eliminação importa |
| `lamp` | a lâmpada de um corredor com um interruptor em cada ponta, e uma mariposa | uma tabela de zeros e uns, onde a amostragem de Gibbs fica presa |
| `gossip` | o segredo do chefe e quem cochicha perto da máquina de café | uma ordem de eliminação exponencialmente ruim |

A primeira tem as variáveis e os números do livro. As outras foram inventadas. `gossip` é construída por uma função, para qualquer
número de colegas, e as outras são arquivos de [networks/](networks/) neste formato, que `--as text` também escreve:

```text
network umbrella
about Nobody takes the umbrella on the right day.

variable Rain: yes no
variable Umbrella: taken forgotten

table Rain
    0.3 0.7
table Umbrella | Rain
    yes: 0.4 0.6
    no: 2/3 1/3
```

As linhas vêm em qualquer ordem, um número pode ser uma fração, e `#` começa um comentário. Todo comando aceita o caminho de um
arquivo desses no lugar de um nome. Um erro é informado com a sua linha: uma linha da tabela que não soma 1 ou que falta, um estado
que ninguém declarou, um número que não é uma probabilidade. Setas que andam em círculo são mostradas como o ciclo.

## Conceitos

- **A rede.** $P(x_1, \dots, x_n) = \prod_i P(x_i \mid \text{pais}(X_i))$. O alarme precisa de 10 números em vez de 31.
- **Independência condicional.** Duas variáveis são independentes dada a evidência quando toda trilha entre elas está fechada: uma
  cadeia ou uma bifurcação por uma variável observada, um colisor por não ter sido observado, nem ele nem nada abaixo dele
  (d-separação).
- **Enumeração.** Somar o produto das tabelas sobre todas as combinações das variáveis ocultas: $O(d^h)$.
- **Eliminação de variáveis.** Para cada variável oculta, multiplicar os fatores que a mencionam e somar sobre os seus estados:
  $`O(n\, d^{w+1})`$, em que $w$ depende da ordem.
- **Amostragem por rejeição.** Sortear mundos, e ficar com os que concordam com a evidência, uma fração $P(\mathbf{e})$ deles.
- **Ponderação por verossimilhança.** Fixar a evidência, sortear o resto, e pesar cada mundo pela probabilidade da evidência dados
  os pais dela.
- **Amostragem de Gibbs.** Sortear uma variável de cada vez dado o seu cobertor de Markov, muitas vezes.

Este é o alarme. Burglary (o ladrão) e Earthquake (o terremoto) são independentes até que o alarme, ou uma das ligações abaixo
dele, seja observado:

```mermaid
flowchart TD
    Burglary(Burglary)
    Earthquake(Earthquake)
    Alarm(Alarm)
    JohnCalls(JohnCalls)
    MaryCalls(MaryCalls)
    Burglary --> Alarm
    Earthquake --> Alarm
    Alarm --> JohnCalls
    Alarm --> MaryCalls
```

A explicação completa, com cada algoritmo resolvido à mão nesta rede, está em
[Redes bayesianas](../notes/bayesian-networks.pt-BR.md).

## Resultados

### O erro conforme as amostras crescem

A raiz do erro quadrático médio de 40 execuções na pergunta do alarme, ao lado do erro padrão que a teoria dá (`run grow alarm`):

| Amostras | Rejeição | esperado | Ponderação | esperado | Gibbs | esperado |
|---:|---:|---:|---:|---:|---:|---:|
| 100 | 0,3688 | 0,9880 | 0,2984 | 0,7460 | 0,0563 | 0,0582 |
| 300 | 0,4180 | 0,5704 | 0,3527 | 0,4307 | 0,0329 | 0,0336 |
| 1.000 | 0,2690 | 0,3124 | 0,2377 | 0,2359 | 0,0188 | 0,0184 |
| 3.000 | 0,1990 | 0,1804 | 0,1490 | 0,1362 | 0,0109 | 0,0106 |
| 10.000 | 0,1007 | 0,0988 | 0,0895 | 0,0746 | 0,0069 | 0,0058 |

```mermaid
xychart-beta
    title "alarm, 40 runs of each sampler"
    x-axis "samples" ["100", "300", "1000", "3000", "10000"]
    y-axis "log10 of the error"
    line [-0.43, -0.38, -0.57, -0.70, -1.00]
    line [-0.53, -0.45, -0.62, -0.83, -1.05]
    line [-1.25, -1.48, -1.73, -1.96, -2.16]
```

De cima para baixo: amostragem por rejeição, ponderação por verossimilhança e amostragem de Gibbs. O erro esperado é o de um número
grande de amostras. Com 100 mundos, quando 2 em 1.000 concordam com a evidência, a maioria das execuções da rejeição não tem
resposta (a tabela só conta as que tiveram), e um erro acima de 1 não tem sentido. Em `alarm`, a rejeição precisa de 288 vezes as
amostras de Gibbs para o mesmo erro, e a ponderação por verossimilhança de 164 vezes. Em `cat`, cuja evidência não é rara, elas
precisam de 3,4 vezes e 1,0 vez: ali as duas últimas são igualmente boas, e a ponderação não tem cadeia com que se preocupar.
`run plot` desenha as duas perguntas em eixos logarítmicos.

### Ordens de eliminação

A pergunta habitual da impressora (`run orders printer`, sem os tempos, todos abaixo de um milissegundo):

| Ordem | Maior produto | Multiplicações |
|---|---:|---:|
| `min-neighbours` | 36 | 170 |
| `min-size` | 36 | 166 |
| `min-fill` | 36 | 170 |
| `forward`, das raízes | 144 | 406 |
| `backward`, das folhas | 96 | 500 |

A enumeração faz 19.566. Com 13 variáveis a ordem é um detalhe. No cochicho de 20 colegas, o segredo primeiro faz 6.291.452
multiplicações e o segredo por último 160, cerca de 27 ms e 0,4 ms numa execução. Com 40 colegas, a primeira ordem precisaria de uma
tabela de 2.199.023.255.552 números, e o programa a recusa antes de começar.

### Onde a amostragem de Gibbs fica presa

A lâmpada está acesa, e ela acende quando os interruptores discordam. `run query lamp`:

```text
state    exact  rejection  weighting    gibbs
up     0.77778    0.77200    0.78247  0.70000
down   0.22222    0.22800    0.21753  0.30000

method      drawn    used  effective  std. error  apart  R-hat
rejection  20,000  10,772     10,772   0.0040005   1.44      -
weighting  20,000  10,711     10,711   0.0040005   1.17      -
gibbs      20,000  20,000         10     0.13144   0.59    inf
gibbs: its chains disagree or hardly move (R-hat below 1.01 and 400 effective draws are wanted).
Gibbs sampling cannot reach every world: they form 2 islands, and no update joins them.
    island 1, probability 0.7778, with Upstairs=up Downstairs=down
    island 2, probability 0.2222, with Upstairs=down Downstairs=up
    --block One,Other draws variables together, and may build a bridge
```

As dez cadeias ficam onde começam, e 0,7 é só a fração delas que começou na primeira ilha. Com `--block Upstairs,Downstairs` há uma
ilha só, e os mesmos 20.000 sorteios valem 19.890.

## Testes

`tests/run-tests.sh` roda três checagens: `ruff format --check`, `ruff check` com as regras de `ruff.toml`, e os 71 testes de
`tests/` com unittest, cada um com o nome do que mostra:

- `test_network.py`: o formato de texto nos dois sentidos, a mensagem e a linha de 22 erros, os ciclos, e o cobertor de Markov;
- `test_exact.py`: a enumeração e a eliminação em todas as ordens uma contra a outra e contra o `numpy.einsum`, em toda pergunta com
  uma observação das redes pequenas e em 200 redes aleatórias com zeros, dentro de $10^{-12}$; o alarme em frações exatas; 2.000
  observações, cuja probabilidade é menor que o menor double; o modelo Beta-Binomial e um modelo oculto de Markov escritos como
  redes, contra os trabalhos que os resolvem;
- `test_sampling.py`: os três amostradores em todas as redes e em 30 aleatórias; os erros de 400 execuções contra os da teoria; as
  condicionais e a matriz de transição da amostragem de Gibbs contra a tabela conjunta; as duas ilhas da lâmpada, as cadeias que
  começam todas numa delas, o mau contato, e a evidência que não pode acontecer;
- `test_separation.py`: a d-separação contra a sua definição em 150 redes aleatórias, e contra os números em 60;
- `test_note.py`: todos os números do texto de conceitos e as tabelas deste README, nos dois idiomas;
- `test_cli.py`: a interface de ponta a ponta, os relatórios contra `tests/expected/`, o prompt, as mensagens para valores errados, as
  cores, a demonstração e os gráficos.

Uma amostra é aceita a até 4,5 erros padrão da resposta exata. O erro padrão não é um palpite: para uma rede com poucos mundos,
`bayesnet/theory.py` o soma sobre eles, a partir do número de amostras, e para a amostragem de Gibbs ele vem da matriz de transição.
Um programa certo passa com praticamente qualquer semente, e as sementes são fixas.

```sh
./run artificial-intelligence/bayesian-networks test
```

## Limitações

- As variáveis têm poucos estados. Não há variáveis contínuas, e a rede Beta-Binomial corta a sua taxa em 200 valores.
- As tabelas são dadas. Nada é aprendido de dados, nem os números nem as setas.
- Cada pergunta é respondida do zero. O prompt de `explore` roda uma eliminação para cada variável, onde uma árvore de junção
  responderia a todas juntas.
- Uma tabela tem uma linha para cada combinação de estados dos pais. Uma variável com vinte pais não cabe no formato.
- A enumeração recusa mais de 1.048.576 combinações de variáveis ocultas para cada estado da pergunta, e a eliminação recusa uma
  ordem com um produto de mais de 67.108.864 números.
- Os erros padrão exatos, e a busca das ilhas, precisam de uma rede com no máximo 65.536 mundos, e de 1.024 mundos que concordam com a
  evidência para a amostragem de Gibbs. Além disso os erros vêm do tamanho efetivo dos sorteios, como em `gossip`.
- O começo de uma cadeia de Gibbs é sorteado por ponderação por verossimilhança. Com uma evidência tão rara que 100.000 sorteios têm
  peso zero, o amostrador desiste e diz isso.
- A referência das respostas exatas é o `numpy.einsum`, e não uma biblioteca de redes bayesianas, porque a imagem não tem nenhuma.
- Os testes recalculam sorteios a partir de sementes e os comparam com relatórios guardados. O NumPy não promete os mesmos sorteios em
  toda versão futura; se eles mudarem, `tests/expected/` e alguns números deste README têm de ser gerados de novo.

## Além do que foi pedido

- **A d-separação** com cada trilha desenhada e a variável que a fecha, ao lado da maior mudança nos números: `run separated`.
- **Um prompt** em que cada observação atualiza todas as crenças: `run explore`.
- **Ordens de eliminação** comparadas por tamanho, multiplicações e tempo, com um escritório que cresce: `run orders` e `run gossip`.
- **As ilhas da amostragem de Gibbs**, encontradas nas tabelas antes de qualquer sorteio, e **blocos** de variáveis sorteadas juntas:
  `run query lamp --block Upstairs,Downstairs`.
- **O erro padrão exato de cada amostrador**, em `theory.py`, que as tolerâncias dos testes e as linhas dos gráficos usam.
- **A eliminação passo a passo**, com os números de cada fator: `run steps`.
- **Dois outros trabalhos como redes**: o
  [modelo Beta-Binomial](../../self-study/bayesian-and-stochastic/beta-binomial/README.pt-BR.md) e um
  [modelo oculto de Markov](../../self-study/bayesian-and-stochastic/hidden-markov-models/README.pt-BR.md) desenrolado no tempo.
- **Uma demonstração roteirizada** em nove cenas, cada uma conferida: `demo`.

## Para outros trabalhos

Com a pasta no caminho (dentro de um contêiner do `./run`, o repositório está em `/work`):

```python
import sys

import numpy as np

sys.path.insert(0, "/work/artificial-intelligence/bayesian-networks")
from bayesnet.exact import elimination
from bayesnet.network import Network, Variable
from bayesnet.sampling import weighting

rain = Variable("Rain", ("yes", "no"), (), np.array([0.3, 0.7]))
cat = Variable("Cat", ("wet", "dry"), ("Rain",), np.array([[0.8, 0.2], [0.1, 0.9]]))
network = Network("garden", [rain, cat])

evidence = network.evidence({"Cat": "wet"})
elimination(network, "Rain", evidence).probabilities  # 0.7742 and 0.2258
weighting(network, "Rain", evidence, 10_000, np.random.default_rng(1)).probabilities
```

## Referências

- RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010.
- KOLLER, D.; FRIEDMAN, N. Probabilistic graphical models: principles and techniques. MIT Press, 2009.
- DECHTER, R. Bucket elimination: a unifying framework for reasoning. Artificial Intelligence, 113(1-2), 41-85, 1999.
- COOPER, G. F. The computational complexity of probabilistic inference using Bayesian belief networks. Artificial
  Intelligence, 42(2-3), 393-405, 1990.
- GEIGER, D.; VERMA, T.; PEARL, J. Identifying independence in Bayesian networks. Networks, 20(5), 507-534, 1990.
- FUNG, R.; CHANG, K.-C. Weighing and integrating evidence for stochastic simulation in Bayesian networks. Uncertainty in
  Artificial Intelligence, 209-219, 1990.
- SHACHTER, R. D.; PEOT, M. A. Simulation approaches to general probabilistic inference on belief networks. Uncertainty in
  Artificial Intelligence, 221-231, 1990.
- PEARL, J. Evidential reasoning using stochastic simulation of causal models. Artificial Intelligence, 32(2), 245-257, 1987.

Onde e quando cada entrada foi conferida está nas
[referências de inteligência artificial](../../docs/references/artificial-intelligence.md).
