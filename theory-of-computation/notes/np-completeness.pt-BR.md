[English](np-completeness.md) · **Português**

# NP-completude, SAT e reduções

Alguns problemas decidíveis não têm nenhum programa conhecido que seja rápido em todas as instâncias, embora
uma solução, quando alguém já a tem, seja fácil de conferir. Milhares deles são o mesmo problema com roupas
diferentes: um programa rápido para um daria um programa rápido para todos. Este texto define essa classe,
mostra como funciona uma busca para o primeiro desses problemas, e transforma o problema em outros dois, com
uma demonstração e um exemplo resolvido de cada vez.

**Antes de ler:** [Máquinas de Turing, decidibilidade e o problema da parada](decidability.pt-BR.md), para as
máquinas, as linguagens e a ideia de redução.
**Neste repositório:** o [resolvedor de SAT e reduções](../sat-and-reductions/README.pt-BR.md), cujo comando
`sat` roda todos os exemplos abaixo; os nomes de arquivo em `examples/` são os desse trabalho.

## P e NP

Um problema, aqui, é uma pergunta de resposta sim ou não sobre uma instância, como no texto anterior, e o
tamanho $n$ de uma instância é o comprimento da sua descrição.

- **P** tem os problemas que algum programa decide em no máximo $p(n)$ passos, para um polinômio $p$.
- **NP** tem os problemas com certificados: há um polinômio $p$ e um programa $V$ em P tais que a resposta
  para $x$ é sim se e somente se há um certificado $c$, com $|c| \leq p(|x|)$, que faz $V(x, c)$ dizer sim.

| Problema | Pergunta | Certificado |
|---|---|---|
| SAT | esta fórmula pode ser verdadeira? | um valor para cada variável |
| clique | há $k$ vértices ligados dois a dois? | os $k$ vértices |
| cobertura de vértices | há $k$ vértices que tocam todas as arestas? | os $k$ vértices |
| coloração | $k$ cores bastam? | a cor de cada vértice |

Todo problema de P está em NP: o programa pode ignorar o certificado. Todo problema de NP é decidível: tente
todos os certificados, em um tempo de cerca de $2^{p(n)}$. Se NP tem um problema que não está em P, não se
sabe.

O nome vem de *polinomial não determinístico*. Uma máquina não determinística que adivinha o certificado e
depois o confere decide o problema em tempo polinomial.

### Exemplo resolvido

`examples/party.cnf` tem cinco variáveis e, portanto, 32 atribuições. Conferir uma custa uma passada pelas
seis cláusulas. `sat compare` tenta todas as 32 e encontra 5 modelos. Com 50 variáveis seriam $2^{50}$, mais
de $10^{15}$, enquanto a conferência ainda seria uma passada pelas cláusulas. A distância entre os dois
números é o assunto deste texto.

### Um "não" é outra história

A definição dá certificados só para o sim. Para convencer alguém de que uma fórmula *não* tem modelo, não se
conhece nenhum certificado curto. Os problemas cujo *não* tem um são a classe coNP, e se ela é igual a NP
também é uma pergunta em aberto.

## Fórmulas

Um *literal* é uma variável $x$ ou a sua negação $\lnot x$. Uma *cláusula* é uma disjunção de literais, e uma
fórmula em *forma normal conjuntiva* é uma conjunção de cláusulas:

$$
(a \lor b) \land (\lnot a \lor b) \land (\lnot b \lor c)
$$

Uma atribuição dá verdadeiro ou falso a cada variável. Ela é um *modelo* quando toda cláusula tem um literal
verdadeiro, e uma fórmula que tem um modelo é *satisfazível*. **SAT** pergunta se uma fórmula é, e **3-SAT**
pergunta o mesmo sobre fórmulas com três literais em cada cláusula.

Dois casos de borda importam para um programa. Uma fórmula sem cláusulas é verdadeira, porque nada se pede.
Uma cláusula sem literais é falsa, porque nada nela pode ser verdadeiro; uma busca que encurta cláusulas falha
quando chega a ela.

## A busca DPLL

Tentar todas as atribuições desperdiça o trabalho em atribuições com o mesmo erro. O procedimento de Davis,
Putnam, Logemann e Loveland constrói a atribuição um literal de cada vez e para na primeira cláusula falsa.

### Como funciona

```text
busca(fórmula sob os literais já atribuídos):
    repita até nada mudar:
        se uma cláusula é falsa, devolva "sem modelo"
        se uma cláusula aberta tem um só literal livre, atribua-o           # propagação unitária
        se a negação de um literal não está em nenhuma cláusula aberta, atribua-o   # literal puro
    se toda cláusula é verdadeira, devolva "modelo"
    escolha um literal livre l
    devolva a busca com l ou, se ela não tem modelo, a busca com ¬l
```

Uma cláusula é *aberta* quando nenhum dos seus literais é verdadeiro ainda.

**A propagação unitária** não perde nada: qualquer outro valor torna a cláusula falsa. **Um literal puro** pode
perder modelos, mas não o último. Tome um modelo em que o literal puro $l$ é falso e torne-o verdadeiro. As
cláusulas com $l$ continuam verdadeiras, nenhuma cláusula aberta tem $\lnot l$, e o resultado também é um
modelo.

### Exemplo resolvido

`examples/conflict.cnf`, com os literais tentados na ordem das variáveis:

```text
$ sat solve --trace --branch first examples/conflict.cnf
    1 ¬a ∨ b
    2 ¬a ∨ ¬b ∨ c
    3 ¬b ∨ ¬c
    4 a ∨ d
    5 ¬d ∨ b ∨ c

  try a
  │ b is forced by clause 1
  │ c is forced by clause 2
  │ ✘ clause 3 is false
  then ¬a
  │ d is forced by clause 4
  │ try b
  │ │ ¬c is forced by clause 3
  │ │ ✔ every clause is true
```

O palpite $a$ falha depois de dois passos forçados, e isso resolve de uma vez as oito atribuições com $a$.

### Qual literal?

Qualquer escolha está certa, e o tempo depende dela. O resolvedor tem três regras. *First* toma as variáveis
em ordem. *Frequent* toma o literal que está em mais cláusulas abertas. *Weighted*, de Jeroslow e Wang, toma o
maior

$$
J(l) = \sum_{\text{aberta } C \ni l} 2^{-|C|}
$$

com $|C|$ o número de literais livres de $C$. Uma cláusula com dois literais livres é falsa em um quarto das
atribuições das suas variáveis, e uma com três, em um oitavo: a soma prefere os literais que afastam mais
perigo.

### Custo

Cada decisão tem dois ramos, e por isso há no máximo $2^n$ folhas, e entre duas decisões o trabalho é
polinomial. Duas famílias de fórmulas mostram as duas pontas:

- Uma fórmula em que cada cláusula tem no máximo um literal positivo não precisa do segundo ramo, quando se
  tenta falso primeiro. Se a propagação termina sem uma cláusula falsa, toda cláusula aberta tem um literal
  negativo livre, e falso em todo lugar é um modelo do resto. Essas são as *fórmulas de Horn*, e o SAT delas
  está em P.
- Ponha $n + 1$ pombos em $n$ casas, no máximo um por casa. O resolvedor, com a sua regra usual, tem $n!$
  conflitos nessa fórmula, um para cada jeito de encher as casas. Haken demonstrou que toda demonstração por
  resolução é exponencialmente longa aqui, e a árvore de uma busca que falhou pode ser transformada em uma.

### No código

`(*solver).search`, em [dpll.go](../sat-and-reductions/dpll.go), é o procedimento acima. Para cada cláusula, o
resolvedor guarda o número de literais verdadeiros e o de literais que não são falsos. Atribuir um literal só
muda as cláusulas que o têm, e desfazer roda as mesmas mudanças de trás para a frente.

## Reduções e completude

Uma *redução polinomial* de $A$ para $B$, que se escreve $A \leq_p B$, é uma função $f$ que um programa
calcula em tempo polinomial, com

$$
x \in A \iff f(x) \in B
$$

Se $B$ está em P, $A$ também está: calcule $f(x)$ e pergunte sobre ele. Lido ao contrário, se $A$ é difícil,
$B$ também é. E as reduções se encadeiam: $A \leq_p B$ e $B \leq_p C$ dão $A \leq_p C$.

$B$ é **NP-completo** quando está em NP e todo problema de NP se reduz a ele. Um programa em P para um
problema NP-completo poria NP inteiro em P.

**O primeiro.** Cook demonstrou que SAT é NP-completo. A ideia: um problema de NP tem uma máquina $V$ que
confere um certificado em $p(n)$ passos. Escreva a execução como uma tabela, com uma linha por passo e uma
coluna por célula da fita. Introduza uma variável para "a célula $j$ tem o símbolo $s$ no passo $i$", e outras
para o estado e a cabeça. As cláusulas dizem que a primeira linha é o início de $V$ em $x$ com algum
certificado, que cada linha segue da anterior, o que se confere em grupos de poucas células vizinhas, e que
$V$ aceita. A fórmula tem tamanho polinomial, e os seus modelos são as execuções que aceitam. Então ela tem um
modelo exatamente quando há um certificado.

**Os outros.** Para demonstrar que um problema novo $B$ é NP-completo:

1. dê o certificado e a sua conferência, para que $B$ esteja em NP;
2. tome um problema $A$ que se sabe NP-completo, e reduza **$A$ a $B$**;
3. demonstre as duas direções do "se e somente se". Cada uma é um jeito de transformar uma solução na outra.

```mermaid
flowchart LR
    NP["todo problema de NP"] -- Cook --> SAT --> T[3-SAT] --> C[clique] --> V[cobertura de vértices]
```

As próximas três seções são as setas depois da primeira. Elas estão entre as de Karp, que deu uma lista de
vinte e um problemas NP-completos um ano depois de Cook.

## De SAT para 3-SAT

### Como funciona

Trabalhe em uma cláusula de cada vez, com variáveis novas que nenhuma outra cláusula tem.

| Literais | Vira |
|---|---|
| nenhum | as 8 cláusulas sobre três variáveis novas com todas as combinações de sinais, que não têm modelo |
| $a$ | $(a \lor y \lor z)(a \lor \lnot y \lor z)(a \lor y \lor \lnot z)(a \lor \lnot y \lor \lnot z)$ |
| $a, b$ | $(a \lor b \lor y)(a \lor b \lor \lnot y)$ |
| $a, b, c$ | ela mesma |
| $l_1, \dots, l_k$ com $k > 3$ | $(l_1 \lor l_2 \lor y_1)(\lnot y_1 \lor l_3 \lor y_2) \cdots (\lnot y_{k-3} \lor l_{k-1} \lor l_k)$ |

**Por que as respostas são iguais.** Em uma cláusula curta, as variáveis novas tomam todas as combinações de
sinais, e por isso uma das cláusulas novas só tem os literais antigos para torná-la verdadeira, sejam quais
forem os valores das novas. Na corrente:

- Se algum $l_i$ é verdadeiro, torne verdadeiros os elos antes dele e falsos os de depois. Cada cláusula à
  esquerda de $l_i$ tem um elo verdadeiro na ponta direita, cada uma à direita tem a negação de um elo falso, e
  $l_i$ cuida da sua.
- Se nenhum $l_i$ é verdadeiro, a primeira cláusula força $y_1$, a segunda força $y_2$, e assim por diante até
  $y_{k-3}$, e a última cláusula é falsa.

Então os modelos da cláusula antiga são exatamente as partes dos modelos das novas.

### Exemplo resolvido

$(a \lor b \lor c \lor d \lor e)$ só com $d$ verdadeiro:

$$
(a \lor b \lor y_1)(\lnot y_1 \lor c \lor y_2)(\lnot y_2 \lor d \lor e)
\qquad y_1 = 1,\ y_2 = 1
$$

e só com $c$ verdadeiro, $y_1 = 1$ e $y_2 = 0$. `sat reduce 3sat examples/party.cnf` faz isso em uma fórmula
inteira: 5 variáveis e 6 cláusulas viram 10 e 11.

### Custo

Uma cláusula com $k > 3$ literais vira $k - 2$ cláusulas e $k - 3$ variáveis, e uma curta, no máximo 8
cláusulas: a fórmula nova é no máximo uma constante vezes mais longa.

Não há truque assim para dois literais. 2-SAT está em P: $(a \lor b)$ é o par de implicações
$\lnot a \to b$ e $\lnot b \to a$, e um grafo de implicações é percorrido em tempo linear.

### No código

`ToThreeSAT`, em [reduce.go](../sat-and-reductions/reduce.go). `Extend` dá a cada elo o valor "os dois literais
antes de mim são falsos", que é a primeira metade da demonstração, e `Back` esquece as variáveis novas, que é
a segunda.

## De 3-SAT para clique

### Como funciona

Uma fórmula com $m$ cláusulas vira um grafo. Há um vértice para cada literal de cada cláusula, e uma aresta
entre dois vértices quando

- eles estão em cláusulas diferentes, e
- um não é a negação do outro.

A pergunta é se o grafo tem uma clique de $m$ vértices.

**Por que as respostas são iguais.**

- Dado um modelo, escolha um literal verdadeiro em cada cláusula. Eles estão em cláusulas diferentes, e dois
  literais verdadeiros não se contradizem; logo, os seus $m$ vértices são ligados dois a dois.
- Dada uma clique de $m$ vértices, não há dois na mesma cláusula, e por isso há um em cada. Torne verdadeiros
  os seus literais. Não há dois que se contradigam, e por isso dá para fazer isso, e toda cláusula tem um
  literal verdadeiro. As outras variáveis podem ter qualquer valor.

### Exemplo resolvido

`examples/breakfast.cnf`: (chá ∨ café) ∧ (¬chá ∨ café) ∧ (¬café ∨ bolo). Ela tem dois literais por cláusula, o
que não incomoda a construção e cabe em um desenho:

```mermaid
flowchart LR
    subgraph one["cláusula 1"]
        a1[chá]
        b1[café]
    end
    subgraph two["cláusula 2"]
        a2[¬chá]
        b2[café]
    end
    subgraph three["cláusula 3"]
        b3[¬café]
        c3[bolo]
    end
    a1 --- b2
    a1 --- b3
    a1 --- c3
    b1 --- b2
    a2 --- b3
    b2 --- c3
    b1 === a2
    b1 === c3
    a2 === c3
```

Há $3 \cdot 4 = 12$ pares de vértices em cláusulas diferentes. Três deles se contradizem, o chá com o ¬chá e
os dois cafés com o ¬café, o que deixa nove arestas. O triângulo grosso é café, ¬chá, bolo: um modelo. Há
outro, o café das duas cláusulas e o bolo, que não diz nada sobre o chá.

### Custo

$3m$ vértices e menos de $9m^2 / 2$ arestas: polinomial. O que é caro é a *resposta*. Um grafo de $n$ vértices
tem $\binom{n}{k}$ conjuntos de $k$, e aqui $k$ cresce com a fórmula. Para um $k$ fixo, tentar todos os
conjuntos leva $O(n^k)$ passos, e clique está em P.

### No código

`ToClique` constrói o grafo, `Extend` e `Back` são os dois itens da demonstração, e `(*Graph).FindClique`, em
[brute.go](../sat-and-reductions/brute.go), tenta todos os conjuntos.

## De clique para cobertura de vértices

### Como funciona

Uma *cobertura de vértices* é um conjunto de vértices com pelo menos uma ponta de cada aresta. Seja
$\overline{G}$ o complemento de $G$: os mesmos vértices, e uma aresta onde $G$ não tem nenhuma. Então

$$
S \text{ é uma clique de } G
\iff
V \setminus S \text{ é uma cobertura de vértices de } \overline{G}
$$

**Por quê.** $S$ é uma clique de $G$ quando $\overline{G}$ não tem nenhuma aresta com as duas pontas em $S$.
Isso quer dizer que toda aresta de $\overline{G}$ tem uma ponta fora de $S$, e é isso que significa
$V \setminus S$ ser uma cobertura.

Então $G$ tem uma clique de $k$ vértices se e somente se $\overline{G}$ tem uma cobertura de $n - k$. Se a
cobertura encontrada é menor, há mais de $k$ vértices fora dela, e quaisquer $k$ deles servem.

### Exemplo resolvido

No grafo do café da manhã, as arestas que faltam são os três pares dentro das cláusulas e as três
contradições. A clique é café (1), ¬chá e bolo. Os outros três vértices são chá, café (2) e ¬café:

| Aresta que falta | Tocada por |
|---|---|
| chá – café (1) | chá |
| ¬chá – café (2) | café (2) |
| ¬café – bolo | ¬café |
| chá – ¬chá | chá |
| café (1) – ¬café | ¬café |
| café (2) – ¬café | os dois |

### Ida e volta

`sat chain` percorre o caminho inteiro. A fórmula ganha antes três literais por cláusula, e por isso os grafos
são maiores do que o desenho:

```text
$ sat chain examples/breakfast.cnf
  problem       instance                question                   answer  how
  ──────────────────────────────────────────────────────────────────────────────────────────
  SAT           3 variables, 3 clauses  a model?                   ✔ yes   0 decisions
  3-SAT         6 variables, 6 clauses  a model?                   ✔ yes   0 decisions
  clique        18 vertices, 120 edges  6 joined two by two?       ✔ yes   18,564 sets of 6
  vertex cover  18 vertices, 33 edges   12 that touch every edge?  ✔ yes   18,564 sets of 12

  from the cover back to a model of the first formula
  outside the cover  coffee.1 ¬x4.2 coffee.3 ¬x5.4 cake.5 ¬x6.6 of the 6 vertices, as literal.clause
  true   coffee cake
  false  tea
  ✔ the solution of each problem was turned into one of every other, and checked
```

### No código

`ToCover` toma o complemento. `Extend` e `Back` devolvem, os dois, os vértices que não estão em um conjunto.

## Vivendo com a NP-completude

"NP-completo" fala do pior caso entre todas as instâncias. Não diz que a sua instância é difícil.

- **A busca exata** muitas vezes funciona. `sat sudoku` resolve um quebra-cabeça com 729 variáveis em poucos
  centésimos de segundo, porque a propagação faz quase tudo.
- **Onde estão as instâncias difíceis.** Sorteie cláusulas de três literais sobre 100 variáveis. Até 3,5
  cláusulas por variável, toda fórmula sorteada tem um modelo, e a partir de 5 nenhuma tem; a busca é rápida
  nas duas pontas. Perto de 4,3, metade delas tem um, e a busca leva mais passos. `sat sweep` mede isso.
- **Casos especiais** podem estar em P: 2-SAT, fórmulas de Horn, uma clique de tamanho fixo, uma cobertura de
  vértices em um grafo de dois lados.
- **Desistir da melhor resposta.** Em problemas sobre o menor ou o maior, um programa pode se contentar com uma
  resposta boa. Escolha uma aresta qualquer, tome as duas pontas, jogue fora as arestas que elas tocam, e
  repita: isso é uma cobertura de vértices no máximo duas vezes maior do que a menor, porque toda cobertura
  precisa de uma ponta de cada aresta escolhida.

## Erros comuns

- Ler NP como "não polinomial". P está dentro de NP.
- Reduzir no sentido errado. Para mostrar que $B$ é difícil, parta de uma instância do problema que *se sabe*
  difícil e produza uma de $B$. Transformar $B$ em SAT mostra que $B$ não é mais difícil do que SAT, e é assim
  que se usa um resolvedor.
- Demonstrar uma direção só. Uma redução que transforma todo sim em um sim também pode transformar um não em um
  sim. A redução que sempre produz a mesma fórmula satisfazível faz isso.
- Ligar os literais da mesma cláusula no grafo da clique. Aí uma cláusula pode dar três vértices, e outra,
  nenhum.
- Uma corrente de elos sem as negações, $(a \lor b \lor y)(y \lor c \lor d)$. Com $y$ verdadeiro, as duas são
  verdadeiras e nenhum literal precisa ser.
- Contar $n$ como o valor de um número. Um número $N$ tem cerca de $\log N$ dígitos, e por isso um programa que
  dá $N$ passos leva um tempo exponencial.
- Acreditar que um resolvedor que é rápido em mil fórmulas é rápido na próxima. Tente os pombos.

## Confira você mesmo

1. Siga `examples/party.cnf` à mão com a regra *first*, e confira com `sat solve --trace --branch first`. O
   modelo depende da regra?
2. Quantos modelos tem $(a \lor b \lor c \lor d \lor e)$ sobre as suas variáveis? E as suas três cláusulas,
   sobre as delas? Por que os números são diferentes, embora as respostas sejam iguais?
3. No grafo de 3-SAT para clique, quantas arestas tem uma fórmula com $m$ cláusulas se não há dois literais que
   se contradigam?
4. Desenhe o grafo de $(a \lor b) \land (\lnot a) \land (\lnot b)$ e veja por que ele não tem uma clique de
   três.
5. Um *conjunto independente* é um conjunto de vértices sem arestas entre eles. Reduza clique a ele, e ele a
   cobertura de vértices, com uma linha cada.
6. Escreva a coloração de um triângulo com três cores como uma fórmula, com uma variável por vértice e cor.
   Confira o tamanho dela com `sat color`.
7. As reduções daqui conservam a resposta. A de SAT para 3-SAT conserva o número de modelos? Mude as cláusulas
   da corrente para que conserve.

## Referências

- SIPSER, M. Introduction to the Theory of Computation. 3. ed. Cengage Learning, 2012. A complexidade de tempo,
  a demonstração do teorema de Cook e as reduções para clique e cobertura de vértices.
- PAPADIMITRIOU, C. H. Computational Complexity. Addison-Wesley, 1994. As classes e muitas outras reduções.
- COOK, S. A. The complexity of theorem-proving procedures. *STOC '71*, 151–158, 1971. DOI
  10.1145/800157.805047. SAT é NP-completo.
- KARP, R. M. Reducibility among Combinatorial Problems. In: *Complexity of Computer Computations*, 85–103.
  Springer, 1972. DOI 10.1007/978-1-4684-2001-2_9. Vinte e um problemas que são.
- DAVIS, M.; PUTNAM, H. A Computing Procedure for Quantification Theory. *Journal of the ACM*, 7(3), 1960. DOI
  10.1145/321033.321034. As cláusulas unitárias e os literais puros.
- DAVIS, M.; LOGEMANN, G.; LOVELAND, D. A machine program for theorem-proving. *Communications of the ACM*,
  5(7), 1962. DOI 10.1145/368273.368557. A busca que tenta os dois valores.
- JEROSLOW, R. G.; WANG, J. Solving propositional satisfiability problems. *Annals of Mathematics and
  Artificial Intelligence*, 1, 1990. DOI 10.1007/BF01531077. Os pesos dos literais.
- HAKEN, A. The intractability of resolution. *Theoretical Computer Science*, 39, 1985. DOI
  10.1016/0304-3975(85)90144-6. Os pombos.
- CRAWFORD, J. M.; AUTON, L. D. Experimental results on the crossover point in random 3-SAT. *Artificial
  Intelligence*, 81(1–2), 1996. DOI 10.1016/0004-3702(95)00046-1. Onde metade das fórmulas aleatórias tem um
  modelo.
