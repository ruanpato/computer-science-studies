[English](computability.md) · **Português**

# Computabilidade: exercícios resolvidos

Sete exercícios sobre máquinas de Turing, sobre o que elas decidem e reconhecem, e sobre perguntas que nenhuma máquina
responde. As ideias estão explicadas em [Máquinas de Turing, decidibilidade e o problema da
parada](../notes/decidability.pt-BR.md). Os blocos que começam com `$` mostram comandos do [simulador de máquinas de
Turing](../turing-machines/README.pt-BR.md) e o que eles imprimem; o [índice](README.pt-BR.md#como-rodar) diz como
rodá-los.

Nos desenhos, uma seta `c → X R` lê $c$, escreve $X$ e vai para a direita, `c R` deixa o $c$ como está, e `any`
representa os símbolos que não têm outra seta ali. O pequeno círculo vazio aponta para o estado inicial, o círculo duplo
aceita, e um símbolo sem seta faz a máquina parar e rejeitar. Como no texto de
conceitos, $\langle M, w \rangle$ é uma máquina e uma palavra escritas como uma palavra só, e um algoritmo em palavras
basta para dizer que uma máquina existe.

## T1. O preço de um combo

Os combos do Café Quântico, $`K = \{\, c^i b^j m^{i \cdot j} \mid i, j \geq 0 \,\}`$, são demais para uma gramática,
como mostra o [C6](context-free-languages.pt-BR.md#c6-o-combo). Dê uma máquina de Turing com uma fita que decida $K$,
diga por que ela para com toda palavra, e quantos passos ela leva.

### Solução

**A ideia.** Um produto é um laço dentro de um laço. Para cada café, passe pelos biscoitos, e para cada biscoito risque
uma moeda. Se as moedas acabam exatamente quando os cafés acabam, o preço está certo.

```
enquanto há um c:
    risque-o, como X
    para cada b:
        marque-o, como B, e risque um m, como M       # sem um m sobrando: rejeite
    transforme cada B em b outra vez
aceite se só sobraram b, e depois só M
```

As marcas fazem o papel das variáveis. $X$ diz onde está o laço de fora, $B$ onde está o de dentro, e $M$ quantas
moedas foram usadas.

<!-- drawing: computability/combo.tm -->
```mermaid
flowchart LR
    start(( )) --> coffee(("coffee"))
    biscuit(("biscuit"))
    check(("check"))
    rest(("rest"))
    done((("done")))
    coin(("coin"))
    restore(("restore"))
    back(("back"))
    coffee -- "c → X R" --> biscuit
    coffee -- "b R" --> check
    coffee -- "M R" --> rest
    coffee -- "_ S" --> done
    biscuit -- "c R" --> biscuit
    biscuit -- "b → B R" --> coin
    biscuit -- "M L<br/>_ L" --> restore
    check -- "b R" --> check
    check -- "M R" --> rest
    check -- "_ S" --> done
    rest -- "M R" --> rest
    rest -- "_ S" --> done
    coin -- "b R<br/>M R" --> coin
    coin -- "m → M L" --> back
    restore -- "B → b L<br/>c L" --> restore
    restore -- "X R" --> coffee
    back -- "B R" --> biscuit
    back -- "any L" --> back
```

- *coffee* começa uma rodada, ou vai para a última olhada quando não há mais nenhum $c$;
- *biscuit* procura o próximo $b$ da rodada, *coin* o próximo $m$, e *back* volta ao último $B$;
- *restore* termina uma rodada;
- *check* e *rest* dão a última olhada: primeiro em cada $b$ e depois em cada $M$, até o fim da palavra.

A ordem das letras não tem um estado só dela. Uma letra fora do lugar encontra um estado sem regra para ela, no mais
tardar em *check* ou em *rest*. Com $cbmb$, por exemplo, o produto está certo, e *rest* para no último $b$.

**Ela para com toda palavra.** Cada rodada transforma um $c$ em um $X$, e nada transforma um $X$ de volta. Dentro de uma
rodada, cada visita a *coin* vem depois de um $b$ que virou um $B$, e só o fim da rodada o transforma de volta. Qualquer
outro estado anda em uma direção só, e por isso chega a algo que muda o seu estado. Nada pode continuar para sempre,
então a máquina *decide* $K$.

**Os passos.** Para uma palavra de $n$ letras, cada moeda custa uma caminhada até ela e de volta, com no máximo $2n$
passos. Há menos de $n$ moedas, então isso é $O(n^2)$. Uma rodada tem uma caminhada pelos biscoitos e de volta, e há no
máximo $n$ rodadas: $O(n^2)$ de novo.

### Com as ferramentas

O arquivo é [computability/combo.tm](computability/combo.tm).

```text
$ tm run --trace computability/combo.tm cbbmm
   step  state    tape
      0  coffee   [c]b b m m _
      1  biscuit   X[b]b m m _
      2  coin      X B[b]m m _
      3  coin      X B b[m]m _
      4  back      X B[b]M m _
      5  back      X[B]b M m _
      6  biscuit   X B[b]M m _
      7  coin      X B B[M]m _
      8  coin      X B B M[m]_
      9  back      X B B[M]M _
     10  back      X B[B]M M _
     11  biscuit   X B B[M]M _
     12  restore   X B[B]M M _
     13  restore   X[B]b M M _
     14  restore  [X]b b M M _
     15  coffee    X[b]b M M _
     16  check     X b[b]M M _
     17  check     X b b[M]M _
     18  rest      X b b M[M]_
     19  rest      X b b M M[_]
     20  done      X b b M M[_]
  cbbmm  ✔ accepted after 20 steps, with XbbMM on the tape

$ tm run computability/combo.tm ccbbbmmmmmm cbmm cbmb cc bbb ''
  ccbbbmmmmmm  ✔ accepted after 84 steps, with XXbbbMMMMMM on the tape
  cbmm         ✘ rejected after 9 steps, in state rest, which has no rule for m
  cbmb         ✘ rejected after 9 steps, in state rest, which has no rule for b
  cc           ✔ accepted after 9 steps, with XX on the tape
  bbb          ✔ accepted after 4 steps, with bbb on the tape
  ε            ✔ accepted after 1 step, with ε on the tape
```

Os testes rodam a máquina com toda palavra de até 9 letras.

## T2. O pote de grãos

Quem cuida do Café Quântico segue uma regra toda manhã. Com um número par $n$ de grãos no pote, metade deles vai para o
moedor. Com um número ímpar, é preciso comprar grãos até haver $(3n + 1)/2$. No dia em que sobra um grão, o café fecha.
Seja $H$ a linguagem das palavras $1^n$, com $n$ grãos, para as quais esse dia chega.

1. Dê uma máquina que reconheça $H$. Ela decide $H$?
2. Seja $Q$ a linguagem dos $1^n$ tais que o dia chega para *todo* número de 1 a $n$. Mostre que $Q$ é decidível.

### Solução

**1. A máquina** tem duas fitas. Ela passa pelos grãos e põe uma marca na segunda fita para cada par.

- Se $n = 2k$, a segunda fita tem $k$ marcas. Tire um grão para cada marca, e sobram $k$.
- Se $n = 2k + 1$, acrescente um grão, e mais um para cada marca. São $2k + 1 + 1 + k = 3k + 2$, e
  $(3(2k + 1) + 1)/2 = 3k + 2$.
- Se $n = 1$, há um grão e nenhuma marca. Pare e aceite.

<!-- file: computability/beans.tm -->
```text
alphabet  1
tapes     2
states    pair half odd add take home last
start     pair
accept    last
pair 1 _ -> half 1 _ R S
half 1 _ -> pair 1 1 R R
pair _ _ -> take _ _ L L
half _ _ -> odd  _ _ S L
odd  _ _ -> last _ _ S S
odd  _ 1 -> add  1 1 R S
add  _ 1 -> add  1 _ R L
add  _ _ -> home _ _ L R
take 1 1 -> take _ _ L L
take * _ -> home * _ S R
home 1 _ -> home 1 _ L S
home _ _ -> pair _ _ R S
```

Com $1^7$, o pote passa por 7, 11, 17, 26, 13, 20, 10, 5, 8, 4, 2 e 1.

```text
$ tm run computability/beans.tm 1 11 111 1111111 ''
  1        ✔ accepted after 3 steps, with 1 on the tape
  11       ✔ accepted after 10 steps, with 1 on the tape
  111      ✔ accepted after 72 steps, with 1 on the tape
  1111111  ✔ accepted after 340 steps, with 1 on the tape
  ε        ↻ never halts: the configuration of step 4 comes back at step 7
```

Sem nenhum grão, metade deles é nenhum, e o simulador vê a mesma configuração voltar. Para $n \geq 1$, a máquina para
com toda palavra? **Ninguém sabe.** A regra é a da *conjectura de Collatz*, que diz que ela chega a 1 a partir de
qualquer número. Ela foi conferida para uma quantidade enorme de números e não tem demonstração. Então esta máquina
reconhece $H$, e se ela decide as palavras que não são a vazia é uma questão em aberto da matemática.

Isso não torna $H$ indecidível. Indecidível quer dizer que *não existe* máquina para a linguagem, e tudo o que se sabe
aqui é que ninguém pode garantir *esta*. Se a conjectura é verdadeira, $H$ é toda palavra menos a vazia, e uma máquina
que olha um símbolo a decide.

**2. A segunda linguagem** parece mais difícil e é fácil. Há dois casos:

- o dia chega para todo número: então $Q$ tem todas as palavras, $`Q = 1^*`$;
- há números para os quais ele não chega: então seja $N$ o menor, e $`Q = \{\, 1^n \mid n < N \,\}`$, que é finita.

Nos dois casos $Q$ é regular, então é decidível. A demonstração não dá uma máquina: ela dá uma lista de candidatas,
mostra que uma delas está certa, e não diz qual. *Decidível* pergunta se uma máquina existe, e não se alguém sabe
apontar para ela. Uma pergunta com uma resposta só, sim ou não, é sempre decidível nesse sentido. As perguntas
interessantes têm infinitos casos.

### Com as ferramentas

O arquivo é [computability/beans.tm](computability/beans.tm). Os testes comparam os grãos no começo de cada rodada com a
regra, para até 60 grãos, e seguem a própria regra para cada número até 100.000.

## T3. Alguém acordou?

Os biólogos e biólogas do parque têm uma máquina $M$ e querem saber se ela aceita *alguma* palavra. Mostre que

```math
W = \{\, \langle M \rangle \mid M \text{ aceita pelo menos uma palavra} \,\}
```

é reconhecível. O exemplo é a preguiça de [computability/sloth.tm](computability/sloth.tm), que lê uma palavra de
cochilos, $z$.

### Solução

**O que não funciona.** Rodar $M$ com a primeira palavra, depois com a segunda, e assim por diante, até uma ser aceita.
A preguiça mostra o problema:

<!-- drawing: computability/sloth.tm -->
```mermaid
flowchart LR
    start(( )) --> zero(("zero"))
    one(("one"))
    two(("two"))
    three(("three"))
    back(("back"))
    awake((("awake")))
    zero -- "z R" --> one
    zero -- "_ R" --> zero
    one -- "z R" --> two
    one -- "_ R" --> one
    two -- "z R" --> three
    two -- "_ R" --> two
    three -- "_ L" --> back
    back -- "z L" --> back
    back -- "_ R" --> awake
```

Com menos de três cochilos ela anda para a direita para sempre, procurando mais um. A execução com $\varepsilon$ nunca
termina, e a palavra que a preguiça aceita, $zzz$, nunca tem a sua vez. Não há um jeito geral de saber que é hora de
desistir de uma palavra, porque isso seria resolver o problema da parada.

**O que funciona** é dar um pouco de tempo a cada palavra, e voltar com mais. Ponha as palavras em uma lista,
$w_1, w_2, w_3, \dots$, as mais curtas primeiro.

```
para t := 1, 2, 3, ...:
    para cada uma das t primeiras palavras:
        rode M com ela desde o começo, por t passos
        se M aceitou, aceite
```

Cada etapa termina, já que tem $t$ execuções de no máximo $t$ passos. Se $M$ aceita a palavra $w_k$ em $s$ passos, a
etapa $t = \max(k, s)$ a encontra, ou uma anterior encontra outra palavra. Se $M$ não aceita nenhuma palavra, a busca
nunca termina, o que um reconhecedor pode fazer. Então $W$ é reconhecível.

**Para a preguiça,** a palavra $zzz$ é a quarta, e leva 8 passos. As etapas que importam são estas, com os passos que
cada execução levou:

| etapa | $\varepsilon$ | $z$ | $zz$ | $zzz$ | $zzzz$ | $z^5$ | $z^6$ | passos da etapa |
|---|---|---|---|---|---|---|---|---|
| 1 | 1 | | | | | | | 1 |
| 2 | 2 | 2 | | | | | | 4 |
| 3 | 3 | 3 | 3 | | | | | 9 |
| 4 | 4 | 4 | 4 | 4 | | | | 16 |
| 5 | 5 | 5 | 5 | 5 | 3, não | | | 23 |
| 6 | 6 | 6 | 6 | 6 | 3, não | 3, não | | 30 |
| 7 | 7 | 7 | 7 | 7 | 3, não | 3, não | 3, não | 37 |
| 8 | 8 | 8 | 8 | **8, sim** | | | | 32 |

São 152 passos para encontrar uma execução de 8. Rodar cada palavra de novo desde o começo desperdiça tempo, e uma
máquina que guardasse todas as configurações desperdiçaria menos. Para a pergunta do que *pode* ser feito, o desperdício
não importa.

**E $W$ é decidível?** Não, pelo teorema de Rice, já que aceitar alguma coisa é uma propriedade da linguagem da máquina
que algumas têm e outras não. Como $W$ é reconhecível e não é decidível, o complemento dela não é reconhecível: não há
um método que, para cada máquina que não aceita nada, um dia diga isso.

### Com as ferramentas

```text
$ tm run computability/sloth.tm '' z zz zzz zzzz
  ε     ? no verdict after 1,000,000 steps: it may halt later, or never
  z     ? no verdict after 1,000,000 steps: it may halt later, or never
  zz    ? no verdict after 1,000,000 steps: it may halt later, or never
  zzz   ✔ accepted after 8 steps, with zzz on the tape
  zzzz  ✘ rejected after 3 steps, in state three, which has no rule for z

$ tm run --trace computability/sloth.tm zzz
   step  state  tape
      0  zero    _[z]z z _
      1  one     _ z[z]z _
      2  two     _ z z[z]_
      3  three   _ z z z[_]
      4  back    _ z z[z]_
      5  back    _ z[z]z _
      6  back    _[z]z z _
      7  back   [_]z z z _
      8  awake   _[z]z z _
  zzz  ✔ accepted after 8 steps, with zzz on the tape
```

Os testes rodam as etapas e encontram os mesmos números.

## T4. Uma leitora que perdoa

O trenzinho do parque compra leitoras para os seus bilhetes. Um bilhete pode ter uma mancha de café, como no
[R6](regular-languages.pt-BR.md#r6-o-bilhete-manchado): falta um símbolo. O parque tem o AFD $D$ dos bilhetes e o AFD
$E$ de uma leitora, e quer saber se a leitora aceita todo bilhete com uma mancha. Mostre que essa pergunta é decidível
para quaisquer dois autômatos:

```math
F = \{\, \langle D, E \rangle \mid S(L(D)) \subseteq L(E) \,\}
```

### Solução

Há infinitos bilhetes, e testá-los um por um nunca termina com um sim. A saída é trabalhar com os autômatos e não com as
palavras. Cada um destes passos é um algoritmo que sempre termina:

1. De $D$, monte o AFN-ε para $S(L(D))$, com as duas cópias do R6.
2. Transforme-o em um AFD $D'$, com a construção de subconjuntos.
3. Monte o produto de $D'$ e $E$ que aceita as palavras do primeiro que o segundo rejeita, $L(D') \setminus L(E)$.
4. Procure um caminho do início dele até um estado que aceita. Se não há nenhum, aceite $\langle D, E \rangle$; se há
   um, rejeite.

Não existe esse caminho exatamente quando $L(D') \setminus L(E) = \emptyset$, isto é, quando
$S(L(D)) \subseteq L(E)$. Cada passo termina, então o conjunto todo decide. $\blacksquare$

E é útil. Quando a resposta é não, o caminho é uma palavra: um bilhete manchado que a leitora recusa.

**Duas leitoras.** A primeira aceita as palavras com um número ímpar de símbolos. Todo bilhete é par, então uma mancha o
torna ímpar, e essa leitora perdoa todos. A segunda aceita tudo o que começa com um furo.

```text
$ fa difference --table --rename regular/stained-ticket.fa 're:(h|d)((h|d)(h|d))*'
dfa · 11 states, 0 accepting · alphabet {d, h}

  state  │ d    h
  ───────┼─────────
  →  q0  │ q1   q2
     q1  │ q3   q4
     q2  │ q5   q4
     q3  │ q6   q7
     q4  │ q8   q7
     q5  │ q8   q9
     q6  │ q3   q10
     q7  │ q3   q10
     q8  │ q3   q4
     q9  │ q5   q4
     q10 │ q6   q7

$ fa difference --table --rename regular/stained-ticket.fa 're:h(h|d)*'
dfa · 11 states, 1 accepting · alphabet {d, h}

  state  │ d     h
  ───────┼─────────
  →  q0  │ q1    q2
   * q1  │ q3    q4
     q2  │ q5    q6
     q3  │ q3    q3
     q4  │ q1    q3
     q5  │ q7    q8
     q6  │ q7    q9
     q7  │ q10   q6
     q8  │ q5    q6
     q9  │ q10   q9
     q10 │ q10   q9
```

Na primeira tabela nada aceita. Na segunda, o estado *q1* aceita, e o caminho até ele é $d$: um bilhete $hd$ com a
mancha em cima do furo.

O mesmo plano, "monte um autômato para os casos ruins e pergunte se ele aceita alguma coisa", decide muitas perguntas
sobre autômatos finitos. Para máquinas de Turing o último passo não existe: se uma máquina aceita alguma coisa é o $W$
do T3.

## T5. A máquina que pode derramar tinta

O Robô Zé imprime o que uma máquina escreve na fita, e a impressora derrama tinta no chão inteiro quando recebe o
símbolo $\sim$. Antes de rodar $M$ com $w$, o Zé gostaria de saber se isso vai acontecer:

```math
\mathrm{SPILL} = \{\, \langle M, w \rangle \mid M, \text{ com } w, \text{ escreve } \sim \text{ em algum momento} \,\}
```

Mostre que $\mathrm{SPILL}$ é reconhecível e não é decidível. E o complemento dela, as máquinas seguras?

### Solução

**Reconhecível.** Rode $M$ com $w$ e observe. Quando ela escrever $\sim$, aceite.

**Não decidível.** A linguagem indecidível $`A_{TM} = \{\, \langle M, w \rangle \mid M \text{ aceita } w \,\}`$ é
reduzida a $\mathrm{SPILL}$. O plano é transformar a pergunta "a máquina $M$ aceita?" em "esta outra máquina derrama
tinta?". De $M$, monte $M_\sim$ assim:

1. Se $\sim$ é um símbolo de $M$, dê outro nome a esse símbolo, nas regras e na palavra $w$.
2. Faça do estado que aceita de $M$ um estado comum, com uma única regra: seja qual for o símbolo debaixo da cabeça,
   escreva $\sim$ e vá para um estado novo, o que aceita.

Nada em $M_\sim$ escreve $\sim$ além da regra nova, e a máquina chega a ela exatamente quando $M$ aceita. Então

```math
\langle M, w \rangle \in A_{TM} \iff \langle M_\sim, w \rangle \in \mathrm{SPILL}
```

Se uma máquina $R$ decidisse $\mathrm{SPILL}$, isto decidiria $A_{TM}$: com $\langle M, w \rangle$, escreva o código de
$M_\sim$ e responda o que $R$ responde com $\langle M_\sim, w \rangle$. Nada decide $A_{TM}$, então $R$ não existe.
$\blacksquare$

A construção muda o texto de uma máquina e nunca a roda. Estas são as linhas que mudam:

```
accept    done            ⇝        accept    spill
                                   done    * -> spill   ~ S
```

[computability/combo-spill.tm](computability/combo-spill.tm) é a máquina do T1 depois disso. Perguntar se ela derrama
tinta com uma conta é o mesmo que perguntar se o preço está certo:

```text
$ tm run computability/combo-spill.tm ccbbmmmm ccbbmmm
  ccbbmmmm  ✔ accepted after 48 steps, with XXbbMMMM~ on the tape
  ccbbmmm   ✘ rejected after 31 steps, in state coin, which has no rule for _
```

Esse par tem uma resposta fácil, já que a máquina do T1 sempre para. Com a máquina do T2 no lugar dela, a mesma
pergunta, para todas as quantidades de grãos, é a conjectura de Collatz.

**As máquinas seguras não são reconhecíveis.** Se fossem, $\mathrm{SPILL}$ e o complemento dela seriam as duas, e então
$\mathrm{SPILL}$ seria decidível: rode os dois reconhecedores lado a lado, e um deles responde. Então "ainda não
derramou" é tudo o que se pode dizer, em geral, de uma máquina segura.

### Com as ferramentas

Os testes aplicam a construção à máquina do T1 e comparam o resultado com o arquivo. Com toda palavra de até 7 letras, a
máquina nova escreve $\sim$ exatamente quando a antiga aceita.

## T6. A ronda da noite

No corredor do parque cada célula de uma palavra é um lugar, e a máquina é quem faz a ronda da noite. A pergunta é se a
ronda alguma vez sai do corredor:

```math
\mathrm{OUT} = \{\, \langle M, w \rangle \mid \text{a cabeça de } M, \text{ com } w, \text{ em algum momento está fora das células de } w \,\}
```

Parece com $\mathrm{SPILL}$, já que as duas perguntam se algo um dia acontece em uma execução. Mostre que $\mathrm{OUT}$
é *decidível*.

### Solução

**Por que é diferente.** Enquanto a ronda está dentro, tudo o que pode mudar está dentro: o estado, o lugar da cabeça e
os símbolos das $n$ células. Há um número finito de combinações,

```math
N = |Q| \cdot n \cdot |\Gamma|^n
```

com $Q$ os estados e $\Gamma$ os símbolos da fita. Uma execução que fica dentro por $N$ passos passou por $N + 1$
configurações, então uma delas veio duas vezes. Dali em diante a máquina faz de novo o que fez, para sempre, e nunca vai
sair.

**O algoritmo.** Com $\langle M, w \rangle$:

```
se w é a palavra vazia, aceite                 # não há célula onde estar
rode M com w por N passos
    se a cabeça sai das células de w, aceite
    se M para, rejeite
rejeite                                        # uma configuração voltou
```

Ele termina depois de no máximo $N$ passos, e a resposta está sempre certa. $\blacksquare$

Em $\mathrm{SPILL}$ não há um $N$. Uma máquina que ainda não derramou tinta pode estar andando para células novas, onde
nenhuma configuração volta, como a preguiça do T3.

**O limite é exagerado?** Ele é exponencial no comprimento da palavra, e algumas máquinas levam mesmo um tempo
exponencial para sair. A ronda de [computability/night-watch.tm](computability/night-watch.tm) anda entre dois portões e
tem lâmpadas no caminho, 1 para acesa e 0 para apagada. Em cada rodada ela soma um, em binário, ao número que as
lâmpadas mostram. Quando estão todas acesas, a soma apaga todas e leva a ronda até o portão da esquerda. Se o portão
está aberto, `(`, a ronda vai para casa. Se está fechado, `|`, tudo começa de novo.

<!-- drawing: computability/night-watch.tm -->
```mermaid
flowchart LR
    start(( )) --> east(("east"))
    add(("add"))
    home((("home")))
    east -- ") L" --> add
    east -- "_ S" --> home
    east -- "any R" --> east
    add -- "1 → 0 L" --> add
    add -- "0 → 1 R<br/>| R" --> east
    add -- "( L" --> home
```

Com $n$ lâmpadas a ronda sai depois de $2^{n+2} - 1$ passos. Ela vê todos os números que as lâmpadas podem mostrar,
então uma lâmpada a mais leva o dobro do tempo.

```text
$ tm run computability/night-watch.tm '(0)' '(00)' '(000)' '(0000)' '|000)'
  (0)     ✔ accepted after 7 steps, with (0) on the tape
  (00)    ✔ accepted after 15 steps, with (00) on the tape
  (000)   ✔ accepted after 31 steps, with (000) on the tape
  (0000)  ✔ accepted after 63 steps, with (0000) on the tape
  |000)   ↻ never halts: the configuration of step 32 comes back at step 62

$ tm run --trace computability/night-watch.tm '(00)'
   step  state  tape
      0  east    _[(]0 0 )
      1  east    _ ([0]0 )
      2  east    _ ( 0[0])
      3  east    _ ( 0 0[)]
      4  add     _ ( 0[0])
      5  east    _ ( 0 1[)]
      6  add     _ ( 0[1])
      7  add     _ ([0]0 )
      8  east    _ ( 1[0])
      9  east    _ ( 1 0[)]
     10  add     _ ( 1[0])
     11  east    _ ( 1 1[)]
     12  add     _ ( 1[1])
     13  add     _ ([1]0 )
     14  add     _[(]0 0 )
     15  home   [_]( 0 0 )
  (00)  ✔ accepted after 15 steps, with (00) on the tape
```

Para a última palavra do primeiro comando, o corredor tem 5 células. A máquina tem 3 estados e 6 símbolos, contando o
branco, então $N = 3 \cdot 5 \cdot 6^5 = 116{.}640$. O simulador encontrou a configuração repetida muito antes, depois
de 62 passos.

### Com as ferramentas

Os testes têm esse algoritmo. Eles o rodam com a ronda, com até quatro lâmpadas, e com as máquinas do T1 e do T3.

## T7. Quais perguntas um programa responde?

Cada uma destas é uma pergunta sobre uma máquina $M$ qualquer que alguém traz. Diga quais são decidíveis.

1. $M$ aceita todo combo do T1?
2. $M$ tem uma regra que move a cabeça para a esquerda?
3. $M$ aceita alguma palavra?
4. $M$ para com a palavra vazia em até mil passos?
5. Existe uma máquina que reconhece a mesma linguagem que $M$?
6. $M$ para com toda palavra?

Para a pergunta 1, monte as máquinas da demonstração em um caso em que a resposta é sim e em um em que é não.

### Solução

**O teorema de Rice** precisa de duas coisas. A pergunta tem de ser sobre a *linguagem* de $M$: duas máquinas com a
mesma linguagem recebem a mesma resposta. E a resposta tem de ser sim para algumas máquinas e não para outras. Então a
pergunta é indecidível.

| Pergunta | Sobre a linguagem? | Sim e não? | Resposta |
|---|---|---|---|
| 1. todo combo | sim | sim: a máquina do T1, e uma que rejeita tudo | indecidível, por Rice |
| 2. uma regra para a esquerda | não: sobre o texto | | decidível: leia as regras |
| 3. alguma palavra | sim | sim: as mesmas duas máquinas | indecidível, por Rice |
| 4. mil passos | não: sobre um pedaço de uma execução | | decidível: rode por mil passos |
| 5. a mesma linguagem | sim | não: sempre sim, e a própria $M$ é uma | decidível: aceite |
| 6. toda palavra | não: sobre as execuções | | o teorema não diz |

**A pergunta 6** é a armadilha. Uma máquina que rejeita uma palavra e uma que nunca para com ela podem ter a mesma
linguagem e receber respostas diferentes. Então o teorema não se aplica, e isso *não é* uma demonstração de que a
pergunta é decidível. Uma redução direta mostra que ela não é. De $\langle M, w \rangle$, monte uma máquina que apaga a
sua palavra, seja qual for, escreve $w$ e faz o que $M$ faz. Ela para com toda palavra se $M$ para com $w$, e com
nenhuma se $M$ não para. Decidir a pergunta 6 seria decidir o problema da parada.

**As máquinas da pergunta 1.** Dado $\langle M, w \rangle$, a demonstração do teorema monta esta máquina $M'$, com a
máquina do T1 como $T$:

```
M', com x:
    rode M com w
    se M aceita w, rode T com x e responda o que ela responder
```

Se $M$ aceita $w$, a linguagem de $M'$ é $K$, com todos os combos. Se não, $M'$ não aceita nada, e $K$ não é vazia.
Então um programa para a pergunta 1, recebendo $M'$, diria se $M$ aceita $w$.

Para montá-la, use duas fitas: $x$ espera na primeira enquanto $M$ trabalha na segunda. Alguns estados escrevem $w$ na
segunda fita e voltam ao começo dela. Depois vêm as regras de $M$, que só olham para a segunda fita. O estado que aceita
de $M$ leva ao início de $T$, cujas regras só olham para a primeira fita. Seja $M$ o tatu do
[simulador](../turing-machines/examples/coffee.tm), que anda para a direita até sentir o cheiro de café, $c$, e anda
para sempre quando não há nenhum.

- Com o corredor `.c` há café: [computability/after-coffee.tm](computability/after-coffee.tm) tem a linguagem dos
  combos.
- Com o corredor `..` não há nenhum: [computability/after-no-coffee.tm](computability/after-no-coffee.tm) tem as mesmas
  regras, menos por um símbolo que ela escreve, e não aceita nada.

```text
$ tm run computability/after-coffee.tm cbm cbmm
  cbm   ✔ accepted after 19 steps, with XbM on the tape
  cbmm  ✘ rejected after 18 steps, in state T.rest, which has no rule for m c

$ tm run computability/after-no-coffee.tm cbm
  cbm  ? no verdict after 1,000,000 steps: it may halt later, or never
```

Os dois arquivos têm uma letra de diferença, e dizer qual deles aceita um combo é dizer se o tatu encontra o seu café.

### Com as ferramentas

O último comando desiste depois de um milhão de passos, e isso não é uma demonstração de que a máquina nunca aceita. A
demonstração é a do tatu: ele vai para a direita a cada passo, e não há nada para encontrar. Os testes montam os dois
arquivos de novo a partir das regras das duas máquinas. Eles comparam o primeiro com a definição dos combos, com toda
palavra de até 6 letras.
