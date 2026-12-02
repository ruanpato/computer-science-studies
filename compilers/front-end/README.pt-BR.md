[English](README.md) · **Português**

# Front end do compilador: analisador léxico e analisador SLR

O front end do compilador deste repositório: ele lê programas Tatu com o analisador léxico que o
[gerador de analisadores léxicos](../../theory-of-computation/lexer-generator/README.pt-BR.md) escreveu, e os
analisa de baixo para cima com uma tabela SLR(1), produzindo uma árvore sintática e uma árvore sintática
abstrata. A tabela vem de qualquer arquivo de gramática: o comando `slr` imprime os conjuntos FIRST e
FOLLOW, os conjuntos de itens LR(0), a tabela e os conflitos, de modo que as construções dos livros podem
ser acompanhadas em gramáticas pequenas e depois vistas em funcionamento numa gramática de verdade.

| | |
|---|---|
| Área | [Compiladores](../README.pt-BR.md) |
| Linguagem e ferramentas | Go 1.27, só a biblioteca padrão; o analisador léxico de Tatu, de `theory-of-computation/lexer-generator` |
| Roda em | `go` |

O trabalho é em Go, como o kit de autômatos e o gerador de analisadores léxicos, para importar como pacote
o analisador léxico gerado de Tatu e ser importado, por sua vez, pelas próximas etapas do compilador.

## O que pede

A primeira etapa de um compilador para uma linguagem pequena: o analisador léxico vem do gerador construído
antes, e um analisador sintático ascendente é construído a partir da gramática da linguagem, pelo método
SLR.

- Escrever a gramática da linguagem num arquivo de texto.
- Calcular FIRST e FOLLOW.
- Construir a coleção canônica de conjuntos de itens LR(0) com closure e goto, e imprimi-la.
- Construir as tabelas de ação e de goto do SLR e relatar cada conflito empilha/reduz e reduz/reduz com os
  itens que o causam.
- Analisar com a tabela, tirando os tokens do analisador léxico gerado, e construir uma árvore sintática.
- Relatar erros de sintaxe com a linha, a coluna e os tokens que eram esperados.
- Mostrar uma execução completa: a gramática, os conjuntos de itens, a tabela e a análise de um programa
  curto.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run compilers/front-end test     # gofmt, go vet e todos os testes
./run compilers/front-end demo     # um roteiro por todos os comandos, sem entrada
./run compilers/front-end run check examples/tatu.grammar                          # a gramática de Tatu é SLR(1)
./run compilers/front-end run parse examples/tatu.grammar examples/burrows.tatu    # um programa, como árvore
./run compilers/front-end shell    # um shell na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativamente

O módulo precisa do gerador de analisadores léxicos ao lado, como neste repositório: o seu `go.mod` aponta
para `../../theory-of-computation/lexer-generator`.

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | Go 1.27 ou mais novo | `cd compilers/front-end && go test ./... && go run ./cmd/slr demo` |
| macOS | Go 1.27 ou mais novo (`brew install go`) | `cd compilers/front-end && go test ./... && go run ./cmd/slr demo` |
| Windows | Go 1.27 ou mais novo (`winget install GoLang.Go`) | `cd compilers\front-end; go test ./...; go run ./cmd/slr demo` |

### Comandos

```text
check GRAMMAR          build the SLR(1) table and explain its conflicts (exit status 1 if any)
grammar GRAMMAR        the numbered productions, the terminals and the non-terminals
sets GRAMMAR           which non-terminals derive ε, and FIRST and FOLLOW of each
items GRAMMAR          the canonical collection of LR(0) item sets, with goto (--lr1: LR(1) items)
table GRAMMAR          the action and goto table; conflicts in red
compare GRAMMAR        states, conflicts and cells of the LR(0), SLR(1), LALR(1) and LR(1) tables
dot GRAMMAR            the LR(0) automaton for Graphviz
parse GRAMMAR FILE...  the abstract syntax tree (--cst: the parse tree; --positions; --trace)
--method M             for check, table and parse: slr (the default), lalr, lr1 or lr0
```

Os erros saem com status 1 (uma entrada rejeitada, ou conflitos no `check`) ou 2 (uma linha de comando ou
uma gramática errada) e dizem o que fazer em seguida. As cores se desligam com `--no-color` ou com a
variável `NO_COLOR`.

## O arquivo de gramática

```text
# The arithmetic of the armadillo: sums and products of ids, with parentheses.
E -> E "+" T    @Add
   | T
T -> T "*" F    @Mul
   | F
F -> "(" E ")"
   | id
```

- Um símbolo à esquerda de uma regra é um não terminal; todo outro símbolo é um terminal. Um terminal entre
  aspas é um literal; um sem aspas é um tipo de token do analisador léxico, como `IDENT`, ou uma palavra,
  como `id`.
- `|` separa alternativas, na mesma linha ou no começo da seguinte; `ε` (ou `%empty`) é a alternativa vazia;
  `#` começa um comentário.
- `@Nome` dá nome ao nó que a produção constrói na árvore sintática abstrata.
- `%start nome` escolhe o símbolo inicial (por padrão, o lado esquerdo da primeira regra); `%list a b` marca
  não terminais cujos nós são encaixados no pai; `%lexer tatu` lê a entrada com o analisador léxico de Tatu.
  Sem `%lexer`, a entrada é lida como os terminais que a gramática nomeia, separados por espaços onde
  ficariam grudados.

Os erros são relatados com a linha e a coluna, como em `bad.grammar:1:15: error: an empty alternative;
write ε (or %empty) to mean the empty string`. Um não terminal que não deriva nenhuma cadeia de terminais é
um erro; um que o símbolo inicial nunca alcança é um aviso.

O [kit de gramáticas livres de contexto](../../theory-of-computation/context-free-grammars/README.pt-BR.md) lê os
mesmos arquivos: remove a recursão à esquerda, converte para a forma normal de Chomsky e procura palavras
ambíguas.

## A gramática de Tatu

[examples/tatu.grammar](examples/tatu.grammar) é a gramática de Tatu, a linguagem da trilha do compilador;
os seus tokens são os de [tatu.lex](../../theory-of-computation/lexer-generator/examples/tatu.lex). Um
programa é uma lista de funções e variáveis globais, cada global com o seu valor inicial. Os comandos são
declarações locais, com ou sem valor, atribuições, chamadas, `if` com `else` e `else if`, `while`, `return`
e blocos; os corpos de `if`, `else` e `while` são sempre blocos, então um `else` nunca fica pendente. Só
chamadas e atribuições são comandos: `burrows + 1;` é um erro de sintaxe. As expressões têm sete níveis, de
`||`, `&&`, `==` e `!=`, as comparações, `+` e `-`, `*`, `/` e `%`, até os unários `!` e `-`; os operadores
binários agrupam à esquerda, e as comparações não se encadeiam. A gramática tem 60 produções (com a
aumentada), 33 terminais e 21 não terminais; o seu autômato LR(0) tem 111 estados, e a sua tabela SLR(1)
não tem conflitos.

```text
// The armadillo's first burrow: two rooms, and three more on each of four levels.
int main() {
    int rooms = 2 + 3 * 4;
    return rooms;
}
```

## Usando o analisador em outro trabalho

O pacote [tatu](tatu/) analisa um programa numa chamada; a [análise semântica](../semantic-analysis/README.pt-BR.md) se
apoia nele. Outro módulo Go do repositório o importa com duas linhas `replace` no seu `go.mod`, e
`go mod tidy` acrescenta o resto:

```text
replace github.com/ruanpato/computer-science-studies/compilers/front-end => ../front-end
replace github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator => ../../theory-of-computation/lexer-generator
```

```go
r, err := tatu.Parse(src) // a tatu.LexicalErrors or a *parser.SyntaxError, with line and column
if err != nil {
	return err
}
// r.Tree is the parse tree: each inner node has Prod, the index of its production in
// r.Grammar.Productions, and one child per symbol of its right side, which is what a translation
// scheme attaches its semantic rules to.
// r.AST is the abstract tree: Program, Function, Global, Param, Block, Local, Assign, If, While,
// Return, Call and the operators Or ... Neg, with IDENT, NUMBER, TRUE, FALSE, INT, BOOL and VOID
// tokens at the leaves. Each node has the position of its operator, keyword or name.
fmt.Print(parser.DrawAST(r.AST, parser.ASTLabel))
```

`r.Tree` é a árvore sintática: cada nó interno tem `Prod`, o índice da sua produção, e um filho por símbolo
do lado direito, que é onde um esquema de tradução prende as suas regras semânticas. `r.AST` é a árvore
abstrata, com a posição do operador, da palavra-chave ou do nome de cada nó. Os pacotes
[grammar](grammar/), [lr](lr/) e [parser](parser/) servem para qualquer gramática.

## Uma execução completa

A gramática de somas e produtos dos livros, do arquivo à árvore.

```text
$ slr grammar examples/expr.grammar
examples/expr.grammar: 7 productions, 6 terminals, 4 non-terminals

    0  E' → E
    1  E → E "+" T    @Add
    2  E → T
    3  T → T "*" F    @Mul
    4  T → F
    5  F → "(" E ")"
    6  F → id

  terminals      "+" "*" "(" ")" id $
  non-terminals  E' E T F

$ slr sets examples/expr.grammar
  non-terminal  nullable  FIRST        FOLLOW
  ─────────────────────────────────────────────────────────
  E             no        { "(", id }  { "+", ")", $ }
  T             no        { "(", id }  { "+", "*", ")", $ }
  F             no        { "(", id }  { "+", "*", ")", $ }

$ slr items examples/expr.grammar
I0
  E' → · E
  E → · E "+" T
  E → · T
  T → · T "*" F
  T → · F
  F → · "(" E ")"
  F → · id
  goto: E → I1, T → I2, F → I3, "(" → I4, id → I5

I1
  E' → E ·
  E → E · "+" T
  goto: "+" → I6

I2
  E → T ·
  T → T · "*" F
  goto: "*" → I7

I3
  T → F ·

I4
  F → "(" · E ")"
  E → · E "+" T
  E → · T
  T → · T "*" F
  T → · F
  F → · "(" E ")"
  F → · id
  goto: E → I8, T → I2, F → I3, "(" → I4, id → I5

I5
  F → id ·

I6
  E → E "+" · T
  T → · T "*" F
  T → · F
  F → · "(" E ")"
  F → · id
  goto: T → I9, F → I3, "(" → I4, id → I5

I7
  T → T "*" · F
  F → · "(" E ")"
  F → · id
  goto: F → I10, "(" → I4, id → I5

I8
  F → "(" E · ")"
  E → E · "+" T
  goto: ")" → I11, "+" → I6

I9
  E → E "+" T ·
  T → T · "*" F
  goto: "*" → I7

I10
  T → T "*" F ·

I11
  F → "(" E ")" ·

12 states, 34 items, 16 of them in kernels

$ slr table examples/expr.grammar
SLR(1) table: action on the left, goto on the right; sN shifts and goes to state N, rN reduces by production N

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

12 states, 36 action cells and 9 goto cells filled, 0 conflicts

$ slr parse --trace examples/expr.grammar --text 'id * ( id + id )'
  step  stack                       input               action
  ────────────────────────────────────────────────────────────────────────────────
  1     0                           id * ( id + id ) $  shift id, go to 5
  2     0 id 5                      * ( id + id ) $     reduce by 6: F → id
  3     0 F 3                       * ( id + id ) $     reduce by 4: T → F
  4     0 T 2                       * ( id + id ) $     shift *, go to 7
  5     0 T 2 * 7                   ( id + id ) $       shift (, go to 4
  6     0 T 2 * 7 ( 4               id + id ) $         shift id, go to 5
  7     0 T 2 * 7 ( 4 id 5          + id ) $            reduce by 6: F → id
  8     0 T 2 * 7 ( 4 F 3           + id ) $            reduce by 4: T → F
  9     0 T 2 * 7 ( 4 T 2           + id ) $            reduce by 2: E → T
  10    0 T 2 * 7 ( 4 E 8           + id ) $            shift +, go to 6
  11    0 T 2 * 7 ( 4 E 8 + 6       id ) $              shift id, go to 5
  12    0 T 2 * 7 ( 4 E 8 + 6 id 5  ) $                 reduce by 6: F → id
  13    0 T 2 * 7 ( 4 E 8 + 6 F 3   ) $                 reduce by 4: T → F
  14    0 T 2 * 7 ( 4 E 8 + 6 T 9   ) $                 reduce by 1: E → E "+" T
  15    0 T 2 * 7 ( 4 E 8           ) $                 shift ), go to 11
  16    0 T 2 * 7 ( 4 E 8 ) 11      $                   reduce by 5: F → "(" E ")"
  17    0 T 2 * 7 F 10              $                   reduce by 3: T → T "*" F
  18    0 T 2                       $                   reduce by 2: E → T
  19    0 E 1                       $                   accept

Mul
├── id
└── Add
    ├── id
    └── id
```

Depois Tatu: a gramática, um programa e um erro.

```text
$ slr check examples/tatu.grammar
✔ examples/tatu.grammar: 60 productions, 33 terminals, 21 non-terminals; LR(0) automaton of 111 states; SLR(1) table with no conflicts

$ slr parse --positions examples/tatu.grammar examples/first-burrow.tatu
Program  2:1
└── Function  2:5
    ├── INT int  2:1
    ├── IDENT main  2:5
    └── Block  2:12
        ├── Local  3:9
        │   ├── INT int  3:5
        │   ├── IDENT rooms  3:9
        │   └── Add  3:19
        │       ├── NUMBER 2  3:17
        │       └── Mul  3:23
        │           ├── NUMBER 3  3:21
        │           └── NUMBER 4  3:25
        └── Return  4:5
            └── IDENT rooms  4:12

$ slr parse examples/tatu.grammar --text 'bool cozy = 1 < 2 < 3;'
text:1:19: syntax error: unexpected "<"; expected ";", "||", "&&", "==", "!=", "+", "-", "*", "/" or "%"
  bool cozy = 1 < 2 < 3;
                    ^
```

`slr items examples/tatu.grammar` e `slr table examples/tatu.grammar` imprimem os 111 estados e a tabela
inteira de Tatu.

## Conceitos

- **FIRST e FOLLOW.** Os terminais que podem começar o que um símbolo deriva, e os que podem vir depois de
  um não terminal; os dois são pontos fixos de equações sobre as produções, calculados iterando até nada
  mudar.
- **Itens LR(0) e a coleção canônica.** Um item é uma produção com um ponto; o closure acrescenta as
  produções do não terminal depois de um ponto, o goto move o ponto. Os conjuntos de itens são os estados de
  um AFD que reconhece as pilhas que uma análise correta pode ter.
- **A tabela SLR(1).** Empilha nos gotos sobre terminais, reduz por $A \to \alpha$ nos terminais de
  $\mathrm{FOLLOW}(A)$, aceita em $`\$`$. A análise leva tempo linear no número de tokens.
- **Conflitos.** Duas ações numa célula: um conflito empilha/reduz ou reduz/reduz. Alguns vêm de
  ambiguidade (o else pendente), outros de o FOLLOW ser grosso demais, o que os lookaheads do LALR(1) e do
  LR(1) canônico corrigem.

A explicação completa está em [Análise sintática ascendente: itens LR(0) e tabelas SLR](../notes/bottom-up-parsing.pt-BR.md).

## Testes

- **Conjuntos à mão** ([grammar/grammar_test.go](grammar/grammar_test.go)): FIRST, FOLLOW e anuláveis das
  expressões sem recursão à esquerda; a numeração de símbolos e produções; cada erro num arquivo de
  gramática, com a linha, a coluna e a mensagem.
- **Conjuntos de itens e tabelas à mão** ([lr/lr_test.go](lr/lr_test.go)): os doze núcleos e dois fechos da
  gramática de expressões, os seus gotos, a sua tabela SLR(1) célula a célula e os seus dois conflitos
  LR(0); o else pendente; a gramática dos ponteiros, SLR(1) contra LALR(1); os 10 estados LR(1) e 7 LALR(1)
  de $`S \to C\,C`$, $`C \to c\,C \mid d`$; um conflito reduz/reduz; a saída para o Graphviz.
- **Analisador** ([parser/parser_test.go](parser/parser_test.go)): os movimentos em `id * id + id` como os
  livros os listam, a árvore sintática e a abstrata, os tokens esperados dos erros de sintaxe. Duas
  propriedades: 300 sentenças aleatórias derivadas da gramática voltam aos mesmos tokens, e toda entrada com
  um token a menos é aceita ou rejeitada com uma posição.
- **Tatu** ([tatu/tatu_test.go](tatu/tatu_test.go)): árvores abstratas esperadas, com posições, dos
  programas válidos de [tatu/testdata/valid](tatu/testdata/valid/) e dos exemplos; mensagens esperadas de
  onze programas inválidos de [tatu/testdata/invalid](tatu/testdata/invalid/); os programas do gerador de
  analisadores léxicos. Um teste de comparação escreve 500 expressões aleatórias com o mínimo de parênteses
  e confere que elas voltam às árvores de onde vieram, o que cobre todos os níveis de precedência e o
  agrupamento.
- **Comando** ([internal/cli/cli_test.go](internal/cli/cli_test.go)): cores e `NO_COLOR`, as mensagens e o
  status de saída dos erros, o acento circunflexo sob um erro de gramática, vários arquivos de uma vez, e os
  outros métodos. `TestDemo` roda a demonstração, que é a execução de ponta a ponta: cada passo falha quando
  a sua saída não é a que ele descreve.

```sh
./run compilers/front-end test
```

Quando uma mudança nas árvores ou nas mensagens é intencional, `go test ./tatu -update` escreve de novo os
arquivos esperados, e `git diff` mostra o que mudou.

## Limitações

- O analisador para no primeiro erro de sintaxe: não há recuperação, então um programa com três erros
  mostra um. Os erros léxicos são todos relatados, e então o analisador sintático não roda.
- Os conflitos são resolvidos só pelas regras padrão (empilhar antes de reduzir, a produção escrita
  primeiro); não há declarações de precedência como `%left`, então uma gramática de expressões dá a cada
  nível de precedência o seu próprio não terminal, como a de Tatu.
- A tabela LALR(1) é construída juntando os estados LR(1) canônicos, o que custa o tempo e a memória da
  coleção LR(1); o método de DeRemer e Pennello, que evita isso, não está implementado.
- A análise confere só a sintaxe: `void burrows = true;` e a chamada de uma função que não existe são
  aceitas, e ficam para a análise semântica.
- Tatu não tem strings, vetores nem laços `for`, e as suas comparações não se encadeiam.
- Sem `%lexer`, o analisador de palavras pega o nome de terminal mais longo em cada lugar, então `idx` é
  `id` e depois um erro: escreva os terminais separados.
- Uma `%list` é encaixada em qualquer pai que construa um nó, então uma lista que chega a outra lista do
  mesmo tipo por uma produção sem rótulo é achatada dentro dela; dê rótulo a essas produções.

## Além do trabalho

- **LALR(1) e LR(1) canônico.** `slr compare` constrói as quatro tabelas de uma gramática e conta estados,
  conflitos e células; `--method lalr|lr1|lr0` confere, imprime e analisa com qualquer uma delas, e
  `items --lr1` imprime a coleção LR(1) com os seus lookaheads. Para Tatu:

  | método | estados | empilha/reduz | reduz/reduz | células de ação |
  |---|---|---|---|---|
  | LR(0) | 111 | 36 | 0 | 2173 |
  | SLR(1) | 111 | 0 | 0 | 786 |
  | LALR(1) | 111 | 0 | 0 | 786 |
  | LR(1) | 306 | 0 | 0 | 2475 |

- **Tokens esperados exatos.** Os tokens esperados são calculados repetindo, para cada terminal, as
  reduções que a tabela faz a partir da pilha como estava quando o token foi lido, então as reduções
  antecipadas do SLR não encolhem nem incham a lista: experimente
  `slr parse examples/expr.grammar --text 'id id'`.
- **Um traço da pilha.** `parse --trace` mostra os estados e símbolos na pilha, a entrada que falta e a
  ação de cada movimento.
- **A árvore sintática abstrata.** Rótulos e listas na gramática transformam a árvore sintática numa
  árvore com um nó por construção, cada um com a posição do seu operador, palavra-chave ou nome.
- **Graphviz.** `slr dot examples/expr.grammar | dot -Tsvg > expr.svg` desenha o autômato LR(0), com o
  núcleo de cada estado acima de uma linha e os estados que reduzem em caixas duplas.
- **Uma demonstração.** `./run compilers/front-end demo` roda dezenove passos, da gramática dos livros aos
  conflitos e a Tatu, sem entrada.

## Referências

- AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. Compiladores: princípios, técnicas e ferramentas. 2. ed.
  Pearson Addison Wesley, 2008. Veja as [referências de compiladores](../../docs/references/compilers.md).
- KNUTH, D. E. On the translation of languages from left to right. Information and Control, 8(6), 1965.
- DEREMER, F. L. Simple LR(k) grammars. Communications of the ACM, 14(7), 1971.
- DEREMER, F.; PENNELLO, T. Efficient Computation of LALR(1) Look-Ahead Sets. ACM TOPLAS, 4(4), 1982.
