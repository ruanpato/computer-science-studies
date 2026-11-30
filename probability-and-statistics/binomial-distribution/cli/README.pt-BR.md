[English](README.md) · **Português**

# Calculadora binomial no terminal

Dois programas, um em C e um em Fortran, que pedem o número de tentativas $n$, o número de sucessos $x$ e a
probabilidade de sucesso $p$, e imprimem a probabilidade binomial de exatamente $x$ sucessos, de no máximo
$x$, de no mínimo $x$, ou as cinco probabilidades em torno de $x$ de uma vez. Os dois fazem as mesmas
perguntas, recusam as mesmas entradas e imprimem as mesmas linhas, byte a byte.

| | |
|---|---|
| Área | [Probabilidade e estatística](../../README.pt-BR.md) |
| Linguagem e ferramentas | C (GNU C11), GCC, Make, clang-format, Valgrind (Memcheck); Fortran 2018, gfortran, fprettify; Python 3 para os casos comuns |
| Roda em | `c-cpp` |

## O que pede

Uma calculadora da distribuição binomial no terminal, em C e em Fortran. Ela lê quatro valores, um depois do
outro, e imprime a probabilidade pedida, como fração e como porcentagem.

- $n$, o número de tentativas, um número inteiro de 1 a 20;
- $x$, o número de sucessos, um número inteiro de 0 a $n$;
- $p$, a probabilidade de sucesso numa tentativa, no intervalo $[0, 1]$; o programa imprime $q = 1 - p$;
- uma condição: `0` para $P(X = x)$, `1` para $P(X \le x)$, `2` para $P(X \ge x)$, ou `-1` para as cinco,
  $P(X = x)$, $P(X \le x)$, $P(X < x)$, $P(X \ge x)$ e $P(X > x)$;
- uma entrada fora do intervalo, ou que não é um número, para o programa com uma mensagem em vermelho e
  código de saída 1.

| Versão | Arquivo | Números |
|---|---|---|
| C | `binomial_distribution.c` | `long double` para $n$, $x$, $p$ e as probabilidades; os fatoriais em `long long int` |
| Fortran | `binomial_distribution.f90` | `real(16)`, precisão quádrupla, para $n$, $x$, $p$ e as probabilidades; os fatoriais em inteiros de 64 bits |

A [versão web](../web/README.pt-BR.md) oferece as mesmas probabilidades no navegador, para $n$ até 1000.

## Como rodar

### Em contêiner

Da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run probability-and-statistics/binomial-distribution/cli test              # compila os dois, confere o formato e roda as 39 conferências
./run probability-and-statistics/binomial-distribution/cli run               # roda a calculadora em C
./run probability-and-statistics/binomial-distribution/cli run --fortran     # roda a calculadora em Fortran
./run probability-and-statistics/binomial-distribution/cli demo              # passa quatro cenas pelos dois programas
./run probability-and-statistics/binomial-distribution/cli build             # só compila o build/binomial-distribution e o build/binomial-distribution-fortran
./run probability-and-statistics/binomial-distribution/cli shell             # abre um shell na imagem c-cpp
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. A entrada também pode vir de um pipe, um
valor por linha:

```sh
printf '5\n2\n0.1\n0\n' | ./run probability-and-statistics/binomial-distribution/cli run --fortran
```

### Nativamente

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc`, `gfortran` e `make` do gerenciador de pacotes; `clang-format`, `valgrind`, `fprettify` e Python 3 para os testes | `make`, depois `build/binomial-distribution` ou `build/binomial-distribution-fortran`; `make test`; `sh demo.sh` |
| macOS | as ferramentas de linha de comando do Xcode (`xcode-select --install`) e o gfortran (por exemplo `brew install gcc`) | os comandos do Linux |
| Windows | WSL, com os requisitos do Linux | os comandos do Linux |

Os comandos foram conferidos no Linux, dentro do contêiner (GCC 14.2, gfortran 14.2, clang-format 19.1,
Valgrind 3.24, fprettify 0.3.7, Python 3.13), e não no macOS nem no Windows.

### Exemplo

O caso de teste `at-least-3-of-5`, dado por um pipe e sem as cores; o programa em Fortran imprime exatamente o
mesmo. As perguntas vêm uma atrás da outra numa linha só, porque os valores vêm do pipe e não aparecem na tela:

```text
$ printf '5\n3\n0.55\n2\n' | ./run probability-and-statistics/binomial-distribution/cli run --fortran
Please enter the values:
{n} Number of trials (e.g. 10) -> {x} Number of successes desired (e.g. 5) -> {p} Probability of getting success in one trial (e.g. 0.5) -> {q} Probability of getting a failure in one trial -> 0.450000

Choose a condition [0 for = | 1 for <= | 2 for >= | -1 for 'all'] (e.g. 0) 
-> 
P(x>=3.000000) = 0.593127 = 59.31%

-------------------------
- n: 5.000000
- x: 3.000000
- p: 0.550000
- q: 0.450000
```

O `./run probability-and-statistics/binomial-distribution/cli demo` passa quatro cenas com dados inventados (um
gato de escritório que quebra canecas, uma goleira, um bilhete de loteria que nunca ganha e uma padaria que
pede croissants demais), mostra o que o programa em C imprime em cada uma, confere que o programa em Fortran
imprime o mesmo e termina com `All 4 scenes passed: the C and Fortran versions agree.`

## Conceitos

- **Distribuição binomial.** O número de sucessos $X$ em $n$ tentativas independentes, cada uma com
  probabilidade de sucesso $p$, tem $P(X = x) = \binom{n}{x} p^x (1-p)^{n-x}$. Os dois programas calculam o
  coeficiente binomial a partir de três fatoriais, como uma divisão exata de inteiros, e o multiplicam pelas
  duas potências.
- **Probabilidades acumuladas.** $P(X \le x)$ e $P(X \ge x)$ são somas da fórmula em $0..x$ e em $x..n$; as
  estritas deixam de fora o termo de $x$. Uma soma leva $O(n^2)$ multiplicações, porque cada termo calcula
  os fatoriais de novo.
- **O limite $n \le 20$.** $20! \approx 2.43 \times 10^{18}$ é o maior fatorial que cabe num inteiro de 64
  bits; $21!$ não cabe.
- **A mesma saída em duas linguagens.** O programa em Fortran escreve cada pergunta com `advance='no'`, cada
  número com o descritor `F48.6` sem os espaços da esquerda, como o `%Lf` do C escreve, e para com
  `stop 1, quiet = .true.`, que define o código de saída sem imprimir nada.

A explicação completa, com os exemplos resolvidos a partir destes casos de teste, está em
[distribuição binomial](../../notes/binomial-distribution.pt-BR.md).

## Testes

O `tests/run-tests.sh`, que o `make test` roda, dá cada arquivo de `tests/cases/` aos dois programas como
entrada e compara o que cada um imprime, com o código de saída, com o arquivo de mesmo nome em
`tests/expected/`: um arquivo esperado serve aos dois. São 39 conferências:

- `build` e `build-fortran`: as compilações com `gcc -std=gnu11 -Wall -Wextra -Wpedantic` e com
  `gfortran -std=f2018 -Wall -Wextra -pedantic` não imprimem nenhum aviso;
- `format` e `format-fortran`: o `binomial_distribution.c` segue o `.clang-format` do repositório, e o
  `binomial_distribution.f90` segue o fprettify com indentação de 4;
- `memcheck-all` e `memcheck-n-not-a-number`: no Memcheck, o programa em C não lê memória que não definiu,
  com as cinco probabilidades e com uma entrada recusada;
- seis casos de probabilidades, para cada programa: $P(X = 2)$, $P(X \le 2)$ e $P(X \ge 2)$ para $n = 5$ e
  $p = 0.1$, $P(X \ge 3)$ para $n = 5$ e $p = 0.55$, as cinco probabilidades de $x = 13$ para $n = 20$ e
  $p = 0.42$, e de $x = 20$ para $n = 20$ e $p = 1$;
- dez casos de entrada recusada, para cada programa: um $n$ acima de 20, um $x$ acima de $n$ ou abaixo de
  zero, um $p$ acima de 1, uma condição desconhecida, um $n$, $x$ ou $p$ que não é número, e um $n$ ou $x$
  que não é inteiro;
- `shared-cases`: o [`../tests/compare.py`](../README.pt-BR.md#casos-comuns) confere os dois programas com
  aritmética racional exata nos 13 casos comuns das três versões e em mais 690 entradas, todo $x$ de todo
  $n$ até 20 para três valores de $p$, dentro de metade da sexta casa decimal.

```sh
./run probability-and-statistics/binomial-distribution/cli test
```

Cada conferência imprime `ok` ou `FAILED` com uma frase que diz o que ela mostra; uma conferência que falha
imprime a diferença entre o arquivo esperado e o que o programa imprimiu. `sh tests/run-tests.sh --record`
escreve de novo os arquivos esperados a partir do que o programa em C imprime agora.

## Limitações

- $n$ vai só até 20, porque os fatoriais são calculados em inteiros de 64 bits; a versão web, que soma
  logaritmos, vai até 1000.
- A condição oferece $=$, $\le$ e $\ge$ sozinhas; $<$ e $>$ vêm só com a condição `-1`, e não há a
  probabilidade de um intervalo $x_1 \le X \le x_2$.
- As probabilidades saem com seis casas decimais, então uma abaixo de $5 \times 10^{-7}$ aparece como
  `0.000000`; $n$, $x$, $p$ e $q$ também saem com seis casas, como em `5.000000`.
- Os programas não imprimem a média $np$ nem a variância $np(1-p)$; a versão web imprime.
- As cores estão sempre ligadas: os programas não leem `--no-color` nem a variável `NO_COLOR`. O demo tira
  as cores do que mostra quando a saída não é um terminal ou quando `NO_COLOR` está definida.
- Cada execução calcula um conjunto de valores; não há menu para calcular outro.
- O programa em Fortran lê cada valor de uma linha própria, e lê a condição como número inteiro: uma
  condição `1.5` é recusada, onde o programa em C a lê como `1`.

## Além do enunciado

- **Um programa em Fortran que imprime o que o de C imprime, byte a byte**, com as cores, para que um só
  conjunto de arquivos esperados teste os dois: o `sh tests/run-tests.sh` roda cada caso duas vezes.
- **Aritmética exata como juiz**: os casos comuns e uma varredura de 690 entradas são comparados com frações
  calculadas por `math.comb` e `Fraction` do Python, e não com a saída de um dos programas:
  `python3 ../tests/compare.py --versions c,fortran`.
- **Um demo roteirizado**: `./run probability-and-statistics/binomial-distribution/cli demo`.

## Referências

- MAGALHÃES, M. N.; LIMA, A. C. P. Noções de probabilidade e estatística. 7. ed. Edusp, 2011.
- BUSSAB, W. O.; MORETTIN, P. A. Estatística básica. 5. ed. Saraiva, 2002.
- BARBETTA, P. A.; REIS, M. M.; BORNIA, A. C. Estatística para cursos de engenharia e informática. 2. ed. Atlas, 2008.
- FELLER, W. An introduction to probability theory and its applications. 3. ed. Wiley, 1968. v. 1.

Onde e quando cada entrada foi conferida está nas
[referências de probabilidade e estatística](../../../docs/references/probability-and-statistics.md).
