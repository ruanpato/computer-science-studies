[English](README.md) · **Português**

# Distribuição binomial

Uma calculadora da distribuição binomial em três versões. Dados o número de tentativas $n$, o número de
sucessos $x$ e a probabilidade de sucesso $p$, ela dá

```math
P(X = x) = \binom{n}{x}\, p^x\, (1 - p)^{n - x} = \frac{n!}{x!\,(n - x)!}\, p^x\, q^{n - x}, \qquad q = 1 - p,
```

e as somas dela para no máximo, menos de, no mínimo e mais de $x$ sucessos.

| Versão | Pasta | O que faz |
|---|---|---|
| C, no terminal | [cli](cli/README.pt-BR.md), `binomial_distribution.c` | pede $n \le 20$, $x$, $p$ e uma condição, e imprime a probabilidade pedida ou as cinco |
| Fortran, no terminal | [cli](cli/README.pt-BR.md), `binomial_distribution.f90` | as mesmas perguntas, conferências e saída do programa em C, byte a byte |
| TypeScript, no navegador | [web](web/README.pt-BR.md) | um formulário para $n \le 1000$ que mostra as cinco probabilidades, a média, a variância e um gráfico da distribuição enquanto se digita |

## Casos comuns

O [`tests/cases.tsv`](tests/cases.tsv) guarda 13 casos, cada um com $n$, $x$ e $p$ e as cinco probabilidades
$P(X = x)$, $P(X \le x)$, $P(X < x)$, $P(X \ge x)$ e $P(X > x)$, escritas como o double mais próximo do valor
exato. O [`tests/compare.py`](tests/compare.py) confere o arquivo e as três versões:

1. calcula de novo as cinco probabilidades com aritmética racional exata, com `math.comb` e `Fraction` do
   Python, e confere que o arquivo as guarda;
2. dá os mesmos $n$, $x$ e $p$ a cada versão, nos 13 casos e numa varredura de todo $x$ de todo $n$ de 1 a 20
   para $p = 0.1$, $0.5$ e $0.73$, 690 entradas;
3. falha quando um valor difere do exato mais do que a tolerância da sua versão: metade da sexta casa
   decimal para os programas em C e Fortran, que imprimem seis casas, e $10^{-12}$ relativo para a versão
   web, que devolve doubles.

Os programas em C e Fortran rodam na imagem `c-cpp` e a versão web na imagem `node`, então o teste de cada
trabalho roda o script nas suas versões; nativamente, no Linux ou no macOS com as três compiladas, um comando roda em todas.

```sh
./run probability-and-statistics/binomial-distribution/cli test    # C e Fortran: 38 conferências, depois os casos comuns
./run probability-and-statistics/binomial-distribution/web test    # web: 6 conferências, depois os casos comuns
python3 tests/compare.py                                           # nativamente, desta pasta, as três versões
```

```text
$ python3 tests/compare.py
ok      cases: the 13 cases of cases.tsv hold the exact values
ok      c: 13 shared cases, largest difference 5.0e-07 (tolerance 5e-7, half of the sixth decimal)
ok      c: 690 points of the sweep, every x of every n <= 20 for p = 0.1, 0.5, 0.73, largest difference 5.0e-07 (tolerance 5e-7, half of the sixth decimal)
ok      fortran: 13 shared cases, largest difference 5.0e-07 (tolerance 5e-7, half of the sixth decimal)
ok      fortran: 690 points of the sweep, every x of every n <= 20 for p = 0.1, 0.5, 0.73, largest difference 5.0e-07 (tolerance 5e-7, half of the sixth decimal)
ok      web: 13 shared cases, largest difference 4.7e-15 (tolerance relative 1e-12)
ok      web: 690 points of the sweep, every x of every n <= 20 for p = 0.1, 0.5, 0.73, largest difference 7.5e-15 (tolerance relative 1e-12)
```

O `python3 tests/compare.py --write` calcula de novo as cinco colunas do `cases.tsv` a partir de $n$, $x$ e $p$,
depois que um caso é acrescentado.

## Como rodar cada versão

```sh
./run probability-and-statistics/binomial-distribution/cli run              # a calculadora em C
./run probability-and-statistics/binomial-distribution/cli run --fortran    # a calculadora em Fortran
./run probability-and-statistics/binomial-distribution/cli demo             # quatro cenas pelos dois programas
./run probability-and-statistics/binomial-distribution/web build            # gera web/build/page/index.html, que abre no navegador
./run probability-and-statistics/binomial-distribution/web demo             # os exemplos da página, no terminal
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. O README de cada versão dá os comandos
nativos.

A fórmula, as probabilidades acumuladas, a média, a variância e o cálculo com logaritmos estão explicados, com
exemplos resolvidos a partir dos casos de teste, em [distribuição binomial](../notes/binomial-distribution.pt-BR.md).

Com $p$ desconhecido, a mesma verossimilhança atualiza uma priori Beta numa posteriori Beta no
[modelo Beta-Binomial](../../self-study/bayesian-and-stochastic/beta-binomial/README.pt-BR.md), que confere
a verossimilhança dele com os casos comuns acima. Como um intervalo para $p$ se comporta, amostra após amostra, é
simulado em [simulação de Monte Carlo](../monte-carlo/README.pt-BR.md).
