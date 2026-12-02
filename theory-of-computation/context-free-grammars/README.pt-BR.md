[English](README.md) · **Português**

# Kit de gramáticas livres de contexto

Um pacote Go e uma ferramenta de linha de comando, `cfg`, para gramáticas livres de contexto e autômatos com
pilha. Ela remove a recursão à esquerda, converte uma gramática para a forma normal de Chomsky, decide se
uma gramática gera uma palavra com o algoritmo de Cocke, Younger e Kasami (CYK), mostrando a tabela e uma
árvore de derivação, e roda autômatos com pilha que aceitam por estado final ou por pilha vazia. Cada
transformação pode imprimir os seus passos, para ser acompanhada em uma gramática pequena.

| | |
|---|---|
| Área | [Teoria da computação](../README.pt-BR.md) |
| Linguagem e ferramentas | Go 1.27, só a biblioteca padrão; o leitor de gramáticas de `compilers/front-end`; `gofmt`, `go vet`, `go test` |
| Roda em | `go` |

O trabalho é em Go, como o [kit de autômatos finitos](../automata/README.pt-BR.md) que vem antes dele na
área. Isso também permite importar o pacote que lê gramáticas no
[front end do compilador](../../compilers/front-end/README.pt-BR.md), de modo que os dois trabalhos dividem
um formato de arquivo.

## O que pede

Construir ferramentas que tomam uma gramática livre de contexto de um arquivo de texto e trabalham nela, e
um simulador dos autômatos que reconhecem as mesmas linguagens.

- um formato de texto para gramáticas, carregado em um tipo do programa;
- a remoção da recursão à esquerda, direta e indireta;
- a conversão para a forma normal de Chomsky, com as suas etapas: produções ε, produções unitárias e lados
  direitos longos ou que misturam terminais e não terminais;
- o algoritmo CYK de pertinência, que imprime a tabela e uma árvore de derivação de uma palavra aceita;
- um simulador de autômatos com pilha que aceitam por estado final e por pilha vazia;
- gramáticas e autômatos de exemplo para parênteses balanceados, palíndromos e expressões aritméticas;
- uma explicação de cada transformação com um caso resolvido.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run theory-of-computation/context-free-grammars test                                          # gofmt, go vet e todos os testes
./run theory-of-computation/context-free-grammars demo                                          # o passeio roteirizado, sem entrada
./run theory-of-computation/context-free-grammars run help                                      # os comandos do cfg
./run theory-of-computation/context-free-grammars run unleft --trace examples/gossip.grammar    # remove a recursão à esquerda, passo a passo
./run theory-of-computation/context-free-grammars run cyk examples/arithmetic.grammar 'x+x*x'   # a tabela do CYK e uma árvore
./run theory-of-computation/context-free-grammars run run --trace examples/palindromes.pda arara
./run theory-of-computation/context-free-grammars shell                                         # um shell na imagem go
```

Depois de `run`, a primeira palavra é o comando do `cfg`; os caminhos são relativos a esta pasta. No Windows
PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativamente

O módulo precisa de outros três deste repositório ao lado dele, como estão aqui: o seu `go.mod` aponta para
`../../compilers/front-end`, `../lexer-generator` e `../automata`. Com Go 1.27 ou mais novo, desta pasta:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | Go de [go.dev/dl](https://go.dev/dl/) ou do gerenciador de pacotes | `go test ./...`, `go run ./cmd/cfg demo`, `go build -o build/cfg ./cmd/cfg` |
| macOS | Go de go.dev/dl ou do Homebrew (`brew install go`) | os comandos do Linux |
| Windows | Go de go.dev/dl ou `winget install GoLang.Go` | `go test ./...`, `go run ./cmd/cfg demo`, `go build -o build\cfg.exe ./cmd/cfg` |

Os comandos foram conferidos dentro do contêiner, e não nativamente em nenhum sistema. O `dot -Tsvg`, para
desenhar a saída de `cfg dot` e de `cfg tree --dot`, vem do [Graphviz](https://graphviz.org/), que o
contêiner não tem.

### Comandos

```text
info FILE               símbolos, ε, recursão à esquerda, forma normal; ou os estados e movimentos de um autômato
words FILE              todas as palavras de até 6 terminais (--max N muda o tamanho)
ambiguous GRAMMAR       procura uma palavra com duas árvores de derivação, até 7 terminais (--max N)
equiv FILE FILE         procura uma palavra que só um dos dois tem, até 7 terminais (--max N)
unleft GRAMMAR          remove a recursão à esquerda, direta, indireta e escondida (--trace)
cnf GRAMMAR             forma normal de Chomsky (--trace)
cyk GRAMMAR WORD...     a tabela do CYK e uma árvore na forma normal (--brief: só o veredito)
tree GRAMMAR WORD...    a árvore de derivação na gramática como foi escrita (--derivation, --dot)
run AUTOMATON WORD...   aceita ou rejeita (--trace, --by final-state|empty-stack, --limit N)
topda GRAMMAR           um autômato de um estado que aceita a linguagem por pilha vazia
togrammar AUTOMATON     uma gramática para a linguagem, pela construção das triplas
toempty, tofinal, dot   para um autômato: o outro jeito de aceitar, e um desenho para o Graphviz
```

Um arquivo cujo nome termina em `.pda` é um autômato; qualquer outro é uma gramática. O que o `cfg` imprime
para uma gramática ou um autômato é um arquivo que ele lê de novo, com os passos ou sem eles. `cyk`, `tree`
e `run` saem com status 1 quando rejeitam uma palavra; um erro na linha de comando ou em um arquivo sai com
status 2 e diz o que escrever no lugar. As cores se desligam com `--no-color` ou com a variável `NO_COLOR`.

### Exemplo

O `cyk` em uma soma e um produto. Cada célula guarda os símbolos que derivam uma parte da palavra: a coluna
diz onde a parte começa, e a linha, o seu tamanho.

```text
$ cfg cyk examples/arithmetic.grammar 'x+x*x'
  x+x*x  ✔ accepted

  length  x         +    x         *    x
  ──────────────────────────────────────────────
  1       E0 E T F  [+]  E0 E T F  [*]  E0 E T F
  2       ·         E.1  ·         T.1
  3       E0 E      ·    E0 E T
  4       ·         E.1
  5       E0 E

  The cell of the whole word has the start symbol, E0.

  E0
  ├── E
  │   └── x
  └── E.1
      ├── [+]
      │   └── "+"
      └── T
          ├── T
          │   └── x
          └── T.1
              ├── [*]
              │   └── "*"
              └── F
                  └── x
```

As araras do Parque das Capivaras só dizem palíndromos sobre `a` e `r`. O autômato delas guarda a primeira
metade de uma palavra na pilha e adivinha onde está o meio:

```text
$ cfg run --trace examples/palindromes.pda arara araa
  arara  ✔ accepted  in 6 moves
      state   still to read  stack  move
      ────────────────────────────────────────────────────
      first   arara          Z
      first   rara           A Z    first a Z -> first A Z
      first   ara            R A Z  first r A -> first R A
      second  ra             R A Z  first a R -> second R
      second  a              A Z    second r R -> second ε
      second  ε              Z      second a A -> second ε
      done    ε              Z      second ε Z -> done Z
  araa   ✘ rejected  after 19 configurations; read at most 4 of 4 terminals
```

`./run theory-of-computation/context-free-grammars demo` faz um passeio de dezoito passos por todos os
comandos.

## Os arquivos

### Gramáticas

O formato é o do
[front end do compilador](../../compilers/front-end/README.pt-BR.md#o-arquivo-de-gramática), lido pelo mesmo
código:

```text
# The tunnels of the armadillo: ( digs one, ) fills it in, and none stays open. Each word has one tree.
S -> "(" S ")" S
   | ε
```

Um símbolo com uma regra é um não terminal, e qualquer outro é um terminal, entre aspas ou pelo nome. Assim,
o `cfg` lê as gramáticas do compilador, a de Tatu inclusive, e o `slr` lê o que o `cfg` escreve. Duas coisas
do formato são da árvore sintática do compilador, e não da linguagem: os rótulos, como `@Add`, e `%list`. O
`cfg` os lê e não os escreve de volta. Uma gramática com `%lexer tatu` lê as suas palavras com o analisador
léxico de Tatu:

```text
$ cfg cyk --brief ../../compilers/front-end/examples/tatu.grammar --file ../../compilers/front-end/examples/burrows.tatu
  INT IDENT = NUMBER ; BOOL IDENT = TRUE ; INT IDENT … (202 terminals)  ✔ accepted
```

Uma palavra na linha de comando se escreve com os seus terminais, com espaços ou sem: `'x+x*x'`,
`'big espresso and foam'`. Em cada lugar vence o terminal mais longo. `''` é a palavra vazia.

### Autômatos com pilha

O formato segue o do [kit de autômatos finitos](../automata/README.pt-BR.md), com uma pilha:

```text
# The armadillo counts open tunnels on the stack: one O each.
mode    empty-stack      # ou final-state, com uma linha como: accept done
states  dig              # opcional: a ordem dos estados
start   dig
bottom  Z                # o que está na pilha no início
dig ( Z -> dig O Z       # estado, entrada, topo da pilha -> estado, o que entra no lugar do topo
dig ( O -> dig O O       # o primeiro símbolo depois do estado fica no topo
dig ) O -> dig ε         # nada volta
dig ε Z -> dig ε         # um movimento ε não lê nada
```

Cada movimento tira exatamente um símbolo da pilha.

| Arquivo | O que é |
|---|---|
| [arithmetic.grammar](examples/arithmetic.grammar) | somas e produtos de `x` com precedência; duas regras recursivas à esquerda |
| [arithmetic-ambiguous.grammar](examples/arithmetic-ambiguous.grammar) | as mesmas palavras com uma regra, e muitas árvores para cada uma |
| [arithmetic.pda](examples/arithmetic.pda) | as mesmas palavras de novo, por um autômato determinístico |
| [balanced.grammar](examples/balanced.grammar), [balanced.pda](examples/balanced.pda) | parênteses balanceados, os túneis de um tatu |
| [balanced-ambiguous.grammar](examples/balanced-ambiguous.grammar) | os mesmos túneis com infinitas árvores para cada palavra |
| [palindromes.grammar](examples/palindromes.grammar), [palindromes.pda](examples/palindromes.pda) | o que as araras dizem; o autômato precisa adivinhar o meio |
| [gossip.grammar](examples/gossip.grammar) | recursão indireta à esquerda, na fila do café |
| [orders.grammar](examples/orders.grammar) | um pedido no Café Quântico, com ε, uma produção unitária e lados direitos longos |

## Conceitos

### Recursão à esquerda

Um não terminal que deriva uma cadeia que começa com ele mesmo põe um analisador descendente em um laço sem
fim. O caso direto se vira do avesso:

$$
A \to A\alpha \mid \beta \qquad\leadsto\qquad A \to \beta A' \qquad A' \to \alpha A' \mid \varepsilon
$$

Os dois dizem: um $\beta$, e depois um número qualquer de $\alpha$. Nas expressões aritméticas, `cfg unleft`
dá

```text
E  -> E "+" T            E  -> T E'
   | T                   E' -> "+" T E' | ε
T  -> T "*" F     ⇝      T  -> F T'
   | F                   T' -> "*" F T' | ε
F  -> "(" E ")" | x      F  -> "(" E ")" | x
```

A recursão indireta passa por outros símbolos: um boato (*rumour*) começa com uma história (*tale*), e uma
história, com um boato. Os símbolos ganham uma ordem, e cada um recebe as alternativas dos anteriores nos
lugares em que começa com eles. O que sobra é direto:

```text
rumour -> tale "allegedly" | "psst"
tale   -> rumour "says" "who" | tale "and" | "apparently"

# tale → rumour … recebe as alternativas de rumour
tale   -> tale "allegedly" "says" "who" | "psst" "says" "who" | tale "and" | "apparently"

# e se vira do avesso
tale   -> "psst" "says" "who" tale' | "apparently" tale'
tale'  -> "allegedly" "says" "who" tale' | "and" tale' | ε
```

Um símbolo anulável pode esconder a recursão: em $A \to B A x$ com $B \to b \mid \varepsilon$, $A$ fica mais
à esquerda quando $B$ deriva $\varepsilon$. Por isso, as produções ε saem primeiro quando a gramática é
recursiva à esquerda e tem alguma, e os ciclos de produções unitárias também. Uma gramática sem recursão à
esquerda fica como está.

### Forma normal de Chomsky

Toda produção vira $A \to BC$ ou $A \to a$. As etapas de `cfg cnf --trace examples/orders.grammar`, em que o
tamanho de um café é opcional:

| Etapa | O que faz | No exemplo |
|---|---|---|
| START | um símbolo inicial novo, se o antigo está em um lado direito | nada: `order` não está em nenhum |
| TERM | cada terminal `a` de um lado direito mais longo vira `[a]` | `extras -> extras "and" extra` vira `extras -> extras [and] extra`, com `[and] -> "and"` |
| BIN | os lados direitos viram cadeias de dois símbolos | `order -> size drink extras` vira `order -> size order.1` e `order.1 -> drink extras` |
| DEL | cada produção ganha cópias sem os seus símbolos anuláveis, e ε sai | `size` é anulável: `order -> order.1` é nova, e `size -> ε` sai |
| UNIT | cada $A \to B$ vira as alternativas de $B$ | `drink -> tea` vira `drink -> "mate"` |

Os símbolos que não derivam nenhuma palavra ou que nada alcança saem no começo e sempre que uma etapa deixa
algum. BIN vem antes de DEL porque um lado direito de $k$ símbolos anuláveis tem $2^k$ versões sem eles, e
um de dois símbolos tem quatro no máximo.

**A palavra vazia** pede cuidado. Quando ela está na linguagem, o símbolo inicial mantém
$S \to \varepsilon$; é por isso que o símbolo inicial não pode estar em nenhum lado direito, ou
$\varepsilon$ voltaria ao meio de uma palavra. `cfg cnf examples/palindromes.grammar` mostra isso: o símbolo
inicial novo, `P0`, tem ε, e `P` não.

### CYK

Na forma normal, um símbolo só deriva uma palavra de dois terminais ou mais por algum $A \to BC$, e uma
tabela das partes da palavra, da mais curta à palavra inteira, decide a pertinência:

```math
T[i, \ell] = \{ A \mid A \to BC,\; B \in T[i, s],\; C \in T[i+s, \ell-s],\; 1 \leq s < \ell \}
```

Ele leva tempo $O(n^3 \cdot |G|)$ para uma palavra de $n$ terminais. Cada célula lembra a primeira produção
e o primeiro corte achados para cada símbolo, de onde se lê a árvore. No exemplo acima, `x+x` é um `E` e não
um `T`, e `*x` não pode vir depois dele como um fator: é a precedência da gramática em ação.

### Autômatos com pilha

Um autômato com pilha é um autômato finito que também pode ver e trocar o topo de uma pilha. Ele aceita por
*estado final* ou por *pilha vazia*, sempre depois da palavra inteira. O simulador visita as configurações
(estado, o que falta ler, pilha) em largura, cada uma uma vez, e por isso acha uma computação de aceitação
mais curta quando há uma. Quando não há, uma pilha que cresce em movimentos ε pode tornar a busca sem fim.
Ela então para em um limite, e o `cfg` transforma o autômato em uma gramática e deixa o CYK responder.

```mermaid
flowchart LR
    G[gramática] -- unleft --> L[sem recursão à esquerda]
    G -- cnf --> C[forma normal de Chomsky]
    C -- cyk --> T[tabela e árvore]
    G -- topda --> P[autômato com pilha]
    P -- togrammar --> G
    P -- run --> V[veredito e computação]
```

A explicação completa, com a razão de cada passo, as conversões entre gramáticas e autômatos e o lema
do bombeamento, está em
[Gramáticas livres de contexto e autômatos com pilha](../notes/context-free-grammars.pt-BR.md). O próximo
passo depois deste trabalho é um analisador em tempo linear, no
[front end do compilador](../../compilers/front-end/README.pt-BR.md).

O que nenhuma gramática gera, como tantos `a` quantos `b` quantos `c`, é tarefa para uma máquina com uma
fita: o [simulador de máquinas de Turing](../turing-machines/README.pt-BR.md) é o próximo trabalho da área.

## Usando o pacote

```go
g, err := cfg.Parse("sums", `E -> E "+" x | x`) // o texto de um arquivo de gramática
ll, steps := cfg.RemoveLeftRecursion(g)         // e a gramática depois de cada passo
cnf, steps := cfg.ToCNF(g)
cyk, err := cfg.NewCYK(cnf)
word, err := g.Tokenize("x+x")
table := cyk.Run(word) // table.Accepted(), table.Cell(0, 3), table.Tree()
cfg.NewChart(g, word).Trees() // uma árvore na gramática como foi escrita, ou duas quando a palavra é ambígua

p, err := cfg.ParsePDA(text) // o texto de um arquivo .pda
p.Run(word, p.Mode, cfg.DefaultLimit).Verdict // Accepted, Rejected ou Undecided
p.ToGrammar()
```

O [doc.go](doc.go) tem a visão geral, e o [example_test.go](example_test.go), exemplos que rodam.

## Testes

```sh
./run theory-of-computation/context-free-grammars test
```

- **Testes de unidade** ([cfg_test.go](cfg_test.go), [pda_test.go](pda_test.go)): os formatos e os seus
  erros, cada transformação em um exemplo de resultado conhecido, a palavra vazia na forma normal, células
  da tabela do CYK, os números de Catalan como contagem de árvores, os vereditos dos autômatos de exemplo
  nos dois modos, e cada autômato de exemplo contra a gramática de mesmo nome.
- **Testes de propriedade** ([property_test.go](property_test.go)), em centenas de gramáticas e autômatos
  aleatórios de sementes fixas, com ε, ciclos unitários, símbolos inúteis e a linguagem vazia entre eles:
  - uma gramática, a sua forma normal, a sua versão sem recursão à esquerda e todas as etapas do caminho têm
    as mesmas palavras de até 5 terminais; as palavras vêm de uma lista que usa as produções como foram
    escritas e nenhuma das transformações;
  - o CYK concorda com a derivação por força bruta, que troca o não terminal mais à esquerda de todos os
    jeitos possíveis, em todas as palavras de até 4 terminais;
  - toda árvore usa produções da sua gramática e lê a sua palavra, e o número de árvores é o número de
    derivações mais à esquerda;
  - uma gramática, o seu autômato e a gramática que volta dele têm as mesmas palavras, e um autômato e as
    suas versões pelo outro jeito de aceitar também.
- **Contra o front end do compilador** ([frontend_test.go](frontend_test.go)): `unleft` transforma
  `expr.grammar` em `expr-ll.grammar`, a versão que o front end mantém à mão; o CYK e o analisador SLR(1)
  concordam em todas as cadeias de até 5 terminais; e a busca por ambiguidade acha o `else` pendente.
- **De ponta a ponta** ([internal/cli/cli_test.go](internal/cli/cli_test.go)): o passeio roteirizado vai até
  o fim, a saída de cada transformação é lida de volta pelo próximo comando, programas em Tatu são aceitos e
  rejeitados, e os erros dizem o que fazer.

Um teste de propriedade que falha imprime a semente e a gramática que o quebrou.

## Limitações

- `equiv` e `ambiguous` tentam as palavras até um tamanho, e dizem isso. Nenhum algoritmo responde a essas
  perguntas para toda gramática.
- `words`, `equiv` e `ambiguous` listam palavras, e o número delas cresce exponencialmente: a gramática de
  Tatu tem 726 palavras de até 7 terminais e 254.769 de até 10.
- A remoção da recursão à esquerda pode fazer uma gramática crescer exponencialmente. Nada a interrompe em
  uma gramática grande, e não há fatoração à esquerda, de modo que o resultado nem sempre é LL(1).
- A construção das triplas escreve uma produção para cada escolha de estados, $|Q|^k$ para um movimento que
  põe $k$ símbolos na pilha.
- O CYK leva tempo cúbico: um programa em Tatu de 202 tokens leva um instante, e um arquivo-fonte grande
  levaria horas.
- Uma gramática que não gera nenhuma palavra é um erro no formato de arquivo. Ela ainda pode sair de
  `togrammar`, como um comentário.
- O `cfg` lê arquivos; não tem modo interativo.

## Além do trabalho

- **De uma gramática para um autômato e de volta:** `cfg topda examples/balanced.grammar` e
  `cfg togrammar examples/balanced.pda`; `toempty` e `tofinal` transformam um jeito de aceitar no outro.
- **Uma resposta para toda palavra:** quando a busca de um autômato passa do limite, o CYK decide na
  gramática do autômato. Experimente `cfg topda examples/arithmetic.grammar > sums.pda` e
  `cfg run sums.pda 'x+'`.
- **Ambiguidade com duas árvores:** `cfg ambiguous examples/arithmetic-ambiguous.grammar` acha a palavra
  ambígua mais curta e desenha duas árvores dela; `cfg tree` conta as árvores de qualquer palavra, também
  quando são infinitas.
- **Árvores na gramática como foi escrita:** `cfg tree --derivation` trabalha sem a forma normal e imprime a
  derivação mais à esquerda.
- **Comparação com testemunha:** `cfg equiv A B` recebe gramáticas e autômatos, e imprime uma palavra mais
  curta que só um deles tem.
- **Recursão à esquerda escondida:** `cfg info` dá o ciclo de cada símbolo recursivo à esquerda e diz quando
  um símbolo anulável o esconde.
- **Desenhos:** `cfg tree --dot` e `cfg dot` escrevem árvores e autômatos para o Graphviz.
- **As gramáticas do compilador:** `cfg cyk --brief --file` julga programas em Tatu pela gramática de Tatu.
- **Um passeio roteirizado:** `./run theory-of-computation/context-free-grammars demo`, que para com um erro
  se um passo não mostra o que diz.

## Referências

- MENEZES, P. B. Linguagens formais e autômatos. 5. ed. Bookman, 2008.
- DAVIS, M. D.; SIGAL, R.; WEYUKER, E. J. Computability, Complexity, and Languages. 2. ed. Academic Press, 1994.
- AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. Compiladores: princípios, técnicas e ferramentas. 2. ed.
  Pearson Addison Wesley, 2008.
- CHOMSKY, N. On certain formal properties of grammars. Information and Control, 2(2), 1959. DOI
  10.1016/S0019-9958(59)90362-6.
- YOUNGER, D. H. Recognition and parsing of context-free languages in time n³. Information and Control,
  10(2), 1967. DOI 10.1016/S0019-9958(67)80007-X.
- CANTOR, D. G. On the ambiguity problem of Backus systems. Journal of the ACM, 9(4), 1962. DOI
  10.1145/321138.321145.

Veja as [referências de teoria da computação](../../docs/references/theory-of-computation.md).
