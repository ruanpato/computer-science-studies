[English](README.md) · **Português**

# Probabilidade e estatística

Uma calculadora da distribuição binomial: a probabilidade de exatamente $x$ sucessos em $n$ tentativas
independentes, e de no máximo, menos de, no mínimo ou mais de $x$ deles. Ela tem três versões, em C e em
Fortran no terminal e em TypeScript no navegador, conferidas com os mesmos casos e com aritmética exata. Cada
pasta abaixo é um trabalho, com o seu README e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [binomial-distribution/cli](binomial-distribution/cli/README.pt-BR.md) | a calculadora em C e em Fortran, que pede $n \le 20$, $x$, $p$ e uma condição e imprime $P(X = x)$, $P(X \le x)$, $P(X \ge x)$ ou as cinco probabilidades em torno de $x$; os dois programas imprimem as mesmas linhas, byte a byte | `c-cpp` |
| [binomial-distribution/web](binomial-distribution/web/README.pt-BR.md) | a calculadora como uma página em TypeScript sem framework, para $n \le 1000$, com as cinco probabilidades, a média, a variância, um gráfico da distribuição e exemplos inventados | `node` |

A pasta [binomial-distribution](binomial-distribution/README.pt-BR.md) reúne as três versões e os casos comuns
que as conferem.

Da raiz do repositório:

```sh
./run probability-and-statistics/binomial-distribution/cli test              # compila os dois programas e roda as 39 conferências
./run probability-and-statistics/binomial-distribution/cli run --fortran     # roda a calculadora em Fortran; sem --fortran, a em C
./run probability-and-statistics/binomial-distribution/web test              # compila a página e roda as 7 conferências
./run probability-and-statistics/binomial-distribution/web demo              # passa os exemplos da página no terminal
./run --all test                                                             # testa todos os trabalhos do repositório
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O README de cada trabalho dá os comandos
nativos.

## Conceitos

| Texto | O que explica |
|---|---|
| [Distribuição binomial](notes/binomial-distribution.pt-BR.md) | as tentativas de Bernoulli, a fórmula de $P(X = x)$, as probabilidades acumuladas, a média $np$ e a variância $np(1-p)$, e o cálculo com logaritmos para $n$ grande, com exemplos resolvidos a partir dos casos de teste da calculadora |

Os livros estão nas [referências de probabilidade e estatística](../docs/references/probability-and-statistics.md).
