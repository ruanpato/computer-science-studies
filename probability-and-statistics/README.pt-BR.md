[English](README.md) · **Português**

# Probabilidade e estatística

Uma calculadora da distribuição binomial: a probabilidade de exatamente $x$ sucessos em $n$ tentativas
independentes, e de no máximo, menos de, no mínimo ou mais de $x$ deles. Ela tem três versões, em C e em
Fortran no terminal e em TypeScript no navegador, conferidas com os mesmos casos e com aritmética exata. E
simulações: distribuições sorteadas a partir de números uniformes, o teorema central do limite, intervalos de
confiança e testes, cada promessa conferida contando. E algoritmos que jogam dados, com a análise da sorte deles.
E filas, simuladas evento por evento e ao lado das fórmulas da teoria das filas. Cada pasta abaixo é um trabalho, com o seu README e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [binomial-distribution/cli](binomial-distribution/cli/README.pt-BR.md) | a calculadora em C e em Fortran, que pede $n \le 20$, $x$, $p$ e uma condição e imprime $P(X = x)$, $P(X \le x)$, $P(X \ge x)$ ou as cinco probabilidades em torno de $x$; os dois programas imprimem as mesmas linhas, byte a byte | `c-cpp` |
| [binomial-distribution/web](binomial-distribution/web/README.pt-BR.md) | a calculadora como uma página em TypeScript sem framework, para $n \le 1000$, com as cinco probabilidades, a média, a variância, um gráfico da distribuição e exemplos inventados | `node` |
| [monte-carlo](monte-carlo/README.pt-BR.md) | o pacote `montecarlo` em Python e NumPy: a Poisson, a normal e a exponencial a partir de números uniformes, o teorema central do limite com cinco fontes e uma página interativa, estimativas cujo erro diminui, intervalos para uma média e para uma proporção com a cobertura deles, o bootstrap, e os testes z e t com os seus erros, o seu poder e o custo de espiar | `python` |
| [randomised-algorithms](randomised-algorithms/README.pt-BR.md) | o pacote `randomised` em Python: o quicksort com pivô sorteado e a lei das comparações dele, o teste de Miller-Rabin com os seus mentirosos, primos para o programa de RSA deste repositório, um filtro de Bloom com a taxa exata de falsos positivos, e a amostragem com reservatório; a tolerância de cada medida é calculada a partir da probabilidade de um alarme falso | `python` |
| [randomised-algorithms/c-checks](randomised-algorithms/c-checks/README.pt-BR.md) | chaves de primos sorteados que passam por `security/rsa/rsa.c` nas duas direções, e o formato do filtro de Bloom escrito em C, com os mesmos bytes | `c-cpp` |
| [queue-simulation](queue-simulation/README.pt-BR.md) | o pacote `queueing` em Python: uma lista de eventos e um relógio, filas com um atendente e com vários, com atendimentos exponenciais e outros, ao lado das fórmulas da M/M/1, da M/M/c (C de Erlang) e da M/G/1 (Pollaczek-Khinchine); execuções independentes com um aquecimento, a cobertura dos intervalos delas e a dos errados, e uma animação da fila | `python` |
| [queue-simulation/c-checks](queue-simulation/c-checks/README.pt-BR.md) | a fila simulada ao lado do escalonador de CPU em C de `operating-systems/cpu-scheduling`: as mesmas cargas, e os mesmos tempos | `c-cpp` |

A pasta [binomial-distribution](binomial-distribution/README.pt-BR.md) reúne as três versões e os casos comuns
que as conferem.

Da raiz do repositório:

```sh
./run probability-and-statistics/binomial-distribution/cli test              # compila os dois programas e roda as 39 conferências
./run probability-and-statistics/binomial-distribution/cli run --fortran     # roda a calculadora em Fortran; sem --fortran, a em C
./run probability-and-statistics/binomial-distribution/web test              # compila a página e roda as 7 conferências
./run probability-and-statistics/binomial-distribution/web demo              # passa os exemplos da página no terminal
./run probability-and-statistics/monte-carlo test                            # ruff e os 72 testes
./run probability-and-statistics/monte-carlo demo                            # dez cenas, cada uma conferida
./run probability-and-statistics/randomised-algorithms test                  # ruff e os 97 testes
./run probability-and-statistics/randomised-algorithms demo                  # oito cenas, cada uma conferida
./run probability-and-statistics/randomised-algorithms/c-checks test         # as chaves e o filtro ao lado de programas em C
./run probability-and-statistics/queue-simulation test                       # ruff e os 81 testes
./run probability-and-statistics/queue-simulation demo                       # nove cenas, cada uma conferida
./run probability-and-statistics/queue-simulation/c-checks test              # a fila ao lado do escalonador de CPU
./run --all test                                                             # testa todos os trabalhos do repositório
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O README de cada trabalho dá os comandos
nativos.

## Conceitos

| Texto | O que explica |
|---|---|
| [Distribuição binomial](notes/binomial-distribution.pt-BR.md) | as tentativas de Bernoulli, a fórmula de $P(X = x)$, as probabilidades acumuladas, a média $np$ e a variância $np(1-p)$, e o cálculo com logaritmos para $n$ grande, com exemplos resolvidos a partir dos casos de teste da calculadora |
| [Distribuições, o teorema central do limite e Monte Carlo](notes/monte-carlo-simulation.pt-BR.md) | a Poisson, a exponencial e a normal, como um número uniforme vira cada uma delas, por que a média de muitos sorteios é quase normal e quando não é, e como calcular um número fazendo médias |
| [Intervalos de confiança e testes](notes/intervals-and-tests.pt-BR.md) | o que 95% prometem, a t, os intervalos para uma proporção e onde o usual falha, o bootstrap, o p-valor, os dois erros, o poder e espiar |
| [Algoritmos aleatorizados](notes/randomised-algorithms.pt-BR.md) | o número esperado de comparações do quicksort e o espalhamento dele, por que o teste de Miller-Rabin funciona e quantas bases mentem, a taxa de falsos positivos de um filtro de Bloom, por que um reservatório é justo, e como testar um programa que joga dados |
| [Filas e simulação de eventos discretos](notes/queueing.pt-BR.md) | o laço de eventos resolvido à mão, a lei de Little, a M/M/1, a fórmula C de Erlang sem estourar, a fórmula de Pollaczek-Khinchine, o aquecimento, as replicações independentes, e por que a média de esperas vizinhas engana |

Os livros e artigos estão nas [referências de probabilidade e estatística](../docs/references/probability-and-statistics.md).
