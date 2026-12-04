[English](linear-and-integer-programming.md) · **Português**

# Programação linear e inteira

Quanto fazer de cada coisa, quando tudo precisa dos mesmos poucos recursos? Se cada coisa gasta e rende em proporção à quantidade
dela, isto é um programa linear, e há um método que acha a melhor resposta e a demonstra. Se meia coisa não vale nada, é um
programa inteiro, que é muito mais difícil, e é o linear que o torna tratável. Este texto explica o método simplex, as duas fases
dele, o que pode dar errado, a demonstração que vem com a resposta, e o branch and bound.

**Antes de ler:** sistemas de equações lineares, e a ideia de uma busca local em
[Heurísticas de busca](search-heuristics.pt-BR.md).
**Neste repositório:** [programação linear e inteira](../linear-programming/README.pt-BR.md), cujos comandos rodam os exemplos
abaixo, e cujo README segue mais um problema quadro a quadro.

## Um programa linear

Escolha números $`x_1, \dots, x_n \ge 0`$ que tornem uma função linear a maior possível, sob restrições lineares:

```math
\text{maximizar } c^T x \quad \text{sujeito a } A x \le b, \; x \ge 0
```

Todo o resto é a mesma coisa com outra roupa: minimizar $f$ é maximizar $-f$; uma restrição com $\ge$ é uma com $\le$ multiplicada
por $-1$; uma igualdade são duas delas; e uma variável sem sinal é a diferença de duas que têm um.

Cada restrição fica com um lado de um plano, então a região viável tem lados planos e nenhuma reentrância. Disso seguem dois
fatos:

- *Um ótimo local é o melhor ponto.* De um ponto que não é o melhor, a linha reta até um melhor fica na região, e o objetivo
  cresce ao longo dela toda. Então uma busca que sobe não pode ficar presa, ao contrário das do caixeiro-viajante.
- *Se há um melhor ponto, um canto é um.* Uma linha de nível do objetivo, empurrada para fora, deixa a região em um canto, ou ao
  longo de um lado, que também tem cantos.

Há um número finito de cantos, mas um cubo em 50 dimensões tem $2^{50}$ deles, então eles não são listados. O método simplex anda
de um para um vizinho que não é pior.

## O método simplex

### Como funciona

Dê a cada restrição uma variável de *folga*, o que sobra dela. Então toda restrição é uma equação, e nenhuma variável fica abaixo
de zero. Com $m$ equações, escolha $m$ colunas independentes, a *base*, e ponha as outras variáveis em 0. As equações dão os
valores da base, e se nenhum é negativo, isto é um canto.

Um *quadro* guarda as equações resolvidas para a base: cada variável básica tem um 1 na linha dela e um 0 nas outras. Uma linha a
mais tem $z_j - c_j$ para cada coluna, a mudança do objetivo, com o sinal trocado, quando a variável $j$ cresce 1 e a base abre
espaço para ela.

```text
enquanto alguma entrada da linha z é negativa:
    entra = uma coluna com entrada negativa
    se nenhuma entrada desta coluna é positiva: pare, não há um melhor ponto
    sai = a linha com o menor lado direito / entrada, entre as entradas positivas
    pivô: divida a linha pela entrada dela, e tire-a das outras até que o resto da coluna seja 0
a base é ótima
```

O teste das razões evita que o lado direito fique negativo: a primeira variável básica que cai a 0 é a que sai.

### Exemplo resolvido

Maximize $2a + 3b$ com $a + b \le 4$ e $a + 3b \le 6$. Com as folgas $s$ e $t$ como primeira base:

| base | $a$ | $b$ | $s$ | $t$ | direita | razão |
|---|---|---|---|---|---|---|
| $s$ | **1** | 1 | 1 | 0 | 4 | 4 |
| $t$ | 1 | 3 | 0 | 1 | 6 | 6 |
| $z$ | -2 | -3 | 0 | 0 | 0 | |

Tanto $a$ quanto $b$ ajudariam. Tome o primeiro, $a$. As razões são 4 e 6, então $s$ sai. Subtraia a primeira linha da segunda, e
some-a duas vezes à última:

| base | $a$ | $b$ | $s$ | $t$ | direita | razão |
|---|---|---|---|---|---|---|
| $a$ | 1 | 1 | 1 | 0 | 4 | 4 |
| $t$ | 0 | **2** | -1 | 1 | 2 | 1 |
| $z$ | 0 | -1 | 2 | 0 | 8 | |

Agora $b$ entra e $t$ sai. Divida a segunda linha por 2, e limpe a coluna:

| base | $a$ | $b$ | $s$ | $t$ | direita |
|---|---|---|---|---|---|
| $a$ | 1 | 0 | 3/2 | -1/2 | 3 |
| $b$ | 0 | 1 | -1/2 | 1/2 | 1 |
| $z$ | 0 | 0 | 3/2 | 1/2 | 9 |

Nenhuma entrada da última linha é negativa: o melhor ponto é $a = 3$, $b = 1$, com 9.

### Custo

Um pivô escreve o quadro inteiro, $O(mn)$ números. O número de pivôs é pequeno na maioria dos programas que as pessoas encontram,
muitas vezes umas poucas vezes $m$. Há programas, construídos para isso, em que as regras comuns visitam um número exponencial de
cantos. Não se conhece uma regra que seja sempre rápida. Outros métodos, que vão pelo interior da região, têm um limite
polinomial.

### No código

`solve` em [`lp/simplex.py`](../linear-programming/lp/simplex.py) tem as duas fases e as regras, e `Tableau.pivot` o pivô.
`standardise` em [`lp/standard.py`](../linear-programming/lp/standard.py) transforma os limites, as relações e os sinais em
colunas.

## Andar em círculos

Quando duas razões são iguais, uma variável básica sai e a outra fica com o valor 0. Em um canto assim, que se chama *degenerado*,
a próxima razão pode ser 0: o pivô muda a base e não o ponto. Alguns desses em seguida não fazem mal. Mas as bases também podem
voltar à primeira, e então o método nunca termina. Beale publicou um exemplo com três restrições em 1955:

```text
$ python -m lp solve beale --rule largest
beale: maximise z = 3/4 x4 - 20 x5 + 1/2 x6 - 6 x7
  first:  1/4 x4 - 8 x5 - x6 + 9 x7 <= 0
  second: 1/2 x4 - 12 x5 - 1/2 x6 + 3 x7 <= 0
  third:  x6 <= 1
  x4 >= 0, x5 >= 0, x6 >= 0, x7 >= 0

No answer: after 0 pivots in phase 1 and 6 in phase 2, the last 6 bases repeat for ever.
The rule of Bland never does that: use --rule bland.
```

A regra ali era tomar a entrada mais negativa da linha $z$, que parece a escolha natural. A regra de Bland, de 1977, toma a
*primeira* coluna com uma entrada negativa e, quando as razões são iguais, a variável básica que vem primeiro. Com ela nenhuma
base volta, e como há um número finito delas, o método termina:

```text
$ python -m lp solve beale
beale: maximise z = 3/4 x4 - 20 x5 + 1/2 x6 - 6 x7
  first:  1/4 x4 - 8 x5 - x6 + 9 x7 <= 0
  second: 1/2 x4 - 12 x5 - 1/2 x6 + 3 x7 <= 0
  third:  x6 <= 1
  x4 >= 0, x5 >= 0, x6 >= 0, x7 >= 0

The best z is 5/4 = 1.25, found with 0 pivots in phase 1 and 6 in phase 2.
  variable  value
  x4        1
  x5        0
  x6        1
  x7        0

  constraint  left side      right side  apart
  first            -3/4  <=           0    3/4
  second              0  <=           0      0
  third               1  <=           1      0
Proof: the constraints added up as 3/2 second + 5/4 third and the bounds of x5, x7 say that z is 5/4 at most.
```

As duas regras precisam que um empate seja visto como um empate. Em ponto flutuante $`0{,}1 + 0{,}2`$ não é $`0{,}3`$, e um
solucionador tem de decidir o que é quase zero. O trabalho deste repositório usa frações, que são lentas e não têm essa questão.

## A primeira base: duas fases

Com $x = 0$ e $b \ge 0$ as folgas são uma base. Uma restrição com $\ge$, ou uma igualdade, não tem uma folga com que começar. Dê a
cada linha dessas uma variável *artificial*, que diz em quanto ela está quebrada, e resolva outro problema antes:

```mermaid
flowchart TD
    A[linhas com folgas<br/>e variáveis artificiais] --> B[fase 1: maximizar w,<br/>menos a soma das artificiais]
    B --> C{w = 0?}
    C -- não --> D[não há<br/>ponto viável]
    C -- sim --> E[tirar as artificiais<br/>da base]
    E --> F[fase 2: o objetivo de verdade,<br/>a partir desta base]
    F --> G{uma coluna que entra<br/>sem entradas positivas?}
    G -- sim --> H[não há um<br/>melhor ponto]
    G -- não --> I[o melhor ponto]
```

A segunda fase começa onde a primeira terminou. Uma variável artificial pode ficar na base com o valor 0. Se a linha dela tem
outra entrada que não é 0, mais um pivô a tira. Se não tem, a linha diz $0 = 0$, e a restrição era uma combinação das outras.

### Exemplo resolvido

Um castelo de areia tem de ter pelo menos 12 de altura, no máximo 7 de largura, e ser feito com 14 baldes:

```text
$ python -m lp solve castle --steps
castle: maximise pride = 3 towers + walls
  flag: 2 towers + walls >= 12
  tide: towers + walls <= 7
  sand: 3 towers + walls <= 14
  towers >= 0, walls >= 0

The columns of the tableau
  slack, what is left of a <=: s2 of tide, s3 of sand
  surplus, what is above a >=: s1 of flag
  artificial, for a first basis: a1 of flag

Phase 1, tableau 1
  basis  towers  walls  s1  s2  s3  a1  right  ratio
  a1          2      1  -1   0   0   1     12      6
  s2          1      1   0   1   0   0      7      7
  s3        [3]      1   0   0   1   0     14   14/3
  w          -2     -1   1   0   0   0    -12
  towers enters: the first column with a negative entry in w. s3 leaves: 14/3 is the least ratio.

Phase 1, tableau 2
  basis   towers  walls  s1  s2    s3  a1  right  ratio
  a1           0    1/3  -1   0  -2/3   1    8/3      8
  s2           0  [2/3]   0   1  -1/3   0    7/3    7/2
  towers       1    1/3   0   0   1/3   0   14/3     14
  w            0   -1/3   1   0   2/3   0   -8/3
  walls enters: the first column with a negative entry in w. s2 leaves: 7/2 is the least ratio.

Phase 1, tableau 3
  basis   towers  walls  s1    s2    s3  a1  right
  a1           0      0  -1  -1/2  -1/2   1    3/2
  walls        0      1   0   3/2  -1/2   0    7/2
  towers       1      0   0  -1/2   1/2   0    7/2
  w            0      0   1   1/2   1/2   0   -3/2
  No entry of w is negative and w = -3/2: an artificial variable stays above 0.

There is no feasible point, found with 2 pivots in phase 1 and 0 in phase 2.
Proof: the constraints added up as -flag + 1/2 tide + 1/2 sand, with the bounds, say that 0 <= -3/2.
```

O $w$ para em $-3/2$. Nada que entre o melhora, então as três restrições não têm um ponto em comum. A última linha é a
demonstração, que é o assunto da próxima seção.

## A demonstração que vem com a resposta

Multiplique cada restrição $i$ por um número $y_i \ge 0$ e some: $`(y^T A)\, x \le y^T b`$ para todo $x$ viável. Se
$`y^T A \ge c^T`$, então, como $x \ge 0$,

```math
c^T x \;\le\; (y^T A)\, x \;\le\; y^T b
```

Então cada $y$ desses é um limite superior para o objetivo em *todo* ponto viável. O melhor limite é outro programa linear, o
*dual*: minimizar $y^T b$ com $`y^T A \ge c^T`$ e $y \ge 0$. Nenhum valor do primeiro fica acima de um valor do segundo. O método
simplex termina com um ponto e um $y$ com o mesmo valor, o que demonstra os dois: os $y$ são as entradas da última linha $z$
embaixo das folgas.

No exemplo resolvido eles são $3/2$ e $1/2$:

```math
\tfrac{3}{2}\,(a + b) + \tfrac{1}{2}\,(a + 3b) = 2a + 3b \;\le\; \tfrac{3}{2} \cdot 4 + \tfrac{1}{2} \cdot 6 = 9
```

Qualquer pessoa pode conferir esta linha sem saber como ela foi achada. As outras respostas também têm uma linha assim:

- **Nenhum ponto viável**: multiplicadores que somam as restrições em algo impossível. Para o castelo, metade de `tide` e metade
  de `sand` menos `flag` é $0 \le -3/2$.
- **Nenhum melhor ponto**: um ponto viável, e uma direção que não quebra nenhuma restrição e melhora o objetivo.

Com igualdades, $y_i$ pode ter qualquer sinal, e com $\ge$ ele é no máximo 0.

### Preços

$y_i$ também é um preço. Se o lado direito da restrição $i$ cresce um pouco, $t$, o melhor valor cresce $y_i t$, enquanto a mesma
base continua viável. Uma restrição em que sobra algo tem o preço 0, já que mais dela não serve para nada. Até onde o lado direito
pode ir também se lê no último quadro: as variáveis básicas mudam $t$ vezes a coluna da folga, e a faixa termina onde a primeira
delas é 0.

No exemplo resolvido, com $4 + t$ na primeira restrição, $a = 3 + 3t/2$ e $b = 1 - t/2$, então o preço $3/2$ vale de $t = -2$ a
$t = 2$.

## Números inteiros

### Por que arredondar não serve

O melhor ponto de um programa linear costuma ter frações. Arredondá-lo pode sair da região, e o melhor ponto inteiro pode não
estar nem perto. Na oficina do README, a relaxação faz $37/4$ guarda-chuvas e $3/2$ chapéus, e o melhor plano inteiro tem 10
guarda-chuvas e nenhum chapéu.

A programação inteira é NP-difícil. Um [problema de satisfatibilidade](../../theory-of-computation/notes/np-completeness.pt-BR.md)
é um programa inteiro, com uma variável que é 0 ou 1 para cada proposição, e para cada cláusula uma restrição que pede pelo menos
um literal verdadeiro.

### Branch and bound

Esqueça que os números têm de ser inteiros. A *relaxação* tem todos os pontos inteiros, e outros, então o melhor valor dela é um
limite: nenhum ponto inteiro é melhor. Se o melhor ponto dela é inteiro, ele é a resposta. Se não, algum $x_j$ tem um valor $v$
entre dois números inteiros, e todo ponto inteiro tem ou $`x_j \le \lfloor v \rfloor`$ ou $`x_j \ge \lfloor v \rfloor + 1`$:

```mermaid
flowchart TD
    A[parte aberta com o melhor limite] --> B[resolver a relaxação dela]
    B --> C{viável?}
    C -- não --> D[fechar: vazia]
    C -- sim --> E{o limite dela supera<br/>o melhor ponto inteiro?}
    E -- não --> F[fechar: nada melhor]
    E -- sim --> G{inteiro?}
    G -- sim --> H[o novo melhor ponto inteiro]
    G -- não --> I[dividir em duas<br/>por uma variável]
    I --> A
```

O ponto fracionário não está em nenhuma das metades, então os limites descem à medida que a árvore cresce. Uma parte é fechada por
uma de três razões: é vazia, o melhor ponto dela é inteiro, ou o limite dela não supera o melhor ponto inteiro. Quando nenhuma
parte está aberta, o melhor ponto inteiro é a resposta.

Quando todas as variáveis do objetivo são inteiras e os coeficientes dele são inteiros, o valor também é inteiro. Então um limite
de $`90{,}5`$ é um limite de 90, e o trabalho usa o máximo divisor comum dos coeficientes do mesmo jeito.

### Exemplo resolvido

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

`#1` é a relaxação. A variável mais longe de um número inteiro é `hats`, com $3/2$. `#2` e `#3` são as metades dela, e os limites
delas, $185/2$ e $181/2$, estão os dois abaixo de $375/4$. `#2` tem o melhor deles e é dividida a seguir. `#4` dá 88, inteiro, e
`#5` dá 90. As metades de `#3` podem ter no máximo 90, e são fechadas sem uma relaxação.

### Custo

Cada nó é um programa linear, e a árvore pode ter um número exponencial deles. O que decide é o quanto os limites são justos. O
caixeiro-viajante mostra isso: com duas estradas em cada cidade e mais nada, a relaxação de 13 cafés tem comprimento 2.725, e o
menor percurso 3.482. Com uma restrição a mais para cada um de 12 conjuntos de cidades, a relaxação *é* o menor percurso, e não há
nada a dividir:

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

### Quando não termina

Com limites em toda variável inteira a árvore é finita. Sem eles pode não ser. $2a - 2b = 1$ não tem ponto inteiro, porque o lado
esquerdo é par, mas a relaxação de toda parte que continua para sempre tem um ponto, e ela é dividida outra vez:

```text
$ python -m lp tree socks --nodes 30 --lines 12
socks: maximise joy = 0
  odd: 2 left - 2 right = 1
  left >= 0, right >= 0
  whole: left, right

#1 joy = 0 at left = 1/2: divide left
+- #2 left <= 0: empty
`- #3 left >= 1: joy = 0 at left = 1, right = 1/2: divide right
   +- #4 right <= 0: empty
   `- #5 right >= 1: joy = 0 at left = 3/2, right = 1: divide left
      +- #6 left <= 1: empty
      `- #7 left >= 2: joy = 0 at left = 2, right = 3/2: divide right
         +- #8 right <= 1: empty
         `- #9 right >= 2: joy = 0 at left = 5/2, right = 2: divide left
            +- #10 left <= 2: empty
            `- #11 left >= 3: joy = 0 at left = 3, right = 5/2: divide right
               +- #12 right <= 2: empty
... and 19 lines more; see --lines.

Stopped at the limit of nodes, after 30 relaxations and 30 pivots, with parts of the tree open.
No whole point was found, and nothing says that there is none. Try more with --nodes.
```

Um solucionador precisa de um limite, e de uma resposta honesta quando chega a ele. Com um melhor ponto até ali e um limite do
valor, a resposta ainda serve para algo: ela diz a que distância do melhor ele pode estar, no máximo.

## Erros comuns

- **Escolher a linha com a menor razão entre todas.** Só contam as linhas com uma entrada positiva na coluna que entra. Uma linha
  com uma entrada negativa dá uma variável que cresce.
- **Ler um preço como se ele valesse para qualquer mudança.** Ele vale na faixa dele, e para um lado direito por vez.
- **Ler um preço da relaxação como um do programa inteiro.** Um fardo a mais pode não mudar nada, ou deixar entrar mais um
  espetáculo.
- **Pedir o mesmo ponto a dois solucionadores.** Um programa pode ter muitos melhores pontos. O que tem de concordar é o valor.
- **Fechar uma parte porque o limite dela é igual ao melhor valor, quando se querem todos os melhores pontos.** Está certo quando
  um deles basta.
- **Acreditar em "inviável" sem uma demonstração.** O README do trabalho tem um programa que um bom solucionador chama de inviável
  com o presolve ligado, e que tem pontos viáveis.

## Confira se entendeu

1. No exemplo resolvido, o que acontece se $b$ entra primeiro? Conte os pivôs.
2. Mude o lado direito da segunda restrição para 12. Duas razões são iguais no caminho. Qual variável básica tem o valor 0 no fim?
3. Some você as restrições do castelo, com $-1$, $1/2$ e $1/2$. Por que `flag` pode ter um multiplicador negativo?
4. Modele uma mochila com três coisas como programa inteiro, e resolva com `python -m lp tree`. De quantas relaxações ele precisa?
5. Por que o limite de uma parte nunca é melhor do que o da parte de onde ela veio?

## Referências

- BAZARAA, M. S.; JARVIS, J. J.; SHERALI, H. D. Linear Programming and Network Flows. 2. ed. Wiley, 1990. O método simplex, as
  duas fases, dualidade e sensibilidade.
- CHVÁTAL, V. Linear Programming. W. H. Freeman, 1983. O mesmo desde o começo, com a dualidade como demonstração.
- BLAND, R. G. New Finite Pivoting Rules for the Simplex Method. Mathematics of Operations Research, 2(2), 1977. DOI
  10.1287/moor.2.2.103. A regra que termina.
- BEALE, E. M. L. Cycling in the dual simplex algorithm. Naval Research Logistics Quarterly, 2(4), 1955. DOI
  10.1002/nav.3800020406. O exemplo que anda em círculos.
- LAND, A. H.; DOIG, A. G. An Automatic Method of Solving Discrete Programming Problems. Econometrica, 28(3), 1960. DOI
  10.2307/1910129. O branch and bound.
- DANTZIG, G.; FULKERSON, R.; JOHNSON, S. Solution of a Large-Scale Traveling-Salesman Problem. Journal of the Operations Research
  Society of America, 2(4),
  1954. DOI 10.1287/opre.2.4.393. As restrições por conjuntos de cidades, acrescentadas quando fazem falta.

Veja as [referências de meta-heurísticas](../../docs/references/metaheuristics.md).
