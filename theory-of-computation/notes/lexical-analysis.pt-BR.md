[English](lexical-analysis.md) · **Português**

# Análise léxica com autômatos finitos

Um analisador léxico lê os caracteres de um programa e os agrupa em tokens: palavras-chave, nomes,
números, operadores. É a primeira passada de um compilador, e é um autômato finito posto para trabalhar:
cada tipo de token é uma expressão regular, todas juntas viram um só AFD, e um laço curto roda esse AFD de
novo e de novo sobre a entrada. Um gerador de analisadores léxicos faz a construção, de modo que quem
projeta a linguagem escreve as expressões e recebe o laço e a sua tabela de graça.

**Antes de ler:** [Autômatos finitos](finite-automata.pt-BR.md), sobretudo a construção de Thompson, a
construção de subconjuntos, a minimização e a construção do produto.
**Neste repositório:** o [gerador de analisadores léxicos](../lexer-generator/README.pt-BR.md), cujo
comando `lexgen` roda todos os exemplos abaixo, sobre o [kit de autômatos finitos](../automata/README.pt-BR.md).
Os nomes de arquivo em `examples/` são os do gerador.

## Tokens e a especificação

Um *token* é um tipo de palavra de uma linguagem, como `IDENT` ou `LE`; um *lexema* é uma ocorrência dele
na entrada, como `fib` ou `<=`; um *padrão* é a expressão regular que diz quais lexemas um token tem. Uma
especificação lista os padrões como regras, em ordem de prioridade, e marca algumas regras como *skip*:
espaços e comentários casam como qualquer token e depois são descartados.

```text
skip  SPACE   [\ \t\r\n]+
token IF      if
token IDENT   [a-z]+
token LE      <=
token LT      <
```

Duas perguntas decidem como uma entrada se divide em tokens, e o resto deste texto é como um autômato as
responde:

1. **Qual o tamanho do próximo token?** O maior possível: `iffy` é um `IDENT` só, e `<=` é um `LE`, nunca
   `LT` seguido de `=`. É a regra do *maior prefixo*, também chamada de *maximal munch*.
2. **Qual regra, quando várias casam o maior prefixo?** A escrita primeiro: `if` casa com `IF` e com
   `IDENT`, e `IF` vence porque vem antes.

## Um autômato para todas as regras

O analisador precisa de um só autômato que, depois de ler um prefixo, saiba quais regras casam com ele.
Cada regra $i$ de expressão $r_i$ ganha um AFN-ε $N_i$ pela construção de Thompson, e cada estado de
aceitação de $N_i$ ganha uma *etiqueta*, o número $i$. A união dos $N_i$, sob um novo estado inicial com
movimentos ε para cada um deles, aceita $L(r_1) \cup \dots \cup L(r_n)$ e ainda sabe, pelas etiquetas, qual
regra aceitou.

### Como funciona

```text
para cada regra i:
    N_i := Thompson(r_i); etiquete o estado de aceitação de N_i com i
N := um novo estado inicial com movimento ε para o início de cada N_i
D := construção de subconjuntos de N
    um estado S do AFD aceita quando algum estado de S aceita,
    e a sua etiqueta é min { etiqueta(q) | q ∈ S de aceitação }   # a regra escrita primeiro
M := minimização de D, partindo da partição por (aceita, etiqueta)
```

O mínimo na construção de subconjuntos é a regra de prioridade: um estado do AFD representa todos os
estados do AFN que o prefixo alcança, então, se duas regras aceitam o prefixo, os estados das duas estão no
conjunto, e o menor número vence. A minimização não pode desfazer isso: a sua primeira partição separa os
estados pela etiqueta além de pela aceitação, então dois estados que aceitam por regras diferentes nunca
são fundidos, mesmo quando aceitam as mesmas continuações.

### Exemplo resolvido

Duas regras sobre letras minúsculas, `IF` = $if$ e `IDENT` = $[a\text{-}z]^+$. Depois da construção de
subconjuntos e da minimização, o AFD tem quatro estados:

```mermaid
flowchart LR
    start(( )) --> q0((q0))
    q0 -- "a-h j-z" --> q1(((q1 IDENT)))
    q0 -- i --> q2(((q2 IDENT)))
    q2 -- f --> q3(((q3 IF)))
    q2 -- "a-e g-z" --> q1
    q3 -- "a-z" --> q1
    q1 -- "a-z" --> q1
```

- Depois de $i$, o conjunto tem o segundo estado de `IF` e o estado de aceitação de `IDENT`: só `IDENT` aceita.
- Depois de $if$, o conjunto tem os estados de aceitação das duas regras, etiquetas 0 e 1, então o estado
  fica com a etiqueta 0: `IF`.
- Depois de $iff$, ou de qualquer palavra que não seja prefixo de $if$, só resta `IDENT`.

$q_1$ e $q_2$ aceitam `IDENT`, mas $f$ leva $q_2$ a um estado de `IF` e $q_1$ a um estado de `IDENT`, então a
minimização os mantém separados. Salve as duas regras num arquivo e rode `lexgen table` nele para ver esta
tabela.

### Custo

A construção de Thompson dá no máximo dois estados por símbolo e operador de cada expressão, então o AFN-ε
tem $O(m)$ estados para especificações de tamanho total $m$. A construção de subconjuntos pode, em
princípio, construir $2^{O(m)}$ estados; especificações de linguagens de programação ficam longe disso,
porque a maioria dos prefixos pertence a uma ou duas regras. Para Tatu, a linguagem da trilha do
compilador, os números são:

| autômato | estados |
|---|---|
| AFN-ε, a união de 35 autômatos de Thompson | 177 |
| AFD pela construção de subconjuntos | 72 |
| AFD mínimo | 67 |

### No código

`Compile`, em [build.go](../lexer-generator/build.go), chama `automata.Thompson(...).SetTag(i)` para cada
regra, depois `automata.Union`, `automata.Determinize` e `automata.Minimize`; a menor etiqueta é escolhida em
`determinize` e a partição por etiqueta em `refine`, ambos no pacote automata.

## O maior prefixo e o laço de varredura

O AFD responde "qual regra casa com este prefixo?", mas o analisador também precisa escolher o prefixo. Ele
roda o AFD a partir da posição atual enquanto houver movimento, lembrando a última vez em que esteve num
estado de aceitação; quando o AFD trava, ou a entrada acaba, ele volta para essa última posição de
aceitação.

### Como funciona

```text
próximo token a partir da posição p:
    estado := q0; última_regra := nenhuma; último_fim := p
    i := p
    enquanto i < tamanho(entrada) e δ(estado, entrada[i]) existe:
        estado := δ(estado, entrada[i]); i := i + 1
        se estado aceita pela regra r: última_regra := r; último_fim := i
    se última_regra = nenhuma: informe um erro léxico em p e pule um caractere
    senão: o token é entrada[p : último_fim], da regra última_regra; o próximo começa em último_fim
```

Os caracteres entre `último_fim` e `i` foram lidos à toa: o analisador esperava um token mais longo, e ele
não veio.

### Exemplo resolvido

No planeta Zorg (`examples/zorg.lex`), `zorp` é palavra-chave, um `NAME` é $z[a\text{-}z]^+$, e a entrada é
`zorpy zo`:

```text
$ lexgen tokens --trace examples/zorg.lex --text 'zorpy zo'
  1:1  NAME   zorpy
      q0 ─z→ q5 ─o→ q8 NAME ─r→ q9 NAME ─p→ q10 ZORP ─y→ q7 NAME ─\s→ ✘
  1:6  SPACE  " "
      q0 ─\s→ q1 SPACE ─z→ ✘
  1:7  NAME   zo
      q0 ─z→ q5 ─o→ q8 NAME end of input
```

O AFD passa por `ZORP` depois de $zorp$ e não para ali: $y$ ainda tem movimento, para um estado de `NAME`, e
só o espaço não tem. O último estado de aceitação é o depois de $y$, então o token é `zorpy`.

Quando o AFD passa do último estado de aceitação, o analisador volta. Em Tatu, `/*` abre um comentário; em
`/*x` não há `*/` que o feche:

```text
$ lexgen tokens --trace examples/tatu.lex --text '/*x'
  1:1  SLASH  /
      q0 ─/→ q11 SLASH ─*→ q31 ─x→ q31 end of input
      went 2 characters past the last accepting state, and back to /
```

### Custo

Cada passo do laço é uma consulta à tabela, mas os caracteres lidos depois do último estado de aceitação
são lidos de novo pelo próximo token. Com as regras $a$ e $`a^*b`$ e a entrada $a^n$, cada token lê até o fim
da entrada esperando um $b$, e volta para um $a$ só:

$$
\sum_{k=1}^{n} k = \frac{n(n+1)}{2} \in \Theta(n^2)
$$

Especificações de linguagens de programação raramente fazem isso, porque os seus tokens se decidem cedo.
Reps mostrou como separar tokens pelo maior prefixo em tempo linear, lembrando, para cada posição e
estado, que uma tentativa que falhou dali não precisa ser feita de novo.

### No código

`(*Scanner).Next`, em [scanner.go](../lexer-generator/scanner.go), e o mesmo laço no arquivo gerado
[tatu/lexer.go](../lexer-generator/tatu/lexer.go). Com `Trace` ligado, o analisador guarda cada movimento em
`Steps`, que é o que `--trace` imprime.

## Classes de caracteres

Uma tabela com uma coluna por caractere é feita quase só de colunas repetidas: no AFD mínimo de Zorg, todo
estado trata $a$ e $q$ do mesmo jeito. Dois caracteres caem na mesma *classe* quando todo estado vai, com
eles, para o mesmo estado, ou não tem movimento com nenhum dos dois; a tabela passa a precisar de uma coluna
por classe.

### Como funciona

```text
para cada caractere a do alfabeto:
    coluna(a) := (δ(q0, a), δ(q1, a), …, δ(qk, a))       # com "nenhum" para movimento ausente
classes := as colunas distintas; classe(a) := o índice de coluna(a)
tabela[q][c] := a entrada da classe c na linha q
```

O analisador consulta primeiro a classe do caractere, num vetor para ASCII e numa lista ordenada de
intervalos para o resto, e depois a tabela.

### Exemplo resolvido

Zorg tem sete regras e 11 estados. O seu alfabeto tem 99 símbolos: os caracteres ASCII imprimíveis,
tabulação, quebra de linha, retorno de carro e *other*, o símbolo que representa todo caractere que nenhuma
regra cita. Eles caem em 10 classes:

```text
$ lexgen table examples/zorg.lex
  c0     \t \n \r \s
  c1     !-) ,-/ 2-` {-~ other
  c2     *
  c3     +
  c4     0 1
  c5     a-n q s-y
  c6     o
  c7     p
  c8     r
  c9     z
```

$o$, $p$, $r$ e $z$ têm classe própria por causa da palavra-chave `zorp`; as outras letras só continuam um
`NAME`. A tabela cai de $11 \times 99 = 1089$ células para $11 \times 10 = 110$. Para Tatu, de
$67 \times 99 = 6633$ para $67 \times 38 = 2546$.

### No código

`buildTable`, em [build.go](../lexer-generator/build.go), agrupa as colunas, e `(*Table).Class` acha a
classe de um caractere.

## Erros léxicos e regras que nunca vencem

Quando o laço termina sem passar por um estado de aceitação, nenhuma regra casa com nenhum prefixo da
entrada a partir dali. O analisador informa a posição, por linha e coluna, e se *recupera* pulando um
caractere e recomeçando; um `@` perdido custa então um erro, e não o resto do arquivo. Uma recuperação mais
esperta é possível, como pular até o próximo espaço, mas pular um caractere é o que os analisadores daqui
fazem.

Dois erros numa especificação podem ser achados antes de varrer qualquer entrada:

- **Uma regra que casa com a palavra vazia**, como `[0-9]*`. O maior prefixo aceitaria zero caracteres e
  o analisador nunca andaria; o gerador recusa essa regra.
- **Uma regra que nunca vence**: quando as regras escritas antes dela casam com toda palavra com que ela
  casa, nenhum estado do AFD tem a sua etiqueta. `IF` depois de `IDENT = [a-z]+` é o caso comum. Para dizer
  qual regra a esconde, o gerador verifica $L(r_i) \subseteq L(r_j)$ para cada regra anterior $j$,
  perguntando se o AFD de $L(r_i) \setminus L(r_j)$, feito pela construção do produto, aceita alguma palavra.

```text
$ lexgen check examples/shadowed.lex
examples/shadowed.lex:8: warning: the rule IF never wins: IDENT, on line 7, matches every word it matches; put IF first
```

## Da tabela ao código

O AFD e o laço podem ser entregues de três jeitos, e o gerador faz os três:

| forma | o que é | neste repositório |
|---|---|---|
| uma tabela lida na execução | o programa constrói ou carrega a tabela e um interpretador a roda | `lexgen.Compile` e `(*Lexer).Scanner`; `lexgen json` para outras linguagens |
| código-fonte gerado | a tabela como constantes ao lado de uma cópia do laço, compilada com o programa | `lexgen go`, como no pacote `tatu` |
| um analisador escrito à mão | um switch no próximo caractere, com o maior prefixo feito à mão | `internal/handwritten`, para comparação |

Um analisador gerado, guiado por tabela, e um escrito à mão com cuidado rodam mais ou menos na mesma
velocidade: os dois fazem poucas operações por caractere. Um motor geral de expressões regulares que tenta
cada regra em cada posição é bem mais lento, porque refaz para cada regra o que o AFD faz uma vez. O README
do gerador traz as medidas.

## Erros comuns

- **Regras na ordem errada.** Uma regra geral antes de uma específica a esconde: ponha as palavras-chave
  antes de `IDENT`. `lexgen check` avisa.
- **Parar no primeiro estado de aceitação.** Isso divide `<=` em `<` e `=`, e `iffy` em `if` e `fy`. O
  analisador precisa seguir enquanto houver movimento e depois voltar.
- **Fundir estados de regras diferentes na minimização.** Começar o refinamento só com aceitação contra
  rejeição faz dos estados de `IF` e de `IDENT` um só; a primeira partição precisa separar por regra.
- **Uma regra que casa com a palavra vazia.** `[0-9]*` no lugar de `[0-9]+` faz o analisador entrar em laço.
- **Um padrão de comentário guloso demais.** `/\*.*\*/` pega tudo do primeiro `/*` ao último `*/` do
  arquivo. O padrão de Tatu, `/\*([^*]|\*+[^*/])*\*+/`, para no primeiro `*/`.

## Teste-se

1. Por que o estado do AFD alcançado depois de $if$ aceita por `IF` e não por `IDENT`, se as duas regras
   casam? O que mudaria se `IDENT` viesse antes? Confira com `lexgen check`.
2. Escreva uma especificação com as regras $a$ e $`a^*b`$ e conte os caracteres que o analisador lê em
   $aaaa$ com `lexgen tokens --trace`. Compare com a fórmula do custo.
3. Acrescente `token ARROW ->` a Tatu. Quantas classes de caracteres a tabela ganha, e por quê? Confira com
   `lexgen stats`.
4. No café de `examples/cafe.lex`, por que `espressos` é um `WORD` só, e não um `DRINK` seguido de um
   `WORD`?
5. Por que um analisador informa um erro para `$`, mas precisaria de outra recuperação para uma string
   literal não fechada?

## Referências

- AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. *Compiladores: princípios, técnicas e ferramentas*. 2.
  ed. Pearson Addison Wesley, 2008. Capítulo 3, sobre análise léxica: tokens, o maior prefixo e geradores de
  analisadores léxicos feitos de expressões regulares e autômatos.
- MENEZES, P. B. *Linguagens formais e autômatos*. 5. ed. Bookman, 2008. Autômatos finitos e expressões
  regulares, que o gerador junta.
- THOMPSON, K. Programming Techniques: Regular expression search algorithm. *Communications of the ACM*,
  11(6), 1968. DOI 10.1145/363347.363387. A construção de expressões para autômatos.
- REPS, T. "Maximal-munch" tokenization in linear time. *ACM Transactions on Programming Languages and
  Systems*, 20(2), 1998. DOI 10.1145/276393.276394. O maior prefixo sem o pior caso quadrático.

A lista completa está nas [referências de teoria da computação](../../docs/references/theory-of-computation.md).
