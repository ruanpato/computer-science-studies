[English](unification-and-resolution.md) · **Português**

# Unificação e resolução

Um programa lógico diz o que é verdade, e uma consulta pergunta o que segue disso. Nada no programa diz como descobrir. Duas ideias fazem isso
para todo programa: a **unificação**, que torna dois termos iguais, e a **resolução**, que troca um objetivo pelas condições de uma regra. Este
texto trabalha as duas à mão, e mostra onde a busca pelas respostas aparece: regras em círculo, o corte e a negação.

**Antes de ler:** recursão e árvores, de
[tipos de dados algébricos, casamento de padrões e recursão](algebraic-data-types-and-recursion.pt-BR.md). O encadeamento para trás sem variáveis está em
[sistemas baseados em regras](../../artificial-intelligence/notes/rule-based-systems.pt-BR.md).
**Neste repositório:** o [mini-Prolog](../mini-prolog/README.pt-BR.md), cujas sessões são os exemplos daqui.

## Programas que dizem o que é verdade

Tudo num programa é um **termo**:

- um **átomo** ou um número, como `jaci` ou `3`;
- uma **variável**, cujo nome começa com letra maiúscula ou `_`;
- um **termo composto**, um nome com termos dentro, como `parent(jaci, bento)`. Uma lista também é um: `[a, b]` é uma cabeça `a` e uma cauda
  `[b]`, e `[X|Xs]` é qualquer lista com a cabeça `X` e a cauda `Xs`.

Uma **cláusula** é uma cabeça e um corpo. `grandparent(G, C) :- parent(G, P), parent(P, C).` se lê "para todos `G`, `P` e `C`, se `G` gerou `P` e `P` gerou
`C`, então `G` é avô ou avó de `C`". Um **fato** é uma cláusula sem nada a verificar. Uma **consulta** é uma lista de objetivos, e pede valores das suas
variáveis que façam todos eles seguirem do programa.

Na lógica, aquela cláusula é uma fórmula com uma implicação:

```math
\forall G\, \forall P\, \forall C\; \bigl(\mathit{parent}(G, P) \land \mathit{parent}(P, C) \rightarrow \mathit{grandparent}(G, C)\bigr)
```

## Unificação

Um objetivo `parent(Who, jilo)` e um fato `parent(hortensia, jilo)` não são iguais, e um valor os torna iguais: `Who = hortensia`. Uma
**substituição** $\theta$ é um conjunto de valores assim, e $t\theta$ é o termo $t$ com eles no lugar. Um **unificador** de $s$ e $t$ é uma substituição com
$s\theta = t\theta$.

`f(X)` e `f(Y)` têm muitos unificadores: `X = 1, Y = 1`, ou `X = a, Y = a`. `X = Y` é melhor que os dois, porque não decide nada que não fosse
necessário. Ele é um **unificador mais geral**: todo outro é este com alguma coisa a mais. Dois termos que têm um unificador têm um mais geral, e todos os mais gerais
são o mesmo, a não ser pelos nomes das variáveis.

### Como funciona

Escreva a pergunta como uma equação e mantenha uma lista de equações. Pegue uma de cada vez, com os valores conhecidos até ali no lugar:

| Equação | O que fazer |
|---|---|
| `a = a`, o mesmo átomo, número ou variável | jogue fora |
| `f(s1, …, sn) = f(t1, …, tn)` | ponha `s1 = t1`, …, `sn = tn` no lugar dela |
| `f(…) = g(…)`, ou com outro número de argumentos | não há unificador |
| `X = t`, em que `X` está dentro de `t` | não há unificador: o **occurs check** |
| `X = t`, nos outros casos, ou `t = X` | guarde o valor `t` para `X` |

Quando a lista está vazia, os valores guardados são um unificador mais geral. Isso sempre termina: cada passo tira uma variável do resto do problema ou
torna menores os termos que sobram.

### Exemplo resolvido

`p(X, g(Y, a))` e `p(g(b, Z), X)`:

| Equações | Valores | Passo |
|---|---|---|
| `p(X, g(Y, a)) = p(g(b, Z), X)` | | mesmo nome e mesmo número de argumentos |
| `X = g(b, Z)`, `g(Y, a) = X` | | `X` não está dentro de `g(b, Z)` |
| `g(Y, a) = X` | `X = g(b, Z)` | `X` tem um valor, então isto é `g(Y, a) = g(b, Z)` |
| `Y = b`, `a = Z` | `X = g(b, Z)` | um valor para `Y` |
| `a = Z` | `X = g(b, Z)`, `Y = b` | um valor para `Z` |
| | `X = g(b, Z)`, `Y = b`, `Z = a` | pronto |

O valor de `X` ainda tem um `Z` dentro. Ler a resposta o segue, e dá `g(b, a)`. A segunda consulta abaixo falha quando `X = a` encontra `b = X`:

```text
?- p(X, g(Y, a)) = p(g(b, Z), X).
X = g(b, a), Y = b, Z = a.
?- f(X, Y, b) = f(Y, a, X).
false.
?- X = f(X).
false.
```

### O occurs check

E se `X = f(X)` fosse guardado? O valor de `X` seria `f(X)`, com `X` dentro, e lê-lo continuaria para sempre. Nenhum termo finito é uma parte de si
mesmo, então não há unificador. Procurar a variável custa tempo, e a maioria dos programas nunca precisa disso, então muitos Prologs pulam essa verificação em `=`. Aí uma
demonstração pode usar um valor que não existe, e o programa demonstra algo que não segue dele. O mini-Prolog sempre verifica.

### Custo

Quando nenhuma variável aparece duas vezes, cada símbolo é olhado um número fixo de vezes, por uma equação ou pelo occurs check, então dois termos com $n$ símbolos levam
$O(n)$ passos. Quando variáveis se repetem, os valores podem dividir as suas partes, e percorrê-los por inteiro pode ser exponencial: depois de

```math
X_1 = f(X_0, X_0), \quad X_2 = f(X_1, X_1), \quad \dots, \quad X_n = f(X_{n-1}, X_{n-1})
```

há $n$ valores guardados, e $X_n$ escrito por extenso tem $2^n$ cópias de $X_0$. O algoritmo de Martelli e Montanari agrupa equações para evitar o trabalho
repetido. O mini-Prolog não faz isso, e em troca é simples.

### No código

`solve`, em [Unify.hs](../mini-prolog/src/Prolog/Unify.hs), é a tabela acima, com um caso para cada linha. Uma substituição é um mapa do número de uma variável para o seu
termo, e `walk` segue uma variável até o seu valor. Como o mapa não muda no lugar, a busca pode guardar um antigo e voltar a ele.

## Resolução

Uma consulta é uma lista de objetivos $G_1, G_2, \dots, G_m$. Um **passo de resolução** pega o primeiro objetivo e uma cláusula $H \leftarrow B_1, \dots, B_k$ com
variáveis novas. Se $\theta$ é um unificador mais geral de $G_1$ e $H$, a consulta vira

```math
(B_1, \dots, B_k, G_2, \dots, G_m)\,\theta
```

Com o corpo na frente, cada condição da regra é resolvida antes do próximo objetivo da consulta. Quando não sobram objetivos, os valores dados às variáveis da consulta são uma
resposta. Isto é a **resolução SLD**: linear, porque cada passo trabalha na consulta que o último deixou, com uma regra que seleciona o objetivo, para cláusulas
definidas. Aqui a regra seleciona o primeiro.

### Por que as variáveis são novas

`join/3` diz que a sua terceira lista é a primeira seguida da segunda:

```prolog
join([], Ys, Ys).
join([X|Xs], Ys, [X|Zs]) :- join(Xs, Ys, Zs).
```

A segunda cláusula chama a si mesma. Se os dois usos tivessem o mesmo `X`, o primeiro item da lista teria de ser igual ao segundo. Uma cláusula vale **para todos** os valores,
então cada uso pega a sua própria cópia. O mini-Prolog escreve o número do passo depois do nome, como em `Zs_1` e `Zs_2`:

```text
?- ,add join([], Ys, Ys).
?- ,add join([X|Xs], Ys, [X|Zs]) :- join(Xs, Ys, Zs).
?- ,trace join([a, b], [c], L).
Call  1  join([a, b], [c], L)
Call  2    join([b], [c], Zs_1)
Call  3      join([], [c], Zs_2)
Exit  3      join([], [c], [c])
Exit  2    join([b], [c], [b, c])
Exit  1  join([a, b], [c], [a, b, c])
L = [a, b, c].
```

O resultado é construído de fora para dentro: depois do primeiro passo `L` é `[a|Zs_1]`, depois do segundo `Zs_1` é `[b|Zs_2]`, e o terceiro passo dá a `Zs_2` o seu valor. Uma
resposta com um buraco é um termo normal, e passos posteriores preenchem o buraco.

### A árvore

Várias cláusulas podem unificar com um objetivo. Cada uma é um ramo, e todos os jeitos de continuar formam a **árvore de resolução**. Nada diz quais argumentos de `join/3` são
conhecidos, então ele também encontra todos os jeitos de dividir uma lista:

```text
?- ,tree join(Front, Back, [a, b]).
join(Front, Back, [a, b])
├── [clause 1, Front = [], Back = [a, b]]  solution: Front = [], Back = [a, b]
└── [clause 2, Front = [a|Xs_1]]  join(Xs_1, Back, [b])
    ├── [clause 1, Xs_1 = [], Back = [b]]  solution: Front = [a], Back = [b]
    └── [clause 2, Xs_1 = [b|Xs_2]]  join(Xs_2, Back, [])
        └── [clause 1, Xs_2 = [], Back = []]  solution: Front = [a, b], Back = []
```

## A ordem da busca

As respostas são as folhas sem objetivos. Qualquer jeito de andar pela árvore que chegue a todo lugar encontra todas. O Prolog vai **em profundidade**: o ramo mais à esquerda até o fim, e
depois volta à última escolha. Isso gasta pouca memória, porque só o ramo atual e as suas escolhas abertas ficam guardados. Mas não chega a todo lugar quando um ramo não tem
fim.

`path/2` e `way/2` dizem o mesmo sobre as arestas de `a` a `b` e de `b` a `c`. Na lógica, eles são iguais. A segunda regra de `path/2` chama `path/2` primeiro, e a busca encontra as duas
respostas e depois desce para sempre:

```text
?- ,add edge(a, b). edge(b, c).
?- ,add path(X, Y) :- edge(X, Y).
?- ,add path(X, Y) :- path(X, Z), edge(Z, Y).
?- ,limit 1000
?- path(a, Who).
Who = b ;
Who = c ;
error: stopped after 1,000 steps without an answer; the rules may go round in a circle
  the next goals were path(a, Z_252), edge(Z_252, Z_251), edge(Z_251, Z_250), ...
```

`way/2` atravessa uma aresta primeiro, então cada chamada é sobre outro lugar, e a busca termina:

```text
?- ,add way(X, Y) :- edge(X, Y).
?- ,add way(X, Y) :- edge(X, Z), way(Z, Y).
?- way(a, Who).
Who = b ;
Who = c ;
false.
?- ,tree way(a, Who).
way(a, Who)
├── [clause 1]  edge(a, Who)
│   └── [clause 1, Who = b]  solution: Who = b
└── [clause 2]  edge(a, Z_1), way(Z_1, Who)
    └── [clause 1, Z_1 = b]  way(b, Who)
        ├── [clause 1]  edge(b, Who)
        │   └── [clause 2, Who = c]  solution: Who = c
        └── [clause 2]  edge(b, Z_3), way(Z_3, Who)
            └── [clause 2, Z_3 = c]  way(c, Who)
                ├── [clause 1]  edge(c, Who)  fails
                └── [clause 2]  edge(c, Z_5), way(Z_5, Who)  fails
```

Com uma aresta de `c` de volta a `a`, `way/2` também não terminaria. Uma lista dos lugares já visitados, como em `knows/2` em
[gossip.pl](../mini-prolog/examples/gossip.pl), resolve isso. O
[sistema especialista](../../artificial-intelligence/expert-system/README.pt-BR.md) encontra os seus círculos sozinho, porque não tem variáveis e pode comparar objetivos.

### Dos fatos para cima

Há outro jeito de dizer o que um programa significa, sem uma busca. Comece sem nada conhecido. Acrescente toda cabeça cujo corpo já é conhecido, com todos os valores para as variáveis, e
repita até nada ser novo. Para um programa $P$ e um conjunto $I$ de fatos conhecidos, com uma cláusula contada uma vez para cada jeito de trocar as suas variáveis:

```math
T_P(I) = \{\, H \mid (H \leftarrow B_1, \dots, B_k) \text{ é uma instância de uma cláusula de } P \text{ e } B_1, \dots, B_k \in I \,\}
```

Aquilo a que se chega é o **menor modelo** do programa: para `way/2`, os fatos `way(a, b)`, `way(b, c)` e `way(a, c)`. Van Emden e Kowalski mostraram que ele é o que a resolução
consegue provar. Os testes do mini-Prolog usam isso: calculam o modelo de 1.500 programas aleatórios e comparam. Subir a partir dos fatos é o encadeamento para frente, e a resolução vai
para trás, a partir do objetivo.

## O corte

`!` sempre tem sucesso, e joga fora as escolhas feitas desde que se entrou na cláusula, com as outras cláusulas do predicado. Dois usos se parecem e não são iguais:

- Um corte **verde** só derruba ramos que falhariam. As respostas são as mesmas, com menos trabalho.
- Um corte **vermelho** derruba respostas. O programa significa outra coisa sem ele, e as suas cláusulas não podem mais ser lidas uma a uma.

Em `size/2`, abaixo, a segunda cláusula diz "qualquer coisa é pequena", e só está certa porque o corte da primeira mantém os pesados longe. Uma consulta que dá o segundo argumento passa por
ele: a cabeça `size(X, big)` não unifica com `size(emu, small)`, então o corte nunca roda. Em `measure/2`, a cabeça aceita qualquer valor, o corte roda, e o valor é comparado depois
dele:

```text
?- ,add heavy(emu). heavy(penguin).
?- ,add size(X, big) :- heavy(X), !.
?- ,add size(_, small).
?- size(emu, What).
What = big.
?- size(sparrow, What).
What = small.
?- size(emu, small).
true.
?- ,add measure(X, What) :- heavy(X), !, What = big.
?- ,add measure(_, small).
?- measure(emu, small).
false.
```

A regra é pôr o teste antes do corte, e o que a cláusula dá depois dele.

### No código

Em [Machine.hs](../mini-prolog/src/Prolog/Machine.hs), as escolhas são uma pilha que não muda no lugar. Cada objetivo leva consigo a pilha do momento em que se entrou na sua cláusula, e um corte pega
essa pilha de volta. Então um corte num predicado que outro chama, ou que uma negação chama, não alcança as escolhas de quem chamou.

## Negação por falha

As cláusulas daqui só dizem o que é verdade. Nada nelas demonstra que algo é falso. O Prolog usa "não há demonstração" no lugar disso: `\+ G` roda uma busca por `G`, falha se ela tem uma resposta, e tem
sucesso se ela termina sem nenhuma. Isso está certo quando tudo o que é verdade sobre o assunto está no programa, o que se chama **hipótese do mundo fechado**. Uma lista das capivaras de um
lago pode ser completa, e uma lista dos sintomas que alguém lembrou geralmente não é. O sistema especialista não tem negação por isso.

### Primeiro os valores

`\+ heavy(X)` com um `X` sem valor pergunta "nada é pesado?", e não "qual `X` não é pesado?". Uma negação nunca dá um valor. Então uma variável precisa do seu valor antes:

```text
?- ,add bird(sparrow). bird(emu). bird(penguin).
?- ,add flies(X) :- bird(X), \+ heavy(X).
?- flies(X).
X = sparrow .
?- ,add wrong(X) :- \+ heavy(X), bird(X).
?- wrong(X).
false.
?- wrong(sparrow).
true.
?- ,tree flies(X).
flies(X)
└── [clause 1]  bird(X), \+ heavy(X)
    ├── [clause 1, X = sparrow]  \+ heavy(sparrow)
    │   ├── [not]  heavy(sparrow), fail  fails
    │   └── [it has no solution]  solution: X = sparrow
    ├── [clause 2, X = emu]  \+ heavy(emu)
    │   └── [not]  heavy(emu), fail
    │       └── [clause 1]  fail  fails
    └── [clause 3, X = penguin]  \+ heavy(penguin)
        └── [not]  heavy(penguin), fail
            └── [clause 2]  fail  fails
```

`wrong/1` tem os mesmos objetivos em outra ordem, falha quando pedem pássaros, e tem sucesso para um pássaro que é dado. Os objetivos que podem ficar em qualquer ordem sem mudar o significado
são os sem negação, sem corte e sem aritmética.

## Enganos comuns

- **Tomar `=` por uma conta.** `X = 1 + 2` dá a `X` o termo `1+2`. `X is 1 + 2` dá 3.
- **Chamar o próprio predicado primeiro** numa regra recursiva, como em `path/2`.
- **Usar `\+` ou uma comparação de números antes de o valor existir.** O primeiro dá uma resposta errada em silêncio, e a segunda é um erro.
- **Escrever a resposta na cabeça de uma cláusula com um corte**, como em `size/2`.
- **Dois `_` para a mesma coisa.** Cada `_` é outra variável.
- **Um nome com letra maiúscula.** `parent(Jaci, bento)` pergunta por qualquer um que gerou `bento`.

## Confira você mesmo

1. Unifique `q(f(A), B, A)` com `q(B, f(c), D)` à mão, com a tabela. Qual é o valor de `D`?
2. Qual linha da tabela encerra `f(X, Y) = f(g(Y), g(X))`?
3. Desenhe a árvore de resolução de `join(X, [b], [a, b])`, e compare com `,tree`. Por que a busca continua depois da resposta?
4. Troque a ordem das duas cláusulas de `way/2`. Que respostas vêm, e em que ordem? E se os dois objetivos da segunda cláusula também forem trocados?
5. Ponha um corte no fim da primeira cláusula de `join/3`. Qual das consultas deste texto dá menos respostas agora?
6. O que `\+ \+ X = a, X = b` responde, e por quê?

## Referências

- ROBINSON, J. A. A machine-oriented logic based on the resolution principle. Journal of the ACM, 12(1), p. 23-41, 1965. A unificação, e por que o
  unificador mais geral basta.
- MARTELLI, A.; MONTANARI, U. An efficient unification algorithm. ACM Transactions on Programming Languages and Systems, 4(2), p. 258-282, 1982. A unificação como
  um conjunto de equações, e como fazê-la mais depressa.
- VAN EMDEN, M. H.; KOWALSKI, R. A. The semantics of predicate logic as a programming language. Journal of the ACM, 23(4), p. 733-742, 1976. O significado de um
  programa a partir dos fatos.
- CLARK, K. L. Negation as failure. In: Logic and data bases. Springer, 1978. p. 293-322. O que significa "não há demonstração".
- NILSSON, U.; MAŁUSZYŃSKI, J. Logic, programming and Prolog. 2. ed. Wiley, 1995. Unificação, resolução SLD, negação e o corte, como um livro-texto.

Onde e quando cada entrada foi conferida está nas
[referências de linguagens de programação](../../docs/references/programming-languages.md).
