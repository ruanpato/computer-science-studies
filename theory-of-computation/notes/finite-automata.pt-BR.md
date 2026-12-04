[English](finite-automata.md) · **Português**

# Autômatos finitos

Um autômato finito lê uma palavra um símbolo por vez, lembra só em qual de um número finito de estados
está e, no fim, diz sim ou não. As linguagens que ele reconhece são as linguagens regulares, as mesmas que
as expressões regulares descrevem. Analisadores léxicos, busca em texto e verificadores de protocolo são
autômatos finitos, e os algoritmos deste texto são como eles são construídos: de uma expressão a um autômato
não determinístico, a um determinístico, ao menor determinístico.

**Antes de ler:** conjuntos, a união e o produto de conjuntos; grafos e busca em largura; o que é uma
palavra sobre um alfabeto.
**Neste repositório:** o [kit de autômatos finitos](../automata/README.pt-BR.md), cujo comando `fa` roda
todos os exemplos abaixo, e o [visualizador](../automata-visualiser/README.pt-BR.md), uma página que desenha os
autômatos e mostra as execuções um símbolo por vez. Os nomes de arquivo em `examples/` são os do kit.

## Autômatos finitos determinísticos

Um autômato finito determinístico (AFD) tem um estado para cada coisa que vale a pena lembrar sobre a
parte da palavra lida até agora, e exatamente um jeito de seguir de cada estado com cada símbolo.

Um AFD é uma tupla $M = (Q, \Sigma, \delta, q_0, F)$: um conjunto finito de estados $Q$, um alfabeto
$\Sigma$, uma função de transição $\delta : Q \times \Sigma \to Q$, um estado inicial $q_0 \in Q$ e um
conjunto de estados de aceitação $F \subseteq Q$. A função se estende a palavras:

$$
\hat\delta(q, \varepsilon) = q, \qquad \hat\delta(q, wa) = \delta(\hat\delta(q, w), a)
$$

e a linguagem de $M$ é $`L(M) = \{\, w \in \Sigma^* \mid \hat\delta(q_0, w) \in F \,\}`$.

Quando $\delta$ é parcial, um movimento que falta vale por um movimento para um *estado morto*, que fica
nele mesmo com qualquer símbolo e nunca aceita. Acrescentar esse estado torna o AFD *completo*; ele aceita
as mesmas palavras.

### Como funciona

```text
state := q0
for each symbol a of w:
    if δ(state, a) is undefined: reject
    state := δ(state, a)
accept if state ∈ F
```

### Exemplo resolvido

A máquina de espresso de `coffee-machine.fa` aceita moedas de 25 centavos $q$ e de 50 centavos $h$ e
aceita quando elas somam exatamente um real. Cada estado é o valor pago até agora.

```mermaid
flowchart LR
    start(( )) --> broke((broke))
    broke -- q --> c25((c25))
    broke -- h --> c50((c50))
    c25 -- q --> c50
    c25 -- h --> c75((c75))
    c50 -- q --> c75
    c50 -- h --> espresso(((espresso)))
    c75 -- q --> espresso
```

Em $qhq$: $\hat\delta(\text{broke}, q) = \text{c25}$, depois $\delta(\text{c25}, h) = \text{c75}$, depois
$\delta(\text{c75}, q) = \text{espresso} \in F$, então $qhq$ é aceita. Em $qhh$ a execução chega a c75 e
não encontra movimento com $h$: a palavra é rejeitada.

### Custo

Uma consulta à tabela por símbolo: tempo $O(|w|)$ e espaço extra $O(1)$.

### No código

`(*DFA).Run` e `(*DFA).Accepts` em [simulate.go](../automata/simulate.go). O AFD guarda um mapa por
estado, `Delta[q][a]`, então uma chave que falta é o estado morto.

## Autômatos finitos não determinísticos

Um autômato finito não determinístico (AFN) pode ter vários movimentos, ou nenhum, para um estado e um
símbolo. Ele aceita uma palavra quando *alguma* sequência de escolhas lê a palavra inteira e termina num
estado de aceitação. Adivinhar torna muitos autômatos bem menores de escrever.

A única mudança na definição é a função de transição, que agora devolve um conjunto de estados:
$\delta : Q \times \Sigma \to 2^Q$. Em palavras,

```math
\hat\delta(q, \varepsilon) = \{q\}, \qquad \hat\delta(q, wa) = \bigcup_{p \in \hat\delta(q, w)} \delta(p, a)
```

e $w \in L(M)$ quando $\hat\delta(q_0, w) \cap F \neq \emptyset$.

### Como funciona

Um AFN roda seguindo todas as escolhas ao mesmo tempo: guarde o conjunto de estados em que o autômato
poderia estar.

```text
S := {q0}
for each symbol a of w:
    S := ⋃ { δ(p, a) : p ∈ S }
accept if S ∩ F ≠ ∅
```

### Exemplo resolvido

O gato Mingau anda num teclado com as teclas $m, e, o, w$. O AFN de `cat-on-keyboard.fa` aceita os
passeios que digitam *meow* em algum lugar: no estado idle ele adivinha, a cada $m$, se o meow começa ali.

```mermaid
flowchart LR
    start(( )) --> idle((idle))
    idle -- "m, e, o, w" --> idle
    idle -- m --> m((m))
    m -- e --> me((me))
    me -- o --> meo((meo))
    meo -- w --> meow(((meow)))
    meow -- "m, e, o, w" --> meow
```

Em $mmeow$ os conjuntos são $`\{idle\} \xrightarrow{m} \{idle, m\} \xrightarrow{m} \{idle, m\}
\xrightarrow{e} \{idle, me\} \xrightarrow{o} \{idle, meo\} \xrightarrow{w} \{idle, meow\}`$, que contém
meow: aceita. `fa run --trace examples/cat-on-keyboard.fa mmeow` imprime esses conjuntos.

### Custo

Cada passo pode olhar todos os movimentos de todos os estados do conjunto: tempo
$O(|w| \cdot |Q|^2)$ e espaço $O(|Q|)$.

## Movimentos vazios e o fecho-ε

Um AFN-ε também pode se mover sem ler um símbolo, num movimento vazio (ε). Os movimentos vazios colam
autômatos: uma parte opcional é um movimento vazio em volta dela, uma escolha são dois movimentos vazios
para dois autômatos.

O *fecho-ε* $E(S)$ de um conjunto de estados é o menor conjunto que contém $S$ e, com cada estado $p$,
todos os estados de $\delta(p, \varepsilon)$. Um passo de um AFN-ε lê um símbolo e depois fecha:

```math
\hat\delta(S, a) = E\Big(\bigcup_{p \in S} \delta(p, a)\Big), \qquad \text{a partir de } E(\{q_0\})
```

### Como funciona

O fecho é uma busca no grafo que só segue arestas ε.

```text
closure := S; stack := S
while stack is not empty:
    p := pop(stack)
    for each t in δ(p, ε) not in closure:
        add t to closure; push t
return closure
```

### Exemplo resolvido

Os números do planeta Zorg (`zorg-numbers.fa`) têm um sinal opcional, bits e uma parte fracionária
opcional. O sinal é opcional por causa de um movimento vazio de begin para sign.

```mermaid
flowchart LR
    start(( )) --> begin((begin))
    begin -- "+, -" --> sign((sign))
    begin -- ε --> sign
    sign -- "0, 1" --> int(((int)))
    int -- "0, 1" --> int
    int -- "." --> point((point))
    point -- "0, 1" --> frac(((frac)))
    frac -- "0, 1" --> frac
```

$`E(\{begin\}) = \{begin, sign\}`$, então a execução de $1.$ vai de $`\{begin, sign\} \xrightarrow{1}
\{int\} \xrightarrow{.} \{point\}`$ e para ali: point não aceita, e $1.$ é rejeitada. A execução de
$-10.1$ termina em $`\{frac\}`$ e é aceita.

### No código

`(*NFA).EpsilonClosure`, `Move` e `Trace` em [simulate.go](../automata/simulate.go); os movimentos vazios
ficam na chave `Epsilon`, que vale $-1$ e por isso nunca é um símbolo. `trace`, em
[run.ts](../automata-visualiser/src/run.ts), dá os mesmos conjuntos à página, que marca os estados que só o fecho
acrescentou de um jeito diferente dos que o símbolo alcançou.

## A construção de subconjuntos

Todo AFN-ε tem um AFD que aceita a mesma linguagem. Os estados dele são os conjuntos de estados do AFN em
que a execução das seções anteriores pode estar.

```math
Q_D \subseteq 2^{Q_N}, \quad q_D = E(\{q_0\}), \quad
\delta_D(S, a) = E\Big(\bigcup_{p \in S} \delta_N(p, a)\Big), \quad
F_D = \{\, S \mid S \cap F_N \neq \emptyset \,\}
```

### Como funciona

Só os conjuntos alcançáveis a partir do início são construídos, com uma lista de trabalho:

```text
start := E({q0}); states := [start]
for each set S in states, in order:
    for each symbol a:
        T := E(move(S, a))
        if T is empty: no move              (the dead state)
        if T is not in states: append T     (a new DFA state)
        δD(S, a) := T
```

### Exemplo resolvido

`fa determinize --trace examples/cat-on-keyboard.fa` lista todos os passos. Os primeiros:

| estado do AFD | símbolo | movimento | fecho-ε | |
|---|---|---|---|---|
| $`\{idle\}`$ | $e$ | $`\{idle\}`$ | $`\{idle\}`$ | |
| $`\{idle\}`$ | $m$ | $`\{idle, m\}`$ | $`\{idle, m\}`$ | novo |
| $`\{idle, m\}`$ | $e$ | $`\{idle, me\}`$ | $`\{idle, me\}`$ | novo |
| $`\{idle, me\}`$ | $o$ | $`\{idle, meo\}`$ | $`\{idle, meo\}`$ | novo |
| $`\{idle, meo\}`$ | $w$ | $`\{idle, meow\}`$ | $`\{idle, meow\}`$ | novo |
| $`\{idle, meow\}`$ | $m$ | $`\{idle, meow, m\}`$ | $`\{idle, meow, m\}`$ | novo |

A construção termina com 8 estados no AFD, dos $2^5 = 32$ conjuntos possíveis: quatro antes de o meow
aparecer, e quatro depois, que ainda acompanham um meow em andamento, embora isso já não importe. A
próxima seção elimina esse desperdício.

### Custo

Pode haver até $2^{|Q_N|}$ estados no AFD, e algumas linguagens precisam de todos. O AFN de
`third-from-last.fa` tem 4 estados e aceita as cadeias de bits cujo terceiro símbolo a partir do fim é 1.
Qualquer AFD para ela precisa de pelo menos $2^3 = 8$ estados: tome duas palavras diferentes $x \neq y$ de
comprimento 3, e uma posição $i$ em que elas diferem, digamos $x_i = 1$ e $y_i = 0$; então $x0^{i-1}$ é
aceita e $y0^{i-1}$ não, então nenhum AFD pode estar no mesmo estado depois de $x$ e depois de $y$. Cada
passo da construção custa $O(|Q_N|^2)$, então o todo é $O(2^{|Q_N|} \cdot |\Sigma| \cdot |Q_N|^2)$ no pior
caso; na prática os conjuntos alcançáveis são poucos.

### No código

`Determinize` e `DeterminizeTrace` em [subset.go](../automata/subset.go). Um estado do AFD tem o nome do
seu conjunto, como `{idle,m}`.

## Minimização

Dois estados são *equivalentes* quando nenhuma palavra os distingue:

```math
p \equiv q \iff \forall w \in \Sigma^* : \big(\hat\delta(p, w) \in F \iff \hat\delta(q, w) \in F\big)
```

Juntar os estados equivalentes, depois de remover os que o início não alcança, dá o menor AFD completo
para a linguagem. Ele é único a menos dos nomes dos estados (o teorema de Myhill–Nerode), então dois
autômatos aceitam a mesma linguagem exatamente quando os seus AFD mínimos são iguais a menos de
renomeação.

### Como funciona

O refinamento de partições de Moore calcula $\equiv$ como o limite de $\equiv_k$, "nenhuma palavra de
comprimento $k$ ou menos os distingue":

```math
p \equiv_0 q \iff (p \in F \iff q \in F), \qquad
p \equiv_{k+1} q \iff p \equiv_k q \;\wedge\; \forall a \in \Sigma : \delta(p, a) \equiv_k \delta(q, a)
```

```text
complete the DFA and keep the reachable states
P := { F, Q \ F }
repeat:
    split every block, putting two states together only if,
    on every symbol, they move into the same block
until no block splits
each block is a state of the minimal DFA
```

Cada rodada divide pelo menos um bloco, então há no máximo $|Q|$ rodadas.

### Exemplo resolvido

O AFD de 8 estados do gato, com $`A = \{idle\}`$, $`B = \{idle, m\}`$, $`C = \{idle, me\}`$,
$`D = \{idle, meo\}`$ e $E$ a $H$ os quatro conjuntos de aceitação (`fa minimize --trace`):

| rodada | partição | por quê |
|---|---|---|
| 0 | $`\{A, B, C, D\}\ \{E, F, G, H\}`$ | aceita ou não |
| 1 | $`\{A, B, C\}\ \{D\}\ \{E, F, G, H\}`$ | com $w$, $D$ vai para o bloco de aceitação e os outros não |
| 2 | $`\{A, B\}\ \{C\}\ \{D\}\ \{E, F, G, H\}`$ | com $o$, $C$ vai para o bloco de $D$ |
| 3 | $`\{A\}\ \{B\}\ \{C\}\ \{D\}\ \{E, F, G, H\}`$ | com $e$, $B$ vai para o bloco de $C$ |

A rodada 4 não divide nada, então o AFD mínimo tem 5 estados: um para "nenhuma parte de meow ainda", um
para cada $m$, $me$ e $meo$, e um para "meow visto". A catraca de `turnstile.fa` para depois da rodada 0:
os seus quatro estados formam dois blocos, $`\{locked, relocked\}`$ e $`\{open, tipped\}`$.

```mermaid
flowchart LR
    start(( )) --> L(("{locked,relocked}"))
    L -- c --> O((("{open,tipped}")))
    L -- p --> L
    O -- c --> O
    O -- p --> L
```

### Custo

Uma rodada compara os movimentos de cada estado: $O(|Q| \cdot |\Sigma|)$ com hashing, e
$O(|Q|^2 \cdot |\Sigma|)$ no total. O algoritmo de Hopcroft divide de um jeito mais esperto, processando
sempre a metade menor de um bloco dividido, e roda em $O(|\Sigma| \cdot |Q| \log |Q|)$.

### No código

`Minimize`, `MinimizeComplete` e `MinimizeTrace` em [minimize.go](../automata/minimize.go). O resultado é
renumerado em ordem de busca em largura a partir do início, com os símbolos em ordem alfabética, então
linguagens iguais dão tabelas iguais. Estados com tags diferentes começam em blocos diferentes.

## Expressões regulares e a construção de Thompson

Uma expressão regular descreve uma linguagem com três operadores sobre símbolos, $\varepsilon$ e
$\emptyset$:

```math
L(r \mid s) = L(r) \cup L(s), \qquad L(rs) = \{\, xy \mid x \in L(r),\ y \in L(s) \,\}, \qquad
L(r^*) = \bigcup_{i \ge 0} L(r)^i
```

com $`r^+ = rr^*`$ e $r? = r \mid \varepsilon$. A estrela liga mais forte, depois a concatenação, depois a
união: $`ab^* \mid c`$ é $`(a(b^*)) \mid c`$.

### Como funciona

A construção de Thompson monta um AFN-ε por indução na expressão. Cada fragmento tem uma entrada $i$ e uma
saída $f$, e nenhum movimento sai de $f$:

- um símbolo $a$: $i \xrightarrow{a} f$; $\varepsilon$: $i \xrightarrow{\varepsilon} f$; $\emptyset$: $i$
  e $f$ sem movimento;
- $r \mid s$: $i \xrightarrow{\varepsilon}$ as entradas de $r$ e de $s$, as saídas delas
  $\xrightarrow{\varepsilon} f$;
- $rs$: a saída de $r$ $\xrightarrow{\varepsilon}$ a entrada de $s$;
- $`r^*`$: $i \xrightarrow{\varepsilon}$ a entrada de $r$ e $i \xrightarrow{\varepsilon} f$; a saída de $r$
  $\xrightarrow{\varepsilon}$ a entrada de $r$ e $\xrightarrow{\varepsilon} f$. $r^+$ deixa de fora
  $i \to f$, e $r?$ deixa de fora o caminho de volta.

### Exemplo resolvido

$`(a \mid b)^*`$ dá oito estados (`fa regex --table '(a|b)*'`): $q_0, q_7$ para a estrela, $q_1, q_6$ para
a união, e $q_2 q_3$, $q_4 q_5$ para os símbolos.

```mermaid
flowchart LR
    start(( )) --> q0((q0))
    q0 -- ε --> q1((q1))
    q0 -- ε --> q7(((q7)))
    q1 -- ε --> q2((q2))
    q1 -- ε --> q4((q4))
    q2 -- a --> q3((q3))
    q4 -- b --> q5((q5))
    q3 -- ε --> q6((q6))
    q5 -- ε --> q6
    q6 -- ε --> q1
    q6 -- ε --> q7
```

Para $`(a \mid b)^*abb`$ a construção dá 14 estados, a construção de subconjuntos 5 e a minimização 4:
`fa regex --to min '(a|b)*abb'`.

### Custo

Cada símbolo e operador acrescenta no máximo dois estados e quatro movimentos, então uma expressão de
comprimento $n$ dá um AFN-ε com $O(n)$ estados e movimentos, em tempo $O(n)$.

### No código

`ParseRegex` (um analisador descendente recursivo, uma função por nível de precedência) em
[regex.go](../automata/regex.go), e `Thompson` em [thompson.go](../automata/thompson.go).

## Propriedades de fechamento

As linguagens regulares são fechadas sob união, concatenação, estrela, complemento e interseção: a partir
de autômatos para $L_1$ e $L_2$ estas operações constroem um autômato para o resultado.

- **União, concatenação, estrela** usam movimentos vazios, como a construção de Thompson, mas com
  autômatos inteiros: um novo início com movimentos vazios para os dois inícios; movimentos vazios dos
  estados de aceitação do primeiro para o início do segundo; um novo início de aceitação, com movimentos
  vazios para dentro do autômato e de volta dos seus estados de aceitação.
- **Complemento** troca os estados de aceitação e de rejeição de um AFD *completo*: $F' = Q \setminus F$.
- **Interseção** roda dois AFD completos lado a lado, a *construção do produto*:

$$
Q = Q_A \times Q_B, \qquad \delta\big((p, q), a\big) = \big(\delta_A(p, a), \delta_B(q, a)\big), \qquad
F = F_A \times F_B
$$

  Outras escolhas de $F$ dão a união ($p \in F_A$ ou $q \in F_B$) e a diferença ($p \in F_A$ e
  $q \notin F_B$).

### Exemplo resolvido

O produto da máquina de espresso com `even-quarters.fa`, que conta as moedas de 25 centavos módulo 2,
começa em (broke, even); com $q$ vai para (c25, odd), com $h$ para (c50, even). O seu único par de
aceitação é (espresso, even). A diferença — pagar um real com um número ímpar de moedas de 25 — não tem
nenhum par de aceitação: $25k + 50m = 100$ obriga $k$ a ser par. `fa difference
examples/coffee-machine.fa examples/even-quarters.fa --table` mostra os 7 pares e 0 estados de aceitação.

### No código

`Union`, `Concat`, `Star`, `Complement`, `Intersect`, `Difference` e `Product` em
[ops.go](../automata/ops.go).

## De um AFD de volta a uma expressão

A eliminação de estados transforma um AFD numa expressão regular. Rotule as arestas com expressões em vez
de símbolos, acrescente um novo início $s$ com $s \xrightarrow{\varepsilon} q_0$ e um novo estado final
$f$ com $p \xrightarrow{\varepsilon} f$ para todo $p \in F$. Depois remova os estados antigos um por vez;
remover $k$ substitui todo caminho $p \to k \to q$:

```math
R'_{pq} = R_{pq} \;\big|\; R_{pk} \, R_{kk}^* \, R_{kq}
```

Quando só sobram $s$ e $f$, $R_{sf}$ é a expressão.

### Exemplo resolvido

`even-quarters.fa` tem os estados even (inicial, de aceitação) e odd, com $`\text{even} \xrightarrow{q}
\text{odd}`$, $\text{even} \xrightarrow{h} \text{even}$, $\text{odd} \xrightarrow{h} \text{odd}$ e
$\text{odd} \xrightarrow{q} \text{even}$. Remover odd transforma o caminho even → odd → even em $`qh^*q`$,
então $`R_{\text{even},\text{even}} = h \mid qh^*q`$. Remover even transforma $s \to \text{even} \to f$ em
$`\varepsilon\,(h \mid qh^*q)^*\,\varepsilon`$:

```math
(h \mid qh^*q)^*
```

que é o que `fa toregex examples/even-quarters.fa` imprime. A ordem de remoção muda a expressão mas não a
linguagem; o kit remove primeiro o estado com menos caminhos passando por ele.

## Equivalência e uma testemunha

Dois AFD aceitam a mesma linguagem quando nenhum par alcançável do seu produto tem um estado de aceitação
e um de rejeição. Uma busca em largura pelos pares encontra esse par, se houver, por uma palavra mais
curta. Para $`a^*b^*`$ e $`(ab)^*`$ o par depois de $\varepsilon$ aceita dos dois lados, e depois de $a$ o
primeiro aceita e o segundo não: $a$ é a testemunha (`fa equiv 're:a*b*' 're:(ab)*'`).

## Onde as linguagens regulares terminam

Um autômato tem um número finito de estados, então o que ele lembra de uma palavra é uma entre finitas coisas. Uma
linguagem que precisa de mais não é regular. Há dois jeitos de transformar isso em uma demonstração.

**O lema do bombeamento.** Se $L$ é regular, há um $p$ tal que todo $w \in L$ com $|w| \geq p$ se divide em $w = xyz$, com
$|xy| \leq p$ e $y \neq \varepsilon$, e

```math
xy^iz \in L \quad\text{para todo } i \geq 0
```

Tome como $p$ o número de estados de um AFD para $L$. Depois de cada um dos $p$ primeiros símbolos de $w$, e antes do
primeiro, o AFD está em algum estado. São $p + 1$ momentos e $p$ estados, então um estado vem duas vezes. O que foi lido
entre os dois momentos é $y$: leva de um estado a ele mesmo, e pode ser lido qualquer número de vezes, ou nenhuma.

Para mostrar que uma linguagem *não* é regular, suponha que é e procure uma contradição: para qualquer $p$, uma palavra
$w \in L$ com pelo menos $p$ símbolos que nenhuma divisão salve.

**Prefixos para distinguir.** Duas palavras $x$ e $y$ são *distinguidas* por $z$ quando uma das palavras $xz$ e $yz$ está
em $L$ e a outra não. Palavras que levam um AFD ao mesmo estado nunca são distinguidas, então $n$ palavras distinguidas
duas a duas precisam de $n$ estados, e infinitas delas não deixam nenhum AFD. A recíproca também vale: quando há só um
número finito de classes de palavras que nada distingue, as classes são os estados de um AFD, e ele é o mínimo. É o teorema
de Myhill e Nerode, e o refinamento da [Minimização](#minimização) procura as palavras $z$ a partir das mais curtas.

### Exemplo resolvido

Um café empilha as xícaras em quadrados, então os números bons de xícaras são 0, 1, 4, 9 e assim por diante. A linguagem
$`\{\, c^{n^2} \mid n \geq 0 \,\}`$ não é regular.

*Com o lema.* Para um número $p$, que é pelo menos 1, tome $w = c^{p^2}$. Uma divisão dá $y = c^k$ com
$1 \leq k \leq p$, e $xy^2z$ tem $p^2 + k$ xícaras. Mas

```math
p^2 < p^2 + k \leq p^2 + p < p^2 + 2p + 1 = (p + 1)^2
```

e não há um quadrado entre dois quadrados seguidos. Então $xy^2z$ não está na linguagem, para nenhuma divisão.

*Com prefixos.* Tome $c^{m^2}$ e $c^{n^2}$ com $m < n$, e acrescente $2m + 1$ xícaras a cada uma. A primeira vira
$(m + 1)^2$, um quadrado. A segunda vira $n^2 + 2m + 1$, que é mais que $n^2$ e menos que $(n + 1)^2$, e não é. Então duas
das palavras $\varepsilon, c, c^4, c^9, \dots$ nunca podem dividir um estado.

Também se mostra que uma linguagem não é regular pelo que ela daria: se $L$ fosse regular, o complemento dela, ou a
interseção dela com uma linguagem regular, também seria, e uma dessas pode ser uma que já se sabe que não é. Os
[exercícios resolvidos](../exercises/regular-languages.pt-BR.md#r7-um-portão-sem-limite) têm os três jeitos em ação.

## Desenhar um autômato

O desenho de um autômato é um grafo num plano, e um mesmo autômato tem desenhos bons e ruins. Quem lê segue as setas a
partir do início, então um desenho ajuda quando as setas vão quase todas para o mesmo lado, poucas se cruzam e nada está
em cima de nada. O desenho em *camadas* cuida disso uma coisa por vez:

1. põe cada estado numa coluna;
2. ordena os estados de cada coluna;
3. escolhe uma curva para cada seta e, depois, um lugar para o rótulo dela.

A coluna de um estado é a distância dele até o início, o número de movimentos de um caminho mais curto de $q_0$ até ele:

```math
\text{coluna}(q) = \min \{\, |w| : w \text{ é um caminho de movimentos de } q_0 \text{ a } q \,\}
```

Nenhum movimento pula uma coluna para a frente: um movimento da coluna $i$ vai no máximo até a coluna $i + 1$. Os
movimentos que voltam, os que ficam dentro de uma coluna e os laços continuam ali, e precisam de curvas.

Só a ordem dentro das colunas decide quais setas entre duas colunas vizinhas se cruzam. Se $\pi(q)$ é o lugar de um
estado na sua coluna, as setas $p \to q$ e $p' \to q'$ entre as mesmas duas colunas se cruzam quando

```math
\big(\pi(p) - \pi(p')\big) \cdot \big(\pi(q) - \pi(q')\big) < 0
```

### Como funciona

Tentar toda ordem de toda coluna leva um tempo que cresce com os fatoriais dos tamanhos delas. A regra do *baricentro*,
de Sugiyama, Tagawa e Toda, chega depressa a uma ordem boa: um estado vai para o lugar médio dos seus vizinhos na coluna
ao lado. As colunas são varridas para a frente e para trás, e fica a melhor ordem vista.

```text
column := distance from the start, by breadth-first search
best := the columns in the order of the search
repeat a few times, forwards and back:
    for each column, beside one that was just ordered:
        place(q) := mean of π(p) over the neighbours p of q in that column
        sort the column by place
    if fewer arrows cross than in best: best := the columns
```

As curvas são escolhidas por custo. Cada seta tem uma lista curta delas, da linha reta às dobras largas, e paga para se
dobrar, para passar por cima de um estado e para chegar perto de outra seta. Quando há um movimento em cada sentido entre
dois estados, cada seta se dobra para a sua própria esquerda, então as duas nunca ficam uma sobre a outra.

### Exemplo resolvido

Na máquina de espresso as distâncias são 0 para broke, 1 para c25 e c50, e 2 para c75 e espresso. Tome as duas últimas
colunas na ordem c25, c50 e espresso, c75. Três movimentos vão de uma à outra:

| movimento | $\pi$ à esquerda | $\pi$ à direita |
|---|---|---|
| c25 → c75 | 1 | 2 |
| c50 → c75 | 2 | 2 |
| c50 → espresso | 2 | 1 |

O primeiro e o último se cruzam, porque $(1 - 2) \cdot (2 - 1) < 0$. Agora cada estado da última coluna vai para o lugar
médio dos seus vizinhos: espresso tem só c50, em 2, e c75 tem c25 e c50, em $(1 + 2) / 2 = 1{,}5$. A ordem passa a ser
c75, espresso, e nada se cruza. Os outros movimentos com $q$, c25 → c50 e c75 → espresso, ficam dentro das suas colunas,
como setas verticais.

### Custo

A busca olha cada uma das $m$ setas uma vez, e uma varredura ordena as colunas, em $O(m + |Q| \log |Q|)$. Contar os
cruzamentos por pares custa $O(m^2)$ em cada varredura. A escolha das curvas compara cada seta com o que está perto
dela, o que é a parte lenta quando há muitas setas; nessa altura o desenho também ajuda pouco quem lê, e uma tabela diz
mais.

### No código

`columnsOf`, `order` e `chooseArrows` em [layout.ts](../automata-visualiser/src/layout.ts). Os estados que o início não
alcança ficam uma coluna antes dos estados para os quais se movem. O `fa dot` entrega o desenho ao Graphviz, que também
trabalha em camadas.

## Erros comuns

- **Complementar um autômato incompleto ou não determinístico.** Trocar $F$ num AFD com movimentos
  faltando esquece o estado morto, que deveria virar de aceitação; num AFN nem chega a complementar.
  Complete e determinize antes.
- **Esquecer o fecho-ε do início.** O conjunto inicial de um AFN-ε é $`E(\{q_0\})`$, não $`\{q_0\}`$; com
  `zorg-numbers.fa` a palavra $1$ seria rejeitada.
- **Fechar antes do movimento em vez de depois.** Um passo é $E(\text{move}(S, a))$. Fechar só o conjunto
  antigo perde os estados alcançados por ε logo depois de ler $a$.
- **Minimizar sem remover os estados inalcançáveis.** Eles podem sobrar como blocos a mais.
- **Ler $`ab^*`$ como $`(ab)^*`$.** A estrela vale para o átomo antes dela.
- **Escolher a divisão no lema do bombeamento.** A palavra é você quem escolhe, e a divisão não: o argumento tem de
  funcionar para todas. E o lema só vai em um sentido. Uma linguagem que pode ser bombeada ainda pode não ser regular.

## Teste-se

1. Por que o AFD do gato precisa de 8 estados antes da minimização e só de 5 depois? Que informação os 4
   estados a mais guardam?
2. Desenhe o AFN-ε que a construção de Thompson dá para $ab \mid c$ e conte os seus estados. Confira com
   `fa regex --table 'ab|c'`.
3. Escreva um AFN para "o segundo símbolo a partir do fim é 1" e preveja o tamanho do seu AFD mínimo.
   Confira com `fa minimize --table`.
4. Mostre com `fa equiv` que o complemento de $`L(a^*)`$ sobre $`\{a, b\}`$ é $`L((a \mid b)^* b (a \mid b)^*)`$,
   usando `fa complement --alphabet ab 're:a*'` salvo num arquivo.
5. Remova à mão os estados de `turnstile.fa` na ordem contrária à que `fa toregex` usa. A expressão é a
   mesma? E a linguagem?
6. Ponha os estados de `turnstile.fa` em colunas. Por que duas setas entre colunas vizinhas não podem se cruzar ali, e
   quais setas precisam de curva? Compare o seu desenho com o do visualizador.

Outros oito, resolvidos passo a passo, estão em
[Linguagens regulares: exercícios resolvidos](../exercises/regular-languages.pt-BR.md).

## Referências

- MENEZES, P. B. *Linguagens formais e autômatos*. 5. ed. Bookman, 2008. Um texto de curso em português
  sobre autômatos finitos, expressões regulares e a equivalência entre eles.
- DAVIS, M. D.; SIGAL, R.; WEYUKER, E. J. *Computability, Complexity, and Languages*. 2. ed. Academic
  Press, 1994. Linguagens regulares e autômatos finitos dentro da teoria da computabilidade.
- THOMPSON, K. Programming Techniques: Regular expression search algorithm. *Communications of the ACM*,
  11(6), 1968. DOI 10.1145/363347.363387. A construção de expressões para autômatos.
- HOPCROFT, J. E. An n log n algorithm for minimizing states in a finite automaton. 1971. DOI
  10.1016/B978-0-12-417750-5.50022-1. A minimização mais rápida citada acima.
- SUGIYAMA, K.; TAGAWA, S.; TODA, M. Methods for Visual Understanding of Hierarchical System Structures. *IEEE
  Transactions on Systems, Man, and Cybernetics*, 11(2), 1981. DOI 10.1109/TSMC.1981.4308636. O desenho em camadas, com
  a regra do baricentro.

A lista completa está nas [referências de teoria da computação](../../docs/references/theory-of-computation.md).
