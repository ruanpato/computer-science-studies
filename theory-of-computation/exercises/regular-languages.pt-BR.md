[English](regular-languages.md) · **Português**

# Linguagens regulares: exercícios resolvidos

Oito exercícios sobre autômatos finitos e expressões regulares, de montar um autômato a mostrar que não existe
nenhum. As ideias estão explicadas em [Autômatos finitos](../notes/finite-automata.pt-BR.md). Os blocos que começam
com `$` mostram comandos das [ferramentas para autômatos finitos](../automata/README.pt-BR.md) e o que elas imprimem;
o [índice](README.pt-BR.md#como-rodar) diz como rodá-los. Nos desenhos, a seta que vem do pequeno círculo
vazio leva ao estado inicial, e um círculo duplo é um estado que aceita.

## R1. O portão entre o lago e o gramado

O portão do Parque das Capivaras anota uma letra cada vez que uma capivara passa: $o$ quando ela sai para o gramado
(*out*) e $i$ quando volta para dentro do lago (*in*). No gramado cabem duas. O dia começa com todas no lago e tem de
terminar assim. Monte um AFD para os registros que um dia pode ter, demonstre que ele está certo e mostre que nenhum
menor basta. De quantos estados precisa um gramado onde cabem $k$ capivaras?

### Solução

**O que lembrar.** O passado só importa pela quantidade de capivaras no gramado. É um número de 0 a 2, e há um estado
para cada um.

<!-- drawing: regular/lake-gate.fa -->
```mermaid
flowchart LR
    start(( )) --> none((("none")))
    one(("one"))
    two(("two"))
    none -- "o" --> one
    one -- "i" --> none
    one -- "o" --> two
    two -- "i" --> one
```

Uma seta que falta, como $i$ sem ninguém no gramado, representa um movimento para um estado morto, que nunca aceita.

**Por que está certo.** Para uma palavra $w$, seja $d(w)$ o número de $o$ menos o número de $i$. Um registro é
possível quando $0 \leq d(u) \leq 2$ para cada prefixo $u$ de $w$, e $d(w) = 0$. O autômato mantém esta promessa:

> depois de ler $w$, ele está no estado do número $n$ se, e somente se, todo prefixo $u$ de $w$ tem
> $0 \leq d(u) \leq 2$, e $d(w) = n$.

A demonstração é por indução no comprimento de $w$. Para $\varepsilon$, o estado inicial é o do 0, e
$d(\varepsilon) = 0$. Suponha que vale para $w$ e leia mais um símbolo. Com $o$ o estado vai de $n$ para $n + 1$, e
$d(wo) = d(w) + 1$. Com $n = 2$ a seta falta, e tem de faltar: $d(wo) = 3$. Com $i$ é igual, um para baixo, e a seta
falta para $n = 0$. Só o estado do 0 aceita, então uma palavra é aceita exatamente quando é um registro possível.

**Por que nenhum menor basta.** Se duas palavras $x$ e $y$ levam um AFD ao mesmo estado, então $xz$ e $yz$ também
levam, para todo $z$, e as duas são aceitas ou as duas são rejeitadas. Então, quando algum $z$ tem $xz$ aceita e $yz$
rejeitada, $x$ e $y$ precisam de estados diferentes. Para as palavras $\varepsilon$, $o$, $oo$ e $ooo$:

| | $o$ | $oo$ | $ooo$ |
|---|---|---|---|
| $\varepsilon$ | $\varepsilon$ | $\varepsilon$ | $\varepsilon$ |
| $o$ | | $i$ | $i$ |
| $oo$ | | | $ii$ |

Cada célula tem um $z$ que distingue a sua linha da sua coluna: $o \cdot i$ é aceita, e $oo \cdot i$ não é. As quatro
palavras precisam de quatro estados: os três do desenho e o morto. Para um gramado onde cabem $k$, o mesmo argumento
com $\varepsilon, o, o^2, \dots, o^{k+1}$ e $z = i^n$ dá $k + 2$ estados, contando o morto, e o autômato que conta
até $k$ tem essa quantidade.

### Com as ferramentas

O arquivo é [regular/lake-gate.fa](regular/lake-gate.fa).

```text
$ fa run regular/lake-gate.fa '' oi ooiioi ooo oii oio
  ε       ✔ accepted
  oi      ✔ accepted
  ooiioi  ✔ accepted
  ooo     ✘ rejected
  oii     ✘ rejected
  oio     ✘ rejected

$ fa minimize --trace regular/lake-gate.fa
round 0: {none} {dead,one,two}
round 1: {none} {dead,two} {one}
round 2: {none} {dead} {one} {two}
no block splits any further: each block is one state of the minimal DFA
⋮
```

O refinamento da partição encontra as mesmas diferenças: a rodada 0 separa o que $\varepsilon$ distingue, a rodada 1
o que um símbolo distingue, e a rodada 2 o que $ii$ distingue. Nenhum par de estados continua junto.

## R2. O alarme das araras

As araras do parque dizem $a$ ou $r$, o dia inteiro. Um alarme dispara quando alguém diz a mesma coisa duas vezes
seguidas, e continua ligado. Dê um AFN para as palavras que o disparam, transforme-o em um AFD com a construção de
subconjuntos e minimize o AFD.

### Solução

**O AFN**, em [regular/alarm.fa](regular/alarm.fa), espera em *calm* e adivinha, em algum grito, que ele é o primeiro de
dois iguais.

<!-- drawing: regular/alarm.fa -->
```mermaid
flowchart LR
    start(( )) --> calm(("calm"))
    s2(("heard-a"))
    s3(("heard-r"))
    alarm((("alarm")))
    calm -- "a, r" --> calm
    calm -- "a" --> s2
    calm -- "r" --> s3
    s2 -- "a" --> alarm
    s3 -- "r" --> alarm
    alarm -- "a, r" --> alarm
```

**A construção de subconjuntos** acompanha todos os palpites ao mesmo tempo. Cada estado do AFD é o conjunto dos
estados onde o AFN pode estar. De $`\{calm\}`$, o símbolo $a$ leva a $`\{calm, heard\text{-}a\}`$. Dali, outro $a$
vai de *calm* para *calm* e *heard-a*, e de *heard-a* para *alarm*: três estados em um conjunto. O símbolo $r$ vai de
*calm* para *calm* e *heard-r*, e de *heard-a* para lugar nenhum. Os mesmos passos para cada conjunto novo terminam
com cinco:

```text
$ fa determinize --trace regular/alarm.fa
start: ε-closure({calm}) = {calm}
⋮
```

<!-- drawing: dfa regular/alarm.fa -->
```mermaid
flowchart LR
    start(( )) --> s0(("{calm}"))
    s1(("{calm,heard-a}"))
    s2(("{calm,heard-r}"))
    s3((("{calm,alarm,heard-a}")))
    s4((("{calm,alarm,heard-r}")))
    s0 -- "a" --> s1
    s0 -- "r" --> s2
    s1 -- "a" --> s3
    s1 -- "r" --> s2
    s2 -- "a" --> s1
    s2 -- "r" --> s4
    s3 -- "a" --> s3
    s3 -- "r" --> s4
    s4 -- "a" --> s3
    s4 -- "r" --> s4
```

**A minimização** começa com dois blocos, o dos conjuntos que aceitam e o dos outros. Os dois conjuntos com *alarm*
nunca saem do bloco deles, com nenhum símbolo, então nada os distingue. Os outros três se separam na primeira rodada:
$a$ só leva $`\{calm, heard\text{-}a\}`$ ao bloco que aceita, e $r$ só leva $`\{calm, heard\text{-}r\}`$.

```text
$ fa minimize --trace regular/alarm.fa
round 0: {{calm},{calm,heard-a},{calm,heard-r}} {{calm,alarm,heard-a},{calm,alarm,heard-r}}
round 1: {{calm}} {{calm,heard-a}} {{calm,heard-r}} {{calm,alarm,heard-a},{calm,alarm,heard-r}}
no block splits any further: each block is one state of the minimal DFA

kind     dfa
alphabet a r
states   {calm} {calm,heard-a} {calm,heard-r} {calm,alarm,heard-a}+1
start    {calm}
accept   {calm,alarm,heard-a}+1
{calm}                 a -> {calm,heard-a}
{calm}                 r -> {calm,heard-r}
{calm,heard-a}         a -> {calm,alarm,heard-a}+1
{calm,heard-a}         r -> {calm,heard-r}
{calm,heard-r}         a -> {calm,heard-a}
{calm,heard-r}         r -> {calm,alarm,heard-a}+1
{calm,alarm,heard-a}+1 a -> {calm,alarm,heard-a}+1
{calm,alarm,heard-a}+1 r -> {calm,alarm,heard-a}+1
```

<!-- drawing: min regular/alarm.fa -->
```mermaid
flowchart LR
    start(( )) --> q0(("q0"))
    q1(("q1"))
    q2(("q2"))
    q3((("q3")))
    q0 -- "a" --> q1
    q0 -- "r" --> q2
    q1 -- "a" --> q3
    q1 -- "r" --> q2
    q2 -- "a" --> q1
    q2 -- "r" --> q3
    q3 -- "a, r" --> q3
```

Os quatro estados dizem o que importa do passado: ainda nenhum grito, o último foi $a$, o último foi $r$, e o alarme
está ligado. Os cinco conjuntos da construção lembravam do último grito também depois do alarme, quando ninguém mais
pergunta.

**Uma expressão para as mesmas palavras** vem do AFN, lido como um caminho: qualquer coisa, dois gritos iguais,
qualquer coisa.

```text
$ fa equiv regular/alarm.fa 're:(a|r)*(aa|rr)(a|r)*'
✔ equivalent: both accept the same words
```

## R3. Cafés com e sem leite

No Café Quântico os pedidos de uma manhã são anotados em fila: $c$ para um café e $cm$ para um café com leite
(*milk*). A expressão é $`(c \mid cm)^*`$. Vá dela até o AFD mínimo, uma construção por vez. Depois volte do AFD para
uma expressão com equações, em vez da eliminação de estados.

### Solução

**Da expressão para um AFN-ε.** A construção de Thompson dá dois estados a cada símbolo, dois à união e dois à
estrela, e um movimento vazio à concatenação: dez estados.

<!-- drawing: regex '(c|cm)*' -->
```mermaid
flowchart LR
    start(( )) --> q0(("q0"))
    q1(("q1"))
    q9((("q9")))
    q2(("q2"))
    q4(("q4"))
    q3(("q3"))
    q5(("q5"))
    q8(("q8"))
    q6(("q6"))
    q7(("q7"))
    q0 -- "ε" --> q1
    q0 -- "ε" --> q9
    q1 -- "ε" --> q2
    q1 -- "ε" --> q4
    q2 -- "c" --> q3
    q4 -- "c" --> q5
    q3 -- "ε" --> q8
    q5 -- "ε" --> q6
    q8 -- "ε" --> q1
    q8 -- "ε" --> q9
    q6 -- "m" --> q7
    q7 -- "ε" --> q8
```

**Do AFN-ε para um AFD.** O fecho-ε de $q_0$ é $`\{q_0, q_1, q_2, q_4, q_9\}`$: o começo de cada pedido e o fim. Três
conjuntos bastam.

```text
$ fa regex --to dfa --table '(c|cm)*'
dfa · 3 states, 3 accepting · alphabet {c, m}

  state                        │ c                           m
  ─────────────────────────────┼────────────────────────────────────────────────
  →* {q0,q1,q2,q4,q9}          │ {q1,q2,q3,q4,q5,q6,q8,q9}   ·
   * {q1,q2,q3,q4,q5,q6,q8,q9} │ {q1,q2,q3,q4,q5,q6,q8,q9}   {q1,q2,q4,q7,q8,q9}
   * {q1,q2,q4,q7,q8,q9}       │ {q1,q2,q3,q4,q5,q6,q8,q9}   ·
```

Depois de um $c$ o autômato está em dois lugares, no fim de um café e no meio de um café com leite. O símbolo
seguinte diz em qual.

**Do AFD para o mínimo.** Os três conjuntos aceitam. O que faz diferença é a seta que falta: o segundo conjunto tem
um movimento com $m$, e os outros dois não têm. Esses dois também concordam em $c$, então são um estado só.

<!-- drawing: regular/coffee-and-milk.fa -->
```mermaid
flowchart LR
    start(( )) --> fresh((("fresh")))
    poured((("poured")))
    fresh -- "c" --> poured
    poured -- "c" --> poured
    poured -- "m" --> fresh
```

**De volta, com equações.** Seja $F$ o conjunto das palavras que levam de *fresh* a um estado que aceita, e $P$ o das
que levam de *poured* até lá. Cada seta é um termo: a partir de *fresh* a palavra é $c$ e depois uma palavra de $P$,
ou é $\varepsilon$, já que *fresh* aceita.

```math
F = cP \mid \varepsilon \qquad\qquad P = cP \mid mF \mid \varepsilon
```

Para resolvê-las, uma regra basta. **Regra de Arden**: se $\varepsilon \notin A$, a única solução de
$X = AX \mid B$ é $`X = A^*B`$.

- Ela é uma solução: $`A^*B = AA^*B \mid B`$, já que uma palavra de $`A^*`$ é vazia ou começa com uma palavra de $A$.
- Qualquer solução $X$ tem todas as palavras de $`A^*B`$: ela tem as de $B$ e, com as de $A^nB$, tem as de
  $A^{n+1}B$.
- Nenhuma solução $X$ tem outras palavras. Tome uma palavra mais curta $w \in X$ que não está em $`A^*B`$. Ela não
  está em $B$, então $w = ax$ com $a \in A$ e $x \in X$. Como $a$ não é vazia, $x$ é mais curta que $w$, então
  $`x \in A^*B`$, e aí $`w \in A^*B`$ também.

Na equação de $P$, tome $A = c$ e $B = mF \mid \varepsilon$:

```math
P = c^*(mF \mid \varepsilon)
```

Ponha isso na equação de $F$, e escreva $c^+$ no lugar de $`cc^*`$:

```math
F = cc^*(mF \mid \varepsilon) \mid \varepsilon = c^+mF \mid c^+ \mid \varepsilon = c^+mF \mid c^*
```

Agora $A = c^+m$ e $`B = c^*`$, e a regra dá

```math
F = (c^+m)^* c^*
```

Leia de novo: a manhã é cortada depois de cada café com leite, e o que sobra no fim é preto.

### Com as ferramentas

O arquivo é [regular/coffee-and-milk.fa](regular/coffee-and-milk.fa). `fa toregex` elimina estados e chega à mesma
expressão.

```text
$ fa equiv regular/coffee-and-milk.fa 're:(c|cm)*'
✔ equivalent: both accept the same words

$ fa equiv regular/coffee-and-milk.fa 're:(c+m)*c*'
✔ equivalent: both accept the same words

$ fa toregex regular/coffee-and-milk.fa
(c+m)*c*
```

## R4. A batida secreta

Os tatus abrem a toca para quem conhece a batida, uma palavra de batidas $k$ (*knock*) e pausas $p$. Ela começa com
uma batida e termina com uma batida, e nunca tem duas pausas seguidas, senão o tatu da porta dorme. Monte o autômato a
partir de um autômato para cada regra.

### Solução

**A primeira regra** é fácil de dizer com um AFD. Uma palavra está certa enquanto o último símbolo é $k$.

<!-- drawing: regular/knock-to-knock.fa -->
```mermaid
flowchart LR
    start(( )) --> silence(("silence"))
    knock((("knock")))
    pause(("pause"))
    silence -- "k" --> knock
    knock -- "k" --> knock
    knock -- "p" --> pause
    pause -- "k" --> knock
    pause -- "p" --> pause
```

**A segunda regra** é mais fácil de dizer ao contrário: um AFN encontra as palavras que *têm* duas pausas seguidas.

<!-- drawing: regular/long-pause.fa -->
```mermaid
flowchart LR
    start(( )) --> listen(("listen"))
    yawn(("yawn"))
    asleep((("asleep")))
    listen -- "k, p" --> listen
    listen -- "p" --> yawn
    yawn -- "p" --> asleep
    asleep -- "k, p" --> asleep
```

O que se quer é o complemento, e aqui há uma armadilha. Trocar os estados que aceitam deste AFN dá um autômato que
aceita em *listen* e em *yawn*. A execução que fica em *listen* lê qualquer palavra, então esse autômato aceita tudo,
$pp$ inclusive. Um AFN aceita quando *alguma* execução aceita, e "alguma execução não aceita" não é o contrário de
"alguma execução aceita". Em um AFD completo há uma execução para cada palavra, e ali a troca está certa. Portanto:
primeiro a construção de subconjuntos, depois a troca.

```text
$ fa complement --table regular/long-pause.fa
dfa · 4 states, 2 accepting · alphabet {k, p}

  state                   │ k                 p
  ────────────────────────┼───────────────────────────────────────
  →* {listen}             │ {listen}          {listen,yawn}
   * {listen,yawn}        │ {listen}          {listen,asleep,yawn}
     {listen,asleep,yawn} │ {listen,asleep}   {listen,asleep,yawn}
     {listen,asleep}      │ {listen,asleep}   {listen,asleep,yawn}
```

Duas pausas levam a $`\{listen, asleep, yawn\}`$, e dali nenhum estado aceita. Sem esses dois estados, e com nomes
mais curtos, é [regular/no-long-pause.fa](regular/no-long-pause.fa):

<!-- drawing: regular/no-long-pause.fa -->
```mermaid
flowchart LR
    start(( )) --> awake((("awake")))
    yawn((("yawn")))
    awake -- "k" --> awake
    awake -- "p" --> yawn
    yawn -- "k" --> awake
```

**As duas regras ao mesmo tempo** são o produto. Um estado é um par, com um estado de cada autômato, contando os
mortos, e aceita quando os dois aceitam. Há $4 \cdot 3 = 12$ pares, e oito podem ser alcançados.

```text
$ fa intersect --table regular/knock-to-knock.fa regular/no-long-pause.fa
dfa · 8 states, 1 accepting · alphabet {k, p}

  state              │ k               p
  ───────────────────┼─────────────────────────────
  →  (silence,awake) │ (knock,awake)   (dead,yawn)
   * (knock,awake)   │ (knock,awake)   (pause,yawn)
     (dead,yawn)     │ (dead,awake)    (dead,dead)
     (pause,yawn)    │ (knock,awake)   (pause,dead)
     (dead,awake)    │ (dead,awake)    (dead,yawn)
     (dead,dead)     │ (dead,dead)     (dead,dead)
     (pause,dead)    │ (knock,dead)    (pause,dead)
     (knock,dead)    │ (knock,dead)    (pause,dead)
```

Cinco dos oito não levam a nada: uma palavra que começou com uma pausa, ou que teve duas seguidas, não tem conserto.
Sobram três: (silence, awake), (knock, awake) e (pause, yawn). O primeiro e o último esperam uma batida e não aceitam
outra coisa, então são o mesmo estado.

<!-- drawing: regular/secret-knock.fa -->
```mermaid
flowchart LR
    start(( )) --> wait(("wait"))
    knock((("knock")))
    wait -- "k" --> knock
    knock -- "k" --> knock
    knock -- "p" --> wait
```

O arquivo é [regular/secret-knock.fa](regular/secret-knock.fa), e a expressão se lê no desenho: uma batida, e depois
batidas com uma pausa ou nenhuma antes de cada uma, $`k(p?k)^*`$.

### Com as ferramentas

```text
$ fa equiv regular/secret-knock.fa 're:k(p?k)*'
✔ equivalent: both accept the same words

$ fa run regular/secret-knock.fa k kpk kkpkk kppk pk ''
  k      ✔ accepted
  kpk    ✔ accepted
  kkpkk  ✔ accepted
  kppk   ✘ rejected
  pk     ✘ rejected
  ε      ✘ rejected
```

A primeira regra está em [regular/knock-to-knock.fa](regular/knock-to-knock.fa), e o contrário da segunda em
[regular/long-pause.fa](regular/long-pause.fa).

## R5. Os números de Zorg, lidos de trás para a frente

No planeta Zorg os números são em binário, e ninguém combinou de que lado eles são lidos. A fila da clínica chama os
múltiplos de 3, e nunca houve uma reclamação. A fila do banco chama os múltiplos de 5, e há briga todo dia. Explique
com autômatos.

### Solução

**Os múltiplos, da esquerda para a direita.** Se os bits lidos até agora são o número $n$, mais um bit $b$ faz dele
$2n + b$. Só o resto importa, então o AFD dos múltiplos de $m$ tem os estados $0, \dots, m - 1$, que os arquivos
chamam de *r0*, *r1* e assim por diante, e os movimentos

```math
\delta(r, b) = (2r + b) \bmod m
```

e o estado 0 é o inicial e o único que aceita. Para $m = 3$:

<!-- drawing: regular/multiples-of-3.fa -->
```mermaid
flowchart LR
    start(( )) --> r0((("r0")))
    r1(("r1"))
    r2(("r2"))
    r0 -- "0" --> r0
    r0 -- "1" --> r1
    r1 -- "0" --> r2
    r1 -- "1" --> r0
    r2 -- "0" --> r1
    r2 -- "1" --> r2
```

**As mesmas palavras, da direita para a esquerda.** Vire cada seta ao contrário e troque o estado inicial com o que
aceita. Em geral isso dá um AFN, já que muitas setas com o mesmo símbolo podem chegar a um estado. Aqui não: para $m$
ímpar, dois restos diferentes nunca têm o mesmo dobro, então chega a cada estado uma seta com cada bit. Seja $h$ a
metade de 1, o número com $2h \equiv 1 \pmod m$. A seta com $b$ que chega a $s$ vem do $r$ com $2r + b \equiv s$:

```math
r = h(s - b) \bmod m
```

**Para $m = 3$,** a metade de 1 é 2, já que $2 \cdot 2 = 4 \equiv 1$. Então
$r = 2(s - b) = 2s - 2b \equiv 2s + b$. É $\delta(s, b)$ outra vez: com as setas viradas, o autômato é ele mesmo. No
desenho, cada seta de um estado para outro tem uma com o mesmo bit que volta. Um número é múltiplo de 3 exatamente
quando é múltiplo lido de trás para a frente, e a clínica tem paz.

**Para $m = 5$,** a metade de 1 é 3, e $r = 3(s - b) \equiv 3s + 2b$. Isso não é $2s + b$.

| estado $s$ | com 0, $2s$ | com 1, $2s + 1$ | com 0, $3s$ | com 1, $3s + 2$ |
|---|---|---|---|---|
| 0 | 0 | 1 | 0 | 2 |
| 1 | 2 | 3 | 3 | 0 |
| 2 | 4 | 0 | 1 | 3 |
| 3 | 1 | 2 | 4 | 1 |
| 4 | 3 | 4 | 2 | 4 |

As duas primeiras colunas de movimentos são [regular/multiples-of-5.fa](regular/multiples-of-5.fa), e as duas últimas,
[regular/multiples-of-5-backwards.fa](regular/multiples-of-5-backwards.fa). Tabelas diferentes ainda poderiam ter as
mesmas palavras, então a pergunta vai para o produto das duas.

```text
$ fa equiv regular/multiples-of-5.fa regular/multiples-of-5-backwards.fa
✘ different: 10011 is accepted by regular/multiples-of-5-backwards.fa only

$ fa run --trace regular/multiples-of-5.fa 11001 10011
  11001  ✔ accepted
      start    {r0}
      read 1   {r1}
      read 1   {r3}
      read 0   {r1}
      read 0   {r2}
      read 1   {r0}
  10011  ✘ rejected
      start    {r0}
      read 1   {r1}
      read 0   {r2}
      read 0   {r4}
      read 1   {r4}
      read 1   {r4}
```

A palavra mais curta com briga é $10011$: 19 de um lado, e $11001$, 25, do outro.

**E para os outros números ímpares?** Só 1 e 3 têm paz. Diga que o último bit de um número está na casa 0, então um 1
na casa $i$ vale $2^i$. Lido de trás para a frente, em uma palavra de $n$ bits, ele vale
$2^{n-1-i} \equiv 2^{n-1}h^i$. Todas as casas têm o fator $2^{n-1}$, que tem inverso, então o número lido de trás para
a frente é múltiplo de $m$ exatamente quando a soma dos $h^i$ é. Alguma potência de 2 tem $2^t \equiv 1$. Tome o
número com um 1 na casa 1 e um 1 em cada uma das casas $t, 2t, \dots, (m - 2)t$:

```math
2 + (m - 2) \equiv 0 \pmod m \qquad\text{mas, de trás para a frente,}\qquad h + (m - 2) \equiv h - 2 \pmod m
```

O segundo só é 0 se $h \equiv 2$, isto é, $1 \equiv 2h \equiv 4$, e isso só acontece quando $m$ divide 3.

### Com as ferramentas

```text
$ fa run regular/multiples-of-3.fa 110 011 1001 10101 111
  110    ✔ accepted
  011    ✔ accepted
  1001   ✔ accepted
  10101  ✔ accepted
  111    ✘ rejected
```

Os testes montam os autômatos de todos os números ímpares até 41, viram as setas e comparam. A clínica usa
[regular/multiples-of-3.fa](regular/multiples-of-3.fa).

## R6. O bilhete manchado

Um bilhete do trenzinho do parque tem furos e pontos alternados, $hd$ uma vez ou mais (*hole*, furo, e *dot*, ponto).
Alguém derramou café em um deles, e *um* símbolo não pode ser lido, nem mesmo que ele estava ali. Dê um autômato para
as palavras que um bilhete com uma mancha pode mostrar, de um jeito que sirva para qualquer linguagem regular $L$ no
lugar dos bilhetes.

### Solução

A nova linguagem é

```math
S(L) = \{\, xy \mid xay \in L \text{ para algum símbolo } a \,\}
```

**A construção.** Tome um AFD para $L$ e faça uma cópia dele, com uma linha em cada nome ($q$ vira $q'$). O autômato
começa no original, onde nada foi pulado ainda. Para cada movimento $q \xrightarrow{a} r$, acrescente um movimento
vazio de $q$ para $r'$: ele faz o que $a$ faria, sem lê-lo, e vai para a cópia. Da cópia não há caminho de volta, e só
ali os estados aceitam.

Para os bilhetes, o AFD é [regular/ticket.fa](regular/ticket.fa):

<!-- drawing: regular/ticket.fa -->
```mermaid
flowchart LR
    start(( )) --> blank(("blank"))
    hole(("hole"))
    dot((("dot")))
    blank -- "h" --> hole
    hole -- "d" --> dot
    dot -- "h" --> hole
```

e o resultado é [regular/stained-ticket.fa](regular/stained-ticket.fa), sem o estado *blank'*, ao qual nenhuma seta
chega:

<!-- drawing: regular/stained-ticket.fa -->
```mermaid
flowchart LR
    start(( )) --> blank(("blank"))
    s4(("hole'"))
    hole(("hole"))
    s1((("dot'")))
    dot(("dot"))
    blank -- "ε" --> s4
    blank -- "h" --> hole
    s4 -- "d" --> s1
    hole -- "ε" --> s1
    hole -- "d" --> dot
    s1 -- "h" --> s4
    dot -- "ε" --> s4
    dot -- "h" --> hole
```

**Por que está certo.** Suponha que $xay \in L$. O original lê $x$ e chega a algum $q$, com $q \xrightarrow{a} r$. O
movimento vazio vai para $r'$, e a cópia lê $y$ como o original leria, até um estado que aceita. Então $xy$ é aceita.
Agora suponha que uma palavra é aceita. A execução dela vai do original para a cópia exatamente uma vez, por um
movimento vazio que existe por causa de algum $q \xrightarrow{a} r$. Seja $x$ o que foi lido antes e $y$ o que foi
lido depois. Os mesmos estados, sem a linha, são uma execução do AFD sobre $xay$ que aceita.

Portanto as linguagens regulares são fechadas por manchas, e o autômato tem no máximo o dobro dos estados.

**Uma conferência à mão.** Uma mancha em um bilhete tira um $h$ ou um $d$ de um dos pares, e deixa o outro sozinho
entre pares inteiros: $`(hd)^*(h \mid d)(hd)^*`$.

### Com as ferramentas

```text
$ fa equiv regular/stained-ticket.fa 're:(hd)*(h|d)(hd)*'
✔ equivalent: both accept the same words

$ fa run --trace regular/stained-ticket.fa hdd
  hdd  ✔ accepted
      start    {blank,hole'}
      read h   {dot',hole}
      read d   {dot,hole'}
      read d   {dot'}

$ fa minimize --table --rename regular/stained-ticket.fa
dfa · 4 states, 2 accepting · alphabet {d, h}

  state │ d    h
  ──────┼────────
  →  q0 │ q1   q2
   * q1 │ ·    q3
   * q2 │ q0   q3
     q3 │ q1   ·
```

Na execução de $hdd$, o primeiro conjunto já tem *hole'*: o primeiro símbolo pode ser o que está debaixo do café. Os
testes aplicam a construção a outros autômatos desta página e comparam o resultado com a definição.

## R7. Um portão sem limite

Outro parque tem um gramado do tamanho que se quiser. O portão ainda anota $o$ e $i$, o dia começa e termina com todas
no lago, e ninguém volta sem ter saído. Mostre que nenhum autômato finito confere os registros desse parque, de dois
jeitos.

### Solução

Seja $G$ essa linguagem: as palavras com $d(u) \geq 0$ para cada prefixo $u$, e $d(w) = 0$ no fim. Na solução do R1 o
número de estados crescia com o espaço no gramado. Isso sugere a resposta, e ainda não é uma demonstração.

**Primeiro jeito: o lema do bombeamento.** Suponha que um AFD com $p$ estados aceita $G$. Em uma palavra de $p$
símbolos ou mais, ele passou por $p + 1$ estados, contando o inicial, depois dos $p$ primeiros símbolos, então algum
estado veio duas vezes. Corte a palavra ali: $w = xyz$, com $|xy| \leq p$ e $y \neq \varepsilon$, onde $y$ é um laço.
O laço pode ser percorrido qualquer número de vezes, então $xy^tz \in G$ para cada $t \geq 0$.

Agora escolha $w = o^p i^p$, que está em $G$. Seja qual for o corte, $y$ está nos $p$ primeiros símbolos, então
$y = o^k$ com $1 \leq k \leq p$. Com o laço percorrido duas vezes, a palavra é

```math
xy^2z = o^{p+k} i^p
```

em que $k$ capivaras dormem no gramado. Ela não está em $G$, e o AFD não existe.

A escolha da palavra é nossa, e a escolha do corte não é. Com $w = (oi)^p$ o argumento falharia: quando $p \geq 2$, o
corte pode ser $y = oi$, e $(oi)^{p+1}$ está em $G$, então não há contradição.

**Segundo jeito: prefixos demais para distinguir.** Como no R1, duas palavras precisam de estados diferentes quando
algum $z$ completa uma e não a outra. Tome $o^m$ e $o^n$ com $m \neq n$, e $z = i^m$: $o^m i^m \in G$, e
$o^n i^m \notin G$. Então $\varepsilon, o, oo, ooo, \dots$ precisam de um estado cada uma, e há infinitas delas.

O segundo jeito diz mais. Ele mostra do que o autômato teria de se lembrar, um número sem limite. E funciona nos dois
sentidos: uma linguagem é regular exatamente quando um número finito de estados basta para distinguir os prefixos.

### Com as ferramentas

Esta é uma demonstração sobre todos os autômatos, e nenhum programa a confere. Os testes conferem o que ela diz para
números pequenos: para cada $p$ até 12, cada um dos $p(p+1)/2$ cortes de $o^p i^p$ sai de $G$ quando o laço é
percorrido duas vezes. Uma pilha é o que falta ao portão, e o próximo grupo começa ali:
[linguagens livres de contexto](context-free-languages.pt-BR.md).

## R8. Tantas saídas quantas voltas, ou não

Em um terceiro parque o portão está quebrado, e deixa qualquer um entrar a qualquer momento. O zelador tem curiosidade
pelos dias em que os números de $o$ e de $i$ são *diferentes*, em qualquer ordem das letras. Mostre que essa linguagem
$D$ não é regular.

### Solução

**Com propriedades de fechamento.** Suponha que $D$ é regular. Então o complemento $\overline{D}$ também é, e também a
interseção do complemento com uma linguagem regular. Escolha a que põe as letras em ordem:

```math
\overline{D} \cap L(o^*i^*) = \{\, o^n i^n \mid n \geq 0 \,\}
```

O primeiro jeito do R7 mostra que essa linguagem não é regular: a palavra $o^p i^p$ está nela, e $o^{p+k} i^p$ não
está. Então $D$ também não é regular.

**Só com o lema do bombeamento.** Dá para fazer, e mostra por que vale a pena conhecer o outro jeito. Uma palavra de
$D$ tem contagens diferentes, e repetir uma parte tem de torná-las *iguais*, seja qual for o comprimento $k$ dessa
parte. Só uma palavra cuidadosa consegue:

```math
w = o^p i^{p + p!}
```

O corte dá $y = o^k$ com $1 \leq k \leq p$. Todo $k$ desses divide $p!$, então $t = 1 + p!/k$ é um número inteiro, e

```math
xy^tz = o^{p + (t - 1)k} i^{p + p!} = o^{p + p!} i^{p + p!} \notin D
```

**Qual usar?** O lema precisa de uma palavra que funcione contra todos os cortes. Quando a linguagem diz que algo é
*diferente*, ou que *não* tem uma certa forma, é difícil achar essa palavra, e o complemento diz que algo é igual. Vá
para o complemento, tire o que está fora de ordem com uma linguagem regular, e use no que sobrou o lema, ou uma
linguagem que já se sabe que não é regular.

### Com as ferramentas

De novo, não há programa para "todos os autômatos". Os testes tomam cada corte da palavra acima para $p$ até 6, em que
a palavra já tem 732 letras, e encontram contagens iguais todas as vezes.
