[English](README.md) · **Português**

# Programação linear e inteira

Um programa linear pede o melhor ponto de uma região de lados retos, e um programa inteiro o melhor ponto inteiro dela. Este
trabalho resolve os dois do zero: o método simplex em tabela, com a regra de Bland e duas fases, e o branch and bound por cima
dele. Todo número é uma fração exata, toda resposta vem com uma demonstração que é conferida sem a busca, e os mesmos programas
são resolvidos pelo HiGHS para comparar.

| | |
|---|---|
| Área | [Meta-heurísticas](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo, só com a biblioteca padrão para o solucionador; SciPy para a comparação com o HiGHS, e matplotlib para os gráficos; ruff; unittest |
| Roda em | `python` |

Está escrito em Python porque o `fractions.Fraction` dele mantém os quadros exatos e legíveis, e porque o SciPy traz um
solucionador de código aberto com que comparar.

## O que pede

- o método simplex em tabela, com a regra de Bland, que avisa quando um programa não tem ponto viável ou não tem um melhor;
- o método das duas fases, para os programas que não mostram uma primeira base;
- o branch and bound sobre a relaxação sem números inteiros;
- um pequeno problema de alocação, modelado como programa linear e como programa inteiro;
- os mesmos modelos em um solucionador de código aberto, com os valores e as soluções comparados;
- um problema resolvido passo a passo, quadro a quadro.

## Como rodar

### Em um contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a preparação da primeira vez):

```sh
./run metaheuristics/linear-programming test                          # ruff e os 43 testes
./run metaheuristics/linear-programming demo                          # dez cenas, cada uma conferida
./run metaheuristics/linear-programming run list                      # os sete programas de examples/
./run metaheuristics/linear-programming run solve workshop --steps    # todos os quadros, e o melhor plano inteiro
./run metaheuristics/linear-programming run solve circus --relax      # sem a exigência de números inteiros
./run metaheuristics/linear-programming run tree circus               # a árvore do branch and bound
./run metaheuristics/linear-programming run sensitivity circus        # preços, e até onde cada número pode ir
./run metaheuristics/linear-programming run solve beale --rule largest   # um programa que anda em círculos
./run metaheuristics/linear-programming run compare                   # todos os exemplos, aqui e no HiGHS
./run metaheuristics/linear-programming run plot workshop             # dois gráficos SVG em build/plots
./run metaheuristics/linear-programming run cost                      # o que as frações custam, em programas sorteados
./run metaheuristics/linear-programming run tour ../travelling-salesman/examples/cafes.tsp   # o menor percurso de 13 cidades
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. `--no-color` (antes do comando) ou a variável `NO_COLOR` desliga
as cores, e `python -m lp --help` lista os comandos.

### Nativamente

| Sistema | Requisitos | Comandos, desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo; `pip install scipy matplotlib` para `compare`, `cost`, `plot` e os testes; ruff para as checagens de formato e de lint | `python3 -m lp solve workshop --steps`, `python3 -m lp demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | os mesmos | os mesmos |
| Windows | os mesmos, no PowerShell, ou o `uv` | `uv run --no-project python -m lp solve workshop --steps` e `uv run --no-project --with scipy --with matplotlib python -m unittest discover -s tests -v` |

Os testes e todos os comandos deste README rodaram no contêiner (Python 3.14.10, SciPy 1.18.1, matplotlib 3.11.2, ruff 0.17.6).
Nada foi rodado nativamente.

### Exemplo

Um circo reparte a semana. Ele tem 57 horas de lona, 46 fardos de feno e 47 quilos de purpurina. Prometeu 5 espetáculos
silenciosos, e os cartazes dizem que as lhamas se apresentam uma vez a mais do que os patos:

```text
$ python -m lp solve circus
circus: maximise coins = 325 llamas + 385 ducks + 140 bear + 345 snails
  tent:    4 llamas + 4 ducks + 3 bear + 4 snails <= 57
  hay:     4 llamas + ducks + 5 bear + 4 snails <= 46
  glitter: llamas + 4 ducks + 3 bear + 7 snails <= 47
  quiet:   bear + snails >= 5
  poster:  llamas - ducks = 1
  llamas >= 0, ducks >= 0, bear >= 0, snails >= 0
  whole: llamas, ducks, bear, snails

The best coins is 3975, found with 7 relaxations and 29 pivots.
  variable  value
  llamas    4
  ducks     3
  bear      1
  snails    4

  constraint  left side      right side  apart
  tent               47  <=          57     10
  hay                40  <=          46      6
  glitter            47  <=          47      0
  quiet               5  >=           5      0
  poster              1   =           1      0
Proof: the 4 boxes of the tree cover every whole point, and each one has a proof that nothing in it is better.
```

A saída do programa é em inglês. O programa está em [examples/circus.lp](examples/circus.lp). O formato é próximo do que se
escreve no papel, com números como `4`, `2.5` ou `7/3`:

```text
maximise
  acorns: 9 umbrellas + 7 hats
subject to
  felt:  2 umbrellas + 3 hats <= 23      # uma linha por restrição: <=, >= ou =, e um número à direita
bounds
  hats <= 5                              # também -1 <= x <= 4, x = 2 e x free; sem uma linha, x >= 0
integer
  umbrellas hats                         # binary é o mesmo, com os limites 0 e 1
```

`solve`, `tree`, `sensitivity`, `compare` e `plot` aceitam o nome de um exemplo ou o caminho de um arquivo.

## Um problema, quadro a quadro

Uma oficina faz guarda-chuvas para patos (`umbrellas`) e chapéus para caracóis (`hats`). Um guarda-chuva leva 2 metros de feltro e
2 potes de cola, e rende 9 bolotas. Um chapéu leva 3 metros e 1 pote, e rende 7. Há 23 metros e 20 potes, e a banca precisa de
pelo menos 2 coisas em cima dela:

```text
$ python -m lp solve workshop --steps
workshop: maximise acorns = 9 umbrellas + 7 hats
  felt:  2 umbrellas + 3 hats <= 23
  glue:  2 umbrellas + hats <= 20
  stall: umbrellas + hats >= 2
  umbrellas >= 0, hats >= 0
  whole: umbrellas, hats

The columns of the tableau
  slack, what is left of a <=: s1 of felt, s2 of glue
  surplus, what is above a >=: s3 of stall
  artificial, for a first basis: a3 of stall

Phase 1, tableau 1
  basis  umbrellas  hats  s1  s2  s3  a3  right  ratio
  s1             2     3   1   0   0   0     23   23/2
  s2             2     1   0   1   0   0     20     10
  a3           [1]     1   0   0  -1   1      2      2
  w             -1    -1   0   0   1   0     -2
  umbrellas enters: the first column with a negative entry in w. a3 leaves: 2 is the least ratio.

Phase 1, tableau 2
  basis      umbrellas  hats  s1  s2  s3  a3  right
  s1                 0     1   1   0   2  -2     19
  s2                 0    -1   0   1   2  -2     16
  umbrellas          1     1   0   0  -1   1      2
  w                  0     0   0   0   0   1      0
  w = 0: every artificial variable is 0, and the basis is feasible.

Phase 2, tableau 3
  basis      umbrellas  hats  s1  s2   s3  right  ratio
  s1                 0     1   1   0    2     19   19/2
  s2                 0    -1   0   1  [2]     16      8
  umbrellas          1     1   0   0   -1      2      -
  z                  0     2   0   0   -9     18
  s3 enters: the first column with a negative entry in z. s2 leaves: 8 is the least ratio.

Phase 2, tableau 4
  basis      umbrellas  hats  s1   s2  s3  right  ratio
  s1                 0   [2]   1   -1   0      3    3/2
  s3                 0  -1/2   0  1/2   1      8      -
  umbrellas          1   1/2   0  1/2   0     10     20
  z                  0  -5/2   0  9/2   0     90
  hats enters: the first column with a negative entry in z. s1 leaves: 3/2 is the least ratio.

Phase 2, tableau 5
  basis      umbrellas  hats    s1    s2  s3  right
  hats               0     1   1/2  -1/2   0    3/2
  s3                 0     0   1/4   1/4   1   35/4
  umbrellas          1     0  -1/4   3/4   0   37/4
  z                  0     0   5/4  13/4   0  375/4
  No entry of z is negative: the basis is optimal.

Without whole numbers
The best acorns is 375/4 = 93.75, found with 1 pivot in phase 1 and 2 in phase 2.
  variable   value
  umbrellas  37/4 = 9.25
  hats       3/2 = 1.5

  constraint  left side      right side  apart
  felt               23  <=          23      0
  glue               20  <=          20      0
  stall            43/4  >=           2   35/4
Proof: the constraints added up as 5/4 felt + 13/4 glue say that acorns is 375/4 at most.

The best acorns is 90, found with 5 relaxations and 12 pivots.
  variable   value
  umbrellas  10
  hats       0

  constraint  left side      right side  apart
  felt               20  <=          23      3
  glue               20  <=          20      0
  stall              10  >=           2      8
Proof: the 4 boxes of the tree cover every whole point, and each one has a proof that nothing in it is better.
```

**As colunas.** Um `<=` ganha uma *folga*, o que sobra dele, e um `>=` um *excesso*, o que passa dele. O feltro e a cola têm as
folgas deles para começar: sem guarda-chuvas e sem chapéus, sobra tudo dos dois. Esse não é um ponto viável, porque a banca está
vazia. Então a terceira linha ganha uma variável *artificial*, `a3`, que diz em quanto a promessa está quebrada.

**Quadro 1.** Cada linha é uma equação, e cada variável básica está em uma só delas, então os valores da base estão à direita:
`s1` = 23, `s2` = 20, `a3` = 2. A primeira fase esquece as bolotas e maximiza $w = -a_3$. Um $-1$ na linha do $w$ diz que um
guarda-chuva a mais faz o $w$ crescer 1. Então `umbrellas` entra. Quantos podem ser? As razões respondem: 23/2 antes que o feltro
acabe, 20/2 antes que a cola acabe, e 2/1 antes que `a3` seja 0. A menor ganha, e `a3` sai.

**O pivô.** O número entre colchetes vira 1, por uma divisão da linha dele, e o resto da coluna dele vira 0: a linha de `s1` menos
2 vezes a linha do pivô, a linha de `s2` menos 2 vezes, e a linha do $w$ mais uma vez. As equações são outras, e as soluções delas
são as mesmas.

**Quadro 2.** $w = 0$: nada está quebrado, e a base é viável, com 2 guarda-chuvas. A coluna de `a3` não é mais mostrada.

**Quadro 3.** A mesma base, agora com a linha do objetivo de verdade, $z_j - c_j$ para cada coluna. Os 2 guarda-chuvas rendem 18
bolotas. O único número negativo está na coluna de `s3`: mais coisas na banca do que o prometido, 9 bolotas por uma. Falta a razão
da linha de `umbrellas`, porque um número que não é positivo não põe limite. A cola põe, depois de 8.

**Quadro 4.** 10 guarda-chuvas, 90 bolotas, e nenhuma cola. Um chapéu renderia $5/2$ a mais do que o que ele tira: ele precisa do
pote de meio guarda-chuva. O feltro permite $3/2$ chapéus.

**Quadro 5.** Nenhum número da linha do $z$ é negativo, então nada que entre ajuda: $375/4$ bolotas, com $37/4$ guarda-chuvas e
$3/2$ chapéus. Os números embaixo das folgas são os preços: um metro de feltro a mais vale $5/4$ bolotas, e um pote de cola
$13/4$. Eles também são uma demonstração que não precisa de quadro nenhum. Tome $5/4$ da linha do feltro e $13/4$ da linha da
cola, e some:

```math
\tfrac{5}{4}\,(2u + 3h) + \tfrac{13}{4}\,(2u + h) = 9u + 7h \;\le\; \tfrac{5}{4} \cdot 23 + \tfrac{13}{4} \cdot 20 = \tfrac{375}{4}
```

**Coisas inteiras.** Ninguém compra um quarto de guarda-chuva. Arredondado para o mais próximo, 9 guarda-chuvas e 2 chapéus levam
24 metros de feltro, e há 23. Arredondado para baixo, 9 e 1 rendem 88. O melhor plano inteiro rende 90 e não tem chapéu nenhum, e
o branch and bound o acha:

```text
$ python -m lp tree workshop
workshop: maximise acorns = 9 umbrellas + 7 hats
  felt:  2 umbrellas + 3 hats <= 23
  glue:  2 umbrellas + hats <= 20
  stall: umbrellas + hats >= 2
  umbrellas >= 0, hats >= 0
  whole: umbrellas, hats

#1 acorns = 375/4 at umbrellas = 37/4, hats = 3/2: divide hats
+- #2 hats <= 1: acorns = 185/2 at umbrellas = 19/2, hats = 1: divide umbrellas
|  +- #4 umbrellas <= 9: acorns = 88 at umbrellas = 9, hats = 1: whole
|  `- #5 umbrellas >= 10: acorns = 90 at umbrellas = 10: whole, the best
`- #3 hats >= 2: acorns = 181/2 at umbrellas = 17/2, hats = 2: divide umbrellas
   +- umbrellas <= 8: not solved: acorns <= 181/2 from above
   `- umbrellas >= 9: not solved: acorns <= 181/2 from above

The best acorns is 90, found with 5 relaxations and 12 pivots.
  variable   value
  umbrellas  10
  hats       0

  constraint  left side      right side  apart
  felt               20  <=          23      3
  glue               20  <=          20      0
  stall              10  >=           2      8
Proof: the 4 boxes of the tree cover every whole point, and each one has a proof that nothing in it is better.
```

A relaxação diz $h = 3/2$. Nenhum plano inteiro fica entre 1 e 2 chapéus, então a região é dividida em duas, e cada parte tem uma
relaxação própria. Os números com `#` são a ordem. Depois que o `#5` tem 90 bolotas, as duas caixas de baixo são fechadas sem
serem resolvidas: o limite acima delas é $181/2$, e $9u + 7h$ é um número inteiro, então elas têm no máximo 90.

`run plot workshop` desenha a região com o caminho do simplex por cima, e o que sobra da região em cada `#`.

## O problema de alocação

`circus.lp` é a mesma pergunta com quatro números de circo, três coisas que acabam e duas promessas. Como programa linear, a
melhor semana tem $124/25$ espetáculos de lhamas, $99/25$ óperas de patos, $11/5$ partidas do urso e $14/5$ corridas de caracóis,
por 4.410,6 moedas. A melhor semana inteira rende 3.975, com 4, 3, 1 e 4:

- o plano inteiro mais próximo, 5, 4, 2 e 3, precisa de 48 quilos de purpurina, e há 47;
- dos 16 jeitos de arredondar cada número para cima ou para baixo, 3 são viáveis, e o melhor deles rende 3.910;
- a melhor semana inteira tem um espetáculo do urso, e as frações tinham mais de dois. Ela não é um arredondamento delas.

Os preços são do programa linear:

```text
$ python -m lp sensitivity circus
circus: maximise coins = 325 llamas + 385 ducks + 140 bear + 345 snails
  tent:    4 llamas + 4 ducks + 3 bear + 4 snails <= 57
  hay:     4 llamas + ducks + 5 bear + 4 snails <= 46
  glitter: llamas + 4 ducks + 3 bear + 7 snails <= 47
  quiet:   bear + snails >= 5
  poster:  llamas - ducks = 1
  llamas >= 0, ducks >= 0, bear >= 0, snails >= 0
  whole: llamas, ducks, bear, snails

This is about the program without whole numbers, which is the one that has prices.

The best coins is 22053/5 = 4410.6.

  constraint  left side  right side    price     from       to
  tent          1337/25          57        0  1337/25      any
  hay                46          46    363/5       35  1330/27
  glitter            47          47    347/5       33   699/13
  quiet               5           5  -2156/5     37/9   214/23
  poster              1           1   -174/5   -67/21     14/3
One unit more on the right side changes coins by the price, while the right side stays between
'from' and 'to' and the rest does not change.

  variable   value  factor    from   to
  llamas    124/25     325  -515/4  any
  ducks      99/25     385  -275/4  any
  bear        11/5     140    -223  487
  snails      14/5     345      -2  708
The point stays the best while its factor in coins is between 'from' and 'to'.
```

Uma hora a mais de lona não vale nada, porque sobram horas. Um fardo de feno vale 72,6 moedas, até 49,2 fardos. Cada espetáculo
silencioso que o circo prometeu custa 431,2 moedas. `any` é sem limite.

## Os mesmos programas no HiGHS

O HiGHS é o solucionador por trás de `scipy.optimize.linprog` e `scipy.optimize.milp`, e trabalha em ponto flutuante:

```text
$ python -m lp compare workshop circus beale picnic castle kettle
  program   kind          here        HiGHS
  workshop  linear       375/4    93.750000  same point
  workshop  whole           90    90.000000  same point
  circus    linear     22053/5  4410.600000  same point
  circus    whole         3975  3975.000000  same point
  beale     linear         5/4     1.250000  same point
  picnic    linear          21    21.000000  same point
  castle    linear  infeasible   infeasible
  kettle    linear   unbounded    unbounded
  kettle    whole    unbounded    unbounded
```

Os valores concordam até um milionésimo, e também nos testes, em 800 programas lineares sorteados e 400 inteiros. Quando um
programa tem muitos melhores pontos os dois podem dar pontos diferentes, e o teste só pede que o ponto daqui seja viável e tenha o
mesmo valor.

Duas respostas do HiGHS não puderam ser tomadas como vieram, com o SciPy 1.18.1:

- para este programa a resposta com o presolve é "infeasible", inviável, e sem ele "unbounded", ilimitado. Ele tem pontos viáveis,
  e o raio que demonstra a segunda resposta é conferido em frações, então o `highs.py` pergunta outra vez sem o presolve quando a
  resposta é "infeasible":

  ```text
  minimise
    4 a + 6 b + 0 c - 3 d
  subject to
    2 b + 4 c = 14
    a - b + 9 c + 2 d <= 17
    a + 4 b + 6 c + 3 d >= 14
  bounds
    a free
    c >= -5
  ```

- maximizar $7x$ com um $x \le 7/2$ inteiro, sem limite inferior, e $-3x \le 14$ deu $`x = 3{,}5`$. O `highs.py` arredonda os
  limites das variáveis inteiras antes de perguntar.

## O que as frações custam

`run cost` resolve programas sorteados com tantas restrições quantas variáveis, com números inteiros de 1 a 99. Em uma execução,
no contêiner, em uma máquina que fazia outras coisas também:

| Variáveis | Pivôs, Bland | Tempo | Pivôs, maior coeficiente | Tempo | Número mais longo | HiGHS |
|---|---|---|---|---|---|---|
| 5 | 3 | 1 ms | 2 | 1 ms | 7 dígitos | 3 ms |
| 10 | 5 | 2 ms | 4 | 2 ms | 12 dígitos | 2 ms |
| 20 | 4 | 6 ms | 4 | 12 ms | 9 dígitos | 3 ms |
| 40 | 24 | 186 ms | 13 | 90 ms | 11 dígitos | 4 ms |
| 60 | 59 | 1.150 ms | 10 | 191 ms | 22 dígitos | 7 ms |

As frações acabam com a questão do arredondamento: zero é zero, um empate é um empate, e uma demonstração é uma demonstração. O
preço é que cada operação simplifica uma fração, que os números ficam mais longos a cada pivô, e que o quadro inteiro é escrito
outra vez a cada um. O HiGHS guarda uma fatoração da base e aproveita os zeros da matriz. A regra de Bland nunca precisa de menos
pivôs do que a do maior coeficiente nesta tabela, e é a que sempre termina.

## Conceitos

**O método simplex.** O melhor valor de um programa linear, se houver um, está em um canto da região. Um canto é uma *base*:
tantas colunas quantas linhas, com as outras variáveis em zero. O método vai de um canto a um vizinho que não é pior, por um pivô,
até que nenhum vizinho seja melhor. Cada pivô escreve $O(mn)$ números, para $m$ linhas e $n$ colunas. O número de pivôs é pequeno
na maioria dos programas, e exponencial em alguns.

**A regra de Bland.** Quando várias razões são iguais, uma variável básica é 0 e um pivô pode mudar a base e não o ponto. Então o
método pode voltar a uma base, e andar em círculos para sempre. Tomar a primeira coluna que melhora, e a primeira variável entre
os empates, nunca faz isso.

**Duas fases.** Variáveis artificiais dão uma primeira base a qualquer programa. Maximizar menos a soma delas ou as leva a 0, e a
base é viável, ou para abaixo de 0, e então não há ponto viável.

**Dualidade.** Um multiplicador para cada restrição as soma em uma desigualdade só. Se o lado esquerdo dela é o objetivo, o lado
direito é um limite para todo ponto viável. No ótimo os dois se encontram, e os multiplicadores são lidos no último quadro.

**Branch and bound.** A relaxação de uma parte da região é um limite para todo ponto inteiro dela. Uma parte é fechada quando é
vazia, quando o melhor ponto dela é inteiro, ou quando o limite dela não supera o melhor ponto inteiro até ali. Senão ela é
dividida em duas por uma variável que não é inteira.

A explicação completa está em [Programação linear e inteira](../notes/linear-and-integer-programming.pt-BR.md).

## Demonstrações para cada resposta

[`lp/certificate.py`](lp/certificate.py) e o `check` de [`lp/branch.py`](lp/branch.py) não resolvem nada. Eles tomam o programa
como foi escrito e os números que vieram com a resposta, e todo comando que imprime uma resposta os roda antes:

| Resposta | Demonstração |
|---|---|
| um melhor ponto | o ponto é viável, e os multiplicadores dão um limite com o mesmo valor |
| nenhum ponto viável | multiplicadores que somam as restrições em $0 \le$ um número negativo |
| nenhum melhor ponto | um ponto viável, e uma direção que não quebra nada e melhora o objetivo |
| um melhor ponto inteiro | uma árvore cujas caixas cobrem todo ponto inteiro; cada caixa que não é dividida tem multiplicadores que provam que ela é vazia, ou que nada nela é melhor |
| nenhum melhor ponto inteiro | um ponto inteiro, e uma direção com passos inteiros |

Os números inteiros também têm uma resposta sem demonstração: `socks.lp` pede $2a - 2b = 1$. Nenhum ponto inteiro resolve isso, e
toda metade da região se parece com o todo, então a árvore nunca termina. A busca para em `--nodes`, 2.000 relaxações por omissão,
diz que não sabe, e dá o melhor ponto e o limite que tem.

Quando a relaxação não tem um melhor ponto, a busca procura um ponto inteiro qualquer. Se houver um, o raio, esticado até que os
passos dele sejam inteiros, parte dali, e o programa inteiro também não tem um melhor ponto.

## Treze cafés

O [travelling-salesman](../travelling-salesman/README.pt-BR.md) procura percursos curtos com buscas que não sabem o quanto eles
são bons. O mesmo problema é um programa inteiro: uma variável para cada estrada, e duas estradas em cada cidade. Isso permite
vários percursos pequenos em vez de um, então cada conjunto de cidades ganha uma restrição contra ter estradas demais dentro dele.
Há milhares delas, e só as que uma solução quebra são acrescentadas, como fizeram Dantzig, Fulkerson e Johnson em 1954:

```text
$ python -m lp tour ../travelling-salesman/examples/cafes.tsp
13 cities, 78 roads, two roads at each city.
  program  sets  length  broken sets  pivots
  1           0    2725           31     111
  2           6    3195           15     147
  3          11    3254            1     167
  4          12    3482            0     170
The last one breaks none of the 4,082 sets, with a constraint for 12 of them.
Whole roads: 1 relaxation.
The shortest tour has length 3482: 1 2 13 8 3 5 4 9 6 10 12 7 11.
```

Três rodadas de restrições bastam, e o quarto programa linear tem uma solução inteira por si só. 3.482 também é o comprimento que
a programação dinâmica do `tsp exact` acha. Sete das oito buscas de lá acham percursos desse comprimento, e isto diz que não há um
mais curto.

## Testes

`tests/run-tests.sh` roda três checagens: `ruff format --check`, `ruff check` com as regras de `ruff.toml`, e os 43 testes de
`tests/` com unittest, cada um com o nome do que mostra:

- `test_reader.py`: cada parte do formato, 22 textos errados, e a forma padrão de um programa com cada tipo de limite, à mão;
- `test_simplex.py`: os quadros acima; 19 programas pequenos (sem ponto viável, sem fim, linhas redundantes, igualdades, variáveis
  livres, números negativos à direita, sem restrições), com as duas regras; o exemplo de Beale; a regra de Bland em 400 programas
  em que todo pivô é um empate; 800 programas sorteados ao lado do HiGHS; demonstrações erradas, que são recusadas; as faixas à
  mão, resolvendo outra vez nas pontas delas, e os preços do SciPy;
- `test_branch.py`: 300 programas contra todos os pontos inteiros da caixa deles, 400 ao lado do HiGHS, e 300 sem limites;
  arredondamento; raios; o limite de nós; árvores em que falta algo; percursos de mapas pequenos contra todas as ordens das
  cidades;
- `test_cli.py`: 18 sessões contra `tests/expected/`, valores errados, cores, a sessão roteirizada, os gráficos, e os blocos deste
  README e do texto de conceitos, que são rodados outra vez nas duas línguas.

Os programas sorteados vêm de sementes fixas. Quando um falha, o número dele está na mensagem.

```sh
./run metaheuristics/linear-programming test
```

## Limitações

- É para programas pequenos: no máximo 200 variáveis e 200 restrições, e lento muito antes disso, como diz a tabela acima.
- Uma variável com dois limites custa uma linha do quadro. Os solucionadores tratam os limites à parte.
- Cada nó da árvore é resolvido desde o começo, com as duas fases. Partir da base do nó de cima, com o simplex dual, levaria
  poucos pivôs.
- Não há planos de corte, fora as restrições por conjuntos do `tour`, nem heurísticas para um primeiro ponto inteiro. O nó com o
  melhor limite é sempre o próximo.
- A árvore só é finita com certeza quando as variáveis inteiras têm dois limites. Senão é o limite de nós que termina a busca.
- As faixas de `sensitivity` são sobre um número que muda por vez, e sobre a base que foi achada. Em um canto com um zero na base,
  outras bases têm outras faixas, e o comando diz quando isso pode acontecer.
- A comparação com o HiGHS tem um limite de 20 segundos para cada programa inteiro, e depois diz que um dos dois desistiu.
- O exemplo de Beale é o publicado, e os números dele foram conferidos contra quadros dele em uma página pública. O artigo em si
  não foi lido.

## Além do enunciado

- **Cada pivô impresso**, com a razão da coluna e da linha: `run solve picnic --steps`.
- **Gráficos** da região, do caminho do simplex, e do que cada relaxação deixa: `run plot workshop`.
- **Análise de sensibilidade** a partir do último quadro: `run sensitivity workshop`.
- **A outra regra**, a do maior coeficiente, que percebe quando anda em círculos: `run solve beale --rule largest`.
- **Demonstrações** para toda resposta, também para "não há nenhum".
- **O menor percurso** de um mapa pequeno, com uma demonstração: `run tour`.
- **O que as frações custam**: `run cost 10 30 60`.
- **Uma sessão roteirizada** em dez cenas, cada uma conferida: `demo`.

## Referências

- BAZARAA, M. S.; JARVIS, J. J.; SHERALI, H. D. Linear Programming and Network Flows. 2. ed. Wiley, 1990.
- CHVÁTAL, V. Linear Programming. W. H. Freeman, 1983.
- BLAND, R. G. New Finite Pivoting Rules for the Simplex Method. Mathematics of Operations Research, 2(2), 1977. DOI
  10.1287/moor.2.2.103.
- BEALE, E. M. L. Cycling in the dual simplex algorithm. Naval Research Logistics Quarterly, 2(4), 1955. DOI
  10.1002/nav.3800020406.
- LAND, A. H.; DOIG, A. G. An Automatic Method of Solving Discrete Programming Problems. Econometrica, 28(3), 1960. DOI
  10.2307/1910129.
- DANTZIG, G.; FULKERSON, R.; JOHNSON, S. Solution of a Large-Scale Traveling-Salesman Problem. Journal of the Operations Research
  Society of America, 2(4), 1954. DOI 10.1287/opre.2.4.393.
- HUANGFU, Q.; HALL, J. A. J. Parallelizing the dual revised simplex method. Mathematical Programming Computation, 10(1), 2018.
  DOI 10.1007/s12532-017-0130-5.

Veja as [referências de meta-heurísticas](../../docs/references/metaheuristics.md).
