[English](README.md) · **Português**

# Simulação de filas por eventos discretos

Um simulador da fila de um balcão, ou de vários, que pula de evento em evento, ao lado das fórmulas da teoria das filas. A mesma
pergunta recebe duas respostas obtidas de maneiras diferentes, e o trabalho mostra quão perto elas ficam, como escrever um
intervalo em volta de uma média simulada, e o que dá errado quando se esquece o começo da simulação ou a semelhança entre
vizinhos.

| | |
|---|---|
| Área | [Probabilidade e estatística](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo com NumPy; a exponencial e os intervalos do [monte-carlo](../monte-carlo/README.pt-BR.md), por importação; SciPy nos testes e matplotlib para os gráficos; ruff; unittest |
| Roda em | `python` |

Ele é escrito em Python, para que os sorteios, os intervalos t e a normal venham do trabalho vizinho. O laço de eventos em si usa
só a biblioteca padrão.

## O que pede

- uma lista de eventos, um relógio, e chegadas e atendimentos exponenciais sorteados a partir de uma semente;
- a simulação da M/M/1 e da M/M/c, com o tempo de espera, o tempo no sistema, o tamanho da fila e a utilização;
- os valores teóricos das mesmas medidas, com a fórmula C de Erlang para vários atendentes;
- a comparação dos dois em várias cargas, com intervalos de confiança de replicações independentes;
- gráficos das medidas contra a utilização;
- o modelo, o laço de eventos e as fórmulas, explicados.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run probability-and-statistics/queue-simulation test                                           # ruff e os 81 testes
./run probability-and-statistics/queue-simulation run theory --arrival-rate 2.4 --servers 3 4 5  # as fórmulas, para um dia de chuva
./run probability-and-statistics/queue-simulation run run                                        # um dia, ao lado do regime estacionário
./run probability-and-statistics/queue-simulation run events --servers 2 --arrival-rate 1.6      # o laço de eventos, volta por volta
./run probability-and-statistics/queue-simulation run watch --delay 0.5                          # e desenhado, como uma animação
./run probability-and-statistics/queue-simulation run compare                                    # simulação e teoria, em cinco cargas
./run probability-and-statistics/queue-simulation run compare --servers 3 --loads 0.5 0.8        # o mesmo para a M/M/3
./run probability-and-statistics/queue-simulation run services                                   # M/M/1, M/D/1 e outras duas M/G/1
./run probability-and-statistics/queue-simulation run empty                                      # uma fila que abre vazia, minuto a minuto
./run probability-and-statistics/queue-simulation run mistakes                                   # cinco maneiras de escrever um intervalo
./run probability-and-statistics/queue-simulation run coverage                                   # com que frequência a certa contém a média
./run probability-and-statistics/queue-simulation run plan                                       # os clientes que uma resposta precisa pede
./run probability-and-statistics/queue-simulation run workload ../../operating-systems/cpu-scheduling/workloads/office-microwave.txt --servers 2
./run probability-and-statistics/queue-simulation run plot                                       # três gráficos SVG em build/plots
./run probability-and-statistics/queue-simulation demo                                           # nove cenas, cada uma conferida
./run probability-and-statistics/queue-simulation shell                                          # um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. `--service` é `exponential`, `constant`, `erlang` ou
`mixture`. `--runs`, `--customers` e `--seed` dão o tamanho de uma simulação, e `--level` o nível de um intervalo. `--no-color`
(antes do comando) ou a variável `NO_COLOR` desliga as cores, e `python -m queueing --help` lista os comandos.

### Nativamente

| Sistema | Requisitos | Comandos, a partir desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo e `pip install numpy`; `pip install scipy` para os testes e `matplotlib` para o `plot`; ruff para as checagens de formato e de lint | `python3 -m queueing compare`, `python3 -m queueing demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | os mesmos | os mesmos |
| Windows | os mesmos, no PowerShell, ou `uv` | `uv run --no-project --with numpy python -m queueing demo` e `uv run --no-project --with numpy --with scipy --with matplotlib python -m unittest discover -s tests -v` |

Os testes e todos os comandos deste README rodaram no contêiner (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, matplotlib 3.11.2,
ruff 0.17.6). Nada rodou nativamente: a máquina Windows deste trabalho só tem Python pelo `uv`, sem NumPy.

### Exemplo

Dois balcões, as primeiras voltas do laço de eventos (`run events --servers 2 --arrival-rate 1.6`). A3 é a chegada do cliente 3, e
D3 é a saída dele:

```text
clock  event  busy  in line  event list
0.30      A1     1        0  0.31 A2, 1.41 D1
0.31      A2     2        0  0.49 D2, 1.41 D1, 1.99 A3
0.49      D2     1        0  1.41 D1, 1.99 A3
1.41      D1     0        0  1.99 A3
1.99      A3     1        0  2.46 A4, 4.83 D3
```

O desenho que o `watch` faz um pouco depois:

```text
    4.58  customer 6 arrives and joins the line
          counter 1  [##################..]  customer 3, until 4.83
          counter 2  [##############......]  customer 4, until 5.43
          line       5 6
          so far     4 called, after 0.00 of waiting on average
```

## Conceitos

- **O modelo.** Os clientes chegam com uma taxa $\lambda$, e cada um dos $c$ atendentes atende com uma taxa $\mu$. Há uma fila só,
  e o primeiro que chega é o primeiro atendido. A carga é $\rho = \lambda/(c\mu)$, e abaixo de 1 as médias se acomodam.
- **O laço de eventos.** Um heap tem os eventos futuros. O laço tira o primeiro, leva o relógio até ele e o deixa agendar outros,
  com custo $O(\log c)$ por evento. Quando vários eventos dividem um instante, as saídas vão primeiro, e depois a ordem em que
  eles foram agendados.
- **As contas.** As esperas vêm dos instantes de cada cliente, e os tamanhos e a utilização vêm do tempo com cada número de
  clientes dentro. A **lei de Little**, $L = \lambda W$, diz que as duas concordam.
- **M/M/1.** A espera é $W_q = \rho/(\mu - \lambda)$, e há $L = \rho/(1 - \rho)$ dentro.
- **M/M/c.** A parte que espera é a **fórmula C de Erlang**, que vem da recorrência da B de Erlang:
  $B_k = a B_{k-1}/(k + a B_{k-1})$ com $a = \lambda/\mu$ e $B_0 = 1$, e então $C = B_c/(1 - \rho(1 - B_c))$. A espera é
  $W_q = C/(c\mu - \lambda)$.
- **M/G/1.** A **fórmula de Pollaczek-Khinchine**, $W_q = \lambda \mathrm{E}[S^2]/(2(1 - \rho))$, para atendimentos com qualquer
  distribuição.
- **Replicações independentes.** A fila roda 20 vezes, com outros números aleatórios. Cada execução dá uma média, e as 20 médias
  entram num intervalo t.

A explicação completa, com uma fila resolvida à mão e os gráficos, está em [Filas e simulação de eventos
discretos](../notes/queueing.pt-BR.md).

### O aquecimento

A fila abre vazia, e o regime estacionário não. Cada execução joga fora os primeiros

```math
5 \left( \frac1\mu + \frac{1 + v}{2} \cdot \frac{1}{(\sqrt{c\mu} - \sqrt\lambda)^2} \right)
```

minutos, cinco vezes um atendimento e um tempo de relaxação, em que $v$ é o quadrado do coeficiente de variação dos atendimentos.
Para a M/M/1 com carga 0,8 são 454 minutos. Depois ela conta um número de clientes e um tempo que foram escolhidos antes da
execução, para que nenhuma média seja a razão de dois números aleatórios. No fim do aquecimento o número médio exato de clientes
dentro da M/M/c está a 0,5% do regime estacionário, e a fila a 1%: um teste confere isso para 1 a 30 atendentes e cargas de 0,3 a
0,95, com a cadeia de Markov e sem simular.

## Resultados

M/M/1, 20 execuções com 20.000 clientes cada depois do aquecimento (`run compare`). A meia largura é a do intervalo de 95%, e os
30 intervalos do relatório, para seis medidas, contêm a teoria:

| Carga | $W_q$, teoria | Simulada | Meia largura |
|---:|---:|---:|---:|
| 0,3 | 0,42857 | 0,42703 | 0,0062871 |
| 0,5 | 1 | 0,99551 | 0,016031 |
| 0,7 | 2,3333 | 2,3288 | 0,051559 |
| 0,8 | 4 | 4,015 | 0,11256 |
| 0,9 | 9 | 8,8588 | 0,5505 |

Em quantos de 1.000 experimentos um intervalo de 95% conteve a espera média, com carga 0,8 e 40.000 clientes em cada experimento
(`run mistakes`):

| Receita | Conteve |
|---|---:|
| uma execução, cada espera como independente | 18,40% |
| 200 execuções curtas, desde a sala vazia | 12,50% |
| 20 execuções, desde a sala vazia | 91,10% |
| 20 execuções, depois de um aquecimento | 92,30% |
| uma execução, um aquecimento, 20 lotes | 93,20% |

E com as 20 execuções de 20.000 clientes que o `compare` usa (`run coverage --customers 20000 --experiments 1000`, que leva um ou
dois minutos):

| Carga | Conteve | Erro padrão |
|---:|---:|---:|
| 0,5 | 95,70% | 0,64% |
| 0,8 | 94,60% | 0,71% |
| 0,9 | 93,90% | 0,76% |

Com menos clientes ele fica aquém: 500 em cada execução, com carga 0,9, dão 88,00%.

## A fila do escalonador de CPU

Uma CPU e a sua fila de prontos são uma fila com um atendente. O comando `workload` lê os arquivos do
[cpu-scheduling](../../operating-systems/cpu-scheduling/README.pt-BR.md), e atende os processos por ordem de chegada, com um
atendente ou com mais. Com `--csv` ele imprime as mesmas linhas que `schedule run --policy fcfs --csv`.

O escalonador é escrito em C, e a imagem do Python não tem compilador de C. Por isso a comparação é feita em dois passos:

1. [c-checks](c-checks/README.pt-BR.md) é um trabalho pequeno na imagem `c-cpp`. Ele compila o escalonador, do jeito que ele é,
   manda 300 cargas sorteadas pelos dois programas, e confere que os arquivos de `tests/cpu-scheduling/` são o que o escalonador
   imprime agora.
2. Os testes deste trabalho comparam a fila com esses arquivos, até o último byte.

Cinco almoços e um micro-ondas esperam 5,80 minutos em média, e com um segundo micro-ondas 1,00.

## Testes

`tests/run-tests.sh` roda três checagens: `ruff format --check`, `ruff check` com as regras de `ruff.toml`, e os 81 testes de
`tests/` com unittest, cada um com o nome do que mostra:

- `test_engine.py`: a regra dos empates, a fila que o texto de conceitos resolve à mão, 300 filas em minutos inteiros contra
  outros dois algoritmos (as recorrências de Lindley e de Kiefer e Wolfowitz) sem nenhuma tolerância, o relógio contra uma
  contagem minuto a minuto, e a lei de Little, exatamente. Com zero clientes não há eventos nem médias;
- `test_theory.py`: B e C de Erlang contra somas de frações exatas, para 1 a 12 atendentes e para 200, e contra o SciPy para
  5.000; as partes do tempo; a variância de uma média no tempo contra álgebra linear; o número de clientes dentro, instante a
  instante, contra a exponencial de uma matriz; uma carga de 1 ou mais;
- `test_experiment.py`: a simulação ao lado das fórmulas, os atendimentos, o aquecimento, a cobertura dos intervalos e das
  receitas erradas, e dois modelos errados que a comparação tem de rejeitar;
- `test_workload.py`: os arquivos do escalonador, e o que é recusado neles;
- `test_note.py`: os números, as tabelas e os gráficos do texto de conceitos e deste README, nas duas línguas. A cobertura com 20.000
  clientes vem de um relatório guardado, que `python tests/test_cli.py --record` faz de novo;
- `test_cli.py`: a interface de ponta a ponta, os relatórios contra `tests/expected/`, as mensagens para valores errados, as
  cores, a animação, a demonstração e os gráficos.

**A tolerância.** A teoria tem de estar dentro de um intervalo t tão largo que um programa certo o erra uma vez em um milhão de
comparações: com 20 execuções ele é de 3 a 4 vezes mais largo que o de 95%. As médias no tempo também são conferidas com os erros
padrão que a teoria dá, em vez dos que as execuções mostram. Assim, um programa certo passa com praticamente qualquer semente, e
as sementes são fixas. Os testes passaram com outros 24 conjuntos de sementes. Um atendente 5% mais lento do que a teoria diz não
passa.

**Até que carga.** A simulação é comparada com as fórmulas em cargas de até 0,9, com 1 e 3 atendentes, e em 0,8 com 10. Acima
disso uma execução leva tempo demais para dizer alguma coisa: com 0,99 só o aquecimento tem 197.014 clientes. As fórmulas e as
médias exatas são conferidas até 0,95, e algumas até 0,99.

```sh
./run probability-and-statistics/queue-simulation test
```

## Limitações

- O intervalo do `compare` fica um pouco aquém do seu nível perto de uma carga de 1, como a cobertura acima mostra. Os clientes
  dele não crescem com a carga: `plan` diz quantos seriam precisos.
- `compare`, `services` e `mistakes` recusam uma carga de 1 ou mais, em que não há média para achar. `run` e `empty` mostram uma
  fila assim.
- Não há fórmula para a M/G/c com mais de um atendente, e o `compare` a recusa. O `run` a simula.
- As chegadas são de Poisson, a fila não tem limite, ninguém desiste, e a ordem é sempre a de chegada. Outras ordens estão no
  [escalonador de CPU](../../operating-systems/cpu-scheduling/README.pt-BR.md).
- A regra do aquecimento é conferida com médias exatas para atendimentos exponenciais. Para os outros ela é uma regra prática, e
  um teste olha a primeira espera depois dele.
- Com números reais, os empates têm probabilidade 0. Eles importam para cargas em unidades inteiras de tempo, em que a regra acima
  foi escolhida e é uma entre várias possíveis.
- O laço de eventos é Python puro, com cerca de um milhão de eventos em um ou dois segundos. Uma execução tem no máximo 5.000.000
  de clientes, e até 1.000 atendentes.
- Os números das tabelas dependem do gerador do NumPy, que não promete os mesmos sorteios em todas as versões futuras. Se eles
  mudarem, `python tests/test_cli.py --record` grava `tests/expected/` de novo, e alguns números dos textos têm de ser calculados outra vez.

## Além do que foi pedido

- **A M/D/1 e outras filas M/G/1**, ao lado da fórmula de Pollaczek-Khinchine: `run services`.
- **Uma animação da fila** no terminal, com os balcões e quem é o próximo: `run watch --delay 0.5`.
- **A própria lista de eventos**, depois de cada evento: `run events`.
- **A média exata desde a sala vazia**, em qualquer instante, para cargas abaixo, em cima e acima de 1: `run empty`.
- **Cinco maneiras de escrever um intervalo** com os mesmos clientes, com a parte das vezes em que cada uma acerta:
  `run mistakes`, e `run coverage` para a certa.
- **Os clientes que uma precisão pede**, calculados da cadeia de Markov antes de simular: `run plan`.
- **As cargas do escalonador de CPU**, com os mesmos tempos do programa em C: `run workload`.
- **Uma demonstração roteirizada** em nove cenas, cada uma conferida: `demo`.

## Referências

- CHWIF, L.; MEDINA, A. C. Modelagem e simulação de eventos discretos: teoria & aplicações. 2. ed. Autores, 2007.
- FREITAS FILHO, P. J. Introdução à modelagem e simulação de sistemas: com aplicações em Arena. 2. ed. Visual Books, 2008.
- POLLACZEK, F. Über eine Aufgabe der Wahrscheinlichkeitstheorie. I. Mathematische Zeitschrift, 32(1), 64-100, 1930.
- LINDLEY, D. V. The theory of queues with a single server. Mathematical Proceedings of the Cambridge Philosophical Society,
  48(2), 277-289, 1952.
- JENSEN, A. Markoff chains as an aid in the study of Markoff processes. Scandinavian Actuarial Journal, 1953(sup1), 87-91, 1953.
- KIEFER, J.; WOLFOWITZ, J. On the theory of queues with many servers. Transactions of the American Mathematical Society, 78(1),
  1-18, 1955.
- WHITT, W. Planning queueing simulations. Management Science, 35(11), 1341-1366, 1989.
- WHITT, W. Asymptotic formulas for Markov processes with applications to simulation. Operations Research, 40(2), 279-291, 1992.

Onde e quando cada item foi conferido está nas [referências de probabilidade e
estatística](../../docs/references/probability-and-statistics.md).
