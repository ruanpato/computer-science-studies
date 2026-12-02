[English](bottom-up-parsing.md) · **Português**

# Análise sintática ascendente: itens LR(0) e tabelas SLR

Um analisador sintático lê os tokens que o analisador léxico produz e encontra a estrutura que a gramática
dá a eles: quais tokens formam uma expressão, quais expressões formam um comando, quais comandos formam uma
função. Um analisador ascendente constrói essa estrutura das folhas para cima. Ele mantém uma pilha, empilha
tokens nela e, cada vez que o topo da pilha é o lado direito de uma produção, pode trocá-lo pelo lado
esquerdo. Uma tabela diz, a partir do que está na pilha e do próximo token, se é para empilhar ou trocar, e
por qual produção. Este texto constrói essa tabela para o método SLR(1), passo a passo, e mostra onde ele
falha.

**Antes de ler:** [Análise léxica com autômatos finitos](../../theory-of-computation/notes/lexical-analysis.pt-BR.md),
para os tokens, e [Autômatos finitos](../../theory-of-computation/notes/finite-automata.pt-BR.md), porque o
coração de um analisador LR é um AFD.
**Neste repositório:** o [front end do compilador](../front-end/README.pt-BR.md), cujo comando `slr`
imprime todas as tabelas e traços abaixo. Os nomes de arquivo em `examples/` são os do front end.

## Gramáticas e derivações

Uma *gramática livre de contexto* tem terminais (os tokens), não terminais, um símbolo inicial e produções
$A \to \alpha$, em que $A$ é um não terminal e $\alpha$ uma cadeia de símbolos, talvez vazia
($\varepsilon$). Uma *derivação* parte do símbolo inicial e troca um não terminal por vez pelo lado direito
de uma das suas produções; as cadeias de terminais a que ela chega formam a linguagem da gramática.

Este texto trabalha sobre a gramática de somas e produtos que todo livro usa, em `examples/expr.grammar`:

```text
  0  E' → E              a produção aumentada, acrescentada pelo analisador
  1  E → E "+" T
  2  E → T
  3  T → T "*" F
  4  T → F
  5  F → "(" E ")"
  6  F → id
```

A produção 0 dá à gramática um novo símbolo inicial, para que o analisador saiba que terminou quando reduz
por ela com a entrada no fim ($`\$`$).

Uma *derivação mais à direita* troca sempre o não terminal mais à direita. Para `id * id`:

```math
E \Rightarrow T \Rightarrow T * F \Rightarrow T * \mathit{id} \Rightarrow F * \mathit{id} \Rightarrow \mathit{id} * \mathit{id}
```

Um analisador ascendente encontra essa derivação de trás para a frente: parte de `id * id` e *reduz* até
sobrar só $E$. Cada redução desfaz um passo: a cadeia que ela troca se chama *handle*. A dificuldade toda é
reconhecer o handle, e o autômato LR(0) faz isso.

## Anulável, FIRST e FOLLOW

Três funções da gramática dizem ao analisador que tokens podem vir onde.

- $\mathit{anulável}(X)$ é verdadeiro quando $X$ deriva a cadeia vazia.
- $\mathrm{FIRST}(\alpha)$ é o conjunto dos terminais que podem começar uma cadeia derivada de $\alpha$.
- $\mathrm{FOLLOW}(A)$ é o conjunto dos terminais que podem vir logo depois de $A$ em alguma forma
  sentencial, com $`\$`$ quando $A$ pode terminar uma.

### Como funciona

Cada uma é a menor solução de um conjunto de equações, encontrada iterando até nada mudar:

```text
anulável: para cada produção A → X1 … Xn: se todo Xi é anulável, A é anulável
FIRST:    FIRST(a) = { a } para um terminal a
          para cada produção A → X1 … Xn: FIRST(A) recebe FIRST(X1);
                                         e FIRST(X2) quando X1 é anulável, e assim por diante
FOLLOW:   $ ∈ FOLLOW(S')
          para cada produção A → α B β:  FOLLOW(B) recebe FIRST(β);
                                         e FOLLOW(A) quando β é anulável (ou vazia)
```

Em fórmulas, com $\mathrm{FIRST}(X_1 \dots X_n)$ a união dos $\mathrm{FIRST}(X_i)$ até o primeiro $X_i$ que
não é anulável:

$$
\mathrm{FOLLOW}(B) \supseteq \mathrm{FIRST}(\beta) \quad\text{e}\quad
\mathit{anulável}(\beta) \implies \mathrm{FOLLOW}(B) \supseteq \mathrm{FOLLOW}(A)
\qquad\text{para cada } A \to \alpha B \beta
$$

### Exemplo resolvido

As expressões escritas sem recursão à esquerda, em `examples/expr-ll.grammar`, precisam de $\varepsilon$:

```text
E  → T E'        E' → "+" T E' | ε
T  → F T'        T' → "*" F T' | ε
F  → "(" E ")" | id
```

`slr sets examples/expr-ll.grammar` imprime:

```text
  non-terminal  nullable  FIRST        FOLLOW
  ─────────────────────────────────────────────────────────
  E             no        { "(", id }  { ")", $ }
  E'            yes       { "+", ε }   { ")", $ }
  T             no        { "(", id }  { "+", ")", $ }
  T'            yes       { "*", ε }   { "+", ")", $ }
  F             no        { "(", id }  { "+", "*", ")", $ }
```

Tome $\mathrm{FOLLOW}(T)$. Em $`E \to T\,E'`$, $T$ é seguido de $E'$, então recebe $`\mathrm{FIRST}(E') = \{+\}`$;
e, como $E'$ é anulável, recebe também $`\mathrm{FOLLOW}(E) = \{),\$\}`$. O mesmo acontece em
$E' \to + T E'$. Daí $`\{+, ), \$\}`$. $F$ é seguido de $T'$, que dá `*`, e $T'$ é anulável, então $F$ recebe
também todo o $\mathrm{FOLLOW}(T)$.

### Custo

Cada rodada da iteração passa uma vez pelas produções e só pode acrescentar terminais, então há no máximo
$|N| \cdot |T|$ rodadas úteis; com os conjuntos guardados como vetores de bits, gramáticas pequenas se
acertam em poucas rodadas.

### No código

[grammar/sets.go](../front-end/grammar/sets.go): `computeSets` itera as três equações, e `FirstOf` calcula
o FIRST de uma cadeia. O teste `TestFirstAndFollowByHand` em
[grammar/grammar_test.go](../front-end/grammar/grammar_test.go) confere a tabela acima.

## Itens LR(0) e a coleção canônica

Um *item* é uma produção com um ponto em algum lugar do lado direito, como $`T \to T \cdot * F`$. Ele diz quanto
de uma produção o analisador já viu: aqui um $T$, e ele espera `*` e depois um $F$. Um item com o ponto no
fim, como $`F \to \mathit{id}\,\cdot`$, está *completo*: o handle está na pilha.

### Como funciona

Duas operações constroem conjuntos de itens:

```text
closure(I):   repita: para cada item A → α · B β de I, com B não terminal,
                      acrescente B → · γ para cada produção B → γ
              até nada ser acrescentado
goto(I, X):   closure de { A → α X · β  para cada A → α · X β de I }
```

O fecho (closure) diz: se o analisador espera ver um $B$, ele pode estar no começo de qualquer produção de
$B$. O goto move o ponto sobre um símbolo. A *coleção canônica* parte de
$`I_0 = \mathrm{closure}(\{S' \to \cdot S\})`$ e aplica goto em cada símbolo a cada conjunto novo até não
aparecer conjunto novo. Os conjuntos são os estados de um AFD cujas transições são os gotos, e esse AFD
reconhece os *prefixos viáveis*: as cadeias que podem estar na pilha de um analisador que não errou.

### Exemplo resolvido

`slr items examples/expr.grammar` constrói doze estados. Os três primeiros:

```text
I0                                    I1                     I2
  E' → · E                              E' → E ·               E → T ·
  E → · E "+" T                         E → E · "+" T          T → T · "*" F
  E → · T                               goto: "+" → I6         goto: "*" → I7
  T → · T "*" F
  T → · F
  F → · "(" E ")"
  F → · id
  goto: E → I1, T → I2, F → I3, "(" → I4, id → I5
```

$I_0$ começa com $E' \to \cdot E$; o ponto está antes de $E$, então o fecho acrescenta as duas produções de
$E$; o ponto de $E \to \cdot T$ está antes de $T$, o que acrescenta as produções de $T$, e essas acrescentam
as de $F$. O goto em $E$ pega os dois itens com $E$ depois do ponto e o move: isso é $I_1$. O autômato
inteiro:

```mermaid
flowchart LR
    I0["I0: E' → ·E"] -->|E| I1["I1: E' → E· ; E → E·+T"]
    I0 -->|T| I2["I2: E → T· ; T → T·*F"]
    I0 -->|F| I3["I3: T → F·"]
    I0 -->|"("| I4["I4: F → (·E)"]
    I0 -->|id| I5["I5: F → id·"]
    I1 -->|"+"| I6["I6: E → E+·T"]
    I2 -->|"*"| I7["I7: T → T*·F"]
    I4 -->|E| I8["I8: F → (E·) ; E → E·+T"]
    I4 -->|T| I2
    I4 -->|F| I3
    I4 -->|"("| I4
    I4 -->|id| I5
    I6 -->|T| I9["I9: E → E+T· ; T → T·*F"]
    I6 -->|F| I3
    I6 -->|"("| I4
    I6 -->|id| I5
    I7 -->|F| I10["I10: T → T*F·"]
    I7 -->|"("| I4
    I7 -->|id| I5
    I8 -->|")"| I11["I11: F → (E)·"]
    I8 -->|"+"| I6
    I9 -->|"*"| I7
```

Cada caixa mostra o núcleo do seu estado, os itens com que se chegou a ele; `slr dot` desenha os conjuntos
inteiros para o Graphviz.

### Custo

O número de estados pode crescer exponencialmente com a gramática no pior caso, como na construção de
subconjuntos, mas gramáticas de linguagens de programação ficam pequenas: as 60 produções de Tatu dão 111
estados. Cada estado é construído uma vez, e o goto em cada símbolo olha cada item uma vez.

### No código

[lr/lr0.go](../front-end/lr/lr0.go): `Closure`, `GotoKernel` e `LR0`. Os estados são identificados pelo
núcleo e numerados na ordem em que são encontrados, com os símbolos na ordem em que aparecem depois dos
pontos, o que dá a numeração dos livros. `TestLR0ItemsByHand` em [lr/lr_test.go](../front-end/lr/lr_test.go)
confere os doze núcleos.

## A tabela SLR(1)

### Como funciona

A tabela tem uma linha por estado. A parte de *ação* tem uma coluna por terminal; a parte de *goto*, uma
coluna por não terminal:

```text
para cada estado i e cada item dele:
  A → α · a β, com a terminal, e goto(i, a) = j:  ação[i, a] = empilha j
  A → α ·, com A ≠ S':                            ação[i, b] = reduz A → α  para cada b de FOLLOW(A)
  S' → S ·:                                       ação[i, $] = aceita
para cada não terminal A com goto(i, A) = j:     goto[i, A] = j
```

A chave é a segunda linha. Um item completo diz que o handle pode estar na pilha; reduzir só está certo se
o próximo token pode vir depois de $A$. O SLR usa FOLLOW(A) como esse teste: o "simples" de Simple LR.

### Exemplo resolvido

`slr table examples/expr.grammar`:

```text
  state  +   *   (   )    id  $    E  T  F
  ─────────────────────────────────────────
  0              s4       s5       1  2  3
  1      s6                   acc
  2      r2  s7      r2       r2
  3      r4  r4      r4       r4
  4              s4       s5       8  2  3
  5      r6  r6      r6       r6
  6              s4       s5          9  3
  7              s4       s5             10
  8      s6          s11
  9      r1  s7      r1       r1
  10     r3  r3      r3       r3
  11     r5  r5      r5       r5
```

A linha 2 tem $`E \to T\,\cdot`$ e $`T \to T \cdot * F`$. O segundo dá `s7` sob `*`. O primeiro reduz pela
produção 2 em $`\mathrm{FOLLOW}(E) = \{+, ), \$\}`$, e `*` não está lá: não há choque.

### O laço do analisador

```text
empilhe o estado 0
laço:
  s = estado no topo; a = próximo token
  ação[s, a] = empilha j:     empilhe a e j; leia o próximo token
  ação[s, a] = reduz A → β:   desempilhe 2·|β| entradas; t = estado agora no topo; empilhe A e goto[t, A]
  ação[s, a] = aceita:        fim
  vazia:                      erro de sintaxe em a
```

`slr parse --trace examples/expr.grammar --text 'id * ( id + id )'` imprime cada movimento; os primeiros:

```text
  step  stack                       input               action
  1     0                           id * ( id + id ) $  shift id, go to 5
  2     0 id 5                      * ( id + id ) $     reduce by 6: F → id
  3     0 F 3                       * ( id + id ) $     reduce by 4: T → F
  4     0 T 2                       * ( id + id ) $     shift *, go to 7
  5     0 T 2 * 7                   ( id + id ) $       shift (, go to 4
```

No passo 4 o analisador está no estado 2 com `*` a seguir, e não reduz $T$ a $E$, pelo teste de FOLLOW
acima. Cada redução faz um nó da árvore sintática cujos filhos são os nós do handle.

### Custo

Cada token é empilhado uma vez, e cada redução constrói um nó da árvore, então a análise leva tempo linear
no tamanho da entrada. A tabela tem $|\text{estados}| \times (|T| + |N|)$ células.

### No código

[lr/table.go](../front-end/lr/table.go): `SLR` e `build` preenchem a tabela;
[parser/parser.go](../front-end/parser/parser.go): `Parse` é o laço. `TestSLRTableByHand` e
`TestTraceByHand` comparam a tabela e os movimentos em `id * id + id` com os calculados à mão.

## Conflitos

Quando duas regras da construção querem ações diferentes numa célula, a tabela tem um *conflito*, e a
gramática não é SLR(1).

### Empilha/reduz: o else pendente

`examples/dangling-else.grammar` aceita corpos sem chaves:

```text
stmt → "if" cond "then" stmt | "if" cond "then" stmt "else" stmt | "dig" | "nap"
```

Em `if rain then if sun then dig else nap`, o `else` poderia fechar qualquer um dos `if`. `slr check` acha o
estado em que os dois são possíveis:

```text
  I9 on "else": shift/reduce
    s10   stmt → "if" cond "then" stmt · "else" stmt   shift "else" and go to I10
    r1    stmt → "if" cond "then" stmt ·               reduce by 1, since "else" is in FOLLOW(stmt)
```

A gramática é ambígua, então nenhum método resolve. Os geradores de analisadores decidem empilhando, o que
dá o `else` ao `if` mais próximo; o front end faz o mesmo e avisa. Tatu evita a questão: os corpos de `if`,
`else` e `while` são sempre blocos, e `else` não está no FOLLOW de um comando.

### Reduz/reduz

No planeta Zorg, `zib` é bebida e petisco (`examples/zib.grammar`). Depois de `zib`, o estado tem
$`\mathit{drink} \to \texttt{zib}\,\cdot`$ e $`\mathit{snack} \to \texttt{zib}\,\cdot`$, e as duas reduções
querem `please`. De novo a gramática é ambígua; o front end usa a produção escrita primeiro.

### Quando o FOLLOW é grosso demais

Nem todo conflito vem de ambiguidade. `examples/pointers.grammar` descreve atribuições por ponteiros:

```text
S → L "=" R | R        L → "*" R | id        R → L
```

O estado 2 tem $S \to L \cdot = R$ e $`R \to L\,\cdot`$. Como `*x = y` põe um $R$ antes de `=`,
$= \in \mathrm{FOLLOW}(R)$, e o SLR reduz também em `=`:

```text
  I2 on "=": shift/reduce
    s6    S → L · "=" R   shift "=" and go to I6
    r5    R → L ·         reduce by 5, since "=" is in FOLLOW(R)
```

Mas no estado 2 o analisador acabou de ler um $L$ no começo de um comando: um $R$ produzido ali seria um
comando inteiro, que só $`\$`$ pode seguir. O FOLLOW mistura todos os lugares onde $R$ aparece.

Os **itens LR(1)** resolvem isso levando o próprio símbolo de lookahead: $[A \to \alpha \cdot \beta,\ a]$ diz
que $a$ pode vir depois deste $A$ aqui. O fecho o calcula: para $[A \to \alpha \cdot B \beta,\ a]$ ele
acrescenta $[B \to \cdot \gamma,\ b]$ para cada $b \in \mathrm{FIRST}(\beta a)$. Um item completo reduz só
nos próprios lookaheads. `slr items --lr1 examples/pointers.grammar` mostra o estado:

```text
I2
  S → L · "=" R  { $ }
  R → L ·        { $ }
```

O **LALR(1)** junta os estados LR(1) que têm os mesmos itens sem os lookaheads, e une os lookaheads. Ele
mantém o autômato LR(0) e, aqui, mantém a correção:

```text
$ slr compare examples/pointers.grammar
  method   states  shift/reduce  reduce/reduce  action cells
  LR(0)    10      1             0              31
  SLR(1)   10      1             0              17
  LALR(1)  10      0             0              17
  LR(1)    14      0             0              22
```

Os métodos formam uma cadeia: toda gramática LR(0) é SLR(1), toda SLR(1) é LALR(1), toda LALR(1) é LR(1).
As tabelas crescem no sentido contrário: para Tatu, SLR(1) e LALR(1) têm 111 estados e o LR(1) canônico tem
306, para o mesmo resultado.

### No código

[lr/lr1.go](../front-end/lr/lr1.go): `Closure1`, `LR1`, `Canonical` e `LALR`. Os conflitos ficam em
`Table.Conflicts`, com os itens por trás de cada ação; `lr_test.go` confere as quatro gramáticas acima.

## Erros de sintaxe e os tokens esperados

Uma célula da tabela sem ação é um erro de sintaxe: o token não cabe. Para dizer o que teria cabido, o front
end não lê a linha do estado em que achou o erro. O SLR pode fazer, com um token do FOLLOW, reduções que
se mostram erradas antes de achar a célula vazia, e esse estado sabe menos. Então o analisador guarda a
pilha como estava quando leu o token e, para cada terminal, repete numa cópia as reduções que a tabela
pede: o terminal é esperado quando, no fim, vem um empilhamento ou a aceitação.

```text
$ slr parse examples/tatu.grammar examples/oops.tatu
examples/oops.tatu:3:10: syntax error: unexpected "+"; expected "(" or "="
      ants + 1;
           ^
```

## Da árvore sintática à árvore abstrata

A árvore sintática tem um nó por redução, com a sua produção: a forma que uma tradução dirigida pela
sintaxe anota, uma regra semântica por produção. A maior parte dos seus nós, porém, são cadeias como
$E \to T \to F \to \mathit{id}$ e pontuação. O front end deriva dela uma árvore abstrata com três marcas na
gramática: terminais entre aspas não deixam nó, `@Nome` dá nome ao nó de uma produção, e os não terminais
de uma `%list` são encaixados no pai, para que uma lista escrita com recursão à esquerda saia plana.
`id * ( id + id )` vira `Mul(id, Add(id, id))`.

## Erros comuns

- Usar FIRST onde é preciso FOLLOW, ou esquecer que o FOLLOW de $B$ em $A \to \alpha B$ recebe todo o
  FOLLOW(A). A tabela então reduz onde não deve, ou nunca reduz.
- Construir o goto só com os itens do fecho, ou comparar estados por todos os itens numa ordem diferente: o
  mesmo estado é criado duas vezes e o autômato não termina, ou termina maior.
- Ler um conflito empilha/reduz como "a gramática é ambígua". A gramática dos ponteiros não é; ela precisa
  de mais lookahead do que o FOLLOW dá.
- Escrever as comparações de uma linguagem como um nível com recursão à esquerda, como as somas: `a < b < c`
  então vira `(a < b) < c`, que compara um booleano com um número. Tatu as torna não associativas, um erro.

## Teste-se

1. Por que existe a produção aumentada $S' \to S$? O que o analisador não saberia sem ela?
2. Calcule à mão FIRST e FOLLOW de `examples/pointers.grammar` e confira com `slr sets`.
3. Na tabela de `examples/expr.grammar`, por que o estado 9 reduz em `+` mas empilha em `*`? Que regra da
   construção dá cada célula?
4. Numa cópia de `examples/expr.grammar`, acrescente `| E "-" T`. Quantos estados o autômato ganha, e ela
   ainda é SLR(1)?
5. Escreva uma gramática LR(1) que não seja LALR(1), e confirme com `slr compare`.

## Referências

- AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. *Compiladores: princípios, técnicas e ferramentas*. 2.
  ed. Pearson Addison Wesley, 2008. Capítulo 4, sobre análise sintática: FIRST e FOLLOW, itens LR(0), as
  tabelas SLR, LR canônica e LALR, conflitos e o else pendente.
- KNUTH, D. E. On the translation of languages from left to right. *Information and Control*, 8(6), 1965.
  DOI 10.1016/S0019-9958(65)90426-2. A análise LR(k), de onde vem a coleção canônica.
- DEREMER, F. L. Simple LR(k) grammars. *Communications of the ACM*, 14(7), 1971. DOI
  10.1145/362619.362625. O autômato LR(0) com lookahead tirado do FOLLOW.
- DEREMER, F.; PENNELLO, T. Efficient Computation of LALR(1) Look-Ahead Sets. *ACM Transactions on
  Programming Languages and Systems*, 4(4), 1982. DOI 10.1145/69622.357187. Lookaheads LALR(1) sem
  construir a coleção LR(1).

A lista completa está nas [referências de compiladores](../../docs/references/compilers.md).
