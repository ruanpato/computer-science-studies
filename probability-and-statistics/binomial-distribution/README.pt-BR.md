[English](README.md) · **Português**

# Distribuição binomial

Uma calculadora da distribuição binomial em três versões. Dados o número de tentativas $n$, o número de
sucessos $x$ e a probabilidade de sucesso $p$, ela dá

$$
P(X = x) = \binom{n}{x}\, p^x\, (1 - p)^{n - x} = \frac{n!}{x!\,(n - x)!}\, p^x\, q^{n - x}, \qquad q = 1 - p,
$$

e as somas dela para no máximo e no mínimo $x$ sucessos.

| Versão | Pasta | Situação |
|---|---|---|
| C, no terminal | [cli](cli/README.pt-BR.md) | funciona, com 22 conferências |
| Fortran, no terminal | [cli](cli/README.pt-BR.md), `binomial_distribution.f90` | ainda não compila |
| React, no navegador | [web](web/README.pt-BR.md) | mostra só o título |

As versões em Fortran e web são terminadas na
[#68](https://github.com/ruanpato/computer-science-studies/issues/68).

```sh
./run probability-and-statistics/binomial-distribution/cli test    # compila a versão em C e roda as conferências
./run probability-and-statistics/binomial-distribution/cli run     # roda a calculadora em C
./run probability-and-statistics/binomial-distribution/web test    # confere os fontes da versão web
```

A fórmula, as probabilidades acumuladas, a média e a variância estão explicadas, com exemplos resolvidos a
partir dos casos de teste, em [distribuição binomial](../notes/binomial-distribution.pt-BR.md).
