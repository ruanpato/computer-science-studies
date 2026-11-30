[English](README.md) · **Português**

# Probabilidade e estatística

Uma calculadora da distribuição binomial: a probabilidade de exatamente $x$ sucessos em $n$ tentativas
independentes, e de no máximo ou no mínimo $x$ deles. Ela tem três versões, das quais o programa em C no
terminal é a que funciona; o programa em Fortran e a página web estão inacabados. Cada pasta abaixo é um
trabalho, com o seu README e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [binomial-distribution/cli](binomial-distribution/cli/README.pt-BR.md) | a calculadora em C, que pede $n$, $x$, $p$ e uma condição e imprime $P(X = x)$, $P(X \le x)$, $P(X \ge x)$ ou as cinco probabilidades em torno de $x$; a versão em Fortran ao lado ainda não compila | `c-cpp` |
| [binomial-distribution/web](binomial-distribution/web/README.pt-BR.md) | o começo da calculadora como uma página React em TypeScript, que mostra o título e tem um formulário inacabado | `node` |

A pasta [binomial-distribution](binomial-distribution/README.pt-BR.md) diz o que cada versão faz hoje.

Da raiz do repositório:

```sh
./run probability-and-statistics/binomial-distribution/cli test    # compila, confere o formato e roda as 22 conferências
./run probability-and-statistics/binomial-distribution/cli run     # roda a calculadora em C
./run probability-and-statistics/binomial-distribution/web test    # confere o formato, o lint e os imports da página
./run --all test                                                   # testa todos os trabalhos do repositório
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O README de cada trabalho dá os comandos
nativos.

## Conceitos

| Texto | O que explica |
|---|---|
| [Distribuição binomial](notes/binomial-distribution.pt-BR.md) | as tentativas de Bernoulli, a fórmula de $P(X = x)$, as probabilidades acumuladas, a média $np$ e a variância $np(1-p)$, com exemplos resolvidos a partir dos casos de teste da calculadora |

Os livros estão nas [referências de probabilidade e estatística](../docs/references/probability-and-statistics.md).
