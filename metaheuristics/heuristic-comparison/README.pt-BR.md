[English](README.md) · **Português**

# Comparação estatística das heurísticas de busca

As oito buscas do [travelling-salesman](../travelling-salesman/README.pt-BR.md) lançam dados, então uma delas pode parecer melhor por
sorte. Este trabalho roda todas muitas vezes em muitos mapas, por um plano escrito antes, e pergunta o que os resultados de fato
sustentam: o teste de Friedman para todas de uma vez, o teste dos postos sinalizados de Wilcoxon para cada par com a correção de
Holm, tamanhos de efeito, curvas de convergência e diagramas de caixa. Os testes são escritos aqui e comparados com o SciPy.

| | |
|---|---|
| Área | [Meta-heurísticas](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo, com a biblioteca padrão para os testes estatísticos, NumPy para uma simulação e matplotlib para os gráficos; SciPy nos testes; ruff; unittest; o comando `tsp`, em C++, em [experiment](experiment/README.pt-BR.md) |
| Roda em | `python`, e `c-cpp` para o experimento |

É escrito em Python porque as frações dele tornam exatos os valores-p exatos, e porque o SciPy está lá para comparar. Os módulos
`wilcoxon`, `friedman` e `correction` só precisam da biblioteca padrão e não sabem nada de percursos, então outros trabalhos podem
importá-los.

## O que pede

- definir um experimento: instâncias, técnicas, orçamento, número de execuções e sementes;
- rodá-lo com um comando e guardar os resultados brutos em CSV;
- comparar as técnicas com o teste dos postos sinalizados, aos pares, e com o de Friedman, todas juntas, com uma correção por fazer
  muitas comparações;
- desenhar as curvas de convergência, com a mediana e uma faixa das execuções, e os custos finais em diagramas de caixa;
- dizer em palavras o que os testes sustentam e o que não sustentam.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run metaheuristics/heuristic-comparison test                            # o ruff e os 50 testes
./run metaheuristics/heuristic-comparison demo                            # dez cenas, cada uma conferida
./run metaheuristics/heuristic-comparison run plan                        # o experimento e as regras da análise
./run metaheuristics/heuristic-comparison run ranks                       # os postos médios, e o teste de Friedman
./run metaheuristics/heuristic-comparison run pairs                       # os 28 pares
./run metaheuristics/heuristic-comparison run pair annealing local        # um par, instância por instância
./run metaheuristics/heuristic-comparison run diagram                     # os postos numa linha, com os grupos
./run metaheuristics/heuristic-comparison run boxes uniform-200-121       # as execuções numa instância, em diagramas de caixa
./run metaheuristics/heuristic-comparison run curves                      # o melhor percurso depois de cada parte do orçamento
./run metaheuristics/heuristic-comparison run choices                     # a mesma análise com uma escolha trocada
./run metaheuristics/heuristic-comparison run signs -4 -1 3 -6 -2 -5      # o teste para diferenças que você digita
./run metaheuristics/heuristic-comparison run pitfall                     # uma simulação do erro mais comum
./run metaheuristics/heuristic-comparison run plot                        # cinco gráficos SVG em build/plots
./run metaheuristics/heuristic-comparison/experiment test                 # roda o experimento outra vez, e compara os arquivos
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. `--no-color` (antes do comando) ou a variável `NO_COLOR` desliga as
cores, e `python -m comparison --help` lista os comandos.

### Nativamente

| Sistema | Requisitos | Comandos, a partir desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo e `pip install numpy`; `pip install scipy matplotlib` para os testes e o `plot`; ruff para as checagens de formato e de lint | `python3 -m comparison ranks`, `python3 -m comparison demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | os mesmos | os mesmos |
| Windows | os mesmos, no PowerShell, ou `uv` | `uv run --no-project --with numpy python -m comparison demo` e `uv run --no-project --with numpy --with scipy --with matplotlib python -m unittest discover -s tests -v` |

Os testes e todos os comandos deste README rodaram no contêiner (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, matplotlib 3.11.2, ruff
0.17.6). Nada rodou nativamente.

### Exemplo

Seis mapas, em que uma busca foi mais curta cinco vezes e mais longa uma:

```text
$ python -m comparison signs -4 -1 3 -6 -2 -5
Wilcoxon's signed ranks for 6 differences, zeros by pratt
  difference  rank  sign
  -4             4     -
  -1             1     -
  3              3     +
  -6             6     -
  -2             2     -
  -5             5     -

  The ranks add up to 3 with a plus and 18 with a minus.
  Of the 2^6 = 64 ways to give them signs, 10 are as far apart: p = 5/32 = 0.1562.
  effect -0.71; shift -3, 95% interval from -6 to 3
```

A saída do programa é em inglês. `rank` é o posto, e a última linha tem o efeito, o deslocamento e o intervalo dele.

## O experimento

[`experiment/plan.toml`](experiment/plan.toml) foi commitado antes da primeira execução dele, com as regras da análise.

| O quê | Valor |
|---|---|
| instâncias | 24, do `tsp generate`: duas de cada tamanho (50, 75, 100, 125, 150 e 200 cidades) e tipo (uniforme e em grupos) |
| técnicas | as oito do `tsp`, com os parâmetros que elas têm lá |
| orçamento | 20.000 cálculos de custo para cada execução, contados em olhadas numa distância ([as regras](../travelling-salesman/README.pt-BR.md#o-orçamento)) |
| execuções | 15 de cada técnica em cada instância, com as sementes de 1 a 15: 2.880 |
| observação | um número para cada técnica e instância: o custo mediano das 15 execuções |
| primeiro teste | Friedman, no nível 0,05; se ele não acha nada, nenhum par é olhado |
| pares | os postos sinalizados de Wilcoxon, bilateral e exato, nos logaritmos das medianas |
| correção | Holm, sobre os 28 pares |

Três dessas escolhas pedem uma razão:

- **Uma observação é uma instância.** A pergunta é sobre mapas que não foram tentados, então o que tem de ser independente são os
  mapas. As 15 execuções de uma busca num mapa dividem o mapa: elas dizem como essa busca vai *ali*, com muita precisão, e nada sobre
  outros mapas. A mediana delas é uma observação, e o número de pares é 24 e não 360. `run pitfall` mostra o que acontece de outro
  jeito.
- **Logaritmos.** Um percurso num mapa grande é mais longo, e uma diferença de 100 quer dizer outra coisa nele. O logaritmo da razão
  de dois custos é uma diferença em por cento, seja qual for o tamanho do mapa. Os postos do teste de Friedman não precisam disso.
- **Zeros pela regra de Pratt.** Duas buscas muitas vezes acham o mesmo percurso num mapa pequeno, e uma diferença de zero não tem
  sinal. Wilcoxon tirava os zeros antes de dar os postos. Pratt dá postos a eles junto com os outros e os tira depois, de modo que os
  outros postos não mudam quando um zero vira uma diferença minúscula. `signed_ranks` tem as duas regras.

As instâncias não são aquelas em que os parâmetros das técnicas foram escolhidos. O README do `tsp` já tinha uma tabela de medianas em
outras instâncias quando o plano foi escrito, então a ordem das técnicas não foi uma surpresa.

Os arquivos estão em [experiment](experiment/README.pt-BR.md), um trabalho à parte porque o `tsp` precisa de um compilador de C++. O
`test` dele roda tudo outra vez e falha se um byte dos arquivos CSV for diferente.

## Resultados

### Todas as técnicas

```text
$ python -m comparison ranks
The 8 techniques on 24 instances
  technique  mean rank  best on  median gap         middle half
  memetic         1.19       23       0.62%      0.10% to 1.05%
  annealing       2.17        4       1.06%      0.41% to 1.71%
  local           2.83        3       1.29%      0.77% to 2.52%
  tabu            4.08        1       2.89%      1.26% to 4.44%
  ants            4.81        0       3.37%      2.15% to 5.41%
  nearest         6.38        0      13.85%     9.55% to 19.68%
  evolution       6.54        0      19.39%     7.93% to 46.96%
  random          8.00        0     629.36%  440.98% to 878.41%

  The gap is how far the median run of an instance is above the lower bound of it. The shortest tour
  is somewhere between, so the gap to it is smaller.

  Friedman: statistic 159.10 with 7 degrees of freedom, p = 5e-31, Kendall's W = 0.95.
  The techniques do not all do equally well.
```

`mean rank` é o posto médio, `best on` o número de instâncias em que a técnica foi a melhor, e `median gap` a distância mediana acima
do limite inferior.

### Os pares

```text
$ python -m comparison pairs
The 28 pairs, by Wilcoxon's signed ranks with Holm's correction
  better rank  worse rank   w-t-l   W        p     Holm  effect   longer       interval, %  differ
  memetic      random      24-0-0   0  1.2e-07  3.3e-06   +1.00  617.02%  411.51 to 896.80     yes
  annealing    random      24-0-0   0  1.2e-07  3.3e-06   +1.00  612.92%  407.85 to 891.56     yes
  local        random      24-0-0   0  1.2e-07  3.3e-06   +1.00  610.84%  408.32 to 881.17     yes
  tabu         random      24-0-0   0  1.2e-07  3.3e-06   +1.00  603.68%  400.14 to 875.01     yes
  ants         random      24-0-0   0  1.2e-07  3.3e-06   +1.00  592.78%  401.75 to 852.47     yes
  nearest      random      24-0-0   0  1.2e-07  3.3e-06   +1.00  531.61%  361.65 to 764.15     yes
  evolution    random      24-0-0   0  1.2e-07  3.3e-06   +1.00  467.55%  338.40 to 613.05     yes
  memetic      evolution   24-0-0   0  1.2e-07  3.3e-06   +1.00   25.48%     8.25 to 50.25     yes
  annealing    evolution   24-0-0   0  1.2e-07  3.3e-06   +1.00   24.84%     8.07 to 49.02     yes
  local        evolution   24-0-0   0  1.2e-07  3.3e-06   +1.00   24.09%     7.83 to 48.32     yes
  tabu         evolution   24-0-0   0  1.2e-07  3.3e-06   +1.00   22.60%     6.72 to 46.27     yes
  memetic      nearest     24-0-0   0  1.2e-07  3.3e-06   +1.00   13.66%     9.73 to 17.51     yes
  annealing    nearest     24-0-0   0  1.2e-07  3.3e-06   +1.00   13.05%     9.32 to 16.77     yes
  local        nearest     24-0-0   0  1.2e-07  3.3e-06   +1.00   12.59%     8.99 to 15.95     yes
  tabu         nearest     24-0-0   0  1.2e-07  3.3e-06   +1.00   11.01%     7.83 to 14.35     yes
  ants         nearest     24-0-0   0  1.2e-07  3.3e-06   +1.00   10.00%     6.97 to 13.17     yes
  memetic      ants        24-0-0   0  1.2e-07  3.3e-06   +1.00    3.21%      1.79 to 4.48     yes
  annealing    ants        24-0-0   0  1.2e-07  3.3e-06   +1.00    2.66%      1.24 to 3.99     yes
  local        ants        24-0-0   0  1.2e-07  3.3e-06   +1.00    2.07%      1.22 to 3.30     yes
  memetic      tabu        23-1-0   0  2.4e-07  3.3e-06   +1.00    2.13%      1.22 to 3.25     yes
  annealing    tabu        23-1-0   0  2.4e-07  3.3e-06   +1.00    1.65%      0.89 to 2.61     yes
  ants         evolution   22-0-2   3    6e-07  4.2e-06   +0.98   21.51%     5.89 to 45.89     yes
  memetic      local       21-3-0   0  9.5e-07  5.7e-06   +1.00    0.92%      0.35 to 1.51     yes
  memetic      annealing   20-3-1   8  5.7e-06  2.9e-05   +0.95    0.39%      0.12 to 0.82     yes
  local        tabu        19-3-2  11  1.2e-05    5e-05   +0.93    1.21%      0.35 to 2.11     yes
  annealing    local       17-2-5  60   0.0100   0.0300   +0.60    0.43%     -0.10 to 1.12     yes
  nearest      evolution   15-0-9  67   0.0164   0.0328   +0.55   10.48%    -2.17 to 30.20     yes
  tabu         ants        17-1-6  76   0.0353   0.0353   +0.49    0.65%     -0.28 to 2.32     yes

  28 of the 28 pairs differ at the level 0.05 of the whole family.
  w-t-l    on how many instances the first one is shorter, as long and longer
  effect   the rank-biserial correlation: +1 is shorter everywhere, 0 is neither
  longer   how much longer the tours of the second one are, by the estimate of Hodges and Lehmann;
           the 28 intervals hold together with probability 0.95 or more
```

`w-t-l` conta em quantas instâncias a primeira é mais curta, igual e mais longa. `Holm` é o valor-p corrigido, `effect` a correlação
bisserial por postos, e `longer` quanto os percursos da segunda são mais longos.

### O que os testes sustentam

Para mapas feitos por estes dois geradores, de 50 a 200 cidades, com este orçamento e estes parâmetros:

- **A ordem não é sorte.** O W de Kendall de 0,95 diz que os 24 mapas ordenam as oito buscas quase do mesmo jeito.
- **O algoritmo memético acha os percursos mais curtos.** Ele é o primeiro em 23 dos 24 mapas, e a única busca com uma mediana mais curta
  em algum deles é o recozimento, em um. A vantagem sobre o recozimento é segura e pequena: 0,39%, e entre 0,12% e 0,82% com todos os
  intervalos juntos.
- **Um valor-p diz quão seguro, e não quanto.** As 19 primeiras linhas têm o mesmo valor-p, $2/2^{24}$, o menor que 24 pares conseguem
  dar. O efeito vai de 2% a 617% nelas.
- **A evolução só com a recombinação é pior do que toda busca que usa 2-opt** e do que as formigas. A busca local em um filho de cada
  dez faz a diferença entre o penúltimo lugar e o primeiro.

### O que eles não sustentam

- **Os três últimos pares são fracos.** Todos os 28 diferem no nível de 5%, e estes três não difeririam no de 1%: o recozimento e a busca
  local, o vizinho mais próximo e a evolução, a busca tabu e as formigas. Os intervalos deles contêm o zero. `run choices` troca uma
  escolha do plano por vez, e dois dos três veredictos somem quando a mediana das execuções dá lugar à média ou à pior:

```text
$ python -m comparison choices
The same analysis with one choice changed
  choice                                 pairs that differ  verdicts changed  turned around
  the plan: median, pratt, 24 instances                 28                 0              0
  the mean of the runs                                  26                 2              0
  the best of the runs                                  26                 2              0
  the worst of the runs                                 26                 2              0
  zeros dropped, by Wilcoxon's rule                     28                 0              0
  only clusters, 12 instances                           27                 1              0
  only uniform, 12 instances                            25                 3              0

  The verdicts that changed:
  the mean of the runs: annealing-local, tabu-ants
  the best of the runs: local-tabu, nearest-evolution
  the worst of the runs: annealing-local, tabu-ants
  only clusters, 12 instances: nearest-evolution
  only uniform, 12 instances: annealing-local, nearest-evolution, tabu-ants

  Only the first line is the plan. The others say how much hangs on its choices.
```

- **"O vizinho mais próximo é melhor do que a evolução" é uma frase sobre esta mistura de tamanhos.** A evolução é mais curta em 7 dos 8
  mapas com 50 e 75 cidades, e mais longa nos 12 mapas com 125 ou mais (`run pair nearest evolution`). Com outros tamanhos o teste
  diria o contrário, e também estaria certo. Um valor-p só, sobre mapas que se comportam de jeitos diferentes, esconde a parte mais
  interessante.
- **Nada sobre outro orçamento.** As curvas se cruzam. Depois de um quinto do orçamento, o recozimento ainda está no percurso de onde
  partiu, e só ultrapassa a busca local tarde. Quem tem menos tempo não deve escolher pela última coluna.
- **Nada sobre as ideias em si.** O recozimento aqui é um programa com um conjunto de parâmetros, escolhido à mão em outras quatro
  instâncias para este orçamento. Pode haver valores melhores para cada uma das oito.
- **Nada sobre mapas de outros tipos,** como cidades de verdade, malhas ou as instâncias da TSPLIB, e nada sobre mais de 200 cidades.
- **"Não se mostrou diferente" não é "igual".** Quereria dizer que 24 mapas foram poucos para saber.

### Os postos numa linha

```text
$ python -m comparison diagram
The mean ranks, with a line under techniques that were not shown to differ
  1         2         3         4          5         6         7         8
  +---------+---------+---------+----------+---------+---------+---------+
    *         *      *           *       *               **              *

  Wilcoxon's signed ranks with Holm's correction, the plan:
  no line, because every pair differs

  The test of Nemenyi, for which mean ranks differ when they are 2.14 apart or more:
    ==================
              ====================
                     =====================
                                         ==================
                                                         =================

   1.19  memetic
   2.17  annealing
   2.83  local
   4.08  tabu
   4.81  ants
   6.38  nearest
   6.54  evolution
   8.00  random

  The two tests do not agree about 12 pairs of 28. The second one looks only at
  the ranks among all the techniques, and not at how long the tours are.
```

Este é o diagrama de diferenças críticas que muitos artigos têm. O teste de Nemenyi compara postos médios entre *todas* as técnicas,
então o veredicto dele sobre duas delas depende de quais outras estão na tabela, e ele tem menos poder aqui: não vê que o algoritmo
memético ganha do recozimento em 20 mapas e perde em um. É por isso que o plano tem os postos sinalizados para os pares.

### Os gráficos

`run plot` escreve cinco arquivos SVG em `build/plots`:

- `curves-uniform-200-121.svg` e `curves-clusters-200-123.svg`: um painel para cada técnica, com a mediana das 15 execuções dela depois
  de cada vigésimo do orçamento, a metade do meio das execuções, todas elas, e as medianas das outras técnicas em cinza;
- `medians.svg`: uma caixa para cada técnica, com as 24 medianas dela;
- `runs.svg`: um painel para cada instância, com uma caixa para as 15 execuções de cada técnica;
- `ranks.svg`: o diagrama de diferenças críticas.

As distâncias são acima do limite inferior de Held e Karp, que o `tsp bound` calcula, porque os percursos mais curtos não são
conhecidos. O diagrama de caixa das medianas, no terminal:

```text
$ python -m comparison boxes
The gaps of the 24 medians of each technique
                                                                              median
  random                                                  |--[=#=]-|         629.36%
  nearest                         |----[=#=]|                                 13.85%
  local      |-----------[==#==]-|                                             1.29%
  tabu       |-------------[====#==]|                                          2.89%
  annealing  |-------[====#==]-|                                               1.06%
  ants                 |------[==#==]|                                         3.37%
  evolution                |----------[====#====]---|                         19.39%
  memetic    [=========#==]-|                                                  0.62%
             0.1%         1%           10%          100%         1000%

  |--[==#==]--| is the least, the first quartile, the median, the third quartile and the most.
  The axis is logarithmic. What is less than 0.1% is drawn at 0.1%.
```

## Conceitos

**O teste dos postos sinalizados de Wilcoxon.** Dê postos aos tamanhos das diferenças, e some os postos de cada sinal. Se nada separa as
duas técnicas, cada diferença tem a mesma chance de ficar acima de zero ou abaixo, então os $2^n$ jeitos de dar sinais aos postos são
igualmente prováveis. O valor-p é a parte deles cujas somas ficam pelo menos tão longe uma da outra. `distribution` os conta
acrescentando um posto por vez, em $O(n^3)$ passos, também com empates.

**O teste de Friedman.** Dê postos às $k$ técnicas em cada uma das $n$ instâncias, e pergunte se os postos médios $`\bar R_j`$ estão mais
longe uns dos outros do que a sorte explica. Este número é quase um qui-quadrado com $k - 1$ graus de liberdade, e com empates ele é
dividido pelo que eles tiram da variância:

```math
\chi^2_F = \frac{12\, n}{k(k+1)} \sum_{j=1}^{k} \left(\bar R_j - \frac{k+1}{2}\right)^2
```

**A correção de Holm.** 28 testes a 5% muitas vezes achariam algo falso onde não há diferença nenhuma. O menor valor-p tem de ser no
máximo $\alpha / 28$, o seguinte no máximo $\alpha / 27$, e assim por diante até que um não seja. A probabilidade de *qualquer*
afirmação falsa fica no máximo em $\alpha$.

**Tamanhos de efeito.** A correlação bisserial por postos é a parte dos postos para um lado menos a parte para o outro. A estimativa de
Hodges e Lehmann, a mediana das médias de cada duas diferenças, diz quanto os percursos são mais longos, e o intervalo tem os
deslocamentos que o teste não rejeita.

A explicação completa, com cada teste resolvido à mão, está em [Comparar heurísticas](../notes/comparing-heuristics.pt-BR.md).

## O erro mais comum

`run pitfall` sorteia duas buscas que são igualmente boas no conjunto de todos os mapas. Em cada mapa uma delas é melhor por sorte do
mapa, por mais ou menos tanto quanto uma execução difere de outra. Depois as testa, com a mediana de cada mapa como um par, e com cada
execução como um par:

```text
$ python -m comparison pitfall
Two techniques that are equally good, on 24 instances, 4,000 times
  runs  pairs: medians  false alarms  pairs: every run  false alarms
     1              24          4.7%                24          4.7%
     5              24          5.1%               120         18.8%
    15              24          4.9%               360         40.4%
    50              24          4.7%              1200         63.6%

  None is better over all the instances. A test at the level of 5% may say that they differ in 5% of the
  experiments; with 24 pairs the exact one does in 4.91%.
  Here each one is better on some instances. Taking every run for a pair breaks the promise, and more
  runs make it worse: they say more and more about the same 24 instances, and nothing about others.
```

`false alarms` são os alarmes falsos. Com 15 execuções, e mapas que favorecem uma busca tanto assim, o segundo jeito chama de diferentes
técnicas iguais em 40% dos experimentos.

## Testes

`tests/run-tests.sh` roda três checagens: `ruff format --check`, `ruff check` com as regras do `ruff.toml`, e os 50 testes de `tests/`
com o unittest, cada um com o nome do que mostra:

- `test_wilcoxon.py`: um exemplo à mão; o valor-p contra todos os jeitos de dar sinais, para listas com empates e zeros e as duas
  regras; as versões exata, por permutação e normal do SciPy; o intervalo contra o teste de onde ele vem;
- `test_friedman.py`: um exemplo à mão; a estatística, o valor-p, o qui-quadrado e a amplitude estudentizada do SciPy; o qui-quadrado
  contra todas as ordens de 6 linhas de 3 técnicas; o nível dele para 24 linhas de 8; Holm contra o teste fechado que o define;
- `test_experiment.py`: os arquivos guardados contra o plano, arquivos errados de nove jeitos, a análise inteira outra vez com o SciPy, o
  que não pode mudar o resultado (a ordem, a unidade), e os alarmes falsos da simulação;
- `test_cli.py`: cada relatório contra `tests/expected/`, valores errados, cores, a demonstração, os gráficos, e os blocos deste README e
  do texto de conceitos, que são rodados de novo nas duas línguas.

```sh
./run metaheuristics/heuristic-comparison test
```

[experiment](experiment/README.pt-BR.md) tem o seu próprio teste, que roda as 2.880 execuções outra vez.

## Limitações

- 24 instâncias de dois geradores. Elas são sorteios dos geradores, mas ninguém sorteou os geradores, nem os seis tamanhos, de coisa
  alguma.
- O teste dos postos sinalizados pergunta se as diferenças são simétricas em torno de zero. Quando os mapas pequenos favorecem uma busca
  e os grandes a outra, um valor-p pequeno pode vir disso, e não de uma ser melhor em toda parte.
- O valor-p do teste de Friedman é a aproximação por um qui-quadrado. Para 24 linhas de 8 técnicas iguais o nível verdadeiro dele é
  cerca de 4,7% e não 5%, por simulação. Valores muito pequenos, como o $5 \cdot 10^{-31}$ acima, são só "muito pequenos".
- Os intervalos de `pairs` são exatos para diferenças sem empates. Com zeros e empates eles são próximos.
- As sementes de 1 a 15 são usadas em toda instância, e as quatro técnicas que partem do vizinho mais próximo partem da mesma cidade
  quando têm a mesma semente. A análise toma as medianas, e não usa isso.
- Só estão guardadas as curvas de duas instâncias, e em 20 pontos. As outras podem ser feitas com `tsp compare --curves`.
- A diferença crítica de Nemenyi está lá só para comparar. Duas técnicas exatamente no limite poderiam cair de qualquer lado por
  arredondamento.

## Além do enunciado

- **Tamanhos de efeito e intervalos** ao lado de cada valor-p: `run pairs`.
- **Um diagrama de diferenças críticas**, com os dois testes nele: `run diagram`, e `ranks.svg`.
- **Quanto depende das escolhas do plano**: `run choices`.
- **Uma simulação de execuções tomadas por pares**: `run pitfall`, com `--spread`, `--runs` e `--instances`.
- **Um par, instância por instância**, com os postos que o teste soma: `run pair tabu ants`.
- **O teste para os seus números**, com a conta de jeitos por trás do valor-p: `run signs 12 -3 4.5 8`.
- **Uma demonstração roteirizada** em dez cenas, cada uma conferida: `demo`.

As buscas descem passo a passo numa paisagem sem inclinações. Onde há inclinações, a mesma pergunta de quão rápido se desce com um dado
orçamento é a da [descida do gradiente](../../self-study/machine-learning/linear-regression/README.pt-BR.md), que as segue.

## Referências

- WILCOXON, F. Individual Comparisons by Ranking Methods. Biometrics Bulletin, 1(6), 1945. DOI 10.2307/3001968.
- PRATT, J. W. Remarks on Zeros and Ties in the Wilcoxon Signed Rank Procedures. Journal of the American Statistical Association,
  54(287), 1959. DOI 10.1080/01621459.1959.10501526.
- FRIEDMAN, M. The Use of Ranks to Avoid the Assumption of Normality Implicit in the Analysis of Variance. Journal of the American
  Statistical Association, 32(200), 1937. DOI 10.1080/01621459.1937.10503522.
- AICKIN, M.; GENSLER, H. Adjusting for multiple testing when reporting research results: the Bonferroni vs Holm methods. American
  Journal of Public Health, 86(5), 1996. DOI 10.2105/AJPH.86.5.726.
- HOLLANDER, M.; WOLFE, D. A.; CHICKEN, E. Nonparametric Statistical Methods. 3. ed. Wiley, 2014.
- KERBY, D. S. The Simple Difference Formula. Comprehensive Psychology, 3, 2014. DOI 10.2466/11.IT.3.1.
- DERRAC, J. et al. A practical tutorial on the use of nonparametric statistical tests as a methodology for comparing evolutionary and
  swarm intelligence algorithms. Swarm and Evolutionary Computation, 1(1), 2011. DOI 10.1016/j.swevo.2011.02.002.
- BENAVOLI, A.; CORANI, G.; MANGILI, F. Should we really use post-hoc tests based on mean-ranks? arXiv, 2015. DOI
  10.48550/arXiv.1505.02288.
- HURLBERT, S. H. Pseudoreplication and the Design of Ecological Field Experiments. Ecological Monographs, 54(2), 1984. DOI
  10.2307/1942661.
- HOOKER, J. N. Testing heuristics: We have it all wrong. Journal of Heuristics, 1(1), 1995. DOI 10.1007/BF02430364.

Veja as [referências de meta-heurísticas](../../docs/references/metaheuristics.md).
