[English](context-free-grammars.md) · **Português**

# Gramáticas livres de contexto e autômatos com pilha

Um autômato finito não sabe contar: ele não tem um estado para cada número de parênteses abertos. Uma
gramática livre de contexto sabe, porque uma regra pode usar a si mesma, e um autômato com uma pilha também.
Os dois descrevem as mesmas linguagens, as livres de contexto, que é onde mora a sintaxe das linguagens de
programação. Este texto segue uma gramática da definição até uma tabela que decide qualquer palavra, e
depois a mesma linguagem pelo lado do autômato.

**Antes de ler:** [Autômatos finitos](finite-automata.pt-BR.md), para palavras, linguagens e não
determinismo.
**Neste repositório:** o [kit de gramáticas livres de contexto](../context-free-grammars/README.pt-BR.md),
cujo comando `cfg` roda todos os exemplos abaixo; os nomes de arquivo em `examples/` são os do kit.
[Análise sintática ascendente](../../compilers/notes/bottom-up-parsing.pt-BR.md) leva as gramáticas adiante,
até um analisador em tempo linear.

## Gramáticas, derivações e árvores

Uma *gramática livre de contexto* é $G = (N, \Sigma, P, S)$: um conjunto $N$ de não terminais, um conjunto
$\Sigma$ de terminais, um símbolo inicial $S \in N$ e um conjunto $P$ de produções $A \to \alpha$, em que
$A \in N$ e $`\alpha \in (N \cup \Sigma)^*`$. Uma produção troca $A$ onde quer que ele esteja, seja o que for
que o cerque, e é isso que *livre de contexto* quer dizer.

Um passo, $\beta A \gamma \Rightarrow \beta \alpha \gamma$, usa uma produção $A \to \alpha$; $`\Rightarrow^*`$
é um número qualquer de passos. As cadeias de símbolos do caminho são *formas sentenciais*, e a linguagem da
gramática é

```math
L(G) = \{\, w \in \Sigma^* \mid S \Rightarrow^* w \,\}
```

### Exemplo resolvido

Em `examples/balanced.grammar`, `(` cava um túnel e `)` o fecha:

```math
S \to ( \; S \; ) \; S \mid \varepsilon
```

A derivação *mais à esquerda* de `()()` troca sempre o não terminal mais à esquerda:

$$
S \Rightarrow (S)S \Rightarrow ()S \Rightarrow ()(S)S \Rightarrow ()()S \Rightarrow ()()
$$

Uma *árvore de derivação* esquece a ordem dos passos e guarda as produções: os filhos de um nó são o lado
direito que o trocou. Cada árvore tem exatamente uma derivação mais à esquerda, e `cfg tree --derivation`
imprime as duas.

```mermaid
flowchart TD
    S1[S] --> a1["("]
    S1 --> S2[S] --> e1[ε]
    S1 --> b1[")"]
    S1 --> S3[S]
    S3 --> a2["("]
    S3 --> S4[S] --> e2[ε]
    S3 --> b2[")"]
    S3 --> S5[S] --> e3[ε]
```

### No código

O [cfg.go](../context-free-grammars/cfg.go) tem `Grammar` e `Production`, e o
[tree.go](../context-free-grammars/tree.go), as árvores. `Language`, em
[language.go](../context-free-grammars/language.go), lista as palavras até um tamanho aplicando as produções
às palavras já achadas, até que nenhuma seja nova.

## Ambiguidade

Uma gramática é *ambígua* quando alguma palavra tem duas árvores de derivação. A palavra está na linguagem
de um jeito ou de outro; o que muda é a sua estrutura, e um compilador dá significado à estrutura.

### Exemplo resolvido

`examples/arithmetic-ambiguous.grammar` tem uma regra, $`E \to E + E \mid E * E \mid (E) \mid x`$, e duas
árvores para `x+x*x`: uma soma por último, a outra multiplica por último.

```mermaid
flowchart TD
    subgraph one["soma por último"]
        A1[E] --> A2[E] --> A3[x]
        A1 --> A4[+]
        A1 --> A5[E]
        A5 --> A6[E] --> A7[x]
        A5 --> A8["*"]
        A5 --> A9[E] --> A10[x]
    end
    subgraph two["multiplica por último"]
        B1[E] --> B2[E]
        B2 --> B3[E] --> B4[x]
        B2 --> B5[+]
        B2 --> B6[E] --> B7[x]
        B1 --> B8["*"]
        B1 --> B9[E] --> B10[x]
    end
```

Com $n$ operadores há tantas árvores quantos são os jeitos de pôr os parênteses, o número de Catalan

$$
C_n = \frac{1}{n+1} \binom{2n}{n}: \qquad 1, 1, 2, 5, 14, 42, 132, 429, \dots
$$

A cura é uma gramática que diz qual operador vem primeiro. `examples/arithmetic.grammar` tem um nível por
precedência: uma expressão $E$ é uma soma de termos, um termo $T$ é um produto de fatores, e um fator $F$ é
um $x$ ou uma expressão entre parênteses.

```math
E \to E + T \mid T \qquad T \to T * F \mid F \qquad F \to ( E ) \mid x
```

Ela tem as mesmas palavras e uma árvore para cada uma. Uma gramática também pode ter infinitas árvores para
uma palavra, quando algum $A \Rightarrow^+ A$: com $`S \to S\,S \mid \varepsilon`$, um $S$ sempre pode virar
dois, e um deles sumir.

Nenhum algoritmo decide se uma gramática é ambígua. `cfg ambiguous` tenta as palavras até um tamanho, de
modo que pode provar a ambiguidade e nunca a ausência dela.

### No código

`Chart`, em [chart.go](../context-free-grammars/chart.go), acha todos os jeitos de cada símbolo derivar cada
parte de uma palavra, com a gramática como foi escrita. `Count` multiplica e soma esses jeitos, e responde
"infinitas" quando uma parte depende de si mesma. `Trees` constrói uma árvore e muda a escolha em um nó para
conseguir outra.

## Recursão à esquerda

Um não terminal é *recursivo à esquerda* quando $A \Rightarrow^+ A\alpha$. Um analisador que trabalha de
cima para baixo e expande primeiro o símbolo mais à esquerda trocaria $A$ por $A\alpha$, depois por
$A\alpha\alpha$, e nunca leria nada. A recursão pode ser

- **direta**: uma produção $A \to A\alpha$;
- **indireta**: por meio de outros, como em $A \to B\alpha$ e $B \to A\beta$;
- **escondida**: atrás de um símbolo que deriva $\varepsilon$, como em $A \to B A \alpha$ com
  $`B \Rightarrow^* \varepsilon`$.

### Como funciona

A recursão direta se vira do avesso. A regra $A \to A\alpha \mid \beta$ deriva
$\beta\alpha\alpha\cdots\alpha$: um $\beta$ e depois um número qualquer de $\alpha$. Basta dizer isso, com
um símbolo novo para a cauda:

$$
A \to A\alpha \mid \beta \qquad\leadsto\qquad A \to \beta A' \qquad A' \to \alpha A' \mid \varepsilon
$$

A recursão indireta vira direta por substituição. Tome os não terminais em uma ordem $A_1, \dots, A_n$:

```text
remova as produções ε e os ciclos A ⇒+ A, se houver
para i := 1 até n:
    para j := 1 até i-1:
        troque cada Aᵢ → Aⱼ γ por Aᵢ → δ γ, para cada Aⱼ → δ
    vire do avesso a recursão direta de Aᵢ
```

Depois da rodada $i$, aquilo com que $A_i$ começa é um terminal ou vem depois na ordem, e nenhum laço
consegue se fechar. A primeira linha é necessária porque $\varepsilon$ esconde recursão e um ciclo $A \to A$
tem um $\alpha$ vazio.

### Exemplo resolvido

`examples/gossip.grammar` é como um boato cresce em uma fila. Ele (*rumour*) começa com uma história
(*tale*), e a história, com um boato:

$$
\begin{aligned}
\text{rumour} &\to \text{tale allegedly} \mid \text{psst} \\
\text{tale} &\to \text{rumour says who} \mid \text{tale and} \mid \text{apparently}
\end{aligned}
$$

1. $i = 1$: rumour não começa consigo mesmo. Nada a fazer.
2. $i = 2$, $j = 1$: tale → rumour says who vira tale → tale allegedly says who e tale → psst says who.
3. Agora tale tem duas alternativas recursivas, com as caudas *allegedly says who* e *and*, e outras duas.
   Do avesso:

$$
\begin{aligned}
\text{tale} &\to \text{psst says who tale}' \mid \text{apparently tale}' \\
\text{tale}' &\to \text{allegedly says who tale}' \mid \text{and tale}' \mid \varepsilon
\end{aligned}
$$

`cfg unleft --trace examples/gossip.grammar` imprime as produções que cada passo tira e põe.

### Custo

As substituições podem multiplicar as alternativas a cada rodada, até uma gramática de tamanho exponencial.
O kit só substitui dentro de um grupo de não terminais que se alcançam, o que deixa as gramáticas comuns
quase como eram: a gramática de Tatu, a linguagem do compilador, vai de 59 produções para 69.

As palavras ficam e as árvores mudam. $E \to E + T$ agrupa `x+x+x` à esquerda; $E' \to + T E'$ pendura os
mesmos termos à direita, e quem constrói uma árvore sintática a partir dela precisa agrupá-los à esquerda de
novo.

### No código

[leftrec.go](../context-free-grammars/leftrec.go): `LeftRecursions` procura, no grafo dos primeiros
símbolos, o ciclo mais curto de cada não terminal, e `RemoveLeftRecursion` roda o algoritmo.

## Forma normal de Chomsky

Na *forma normal de Chomsky*, toda produção é $A \to BC$ ou $A \to a$, e só o símbolo inicial, que não está
em nenhum lado direito, pode ter $S \to \varepsilon$. Toda gramática livre de contexto tem uma. Duas coisas
vêm de graça: uma árvore é binária acima do último nível, e uma palavra de tamanho $n \geq 1$ leva
exatamente $2n - 1$ passos para ser derivada, $n - 1$ para crescer e $n$ para escrever os terminais.

### Como funciona

| Etapa | O que faz | Por que as palavras ficam |
|---|---|---|
| START | um símbolo inicial novo, $S_0 \to S$, se $S$ está em algum lado direito | $S_0$ deriva o que $S$ deriva |
| TERM | em lados direitos de dois símbolos ou mais, $a$ vira $[a]$, com $[a] \to a$ | $[a]$ só deriva $a$ |
| BIN | $A \to X_1 X_2 \cdots X_k$ vira $A \to X_1 A_1$, $A_1 \to X_2 A_2$, …, $A_{k-2} \to X_{k-1} X_k$ | cada $A_i$ deriva o que ainda falta |
| DEL | para cada $B$ anulável, uma cópia de cada produção sem ele; depois, nenhum $A \to \varepsilon$ a não ser no início | a cópia está no lugar do $B$ que derivou $\varepsilon$ |
| UNIT | cada $A \to B$ vira $A \to \gamma$ para cada $B \to \gamma$ que não é unitária | $A \Rightarrow B \Rightarrow \gamma$ em um passo |

Um símbolo é *anulável* quando deriva $\varepsilon$: quando tem uma alternativa só de símbolos anuláveis, a
vazia inclusive. O conjunto cresce a partir do nada, até que nenhuma produção acrescente algo a ele.

A ordem importa. Um lado direito de $k$ símbolos anuláveis tem $2^k$ cópias em DEL; depois de BIN, nenhum
lado direito tem mais de dois símbolos, e há no máximo quatro. UNIT vem depois de DEL, que cria produções
unitárias novas. START vem primeiro, para que $S_0 \to \varepsilon$ possa dizer que a palavra vazia está na
linguagem sem deixar $\varepsilon$ voltar ao meio de uma palavra.

### Exemplo resolvido

`examples/orders.grammar` é um pedido no Café Quântico, em que o tamanho (*size*) é opcional:

$$
\begin{aligned}
\text{order} &\to \text{size drink extras} & \text{size} &\to \text{big} \mid \varepsilon \\
\text{drink} &\to \text{espresso} \mid \text{tea} & \text{tea} &\to \text{mate} \\
\text{extras} &\to \text{extras and extra} \mid \varepsilon & \text{extra} &\to \text{foam} \mid \text{doubt}
\end{aligned}
$$

1. START: order não está em nenhum lado direito. Nada a fazer.
2. TERM: extras → extras [and] extra, com [and] → and.
3. BIN: order → size order.1 e order.1 → drink extras; extras → extras extras.1 e extras.1 → [and] extra.
4. DEL: size e extras são anuláveis. Cada um dá uma cópia sem ele: order → order.1, order.1 → drink, extras
   → extras.1. Depois, size → ε e extras → ε saem.
5. UNIT: order.1 → drink e drink → tea viram as palavras a que levam, e order → order.1 recebe as
   alternativas de order.1.

Dez produções viraram dezesseis:

```text
order    -> size order.1 | drink extras | "espresso" | "mate"
order.1  -> drink extras | "espresso" | "mate"
size     -> "big"
drink    -> "espresso" | "mate"
extras   -> extras extras.1 | [and] extra
extras.1 -> [and] extra
extra    -> "foam" | "doubt"
[and]    -> "and"
```

A palavra vazia não é um pedido. Em `examples/palindromes.grammar`,
$P \to aPa \mid rPr \mid a \mid r \mid \varepsilon$, ela é uma palavra, e $P$ está nos próprios lados
direitos. START acrescenta $P_0 \to P$, e o resultado tem $P_0 \to \varepsilon$ e nenhum outro
$\varepsilon$.

### Custo

TERM, BIN e DEL multiplicam o tamanho da gramática por uma constante. UNIT pode elevá-lo ao quadrado: cada
um dos $n$ símbolos de uma cadeia de produções unitárias pode receber as alternativas de todos os que vêm
depois dele.

### No código

[cnf.go](../context-free-grammars/cnf.go) tem as etapas em ordem, e
[clean.go](../context-free-grammars/clean.go), os conjuntos e a remoção das produções ε, das produções
unitárias e dos símbolos inúteis. `cfg cnf --trace` imprime cada etapa.

## O algoritmo de Cocke, Younger e Kasami

Uma gramática gera uma palavra? Na forma normal de Chomsky, um símbolo só deriva uma palavra de dois
terminais ou mais por meio de $A \to BC$, com $B$ derivando um começo da palavra e $C$ o resto. Todas as
partes da palavra são palavras mais curtas, e uma tabela delas responde.

### Como funciona

Seja $T[i, \ell]$ o conjunto dos não terminais que derivam os $\ell$ terminais a partir da posição $i$:

```math
T[i, 1] = \{ A \mid A \to w_i \} \qquad
T[i, \ell] = \{ A \mid A \to BC,\; B \in T[i, s],\; C \in T[i+s, \ell-s],\; 1 \leq s < \ell \}
```

```text
para ℓ := 1 até n:
    para i := 1 até n-ℓ+1:
        preencha T[i, ℓ] com as células de ℓ menor
aceite se S ∈ T[1, n]
```

A palavra vazia não tem célula; ela é aceita quando a gramática tem $S \to \varepsilon$. Uma célula que
guarda, com cada $A$, a produção e o corte que o puseram ali dá uma árvore de derivação, lida de $T[1, n]$
para baixo.

### Exemplo resolvido

`cfg cyk examples/arithmetic.grammar 'x+x*x'`. Cada coluna é onde uma parte começa, e cada linha, o seu
tamanho:

```text
  length  x         +    x         *    x
  ──────────────────────────────────────────────
  1       E0 E T F  [+]  E0 E T F  [*]  E0 E T F
  2       ·         E.1  ·         T.1
  3       E0 E      ·    E0 E T
  4       ·         E.1
  5       E0 E
```

- Linha 2: `+x` é E.1, por E.1 → [+] T. `x+` não é nada.
- Linha 3: `x+x` é E, por E → E E.1, e não T: uma soma não é um termo. `x*x` é T, por T → T T.1, e por isso
  também E.
- Linha 5: `x+x*x` é E, como `x` e depois `+x*x`, o E.1 da linha 4. O outro corte, `x+x` e `*x`, pediria um
  T no lugar de `x+x`, e não há. É assim que a gramática mantém o produto junto.

### Custo

Há $n(n+1)/2$ células, com até $n - 1$ cortes cada uma e uma olhada em cada produção binária para cada
corte:

$$
O(n^3 \cdot |G|) \text{ de tempo} \qquad O(n^2 \cdot |N|) \text{ de espaço}
$$

Para toda linguagem livre de contexto, é uma garantia polinomial, e é demais para um compilador: um arquivo
de 100.000 tokens levaria uns $10^{14}$ passos por produção. Os analisadores LR leem as palavras da maioria
das linguagens de programação em tempo linear, e recusam as gramáticas que não conseguem tratar.

### No código

`(*CYK).Run` e `(*Table).Tree`, em [cyk.go](../context-free-grammars/cyk.go). O `cfg cyk` também lê
programas em Tatu: os 202 tokens de `burrows.tatu` são uma palavra da gramática de Tatu.

## Autômatos com pilha

Um *autômato com pilha* é um autômato finito com uma pilha, onde ele pode pôr quantos símbolos quiser e só
ver o do topo. Ele é $M = (Q, \Sigma, \Gamma, \delta, q_0, Z, F)$, com um alfabeto da pilha $\Gamma$ e um
símbolo $Z \in \Gamma$ que está sozinho na pilha no início. Um movimento $(p, \gamma) \in \delta(q, a, X)$
vai de $q$ para $p$, lê $a$, ou nada quando $a = \varepsilon$, e põe a cadeia $\gamma$ no lugar do símbolo
do topo, $X$.

Uma *configuração* $(q, w, \gamma)$ é o estado, o que ainda falta ler e a pilha, com o topo primeiro. Um
movimento é um passo entre configurações:

$$
(q, aw, X\beta) \vdash (p, w, \gamma\beta) \quad\text{quando } (p, \gamma) \in \delta(q, a, X)
$$

Há dois jeitos de aceitar, os dois depois da palavra inteira:

```math
L(M) = \{ w \mid (q_0, w, Z) \vdash^* (f, \varepsilon, \gamma),\; f \in F \} \qquad
N(M) = \{ w \mid (q_0, w, Z) \vdash^* (q, \varepsilon, \varepsilon) \}
```

por *estado final* e por *pilha vazia*. Um autômato tem uma linguagem de cada tipo, e elas podem ser
diferentes, mas os dois jeitos descrevem as mesmas linguagens. Para ir do estado final à pilha vazia, ponha
um símbolo novo embaixo do fundo, para que a pilha não se esvazie cedo demais, e deixe cada estado de
aceitação ir a um estado que a esvazia. Para voltar, ponha um símbolo novo embaixo do fundo e aceite quando
ele chegar ao topo.

### Exemplo resolvido

As araras de `examples/palindromes.pda` repetem palíndromos sobre $a$ e $r$. A primeira metade de uma
palavra vai para a pilha, e a segunda precisa combinar com o que sai dela. Nada marca o meio, e o autômato o
adivinha:

```mermaid
flowchart LR
    start(( )) --> first((first))
    first -- "a, X / A X<br/>r, X / R X" --> first
    first -- "ε, X / X<br/>a, X / X<br/>r, X / X" --> second((second))
    second -- "a, A / ε<br/>r, R / ε" --> second
    second -- "ε, Z / Z" --> done(((done)))
```

Uma aresta `a, X / A X` lê $a$ com $X$ no topo e põe $A$ em cima dele; aqui, $X$ está no lugar de qualquer
um de $Z$, $A$ e $R$. Em `arara`, um palpite dá certo:

$$
(\text{first}, arara, Z) \vdash (\text{first}, rara, AZ) \vdash (\text{first}, ara, RAZ) \vdash (\text{second}, ra, RAZ)
\vdash (\text{second}, a, AZ) \vdash (\text{second}, \varepsilon, Z) \vdash (\text{done}, \varepsilon, Z)
$$

Aqui é preciso adivinhar. Com autômatos finitos, a construção de subconjuntos remove toda escolha; com uma
pilha ela não consegue, porque duas escolhas podem deixar duas pilhas diferentes. As linguagens livres de
contexto *determinísticas* são menos, e os palíndromos não são uma delas. As expressões são:
`examples/arithmetic.pda` nunca tem dois movimentos para escolher.

### Custo

Uma busca em largura, que visita cada configuração uma vez, acha uma computação de aceitação mais curta
quando há uma. Quando não há, ela pode não terminar: um movimento ε que põe algo na pilha pode se repetir
para sempre, e cada volta é uma configuração nova. Por isso, um simulador de autômatos com pilha não
determinísticos que responda para toda palavra precisa fazer outra coisa, e a próxima seção a tem.

### No código

`(*PDA).Run`, em [simulate.go](../context-free-grammars/simulate.go), é a busca, com um limite; as pilhas
dividem as suas caudas, e uma configuração ocupa espaço constante. `cfg run --trace` imprime a computação.

## Gramáticas e autômatos descrevem as mesmas linguagens

**De uma gramática para um autômato.** Um estado basta. A pilha guarda o que ainda falta derivar, $S$ no
início; um não terminal no topo dá lugar a uma das suas alternativas, sem leitura, e um terminal no topo é
lido:

```math
\delta(q, \varepsilon, A) = \{ (q, \alpha) \mid A \to \alpha \} \qquad \delta(q, a, a) = \{ (q, \varepsilon) \}
```

As computações que esvaziam a pilha são as derivações mais à esquerda. Este é o esqueleto de um analisador
descendente, com a escolha da alternativa ainda por fazer, e ele mostra o que a recursão à esquerda faz:
$E \to E + T$ vira $E$ em $E + T$ na pilha, de novo e de novo, sem ler. `cfg topda` escreve esse autômato.
Em `x+`, que não é uma expressão, a busca passa de qualquer limite; depois de `cfg unleft`, ela termina em
catorze configurações.

**De um autômato para uma gramática.** Tome um que aceita por pilha vazia. O símbolo $[p, X, q]$ deriva as
palavras que levam o autômato do estado $p$ ao estado $q$ enquanto ele tira $X$ da pilha. Um movimento de
$p$ para $r$ que lê $a$ e põe $Y_1 \cdots Y_k$ no lugar de $X$ precisa tirar cada $Y_i$ depois disso,
passando por alguns estados:

```math
[p, X, r_k] \to a\,[r, Y_1, r_1]\,[r_1, Y_2, r_2] \cdots [r_{k-1}, Y_k, r_k] \quad\text{para todos } r_1, \dots, r_k \in Q
```

e o símbolo inicial deriva $[q_0, Z, q]$ para cada $q$. É a *construção das triplas*. Pode haver $|Q|^k$
produções para um movimento, e o kit escreve só as triplas que derivam alguma palavra e que o símbolo
inicial alcança.

### Exemplo resolvido

`cfg togrammar examples/balanced.pda`. O autômato tem um estado, dig, e põe um O na pilha para cada `(`:

```text
S           -> [dig,Z,dig]
[dig,Z,dig] -> ( [dig,O,dig] [dig,Z,dig]
             | ε
[dig,O,dig] -> ( [dig,O,dig] [dig,O,dig]
             | )
```

A tripla de Z deriva as palavras balanceadas; a tripla de O deriva tudo até o `)` que fecha um túnel, ele
inclusive.

### No código

[convert.go](../context-free-grammars/convert.go) tem as quatro conversões. `(*PDA).Decide` as põe para
trabalhar: quando a busca passa do limite, ele transforma o autômato em uma gramática e pergunta ao CYK, que
responde para toda palavra.

## Onde as linguagens livres de contexto terminam

Palavras longas têm árvores altas, e em uma árvore alta algum não terminal está acima de si mesmo. A parte
da árvore entre os dois pode ser repetida ou removida. É o **lema do bombeamento**: para cada linguagem
livre de contexto $L$ há um $p$ tal que todo $z \in L$ com $|z| \geq p$ se divide em $z = uvwxy$, com
$|vwx| \leq p$ e $vx \neq \varepsilon$, e

$$
u v^i w x^i y \in L \quad\text{para todo } i \geq 0
$$

**Exemplo.** $`L = \{ a^n b^n c^n \mid n \geq 0 \}`$ não é livre de contexto. Tome $z = a^p b^p c^p$. A parte
$vwx$ tem no máximo $p$ símbolos, e não pode ter um $a$ e um $c$. Então $uv^2wx^2y$ tem mais de uma ou duas
letras e não tem mais de uma terceira: não está em $L$, seja qual for a divisão.

Uma pilha consegue comparar duas contagens, e comparar gasta uma delas. O que reconhece $a^n b^n c^n$ é uma
máquina que pode voltar e ler o que escreveu: uma [máquina de Turing](decidability.pt-BR.md), o próximo passo da hierarquia.

| Pergunta sobre linguagens livres de contexto | |
|---|---|
| $w \in L(G)$? | decidível: CYK |
| $L(G)$ é vazia? é finita? | decidível: o símbolo inicial é produtivo; há um laço na forma normal |
| $L(G_1) = L(G_2)$? $`L(G) = \Sigma^*`$? $G$ é ambígua? | indecidível |

## Erros comuns

- Remover $A \to \varepsilon$ e esquecer as cópias: sem order → order.1, um pedido sem tamanho deixa de ser
  uma palavra.
- Perder a palavra vazia de uma linguagem na conversão para a forma normal. Confira com `cfg equiv`.
- Remover a recursão à esquerda de uma gramática com produções $\varepsilon$ como se elas não estivessem lá:
  a recursão que se esconde atrás de um símbolo anulável fica. `cfg info` a mostra.
- Esperar que a árvore da forma normal seja a árvore da gramática. As palavras são as mesmas, e as árvores
  não.
- Aceitar uma palavra em um estado final antes do fim dela, ou com a pilha vazia antes dele.
- Trocar "duas derivações mais à esquerda" por "duas derivações". Toda palavra com dois não terminais no
  caminho tem muitas derivações; a ambiguidade é sobre duas *árvores*.

## Verifique se entendeu

1. Dê as duas árvores de `x+x*x` em `examples/arithmetic-ambiguous.grammar`, e confira com
   `cfg tree examples/arithmetic-ambiguous.grammar 'x+x*x'`. Quantas árvores tem `x+x*x+x`?
2. Remova à mão a recursão à esquerda de $A \to B a \mid c$, $B \to A b \mid B d \mid e$, e confira com
   `cfg unleft --trace`.
3. Na tabela de `x+x*x`, por que T está na célula de `x*x` e não na de `x+x`?
4. Converta $S \to a S b S \mid \varepsilon$ para a forma normal de Chomsky. Quantas produções DEL
   acrescenta a um lado direito de dois símbolos anuláveis?
5. Crie um autômato para $`\{ a^n b^{2n} \}`$ e rode-o com `cfg run --trace`. Depois, faça com que ele aceite
   do outro jeito com `cfg toempty` ou `cfg tofinal`.
6. Use o lema do bombeamento em $`\{ ww \mid w \in \{a, b\}^* \}`$, com $z = a^p b^p a^p b^p$.

Outros sete, resolvidos passo a passo, estão em
[Linguagens livres de contexto: exercícios resolvidos](../exercises/context-free-languages.pt-BR.md).

## Referências

- MENEZES, P. B. Linguagens formais e autômatos. 5. ed. Bookman, 2008. Gramáticas livres de contexto, formas
  normais e autômatos com pilha, em português.
- DAVIS, M. D.; SIGAL, R.; WEYUKER, E. J. Computability, Complexity, and Languages. 2. ed. Academic Press, 1994.
  Linguagens livres de contexto e autômatos com pilha, com demonstrações.
- AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. Compiladores: princípios, técnicas e ferramentas. 2. ed.
  Pearson Addison Wesley, 2008. Recursão à esquerda e ambiguidade, pelo lado do analisador.
- CHOMSKY, N. On certain formal properties of grammars. *Information and Control*, 2(2), 1959. DOI
  10.1016/S0019-9958(59)90362-6. A hierarquia das gramáticas e a forma normal.
- YOUNGER, D. H. Recognition and parsing of context-free languages in time n³. *Information and Control*,
  10(2), 1967. DOI 10.1016/S0019-9958(67)80007-X. O algoritmo da tabela.
- CANTOR, D. G. On the ambiguity problem of Backus systems. *Journal of the ACM*, 9(4), 1962. DOI
  10.1145/321138.321145. Por que nenhum algoritmo decide a ambiguidade.
