[English](README.md) · **Português**

# Programas paralelos e o ganho deles

Dois problemas, cada um com um programa sequencial, um com OpenMP e um com MPI: a multiplicação de duas matrizes, que se reparte
sozinha, e a soma de prefixos, que parece impossível de repartir. Todo número de threads e de processos dá os mesmos bits do programa
sequencial. Um estudo mede todos eles, calcula o ganho, a eficiência e a parte serial da lei de Amdahl, e desenha os gráficos.

| | |
|---|---|
| Área | [Sistemas distribuídos](../README.pt-BR.md) |
| Linguagem e ferramentas | C11, OpenMP (GCC 14.2), Open MPI 5.0, Make; Valgrind, sanitizers e `clang-format` nos testes |
| Roda em | `c-cpp` |

Os programas são em C porque o OpenMP e o MPI são definidos para ela, e porque nada na linguagem se põe entre os laços e a memória, que
decide boa parte do que se mede aqui.

## O que pede

- um programa sequencial para cada problema, como referência;
- o mesmo com OpenMP e com MPI, com qualquer número de threads e de processos;
- tempos para vários tamanhos e vários números de trabalhadores, como a mediana de execuções repetidas;
- o ganho e a eficiência tirados desses tempos, com gráficos;
- uma leitura dos resultados com a lei de Amdahl.

## Como rodar

### Em container

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para preparar a primeira vez):

```sh
./run distributed-systems/parallel-speedup test                  # todos os testes
./run distributed-systems/parallel-speedup demo                  # nove cenas, sem entrada
./run distributed-systems/parallel-speedup run study             # todos os tamanhos e trabalhadores; minutos, de preferência calmos
./run distributed-systems/parallel-speedup run study --quick     # o mesmo em pequeno, em segundos
./run distributed-systems/parallel-speedup run multiply --size 512 --workers 1,2,4
./run distributed-systems/parallel-speedup run scan --size 4Mi --workers 1,2,4 --runs 11
./run distributed-systems/parallel-speedup run explain           # a soma de prefixos paralela, passo a passo
./run distributed-systems/parallel-speedup shell                 # um shell na imagem c-cpp
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. Os processos do MPI rodam dentro do mesmo container, que não precisa de
rede para eles.

### Nativo

A partir desta pasta:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc`, `make`, `openmpi-bin` e `libopenmpi-dev` (Debian e Ubuntu); os testes também querem `valgrind`, `clang-format` e `python3` | `make`, `build/speedup study`, `make test`, `make demo` |
| macOS | Homebrew: `gcc` e `open-mpi` (o `gcc` do Xcode é o Clang, sem OpenMP) | `export OMPI_CC=gcc-N`, `make CC=gcc-N` com a versão que o Homebrew instalou no lugar do `N`, depois `build/speedup study` |
| Windows | WSL com uma distribuição Linux | os comandos do Linux, dentro do WSL |

Os comandos foram conferidos dentro do container, e não nativamente em algum sistema. O `make test` é só para Linux: a biblioteca que
faz o papel do OpenMP no Helgrind usa as barreiras do POSIX, que o macOS não tem.

O Open MPI não começa mais processos do que há núcleos, a não ser que alguém mande. O `speedup` manda, com `--oversubscribe`, e acrescenta
`--bind-to none`, para que os processos possam mudar de núcleo como as threads.

### Comandos

```text
multiply     o tempo da multiplicação de duas matrizes aleatórias com vários números de trabalhadores
scan         o mesmo para a soma de prefixos de um vetor de números aleatórios
kernels      as três ordens dos laços da multiplicação, em uma thread
join         o passo entre os processos da soma de prefixos: uma corrente, dobrar a distância e o MPI_Scan
study        tudo isso para vários tamanhos, também com mais trabalho para mais trabalhadores; grava uma tabela e gráficos
report FILE  as tabelas e os gráficos de um estudo gravado antes
explain      a soma de prefixos paralela de alguns números, passo a passo
limits       o que a lei de Amdahl e a contagem das adições permitem
rounding     o que uma soma de prefixos paralela faz com doubles
```

`--size`, `--workers`, `--runs`, `--kernel`, `--join`, `--seed` e `--out` escolhem o que é medido; o `speedup help` os lista. As cores se
desligam com `--no-color` ou com a variável `NO_COLOR`. O código de saída é 1 quando um resultado não é o do programa sequencial ou um
programa não roda, e 2 depois de um erro no comando.

O `speedup` começa sozinho os programas com MPI. Sem ele, serve `mpirun --oversubscribe -n 4 build/speedup-mpi scan --size 1000`.

### Exemplo

```text
$ speedup explain --size 10 --workers 3
The prefix sum of 10 numbers: each one becomes the sum of itself and all before it.

With 3 threads: 4 blocks, one more than threads

              block 0     block 1     block 2     block 3
  numbers     6 2 1       6 8 3       9 5         1 5
  step 1      6 8 9       sum 17      sum 14
              (thread 0)  (thread 1)  (thread 2)
  between                 left: 9     left: 26    left: 40
  step 2                  15 23 26    35 40       41 46
                          (thread 0)  (thread 1)  (thread 2)

  Additions: 10 in the plain loop. Here 15, of which 6 after one another:
  at most 1.67 times as fast, when every addition takes the same time.
  ...
```

## Os programas

| Arquivo | O que tem |
|---|---|
| [`split.h`](src/split.h) | quais linhas ou números são de qual trabalhador |
| [`matrix.c`](src/matrix.c) | as três ordens dos laços, para qualquer parte das linhas |
| [`matrix_openmp.c`](src/matrix_openmp.c), [`matrix_mpi.c`](src/matrix_mpi.c) | quem faz quais linhas; com MPI também `MPI_Scatterv`, `MPI_Bcast` e `MPI_Gatherv` |
| [`scan.c`](src/scan.c) | o laço, e as duas coisas de que um bloco precisa: a soma dele, e as somas de prefixos depois do que está à esquerda |
| [`scan_openmp.c`](src/scan_openmp.c), [`scan_mpi.c`](src/scan_mpi.c) | os dois passos sobre blocos; com MPI também a corrente, a distância dobrada e o `MPI_Scan` |
| [`measure.c`](src/measure.c), [`stats.c`](src/stats.c), [`report.c`](src/report.c), [`chart.c`](src/chart.c) | as execuções, a mediana e a parte serial, as tabelas, e os gráficos em SVG |

## Conceitos

- **Multiplicação de matrizes.** Cada elemento de $c = ab$ é uma soma de $n$ produtos e não precisa de outro elemento. Os
  trabalhadores recebem linhas de $c$. Com $n^3$ produtos e $p$ trabalhadores, o limite do ganho é $p$ quando $p$ divide $n$. Com
  MPI são enviados cerca de $n^2$ números para cada matriz, contra $n^3/p$ produtos de um processo, de modo que matrizes maiores
  sofrem menos com as mensagens.
- **A ordem dos laços.** As três ordens fazem os mesmos produtos. A dos livros desce pelas colunas de $b$, onde cada número está em
  outra linha da cache. A segunda anda pelas linhas, e a terceira faz isso em ladrilhos de 64 × 512 números (256 KiB), que ficam na
  cache até todas as linhas os usarem.
- **Soma de prefixos.** $y_i = x_0 + \dots + x_i$. O laço faz $n$ adições, cada uma à espera da anterior. A versão paralela dá dois
  passos sobre blocos: primeiro a soma de cada bloco, depois as somas de prefixos de cada bloco, que começam com a soma de tudo o
  que está à esquerda. Assim, quase toda adição é feita duas vezes.
- **Ganho e eficiência.** $S_p = T_1 / T_p$ com o tempo $T_1$ do programa sequencial, e $E_p = S_p / p$.
- **Lei de Amdahl.** Com uma parte $f$ do tempo sequencial que não se reparte, $S_p = 1 / (f + (1-f)/p) < 1/f$. Resolvida para $f$,
  ela dá a parte serial que explicaria um ganho medido.

### O que a soma de prefixos pode ganhar

Isso se sabe antes de medir. Com OpenMP há $p + 1$ blocos, dos quais cada thread cuida de um em cada passo. A maior corrente de adições tem
$2n/(p+1)$ delas em vez de $n$:

```math
S_p \le \frac{p + 1}{2} \qquad \text{e com MPI, em que um processo fica com o seu bloco, } S_p \le \frac{p}{2}
```

Então 4 threads são 2,5 vezes mais rápidas no melhor caso, e dois processos nunca são mais rápidos do que um, se toda adição levar o
mesmo tempo. Não é bem assim, como mostram os [resultados](#o-que-a-lei-de-amdahl-diz-e-o-que-não-diz). A coluna `limit` de todas as
tabelas tem esses números, que vêm das adições contadas do trabalhador que mais fez. Os testes conferem as contagens.

### Por que uma soma doubles e a outra inteiros

A multiplicação usa doubles. Um elemento recebe os seus produtos na ordem $k = 0, 1, 2, \dots$ nas três ordens dos laços, e um só
trabalhador faz todos. Os arredondamentos são então sempre os mesmos, e os bits também. (O compilador não pode juntar um produto e uma soma
numa operação com um arredondamento só em alguns lugares e em outros não: é o que faz o `-ffp-contract=off`.)

A soma de prefixos agrupa as adições por blocos. Com doubles, outros blocos arredondam de outro modo, e o resultado dependeria do número de
trabalhadores. O `speedup rounding` mostra isso. Inteiros de 64 bits que dão a volta não têm esse problema: a soma módulo $2^{64}$ é a mesma
para todo agrupamento. Por isso cada execução pode ser comparada com o programa sequencial, bit a bit.

A explicação completa, com exemplos resolvidos, está em [Programas paralelos e o ganho
deles](../notes/parallel-programs-and-speedup.pt-BR.md).

## Resultados

Estas são as tabelas de uma execução de

```sh
./run distributed-systems/parallel-speedup run study
```

num notebook com um Intel Core i7-13620H. Ele tem dez núcleos, dos quais seis são rápidos e rodam duas threads cada, e portanto 16
processadores lógicos. O container roda na máquina virtual do Docker Desktop no Windows, que os mostra como 8 núcleos com duas threads cada,
com 15,8 GB de memória. As caches do segundo nível têm 9,5 MiB ao todo, e a do terceiro, que todos os núcleos dividem, tem 24 MiB. GCC 14.2
com `-O3`.

**Outros programas rodavam ao mesmo tempo.** Eles mantinham ocupados dois ou três dos 16 processadores, e nem sempre os mesmos. Por isso
cada tempo é a mediana de 11 execuções e vem com a mais rápida e a mais lenta, muitas vezes distantes. O que difere por um quinto diz pouco
aqui. A execução anterior, em que os outros ocupavam três ou quatro processadores, teve a mesma forma, com 4,31 em vez de 5,24 para a
multiplicação com 8 threads, e 1,90 em vez de 1,83 para a soma de prefixos. Os seus números serão outros.

O tempo de um programa cobre o cálculo, e no MPI também as cópias entre os processos, mas não o começo do `mpirun` nem o das
threads. Antes de o relógio andar, a equipe está completa e já se encontrou numa barreira. Cada uma das 11 rodadas passa por todos
os programas com threads, de modo que um momento movimentado atinge todos.

### A ordem dos laços

O `speedup kernels` sozinho faz esta parte, em uma thread:

```text
      size  loops      median, ms  ns per product  times the fastest
       256  textbook        10.39           0.619               4.67
       256  rows             4.22           0.252               1.90
       256  blocked          2.22           0.133               1.00
       512  textbook       319.73           2.382              14.89
       512  rows            42.98           0.320               2.00
       512  blocked         21.47           0.160               1.00
      1024  textbook      3623.46           3.375              21.05
      1024  rows           322.44           0.300               1.87
      1024  blocked        172.18           0.160               1.00
```

A ordem dos livros faz os mesmos produtos e leva até 21 vezes mais tempo. De 256 para 512 linhas é que ela mais perde: uma coluna de
$b$ toca então 512 linhas da cache, a 4096 bytes uma da outra, que disputam os mesmos poucos lugares da primeira cache. Andando
pelas linhas isso acaba, e os ladrilhos ganham mais um fator de dois, pois a $b$ de 1024 linhas tem 8 MiB e um ladrilho 256 KiB.
Todos os ganhos abaixo são contra o programa com ladrilhos. Contra o dos livros, tudo pareceria 21 vezes melhor.

### Multiplicação de matrizes, 1024 × 1024

A coluna `serial` é a parte serial que explicaria o ganho pela lei de Amdahl, e `no copies` é o ganho do MPI sem o tempo de enviar
$a$ e $b$ e de juntar $c$. As linhas da distribuição dinâmica estão cortadas aqui. Ela fez pouca diferença: 4,99 com 8 threads e
5,68 com 12.

```text
  program          workers     size     median   fastest   slowest  speedup  limit efficiency   serial no copies
  sequential             1     1024    212.843   170.700   247.306
  OpenMP                 1     1024    189.939   163.122   254.685     1.12   1.00      112 %
  OpenMP                 2     1024     90.206    81.053   129.643     2.36   2.00      118 %  -15.2 %
  OpenMP                 3     1024     70.438    60.282    98.253     3.02   2.99      101 %   -0.4 %
  OpenMP                 4     1024     64.047    49.939    74.331     3.32   4.00       83 %    6.8 %
  OpenMP                 6     1024     50.404    46.893    60.043     4.22   5.99       70 %    8.4 %
  OpenMP                 8     1024     40.611    38.192    54.016     5.24   8.00       66 %    7.5 %
  OpenMP                12     1024     39.325    29.942    76.021     5.41  11.91       45 %   11.1 %
  OpenMP                16     1024     57.512    43.013    90.386     3.70  16.00       23 %   22.2 %
  MPI                    1     1024    164.492   155.221   180.226     1.29   1.00      129 %               1.31
  MPI                    2     1024    104.806    85.180   124.994     2.03   2.00      102 %   -1.5 %      2.08
  MPI                    3     1024     88.448    78.836   106.164     2.41   2.99       80 %   12.3 %      2.50
  MPI                    4     1024     66.132    48.114    84.292     3.22   4.00       80 %    8.1 %      3.49
  MPI                    6     1024     59.252    54.260    62.213     3.59   5.99       60 %   13.4 %      4.02
  MPI                    8     1024     53.131    46.847    67.134     4.01   8.00       50 %   14.2 %      4.55
  MPI                   12     1024     55.955    46.462    78.741     3.80  11.91       32 %   19.6 %      4.67
  MPI                   16     1024    133.135    86.280   199.942     1.60  16.00       10 %   60.1 %      2.36

  The serial part that fits best in Amdahl's law:
  OpenMP                   9.1 %  with 16 workers the law gives  6.78, measured  3.70; never more than 11.0
  OpenMP, dynamic         10.1 %  with 16 workers the law gives  6.38, measured  3.96; never more than 9.9
  MPI                     22.3 %  with 16 workers the law gives  3.68, measured  1.60; never more than 4.5
  MPI without the copies  15.1 %  with 16 workers the law gives  4.89, measured  2.36; never more than 6.6
```

```mermaid
xychart-beta
    title "Multiplicação de 1024 x 1024: ganho"
    x-axis "threads ou processos" ["1", "2", "3", "4", "6", "8", "12", "16"]
    y-axis "vezes mais rápido" 0 --> 16
    line [1.00, 2.00, 2.99, 4.00, 5.99, 8.00, 11.91, 16.00]
    line [1.12, 2.36, 3.02, 3.32, 4.22, 5.24, 5.41, 3.70]
    line [1.29, 2.03, 2.41, 3.22, 3.59, 4.01, 3.80, 1.60]
```

A linha de cima é o limite pelas linhas do trabalhador mais ocupado, a seguinte é o OpenMP, e a de baixo o MPI. Os gráficos do programa, com
legenda, todos os tamanhos e a eficiência, estão em `build/study/` depois de um estudo.

### Soma de prefixos de 32Mi números

```text
  program          workers     size     median   fastest   slowest  speedup  limit efficiency   serial no copies
  sequential             1     32Mi     32.385    28.259    39.231
  OpenMP                 1     32Mi     31.686    30.215    41.373     1.02   1.00      102 %
  OpenMP                 2     32Mi     26.479    23.369    32.523     1.22   1.50       61 %   63.5 %
  OpenMP                 3     32Mi     22.575    19.967    28.763     1.43   2.00       48 %   54.6 %
  OpenMP                 4     32Mi     20.572    19.079    28.028     1.57   2.50       39 %   51.4 %
  OpenMP                 6     32Mi     18.133    17.333    38.181     1.79   3.50       30 %   47.2 %
  OpenMP                 8     32Mi     17.674    15.191    39.367     1.83   4.50       23 %   48.1 %
  OpenMP                12     32Mi     20.602    15.428    47.939     1.57   6.50       13 %   60.3 %
  OpenMP                16     32Mi     49.002    37.386    69.215     0.66   8.50        4 %  > 100 %
  MPI                    1     32Mi     68.587    59.257    76.623     0.47   1.00       47 %               1.01
  MPI                    2     32Mi     84.195    80.572    95.114     0.38   1.00       19 %  > 100 %      0.98
  MPI                    3     32Mi     77.545    74.184    89.983     0.42   1.50       14 %  > 100 %      1.19
  MPI                    4     32Mi     82.048    76.557    96.699     0.39   2.00       10 %  > 100 %      1.33
  MPI                    6     32Mi     78.139    72.562    85.359     0.41   3.00        7 %  > 100 %      1.50
  MPI                    8     32Mi     80.494    74.367    90.179     0.40   4.00        5 %  > 100 %      1.79
  MPI                   12     32Mi    160.526   107.686   243.122     0.20   6.00        2 %  > 100 %      1.73
  MPI                   16     32Mi    176.868   132.914   287.664     0.18   8.00        1 %  > 100 %      1.72

  The serial part that fits best in Amdahl's law:
  OpenMP                  73.3 %  with 16 workers the law gives  1.33, measured  0.66; never more than 1.4
  MPI                    none: it is slower than the sequential program
  MPI without the copies  61.1 %  with 16 workers the law gives  1.57, measured  1.72; never more than 1.6
```

```mermaid
xychart-beta
    title "Soma de prefixos de 32Mi números: ganho"
    x-axis "threads ou processos" ["1", "2", "3", "4", "6", "8", "12", "16"]
    y-axis "vezes mais rápido" 0 --> 9
    line [1.00, 1.50, 2.00, 2.50, 3.50, 4.50, 6.50, 8.50]
    line [1.02, 1.22, 1.43, 1.57, 1.79, 1.83, 1.57, 0.66]
    line [0.47, 0.38, 0.42, 0.39, 0.41, 0.40, 0.20, 0.18]
```

De novo o limite, aqui $(p+1)/2$, depois o OpenMP, depois o MPI com as cópias.

### Mais trabalho para mais trabalhadores

O mesmo para problemas que crescem com os trabalhadores, de modo que cada um tem tanto a fazer quanto um só tinha no começo. O ganho
é o do trabalho: quantas vezes mais foi feito por unidade de tempo. As tabelas estão cortadas para alguns números de trabalhadores.
O `limit` fica atrás do número de trabalhadores onde as linhas não se repartem por igual, e na soma de prefixos.

```text
  program          workers     size     median   fastest   slowest  speedup  limit efficiency no copies
  sequential             1      384      9.724     8.103    14.121
  OpenMP                 1      384      9.714     8.081    13.111     1.00   1.00      100 %
  MPI                    1      384      9.300     8.228    14.591     1.05   1.00      105 %      1.07
  OpenMP                 2      484     15.904     8.281    20.311     1.22   2.00       61 %
  MPI                    2      484     16.646    13.372    17.757     1.17   2.00       58 %      1.23
  OpenMP                 4      610     13.876    11.014    16.863     2.81   3.99       70 %
  MPI                    4      610     17.028    13.733    19.516     2.29   3.99       57 %      2.65
  OpenMP                 8      768     16.914    16.221    19.714     4.60   8.00       57 %
  MPI                    8      768     28.079    23.110    40.501     2.77   8.00       35 %      3.64
  OpenMP                16      968     52.012    41.829    71.491     2.99  15.87       19 %
  MPI                   16      968    106.264    57.244   164.030     1.47  15.87        9 %      3.05
```

```text
  program          workers     size     median   fastest   slowest  speedup  limit efficiency no copies
  sequential             1      2Mi      2.137     1.801     2.382
  OpenMP                 1      2Mi      1.963     1.853     2.448     1.09   1.00      109 %
  MPI                    1      2Mi      4.665     4.169     6.258     0.46   1.00       46 %      1.04
  OpenMP                 2      4Mi      3.364     3.190     3.660     1.27   1.50       64 %
  MPI                    2      4Mi     11.167     9.001    16.247     0.38   1.00       19 %      0.92
  OpenMP                 4      8Mi      5.442     4.325     6.666     1.57   2.50       39 %
  MPI                    4      8Mi     20.101    17.731    25.017     0.43   2.00       11 %      1.49
  OpenMP                 8     16Mi      8.705     8.112     9.901     1.96   4.50       25 %
  MPI                    8     16Mi     37.348    34.888    43.059     0.46   4.00        6 %      1.94
  OpenMP                16     32Mi     52.970    25.307    80.007     0.65   8.50        4 %
  MPI                   16     32Mi    140.897   107.017   263.339     0.24   8.00        2 %      1.58
```

### O passo entre os processos

O que o `speedup join` mede: cada processo tem um número e quer a soma dos que estão à esquerda.

```text
  processes  how                     messages median, µs
          4  a chain                        3        0.48
          4  doubling the distance          5        0.37
          4  MPI_Scan                                0.66
          8  a chain                        7        1.47
          8  doubling the distance         17        0.89
          8  MPI_Scan                                1.56
         16  a chain                       15        7.15
         16  doubling the distance         49      979.88
         16  MPI_Scan                               17.22
```

Dobrar a distância envia mais mensagens e espera por menos delas, e de 4 a 12 processos foi o mais rápido dos três. Com 8 deles o
`MPI_Scan`, uma só linha de código, levou 1,8 vez o tempo. Com 16, mais do que havia de processadores livres, uma mensagem espera
até quem a recebe estar rodando de novo, e os 980 µs não dizem mais do que isso. Todos levam microssegundos, e as somas de um bloco
de 32Mi números levam milissegundos: para vetores grandes tanto faz qual se usa.

### O que a lei de Amdahl diz, e o que não diz

Para a multiplicação com OpenMP, a parte serial que melhor se ajusta é de 9,1 %. Com ela a lei promete 6,78 com 16 threads, e não
mais de 11 com qualquer número. O medido foi 3,70. O programa não tem essa parte: as threads repartem todos os produtos, e só o
começo e o fim da equipe são seriais. Então os 9,1 % são um nome para outra coisa. A coluna `serial` também mostra isso. Uma parte
serial de verdade ficaria igual de linha para linha. Aqui ela começa abaixo de zero, fica perto de 7 % de 4 a 8 threads, e vai a 11
% com 12 e a 22 % com 16. O que cresce com as threads, e a lei não conhece:

- **Os processadores não são 16 iguais.** Seis núcleos são mais rápidos do que os outros quatro, e uma segunda thread num núcleo
  divide a aritmética dele com a primeira. A distribuição estática dá a todos o mesmo número de linhas, e o fim espera pelo mais
  lento. A dinâmica deixa os núcleos rápidos fazerem mais, e mesmo assim ganhou pouco aqui.
- **Os outros.** Com 16 threads todo processador é necessário, e dois ou três deles tinham mais o que fazer. Uma thread que tem de
  esperar segura todas. É a razão provável de tudo ser mais lento com 16 do que com 12.
- **A memória.** As três matrizes têm 24 MiB, tanto quanto a última cache. O que não cabe vem de uma memória que todas as threads
  dividem.
- **O relógio.** Um núcleo ocupado sozinho pode rodar mais rápido do que dez, e aí o tempo sequencial fica melhor do que seria
  justo. Isso não foi medido.

No MPI há mais uma coisa, **as cópias**. Com 8 processos, os ganhos de 4,01 e de 4,55 sem elas significam 53,1 e 46,8 ms: 6,3 ms
para enviar $a$ e $b$ e juntar $c$. A lei de Amdahl não tem lugar para elas, porque dependem do tamanho e do número de processos. Os
processos também são mais lentos do que as threads sem as cópias, que levaram 40,6 ms. Uma razão provável é que cada um tem a sua
própria $b$: oito delas são 64 MiB, que não cabem na cache que as threads enchem com uma só. Com 512 linhas, em que oito são 16 MiB,
o MPI sem as cópias foi tão rápido quanto o OpenMP: 4,49 e 4,46 com 8.

**A soma de prefixos** parece um programa com uma parte serial de metade: 51, 47 e 48 % com 4, 6 e 8 threads, quase tão constante
quanto a lei quer. E no entanto nada ali é serial além de poucas adições. Uma parte disso é o algoritmo. No seu limite de $(p+1)/2$
ele já pareceria ter 20 % com 4 threads e 11 % com 8. O resto é a memória. Os dois passos leem o vetor duas vezes e escrevem outro,
768 MiB. Em 17,7 ms com 8 threads são 46 GB por segundo, e o laço em uma thread, que lê uma vez e escreve uma vez, tem 17. Somar
custa quase nada, e mais núcleos não podem somar o que não chegou.

Com MPI a soma de prefixos nunca foi mais rápida do que o laço, em nenhum tamanho. Vão 256 MiB para os processos e voltam 256 MiB, o
que leva mais tempo do que somar os números onde estão. Sem as cópias 8 processos foram 1,79 vez mais rápidos, com um limite de 4. É
para isso que o MPI serve aqui: um vetor que já está espalhado pelos processos, e que talvez nem caiba em um deles.

**Acima do limite.** O vetor de 256Ki números tem 2 MiB, e fica nas caches. Ali 2 threads foram 2,16 vezes mais rápidas e 4 threads
3,46 vezes, com limites de 1,5 e 2,5. O limite conta as adições como se fossem todas iguais, e elas não são. Na soma de um bloco o
compilador soma dois números de cada vez (`paddq` no código de máquina), porque a ordem é livre, e não guarda nada. As somas de
prefixos esperam uma pela outra, e cada uma é guardada. Então o primeiro passo custa menos da metade do trabalho, enquanto os
números estão perto. Com 32Mi deles quem decide é a memória, e isso some.

Para as matrizes não há essa desculpa: 2 threads são 2,36 vezes mais rápidas com 1024 linhas, em que o limite é 2. O programa
sequencial levou 212,8 ms na mediana e 170,7 ms na mais rápida, de modo que alguém o atrasou. A lei e as contagens são sobre
trabalho, e uma medida também é sobre os vizinhos.

**Trabalhadores demais para um problema pequeno** são piores do que um. Os 256Ki números levam 0,26 ms em sequência, 0,07 ms com 8
threads, e 9,5 e 30 ms com 12 e 16. Em cada barreira todas esperam pela última, e se o sistema deu o processador dela a outro
programa, isso leva alguns milissegundos, por pouco que haja para somar.

## Testes

O `tests/run-tests.sh` compila tudo, roda as verificações e compara a saída com os arquivos de `tests/expected/`. Depois de uma mudança de
propósito, `sh tests/run-tests.sh --record` dentro do `./run ... shell` os grava de novo. Uma falha imprime a diferença.

Nenhum teste olha um tempo ou um ganho. Eles olham resultados, contagens do trabalho, e tabelas feitas de medidas
[inventadas](tests/measurements.csv) para que se possa conferi-las à mão.

- **Resultados e trabalho** (`threads`, `processes`): de 1 a 17 threads e de 1 a 17 processos contra o programa sequencial, bit a
  bit, com tamanhos que os trabalhadores não dividem, com mais trabalhadores do que linhas, e com os tamanhos 0 e 1. Os produtos e
  as adições do trabalhador mais ocupado, e o número de mensagens da corrente e da distância dobrada, são os das fórmulas.
- **Corridas de dados** (`races`): o Helgrind segue os programas com OpenMP e não acha nenhuma. Três cópias com um erro, sem a
  barreira, sem esperar pelas somas à esquerda e sem a redução, têm de ter uma cada.
- **Memória** (`...-sanitizers`, `...-memcheck`): os dois programas com os sanitizers de endereços e de comportamento indefinido e
  no Memcheck, o do MPI em cinco e em três processos. Uma cópia que esquece de liberar um bloco tem de ser pega (`processes-leak`).
- **As tabelas e os gráficos** (`report`, `charts`, `chart-points`), **as lições** (`explain`, `limits`, `rounding`) e **os erros**
  nos comandos, com as mensagens e os códigos de saída.
- **De ponta a ponta** (`multiply`, `scan`, `mpirun`, `broken`, `study`): comandos inteiros, entre eles um estudo pequeno, e o que
  acontece quando um resultado difere, falta um programa ou não há `mpirun`.

```sh
./run distributed-systems/parallel-speedup test
```

### O que não foi conferido

- **A biblioteca do GCC no Helgrind.** Ela põe as threads em ordem com instruções atômicas e chamadas de sistema, que o Helgrind não
  entende: ele relata corridas num programa correto de dez linhas. Por isso os testes ligam os programas com o
  [`openmp_on_pthreads.c`](tests/openmp_on_pthreads.c), que oferece as mesmas funções feitas de threads POSIX. Isso confere as
  diretivas e os laços, e não a biblioteca que os programas usam fora dali.
- **O ThreadSanitizer.** Ele não começa no container daqui, em que os endereços da memória não estão dispostos como ele espera.
- **O interior do Open MPI.** Ele deixa memória para trás e envia preenchimento que nunca foi escrito. O
  [`openmpi.supp`](tests/openmpi.supp) tem três regras para isso, com o motivo de cada uma, e nenhum outro achado é calado. Os
  vazamentos ficam com o Memcheck, e desligados no sanitizer de endereços.
- **Dois computadores.** Todos os processos rodaram em um só.

## Limitações

- As matrizes são quadradas, de no máximo 8192 linhas, e os vetores têm no máximo 256Mi números.
- Todo processo do MPI guarda a matriz $b$ inteira. Algoritmos que repartem também $b$, como o de Cannon ou o SUMMA, precisam de
  menos memória e enviam menos.
- A entrada começa no processo 0 e o resultado termina nele. Para a soma de prefixos isso custa mais do que se pode poupar. A coluna
  `no copies` mostra o tempo sem isso, para blocos que já estão com os processos.
- A multiplicação não usa os truques de uma biblioteca de álgebra linear: nada de ladrilhos empacotados nem de laços escritos para
  os registradores de um processador. O compilador faz dos laços o que pode para qualquer processador de 64 bits.
- Threads e processos não ficam presos a núcleos. O sistema os muda de lugar como quer, e as caches que eles encheram ficam para
  trás.

## Além do enunciado

- **A multiplicação em blocos** contra as ordens simples dos laços: `run kernels --size 256,512,1024`.
- **Escalabilidade forte e fraca**, cada uma com o seu gráfico: o mesmo problema para mais trabalhadores, e mais problema para mais
  trabalhadores. As duas estão no `study`.
- **Uma distribuição dinâmica** das linhas, 8 de cada vez, para núcleos que não são todos igualmente rápidos. Está em todas as
  tabelas da multiplicação.
- **Três modos de os processos somarem as suas somas**: uma corrente, dobrar a distância, e o `MPI_Scan`. `run join`.
- **A soma de prefixos paralela passo a passo**, para poucos números quaisquer: `run explain --size 10 --workers 3`.
- **O que as leis permitem** e **o que blocos fazem com doubles**: `run limits` e `run rounding`.
- **O estudo de novo a partir da tabela dele**, sem medir: `run report build/study/measurements.csv`.

## Trabalhos relacionados

- [Média iterativa](../../operating-systems/iterative-averaging/README.pt-BR.md): threads POSIX que se encontram numa barreira a
  cada passo.
- [Álgebra linear](../../mathematics-for-computing/linear-algebra/README.pt-BR.md): para que se multiplicam matrizes.
- [Simulador de cache](../../computer-organization/cache-simulator/README.pt-BR.md): os acertos e as faltas por trás da ordem dos
  laços.

## Referências

- AMDAHL, G. M. Validity of the single processor approach to achieving large scale computing capabilities. AFIPS, 1967.
- GUSTAFSON, J. L. Reevaluating Amdahl's law. Communications of the ACM, 31(5), 1988.
- KARP, A. H.; FLATT, H. P. Measuring parallel processor performance. Communications of the ACM, 33(5), 1990.
- HILLIS, W. D.; STEELE, G. L. Data parallel algorithms. Communications of the ACM, 29(12), 1986.
- LAM, M. S.; ROTHBERG, E. E.; WOLF, M. E. The cache performance and optimizations of blocked algorithms. ASPLOS IV, 1991.
- O padrão MPI, versão 4.1, a especificação do OpenMP, versão 5.2, e o manual do Helgrind.

Veja as [referências de sistemas distribuídos](../../docs/references/distributed-systems.md).
