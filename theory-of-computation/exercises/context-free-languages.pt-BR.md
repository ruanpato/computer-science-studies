[English](context-free-languages.md) · **Português**

# Linguagens livres de contexto: exercícios resolvidos

Sete exercícios sobre gramáticas e autômatos com pilha, de criar uma gramática a mostrar que não existe nenhuma. As
ideias estão explicadas em [Gramáticas livres de contexto e autômatos com
pilha](../notes/context-free-grammars.pt-BR.md). Os blocos que começam com `$` mostram comandos das [ferramentas para
gramáticas livres de contexto](../context-free-grammars/README.pt-BR.md) e o que elas imprimem; o
[índice](README.pt-BR.md#como-rodar) diz como rodá-los. Nos desenhos de autômatos, o pequeno círculo vazio aponta para o
estado inicial e um círculo duplo aceita; nos de árvores, os círculos são as letras da palavra.

## C1. A conta do Café Quântico

A conta de uma mesa é uma palavra só: primeiro os cafés, $c$, depois os biscoitos, $b$, depois as moedas, $m$. Um café
custa uma moeda e um biscoito duas, e ninguém deixa gorjeta. Dê uma gramática para as contas certas, demonstre que ela
gera essas e nenhuma outra, e dê um autômato com pilha que confere uma conta.

### Solução

A linguagem é $`\{\, c^i b^j m^{i + 2j} \mid i, j \geq 0 \,\}`$.

**A ideia.** Uma gramática livre de contexto faz duas pontas de uma palavra crescerem juntas, então as moedas têm de
crescer à direita para cada coisa que cresce à esquerda. O primeiro café paga com a *última* moeda, e o que está entre
eles é de novo uma conta. Quando os cafés acabam, o primeiro biscoito paga com as duas últimas moedas.

<!-- file: context-free/bill.grammar -->
```text
bill   -> "c" bill "m"
        | snacks
snacks -> "b" snacks "m" "m"
        | ε
```

Para um café e um biscoito:

<!-- drawing: tree context-free/bill.grammar cbmmm 1 -->
```mermaid
flowchart TD
    n0["bill"]
    n0 --- n1(("c"))
    n0 --- n2["bill"]
    n2 --- n3["snacks"]
    n3 --- n4(("b"))
    n3 --- n5["snacks"]
    n5 --- n6((ε))
    n3 --- n7(("m"))
    n3 --- n8(("m"))
    n0 --- n9(("m"))
```

**Ela só gera contas certas.** Por indução no número de passos, toda palavra que *snacks* deriva é $b^j m^{2j}$. Com
um passo ela é $\varepsilon$, em que $j = 0$. Com mais, o primeiro passo dá *b snacks m m*, o *snacks* de dentro
deriva $b^j m^{2j}$ em menos passos, e o todo é $b^{j+1} m^{2j+2}$. Do mesmo jeito, uma palavra que *bill* deriva é
uma dessas, em que $i = 0$, ou é $c$, uma conta certa $c^i b^j m^{i+2j}$ e $m$, o que dá
$c^{i+1} b^j m^{(i+1)+2j}$.

**Ela gera todas.** Para $c^i b^j m^{i+2j}$, use a primeira regra de *bill* $i$ vezes, a segunda uma vez, a primeira
regra de *snacks* $j$ vezes, e a vazia no fim.

Cada demonstração é a outra lida na direção contrária, e as duas são necessárias. A gramática com a única regra *bill*
$\to \varepsilon$ passa na primeira, e a gramática de todas as palavras passa na segunda.

**Com uma pilha.** O que a gramática deixa para depois, as moedas que faltam pagar, é o que o autômato guarda na
pilha. Um café põe um $M$, um biscoito põe dois, e uma moeda tira um. Os estados só cuidam da ordem. A palavra é
aceita quando a pilha está vazia no fim.

<!-- drawing: context-free/bill.pda -->
```mermaid
flowchart LR
    start(( )) --> coffees(("coffees"))
    biscuits(("biscuits"))
    coins(("coins"))
    coffees -- "c, Z / M Z<br/>c, M / M M<br/>ε, Z / ε" --> coffees
    coffees -- "b, Z / M M Z<br/>b, M / M M M" --> biscuits
    coffees -- "m, M / ε" --> coins
    biscuits -- "b, M / M M M" --> biscuits
    biscuits -- "m, M / ε" --> coins
    coins -- "m, M / ε<br/>ε, Z / ε" --> coins
```

Uma seta `c, Z / M Z` lê $c$ com $Z$ no topo da pilha e põe $M Z$ no lugar dele, com $M$ no topo.

### Com as ferramentas

Os arquivos são [context-free/bill.grammar](context-free/bill.grammar) e
[context-free/bill.pda](context-free/bill.pda).

```text
$ cfg words --max 8 context-free/bill.grammar
   0  ε
   2  cm
   3  bmm
   4  ccmm
   5  cbmmm
   6  cccmmm  bbmmmm
   7  ccbmmmm
   8  ccccmmmm  cbbmmmmm
10 words of up to 8 terminals

$ cfg run --trace context-free/bill.pda cbmmm cbmm
  cbmmm  ✔ accepted  in 6 moves
      state     still to read  stack    move
      ───────────────────────────────────────────────────────────────
      coffees   cbmmm          Z
      coffees   bmmm           M Z      coffees c Z -> coffees M Z
      biscuits  mmm            M M M Z  coffees b M -> biscuits M M M
      coins     mm             M M Z    biscuits m M -> coins ε
      coins     m              M Z      coins m M -> coins ε
      coins     ε              Z        coins m M -> coins ε
      coins     ε              ε        coins ε Z -> coins ε
  cbmm   ✘ rejected  after 6 configurations; read at most 4 of 4 terminals

$ cfg equiv --max 12 context-free/bill.grammar context-free/bill.pda
✔ the same words of up to 12 terminals; longer ones were not compared
```

O último comando compara duas listas de palavras. Nenhum programa compara duas gramáticas para todos os comprimentos,
e é por isso que há uma demonstração acima.

## C2. Quem ficou no gramado?

De volta ao portão das capivaras, com $o$ para quem sai e $i$ para quem volta. Ninguém volta sem ter saído, e agora
alguém pode ficar no gramado. Em um registro como $ooi$ alguém ficou. Esta gramática dá cada $i$ a um dos $o$ antes
dele:

<!-- file: context-free/lawn.grammar -->
```text
lawn -> "o" lawn
      | "o" lawn "i" lawn
      | ε
```

Mostre que ela é ambígua e diga o que a ambiguidade significa. Depois dê uma gramática para as mesmas palavras sem
ambiguidade, e demonstre que cada palavra tem uma árvore só.

### Solução

**Duas árvores para $ooi$.** Na primeira, a segunda capivara voltou, e a primeira ainda está fora. Na segunda, é o
contrário.

<!-- drawing: tree context-free/lawn.grammar ooi 1 -->
```mermaid
flowchart TD
    n0["lawn"]
    n0 --- n1(("o"))
    n0 --- n2["lawn"]
    n2 --- n3(("o"))
    n2 --- n4["lawn"]
    n4 --- n5((ε))
    n2 --- n6(("i"))
    n2 --- n7["lawn"]
    n7 --- n8((ε))
```

<!-- drawing: tree context-free/lawn.grammar ooi 2 -->
```mermaid
flowchart TD
    n0["lawn"]
    n0 --- n1(("o"))
    n0 --- n2["lawn"]
    n2 --- n3(("o"))
    n2 --- n4["lawn"]
    n4 --- n5((ε))
    n0 --- n6(("i"))
    n0 --- n7["lawn"]
    n7 --- n8((ε))
```

A palavra está certa nos dois casos. O que muda é a história, e quem lê a árvore para saber qual capivara procurar
recebe duas respostas. Para $o^n i$ há $n$ árvores, uma para cada capivara que pode ter voltado. As linguagens de
programação têm o mesmo problema quando um *else* pode ser de um *if* ou de outro.

**Uma decisão.** O $i$ é do *último* $o$ que ainda está aberto. É uma escolha, e a de costume: entre um $o$ e o seu
$i$, todas as que saíram voltaram. Então há dois tipos de palavra. Uma *trip* (passeio) é uma palavra em que todas
voltaram, e um *lawn* (gramado) pode ter alguém que ficou.

<!-- file: context-free/lawn-one-tree.grammar -->
```text
lawn -> "o" lawn
      | "o" trip "i" lawn
      | ε
trip -> "o" trip "i" trip
      | ε
```

**As palavras são as mesmas.** As duas gramáticas só geram palavras em que nenhum prefixo tem mais $i$ do que $o$, já
que cada $i$ vem com um $o$ antes dele. Para a outra direção, tome uma palavra $w$ assim que não seja vazia. Ela
começa com $o$. Se o número de capivaras no gramado volta a 0 em algum ponto, tome o primeiro. A palavra é então
$`o\,t\,i\,w'`$, em que todas as que saem durante $t$ voltam durante $t$, então $t$ é um passeio, e $w'$ é uma palavra
mais curta do mesmo tipo. Se ele nunca volta a 0, a palavra é $`o\,w'`$, e $w'$ é, de novo, uma palavra mais curta do
mesmo tipo. Por indução, a nova gramática deriva todas elas.

**Uma árvore para cada palavra.** A demonstração é o mesmo corte, lido mais uma vez. Em uma árvore que começa com a
regra $`lawn \to o\; trip\; i\; lawn`$, o número de capivaras no gramado volta a 0 naquele $i$, e pela primeira vez,
porque um passeio nunca desce abaixo do seu começo. Em uma que começa com $`lawn \to o\; lawn`$ ele nunca volta. Então
a palavra sozinha diz qual regra vem primeiro e onde ela corta a palavra. Para um passeio só existe a primeira regra,
com o mesmo corte. As partes são mais curtas e, por indução, têm uma árvore cada uma.

### Com as ferramentas

Os arquivos são [context-free/lawn.grammar](context-free/lawn.grammar) e
[context-free/lawn-one-tree.grammar](context-free/lawn-one-tree.grammar).

```text
$ cfg ambiguous context-free/lawn.grammar
✘ ambiguous: ooi has 2 parse trees
⋮

$ cfg ambiguous --max 12 context-free/lawn-one-tree.grammar
✔ no ambiguous word among the 1912 words of up to 12 terminals; longer ones were not tried

$ cfg equiv --max 12 context-free/lawn.grammar context-free/lawn-one-tree.grammar
✔ the same words of up to 12 terminals; longer ones were not compared
```

A primeira resposta é uma demonstração, já que as duas árvores estão ali. As outras duas são sobre palavras de até 12
letras. Um programa pode encontrar uma palavra ambígua, e nenhum programa pode dizer, para toda gramática, que não
existe nenhuma.

## C3. A canção na forma normal

Uma arara aprendeu uma canção no rádio. Ela tem versos de *la* que podem terminar com *li*, e um assobio, *fiu*, entre
dois versos. Um verso pode ser mudo. Leve a gramática à forma normal de Chomsky, uma etapa por vez, e diga o que cada
etapa estragaria se viesse sem as outras.

<!-- file: context-free/song.grammar -->
```text
song   -> verse "fiu" song
        | verse
verse  -> "la" verse
        | ending
ending -> "li"
        | ε
jingle -> "la" jingle
        | "compre"
```

### Solução

Na forma normal cada regra é $A \to BC$ ou $A \to a$, e só o símbolo inicial, que não está em nenhum lado direito,
pode ter $\varepsilon$.

1. **Símbolos inúteis.** Nada do que se deriva de *song* tem um *jingle*. As duas regras dele saem, com a palavra
   *compre*.
2. **Um símbolo inicial novo.** *song* está em um lado direito dele mesmo, então *song0* $\to$ *song* vem antes. Sem
   isso, um $\varepsilon$ guardado para a canção vazia também estaria disponível no meio de outra.
3. **Terminais sozinhos.** Em lados direitos de dois símbolos ou mais, *la* vira [la] e *fiu* vira [fiu], com uma
   regra cada um. A regra *ending* $\to$ *li* já está na forma certa.
4. **Dois a dois.** O único lado direito com três símbolos é o do assobio. Ele vira *song* $\to$ *verse song.1*, com
   *song.1* $\to$ [fiu] *song*.
5. **Sem a palavra vazia.** *ending* deriva $\varepsilon$, então *verse* deriva, e também *song* e *song0*: todos são
   anuláveis. Cada regra com símbolos anuláveis ganha cópias sem eles. De *song* $\to$ *verse song.1* vem *song*
   $\to$ *song.1*, para um primeiro verso mudo. De *song.1* $\to$ [fiu] *song* vem *song.1* $\to$ [fiu], para o
   silêncio depois do assobio. De *verse* $\to$ [la] *verse* vem *verse* $\to$ [la]. Então a regra *ending*
   $\to \varepsilon$ sai, e *song0* $\to \varepsilon$ fica para a canção sem nenhum som.
6. **Sem trocas de nome.** Uma regra como *song* $\to$ *verse* só passa o problema para outro símbolo. *song* recebe o
   que *verse* tem, *verse* recebe *li* de *ending*, e *ending* some.

A etapa 5 cria regras com um símbolo à direita, então a etapa 6 tem de vir depois dela. E a etapa 5 vem depois da
etapa 4 porque um lado direito com $k$ símbolos anuláveis tem até $2^k$ cópias, e um de dois símbolos tem no máximo
quatro.

```text
$ cfg cnf --trace context-free/song.grammar
# USELESS: dropped jingle
#   - jingle → "la" jingle
#   - jingle → "compre"

# START: song is in a right side, so song0 takes its place as the start symbol
#   + song0 → song

# TERM: each terminal of a longer right side gets a non-terminal of its own
#   - song → verse "fiu" song
#   - verse → "la" verse
#   + song → verse [fiu] song
#   + verse → [la] verse
#   + [fiu] → "fiu"
#   + [la] → "la"

# BIN: right sides of three symbols or more become chains of two
#   - song → verse [fiu] song
#   + song → verse song.1
#   + song.1 → [fiu] song

# DEL: nullable: song0, song, verse, ending; the empty word stays as song0 → ε
#   - ending → ε
#   + song0 → ε
#   + song → song.1
#   + song.1 → [fiu]
#   + verse → [la]

# UNIT: each A → B becomes the alternatives of B
#   - song0 → song
#   - song → song.1
#   - song → verse
#   - song.1 → [fiu]
#   - verse → [la]
#   - verse → ending
#   - ending → "li"
#   + song0 → verse song.1
#   + song0 → [fiu] song
#   + song0 → "fiu"
#   + song0 → [la] verse
#   + song0 → "la"
#   + song0 → "li"
#   + song → [fiu] song
#   + song → "fiu"
#   + song → [la] verse
#   + song → "la"
#   + song → "li"
#   + song.1 → "fiu"
#   + verse → "la"
#   + verse → "li"

# the result, 20 productions:
song0  -> verse song.1
        | [fiu] song
        | "fiu"
        | [la] verse
        | "la"
        | "li"
        | ε
song   -> verse song.1
        | [fiu] song
        | "fiu"
        | [la] verse
        | "la"
        | "li"
song.1 -> [fiu] song
        | "fiu"
verse  -> [la] verse
        | "la"
        | "li"
[fiu]  -> "fiu"
[la]   -> "la"
```

Oito regras viraram vinte, e *song* e *song0* têm quase as mesmas: é o preço de um símbolo inicial que nenhum lado
direito tem.

**O que a forma dá.** Uma palavra de $n \geq 1$ terminais leva exatamente $2n - 1$ passos: $n - 1$ com regras de dois
símbolos, cada um dos quais acrescenta um, e $n$ com regras de um terminal. A canção *la li fiu* leva cinco.

**Aliás,** essa linguagem não precisa de pilha. Escreva $a$, $i$ e $f$ para *la*, *li* e *fiu*. Um verso é
$`V = a^*i?`$, e as duas regras de *song* dizem $X = VfX \mid V$. A regra de Arden, da solução do
[R3](regular-languages.pt-BR.md#r3-cafés-com-e-sem-leite), dá $`X = (Vf)^*V`$, que é a expressão regular
$`(a^*i?f)^*a^*i?`$. Uma gramática pode descrever uma linguagem regular; é só mais do que o necessário.

### Com as ferramentas

O arquivo é [context-free/song.grammar](context-free/song.grammar). Nos testes, a forma normal tem as mesmas canções
de até 8 palavras, cada derivação tem $2n - 1$ passos, e a expressão tem as mesmas canções.

```text
$ cfg cyk --brief context-free/song.grammar 'la li fiu' '' 'fiu fiu' 'li la'
  la li fiu  ✔ accepted
  ε  ✔ accepted
  fiu fiu  ✔ accepted
  li la  ✘ rejected
```

## C4. Falta uma moeda

A conta $ccbmmm$ está errada: dois cafés e um biscoito custam quatro moedas, e há três. Preencha a tabela de CYK à mão.
Depois leia nela, além do veredito, a parte mais longa da palavra que é uma conta certa.

### Solução

**A forma normal** da gramática do C1 tem nomes curtos aqui: $B$ é uma conta, $S$ são os biscoitos com as moedas deles,
e $`\bar c`$, $`\bar b`$ e $`\bar m`$ são os símbolos que representam um terminal. $B'$ é uma conta e mais uma moeda,
$S'$ é um $S$ e mais duas moedas, e $D$ são duas moedas.

```math
\begin{aligned}
B &\to \bar c\, B' \mid \bar b\, S' & B' &\to B\, \bar m \mid m \cr
S &\to \bar b\, S' & S' &\to S\, D \mid \bar m\, \bar m \qquad D \to \bar m\, \bar m
\end{aligned}
```

Os símbolos dos terminais têm $`\bar c \to c`$, $`\bar b \to b`$ e $`\bar m \to m`$. Na saída da ferramenta $B'$ é
*bill.1*, $S'$ é *snacks.1* e $D$ é *snacks.2*. O símbolo inicial lá é *bill0*, que tem as regras de $B$ e a palavra
vazia, então ele está nas mesmas células que $B$, e a tabela daqui não o mostra.

**A tabela.** A célula da coluna $i$ e da linha $\ell$ tem os símbolos que derivam as $\ell$ letras a partir da posição
$i$. A linha 1 vem das regras com um terminal. Uma célula de outra linha olha cada jeito de cortar a sua parte em duas
e, para cada regra $X \to YZ$, pergunta se $Y$ está na célula do começo e $Z$ na célula do resto.

| $\ell$ | 1: $c$ | 2: $c$ | 3: $b$ | 4: $m$ | 5: $m$ | 6: $m$ |
|---|---|---|---|---|---|---|
| 1 | $`\bar c`$ | $`\bar c`$ | $`\bar b`$ | $`B', \bar m`$ | $`B', \bar m`$ | $`B', \bar m`$ |
| 2 | | | | $S', D$ | $S', D$ | |
| 3 | | | $B, S$ | | | |
| 4 | | | $B'$ | | | |
| 5 | | $B$ | | | | |
| 6 | | | | | | |

- Linha 2: $mm$ é $`\bar m\, \bar m`$, então é $S'$ e $D$. A parte $cc$ tem $`\bar c\,\bar c`$, e nenhuma regra tem
  isso.
- Linha 3: $bmm$ é $`\bar b`$ e o $S'$ da coluna ao lado. É um biscoito com as suas duas moedas, tanto $B$ quanto $S$.
- Linha 4: $bmmm$ é $B$ e um $`\bar m`$, então é um $B'$.
- Linha 5: $cbmmm$ é $`\bar c`$ e aquele $B'$: uma conta certa. A outra parte de cinco letras, $ccbmm$, precisaria de
  um $B'$ no lugar de $cbmm$, e não há nenhum.
- Linha 6: a palavra inteira precisaria de um $B'$ em $cbmmm$. Há um $B$ ali e nenhum $B'$. A palavra é rejeitada.

**O que mais a tabela diz.** Ela foi preenchida para a palavra inteira, e respondeu para cada uma das suas 21 partes. O
símbolo $B$ está nas células de $bmm$ e de $cbmmm$, e a mais longa deixa um $c$ de fora. Então a conta está certa sem o
primeiro café, e quem o tomou não pagou.

### Com as ferramentas

```text
$ cfg cyk context-free/bill.grammar ccbmmm
  ccbmmm  ✘ rejected

  length  c    c           b                  m                  m                  m
  ────────────────────────────────────────────────────────────────────────────────────────────
  1       [c]  [c]         [b]                bill.1 [m]         bill.1 [m]         bill.1 [m]
  2       ·    ·           ·                  snacks.1 snacks.2  snacks.1 snacks.2
  3       ·    ·           bill0 bill snacks  ·
  4       ·    ·           bill.1
  5       ·    bill0 bill
  6       ·

  The cell of the whole word does not have the start symbol, bill0.
```

Os testes perguntam a cada célula desta tabela se ela tem o símbolo inicial, e comparam as respostas com a aritmética
da conta.

## C5. O empate

Os tatus, $a$ (*armadillos*), jogam contra as capivaras, $c$, e a palavra de uma partida tem uma letra para cada gol,
na ordem dos gols. Dê um autômato com pilha que aceite as partidas que terminam empatadas, sem nenhuma escolha entre
dois movimentos. Depois dê uma gramática para as mesmas palavras com uma árvore para cada uma.

### Solução

**O que lembrar.** Só a vantagem, que é um número sem limite, e o lado que a tem. A pilha guarda as duas coisas: $A$
tantas vezes quantos gols os tatus têm a mais, ou $C$ tantas vezes quantos as capivaras têm a mais. As duas letras
nunca estão juntas na pilha. Um gol de quem está na frente põe mais uma letra, e um gol do outro lado tira uma.

<!-- drawing: context-free/draw.pda -->
```mermaid
flowchart LR
    start(( )) --> level((("level")))
    ahead(("ahead"))
    level -- "a, Z / A Z<br/>c, Z / C Z" --> ahead
    ahead -- "a, A / A A<br/>c, A / ε<br/>c, C / C C<br/>a, C / ε" --> ahead
    ahead -- "ε, Z / Z" --> level
```

Quando o símbolo do fundo $Z$ volta ao topo, a partida está empatada, e o movimento sem ler nada vai para *level*, o
estado que aceita. Em *ahead* com $Z$ no topo esse é o único movimento, e com $A$ ou $C$ no topo há um movimento para
cada letra. Então nunca há uma escolha, e o autômato dá um ou dois passos para cada gol.

**Uma gramática com uma árvore.** Corte a partida onde ela fica empatada pela primeira vez depois do primeiro gol. Se
os tatus fizeram aquele gol, as capivaras fizeram o que cortou a palavra. Entre os dois, os tatus estiveram sempre na
frente por um ou mais: visto dali, é um pedaço em que eles nunca ficam atrás, e que termina empatado.

<!-- file: context-free/draw.grammar -->
```text
match   -> "a" armad "c" match
         | "c" capy "a" match
         | ε
armad   -> "a" armad "c" armad
         | ε
capy    -> "c" capy "a" capy
         | ε
```

O símbolo *armad* deriva esses pedaços, e *capy* é o mesmo com os lados trocados. A palavra sozinha diz onde está o
primeiro corte, então, como no C2, há uma árvore para cada palavra. Para $acca$ o corte é depois de dois gols:

<!-- drawing: tree context-free/draw.grammar acca 1 -->
```mermaid
flowchart TD
    n0["match"]
    n0 --- n1(("a"))
    n0 --- n2["armad"]
    n2 --- n3((ε))
    n0 --- n4(("c"))
    n0 --- n5["match"]
    n5 --- n6(("c"))
    n5 --- n7["capy"]
    n7 --- n8((ε))
    n5 --- n9(("a"))
    n5 --- n10["match"]
    n10 --- n11((ε))
```

A gramática mais curta $`M \to aMcM \mid cMaM \mid \varepsilon`$ tem as mesmas palavras e é ambígua: $acac$ tem duas
árvores, já que o primeiro $a$ pode ir com qualquer um dos $c$.

### Com as ferramentas

Os arquivos são [context-free/draw.pda](context-free/draw.pda) e
[context-free/draw.grammar](context-free/draw.grammar).

```text
$ cfg info context-free/draw.pda
context-free/draw.pda: a pushdown automaton of 2 states and 7 moves
  states         level ahead
  starts in      level with Z on the stack
  accepts        by final-state: level
  reads          a c
  stack symbols  Z A C
  deterministic  yes

$ cfg run --trace context-free/draw.pda acca aac
  acca  ✔ accepted  in 6 moves
      state  still to read  stack  move
      ───────────────────────────────────────────────────
      level  acca           Z
      ahead  cca            A Z    level a Z -> ahead A Z
      ahead  ca             Z      ahead c A -> ahead ε
      level  ca             Z      ahead ε Z -> level Z
      ahead  a              C Z    level c Z -> ahead C Z
      ahead  ε              Z      ahead a C -> ahead ε
      level  ε              Z      ahead ε Z -> level Z
  aac   ✘ rejected  after 4 configurations; read at most 3 of 3 terminals

$ cfg equiv --max 10 context-free/draw.grammar context-free/draw.pda
✔ the same words of up to 10 terminals; longer ones were not compared

$ cfg ambiguous --max 12 context-free/draw.grammar
✔ no ambiguous word among the 1275 words of up to 12 terminals; longer ones were not tried
```

## C6. O combo

O Café Quântico tem um preço novo. Um combo de $i$ cafés e $j$ biscoitos custa $i \cdot j$ moedas, o que faz de um café
com um biscoito uma pechincha. Mostre que nenhuma gramática gera os combos,

```math
K = \{\, c^i b^j m^{i \cdot j} \mid i, j \geq 0 \,\}
```

### Solução

No C1 as moedas eram uma soma, e cada coisa à esquerda podia trazer as suas próprias moedas à direita. Aqui um café a
mais traz $j$ moedas, um número que não está na regra. A demonstração usa o lema do bombeamento.

Suponha que $K$ é livre de contexto. Seja $p$ o número do lema, e tome

```math
z = c^p b^p m^{p^2} \in K
```

O lema corta $z = uvwxy$ com $|vwx| \leq p$ e $vx \neq \varepsilon$, e diz que $uv^2wx^2y \in K$. Há $p$ letras $b$
entre o último $c$ e o primeiro $m$, então $vwx$ não tem um $c$ junto com um $m$. Isso deixa estes casos.

1. **Letras misturadas.** Se $v$ ou $x$ tem duas letras diferentes, então, repetida, ela tem uma letra fora de ordem,
   como em $cbcb$. A palavra nova não está em $K$.
2. **Só moedas.** Se $v$ e $x$ não têm outra letra além de $m$, as moedas crescem, e os cafés e biscoitos não: errado.
3. **Nenhuma moeda.** Se $v$ e $x$ só têm $c$ e $b$, há mais cafés, ou mais biscoitos, ou mais dos dois. O preço
   cresce, porque há $p \geq 1$ do outro para multiplicá-lo. As moedas ficam iguais: errado.
4. **Biscoitos e moedas.** O que resta é $v = b^s$ e $x = m^t$, com $s \geq 1$ e $t \geq 1$. O preço agora é
   $p(p + s)$, e há $p^2 + t$ moedas. Eles só são iguais se $t = ps$. Mas então $|vx| = s + ps \geq p + 1$, mais do que
   as $p$ letras que $vwx$ tem.

Em todos os casos $uv^2wx^2y \notin K$, contra o lema. Então $K$ não é livre de contexto.

O caso 4 é o centro de tudo. É o único em que os dois lados da conta crescem, e a janela de $p$ letras é pequena
demais para as moedas de um único biscoito a mais.

### Com as ferramentas

O lema é sobre todas as gramáticas, e um programa não pode testá-las. Os testes tomam cada corte de $z$ para $p$ até 5,
e descobrem que nenhuma das palavras $uv^2wx^2y$ é um combo. Uma máquina com uma fita não tem dificuldade com uma
multiplicação: é o primeiro exercício de [computabilidade](computability.pt-BR.md).

## C7. Três sabores

Para uma festa há sorvete de acerola, $a$, açúcar queimado, $b$ (*burnt sugar*), e coco, $c$, e os convidados escolhem
um depois do outro. A festa é *justa* quando os três sabores são escolhidos o mesmo número de vezes. Mostre que as
festas justas não são uma linguagem livre de contexto, e que as injustas são. O que isso diz sobre complementos?

### Solução

**As festas justas não são livres de contexto.** Seja $E$ a linguagem delas. As linguagens livres de contexto são
fechadas pela interseção com uma linguagem *regular*. O autômato para ela roda o autômato com pilha e um AFD lado a
lado. Um estado é um par, um movimento que lê $a$ move os dois, um movimento que não lê nada move só o primeiro, e a
pilha é só do primeiro. Com duas pilhas isso não funcionaria, mas um AFD não tem nenhuma.

Suponha que $E$ é livre de contexto. Então também é

```math
E \cap L(a^*b^*c^*) = \{\, a^n b^n c^n \mid n \geq 0 \,\}
```

e o [lema do bombeamento mostra que não
é](../notes/context-free-grammars.pt-BR.md#onde-as-linguagens-livres-de-contexto-terminam). Então $E$ não é livre de
contexto. Aqui o lema sozinho também basta, com a mesma palavra $a^p b^p c^p$. O fechamento diz isso sem nada para
contar.

**As festas injustas são livres de contexto.** Uma festa é injusta quando dois dos números são diferentes. Se $a$ e $b$
fossem iguais, e $b$ e $c$ também, os três seriam. Então dois palpites bastam, *a e b são diferentes* ou *b e c são
diferentes*, e o autômato dá um deles no começo. Dali em diante ele é o autômato do C5 para dois lados. Ele passa pelo
terceiro sabor sem contar e aceita com alguma coisa na pilha no fim, em vez de nada.

<!-- drawing: context-free/unfair.pda -->
```mermaid
flowchart LR
    start(( )) --> guess(("guess"))
    ab(("ab"))
    bc(("bc"))
    s3((("differ-ab")))
    s4((("differ-bc")))
    guess -- "ε, Z / Z" --> ab
    guess -- "ε, Z / Z" --> bc
    ab -- "a, Z / A Z<br/>a, A / A A<br/>a, B / ε<br/>b, Z / B Z<br/>b, B / B B<br/>b, A / ε<br/>c, Z / Z<br/>c, A / A<br/>c, B / B" --> ab
    ab -- "ε, A / A<br/>ε, B / B" --> s3
    bc -- "b, Z / B Z<br/>b, B / B B<br/>b, C / ε<br/>c, Z / C Z<br/>c, C / C C<br/>c, B / ε<br/>a, Z / Z<br/>a, B / B<br/>a, C / C" --> bc
    bc -- "ε, B / B<br/>ε, C / C" --> s4
```

As duas metades são o mesmo autômato com outras letras. Um palpite basta para aceitar, então nada tem de ser comparado
duas vezes.

**O que isso diz.** O complemento de uma linguagem livre de contexto pode não ser livre de contexto: as festas injustas
são, e o complemento delas não é. As interseções também não são seguras. As festas com tantos $a$ quantos $b$ são
livres de contexto, pelo autômato do C5 que passa por $c$, e também as que têm tantos $b$ quantos $c$. A interseção das
duas é $E$.

As linguagens regulares não têm nenhum desses problemas, e o [R4](regular-languages.pt-BR.md#r4-a-batida-secreta) mostra
por quê, para o complemento: os autômatos delas podem ser tornados determinísticos, e aí as respostas podem ser
trocadas. Os autômatos com pilha que são determinísticos também podem ter as respostas trocadas, com algum cuidado com
os movimentos que não leem nada. Então nenhum determinístico aceita as festas injustas, ou as justas seriam livres de
contexto. O palpite do começo tem de ser um palpite.

### Com as ferramentas

O arquivo é [context-free/unfair.pda](context-free/unfair.pda). Na execução de $aabbc$, o palpite que funciona é que
$b$ e $c$ são diferentes.

```text
$ cfg run --trace context-free/unfair.pda aabbc bacacb
  aabbc   ✔ accepted  in 7 moves
      state      still to read  stack  move
      ──────────────────────────────────────────────────────
      guess      aabbc          Z
      bc         aabbc          Z      guess ε Z -> bc Z
      bc         abbc           Z      bc a Z -> bc Z
      bc         bbc            Z      bc a Z -> bc Z
      bc         bc             B Z    bc b Z -> bc B Z
      bc         c              B B Z  bc b B -> bc B B
      bc         ε              B Z    bc c B -> bc ε
      differ-bc  ε              B Z    bc ε B -> differ-bc B
  bacacb  ✘ rejected  after 21 configurations; read at most 6 of 6 terminals
```

Os testes comparam o autômato com uma contagem das letras, em toda palavra de até 8, e montam o produto do autômato do
C5 com o AFD de $`a^*c^*`$.
