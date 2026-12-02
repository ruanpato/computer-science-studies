[English](README.md) · **Português**

# Gerador de analisadores léxicos

Um gerador de analisadores léxicos em Go, `lexgen`, construído sobre o
[kit de autômatos finitos](../automata/README.pt-BR.md). Ele lê uma especificação de tokens, em que cada
regra dá nome a um token e uma expressão regular para ele, constrói um só AFD mínimo para todas as regras e
o transforma num analisador léxico: uma tabela que o pacote roda, um arquivo Go sem dependências, ou JSON
para um analisador em outra linguagem. É o analisador léxico de Tatu, a pequena linguagem que o [compilador](../../compilers/front-end/README.pt-BR.md)
deste repositório leva até RISC-V.

| | |
|---|---|
| Área | [Teoria da computação](../README.pt-BR.md) |
| Linguagem e ferramentas | Go 1.27, só a biblioteca padrão; `gofmt`, `go vet`, `go test` |
| Roda em | `go` |

O gerador é em Go porque o kit de autômatos que ele reaproveita é, e também será o compilador que usa o
que ele produz.

## O que pede

Um gerador que produz analisadores léxicos a partir de expressões regulares, usado para a linguagem do
compilador.

- um formato de arquivo para especificações de tokens: nomes, expressões regulares, prioridades e padrões
  que são descartados;
- um só AFN-ε para todas as expressões, transformado no AFD mínimo, com cada estado de aceitação sabendo o
  seu token;
- um laço de varredura que pega o maior prefixo e, no empate, a regra de maior prioridade;
- erros léxicos informados com linha e coluna;
- o analisador escrito como uma tabela lida na execução ou como código-fonte;
- a especificação de tokens da pequena linguagem do compilador;
- uma execução completa, da especificação ao fluxo de tokens.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run theory-of-computation/lexer-generator test                                                  # gofmt, go vet e todos os testes
./run theory-of-computation/lexer-generator demo                                                  # o roteiro, sem entrada
./run theory-of-computation/lexer-generator run help                                              # os comandos do lexgen
./run theory-of-computation/lexer-generator run tokens examples/tatu.lex examples/fibonacci.tatu  # um programa Tatu, em tokens
./run theory-of-computation/lexer-generator run stats examples/tatu.lex                           # tamanhos dos autômatos e da tabela
./run theory-of-computation/lexer-generator shell                                                 # um shell na imagem go
```

Depois de `run`, a primeira palavra é o comando do `lexgen`; os caminhos são relativos a esta pasta. No
Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativamente

Com Go 1.27 ou mais novo, a partir desta pasta:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | Go de [go.dev/dl](https://go.dev/dl/) ou do gerenciador de pacotes | `go test ./...`, `go run ./cmd/lexgen demo`, `go build -o build/lexgen ./cmd/lexgen` |
| macOS | Go de go.dev/dl ou do Homebrew (`brew install go`) | os comandos do Linux |
| Windows | Go de go.dev/dl ou `winget install GoLang.Go` | `go test ./...`, `go run ./cmd/lexgen demo`, `go build -o build\lexgen.exe ./cmd/lexgen` |

O módulo precisa do kit de autômatos ao lado, em `../automata`, como neste repositório. Os comandos foram
conferidos dentro do contêiner, e não nativamente em nenhum sistema. `dot -Tsvg`, para desenhar a saída de
`lexgen dot`, vem do [Graphviz](https://graphviz.org/), que o contêiner não tem.

### Exemplo

Da especificação ao fluxo de tokens. O tatu de Tatu conta as suas tocas:

```text
$ lexgen check examples/tatu.lex
✔ examples/tatu.lex: 35 rules (3 skipped), 2 definitions; minimal DFA of 67 states over 38 character classes

$ lexgen tokens examples/tatu.lex examples/fibonacci.tatu
  at     token    text
  ────────────────────────
  2:1    INT      int
  2:5    IDENT    fib
  2:8    LPAREN   (
  2:9    INT      int
  2:13   IDENT    n
  2:14   RPAREN   )
  2:16   LBRACE   {
  3:5    IF       if
  …
  29:1   RBRACE   }
  30:1   EOF

130 tokens, no errors
```

O maior prefixo e a prioridade das regras: `iffy` é um `IDENT` só, `if` é `IF` porque vem antes de
`IDENT`, e `<=` é um token só, enquanto `< =` são dois.

```text
$ lexgen tokens examples/tatu.lex --text 'iffy if x<=y x< =y'
  at    token   text
  ──────────────────
  1:1   IDENT   iffy
  1:6   IF      if
  1:9   IDENT   x
  1:10  LE      <=
  1:12  IDENT   y
  1:14  IDENT   x
  1:15  LT      <
  1:17  ASSIGN  =
  1:18  IDENT   y
  1:19  EOF

9 tokens, no errors
```

Erros léxicos, cada um com a sua linha e coluna; o analisador pula um caractere e segue, e o código de
saída é 1:

```text
$ lexgen tokens examples/tatu.lex examples/broken.tatu
…
17 tokens, 3 lexical errors
examples/broken.tatu:2:8: error: unexpected 'ç'
    2 │ int preço = 3;
      │        ^
examples/broken.tatu:3:15: error: unexpected '&'
    3 │ int mask = 12 & 10;
      │               ^
examples/broken.tatu:4:15: error: unexpected '$'
    4 │ bool hungry = $true;
      │               ^
Each error skips one character, and the scanner goes on after it.
```

`--trace` mostra os movimentos do AFD em cada token, e quanto o analisador passou do último estado de
aceitação antes de voltar:

```text
$ lexgen tokens --trace examples/tatu.lex --text '/*x'
  at   token  text
  ────────────────
  1:1  SLASH  /
      q0 ─/→ q11 SLASH ─*→ q31 ─x→ q31 end of input
      went 2 characters past the last accepting state, and back to /
  1:2  STAR   *
      q0 ─*→ q7 STAR ─x→ ✘
  1:3  IDENT  x
      q0 ─x→ q17 IDENT end of input
  1:4  EOF

3 tokens, no errors
```

`./run theory-of-computation/lexer-generator demo` toca um roteiro de catorze passos que cobre todos os
comandos; a sua saída está em [internal/cli/testdata/demo.golden](internal/cli/testdata/demo.golden).

## A especificação

```text
# The calculator of planet Zorg: numbers are written in bits, and zorp is the word for "equals".
let bit = [01]                  # uma definição, usada como {bit} pelas linhas depois dela

skip  SPACE  [\ \t\r\n]+        # uma regra cujos casamentos são descartados
token ZORP   zorp               # uma regra cujos casamentos viram tokens
token NAME   z[a-z]+
token BITS   {bit}+
token POW    \*\*
token TIMES  \*
```

(Numa especificação de verdade os comentários ocupam uma linha só para eles, como em
[examples/zorg.lex](examples/zorg.lex); aqui estão ao lado das linhas só para explicá-las.)

- Uma linha é vazia, um comentário começando com `#`, uma definição ou uma regra.
- Uma **definição** é `let nome = expressão`. As linhas seguintes a usam como `{nome}`, que representa a
  expressão entre parênteses.
- Uma **regra** é `token NOME expressão` ou `skip NOME expressão`. O nome começa com letra maiúscula e
  segue com letras, dígitos e `_`; `EOF` já está tomado. A expressão vai até o fim da linha.
- A **prioridade** é a ordem das regras: quando duas regras casam o mesmo maior prefixo, vence a escrita
  primeiro. Ponha as palavras-chave antes dos identificadores.
- As **expressões** têm a sintaxe do [kit](../automata/README.pt-BR.md#o-formato-de-texto): `|`,
  concatenação, `*`, `+`, `?`, parênteses, classes como `[a-z]` e `[^\n]`, `.` para qualquer caractere, e
  `\n`, `\t` e uma barra invertida antes de pontuação. O gerador acrescenta `{nome}` e `\r`. Um espaço se
  escreve `\ ` ou dentro de uma classe, e uma chave como `\{`.
- `.` e uma classe negada casam com qualquer caractere, letras acentuadas e emoji incluídos: o analisador
  lê todo caractere que nenhuma regra cita como um símbolo só, *other*.
- Uma regra que casa com a palavra vazia é um erro. Uma regra que nunca vence e uma definição nunca usada
  são avisos, que `lexgen check` imprime com as suas linhas.

[examples/tatu.lex](examples/tatu.lex) é a especificação de Tatu: `int`, `bool` e `void`, `if`, `else`,
`while` e `return`, `true` e `false`, identificadores, números decimais, os operadores
`== != <= >= && || = < > ! + - * / %`, a pontuação `( ) { } , ;`, e comentários em `//` e `/* */`.

## Usando o analisador em outro trabalho

### O arquivo Go gerado

`lexgen go` escreve um arquivo Go, sem importar nada além da biblioteca padrão:

```sh
go run ./cmd/lexgen go --package tatu -o tatu/lexer.go examples/tatu.lex   # ou: go generate ./tatu
```

| Nome | O que é |
|---|---|
| `type Kind int` e uma constante por regra, como `IDENT`, `LE`, `SPACE` | o tipo de um token, numerado na ordem das regras; `EOF` é −1 |
| `(Kind).String()`, `(Kind).Skipped()` | o nome da regra, e se ela é uma regra skip |
| `type Pos struct{ Offset, Line, Column int }` | um deslocamento em bytes a partir de 0, uma linha e uma coluna a partir de 1; a coluna conta caracteres |
| `type Token struct{ Kind Kind; Text string; Pos Pos }` | um token |
| `type Error struct{ Pos Pos; Text string }` | um erro léxico; `Error()` dá `line 2, column 8: unexpected 'ç'` e `Message()` a parte depois da posição |
| `NewScanner(src string) *Scanner` | um analisador sobre a entrada; ligue `KeepSkipped` para ver os tokens das regras skip |
| `(*Scanner).Next() (Token, error)` | o próximo token, ou um `*Error` depois do qual o analisador já pulou um caractere; no fim, `EOF` toda vez |
| `Tokenize(src string) ([]Token, []*Error)` | todos os tokens, o último `EOF`, e todos os erros |

O pacote [tatu](tatu/) é este arquivo para Tatu. Outro módulo Go do repositório o importa por uma diretiva
`replace` com o caminho relativo até esta pasta; do [front end do compilador](../../compilers/front-end/README.pt-BR.md), por exemplo:

```text
require github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator v0.0.0
replace github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator => ../../theory-of-computation/lexer-generator
```

```go
s := tatu.NewScanner(src)
for {
	tok, err := s.Next()
	if err != nil {
		report(err) // a *tatu.Error, with its line and column; scanning goes on
		continue
	}
	if tok.Kind == tatu.EOF {
		break
	}
	parse(tok) // tok.Kind, tok.Text, tok.Pos.Line, tok.Pos.Column
}
```

Um módulo que importe o próprio pacote `lexgen`, para construir um analisador na execução, também precisa
da diretiva `replace` do kit de autômatos, já que `lexgen` o importa.

### O pacote

`import lexgen "github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator"`

| Função ou método | O que faz |
|---|---|
| `ParseSpec`, `SpecError`, `SpecErrors` | lê uma especificação; todo erro tem linha e coluna |
| `Compile`, `MustCompile` | os autômatos e a tabela; `Lexer.Warnings` lista as regras que nunca vencem |
| `(*Lexer).Scanner`, `(*Scanner).Next`, `(*Lexer).Tokenize` | varre com a tabela; `Scanner.Trace` guarda os movimentos do AFD |
| `(*Lexer).GoSource`, `(*Lexer).JSON`, `(*Lexer).Dot` | o analisador como código Go, como JSON e como desenho do Graphviz |
| `(*Lexer).Stats` | os estados de cada autômato, os símbolos e as classes de caracteres |
| `Lexer.NFA`, `Lexer.DFA`, `Lexer.Min`, `Lexer.Table` | os autômatos do caminho, para quem quiser olhar dentro |

### O JSON

`lexgen json` escreve a mesma tabela para um analisador em qualquer linguagem:

| Campo | O que guarda |
|---|---|
| `rules` | para cada regra, em ordem: `name`, `skip` e `pattern` |
| `start` | o estado inicial |
| `accept` | para cada estado, o número da regra que ele aceita, ou −1 |
| `next` | para cada estado, o próximo estado para cada classe, ou −1 onde o analisador para |
| `ascii` | a classe de cada caractere de 0 a 127 |
| `ranges` | `lo`, `hi` e `class` para os caracteres a partir de U+0080 que alguma regra cita |
| `other_class` | a classe de todos os outros caracteres |

O laço de varredura é o do [texto de conceitos](../notes/lexical-analysis.pt-BR.md#o-maior-prefixo-e-o-laço-de-varredura):
rode a partir de `start`, lembre o último estado cujo `accept` não é −1, e volte para ele quando `next` der
−1. Um teste lê só o JSON e varre com ele.

## Conceitos

- **Um AFD para todas as regras.** Cada regra vira um AFN-ε pela construção de Thompson, com o estado de
  aceitação etiquetado com o número da regra; a união é determinizada, um estado do AFD fica com a menor
  etiqueta entre os seus estados do AFN, e a minimização nunca funde estados de regras diferentes.
- **O maior prefixo.** O analisador roda o AFD até onde der, lembra o último estado de aceitação e volta
  para ele. Cada passo é uma consulta, mas os caracteres lidos depois do fim de um token são lidos de novo;
  no pior caso, regras $a$ e $`a^*b`$ sobre $a^n$, isso é $\Theta(n^2)$.
- **Classes de caracteres.** Caracteres que todo estado trata do mesmo jeito dividem uma coluna da tabela.
  Para Tatu, a tabela cai de $67 \times 99$ células para $67 \times 38$.
- **Regras que nunca vencem.** Uma regra cujas palavras as regras anteriores todas casam não tem estado
  próprio no AFD; o gerador diz qual regra a esconde verificando que a diferença das linguagens é vazia.

A explicação completa, com exemplos resolvidos, está em [Análise léxica com autômatos finitos](../notes/lexical-analysis.pt-BR.md).

## Testes

```sh
./run theory-of-computation/lexer-generator test
```

- **Testes de unidade** ([spec_test.go](spec_test.go), [lexer_test.go](lexer_test.go)): o formato da
  especificação e a linha e a coluna de cada erro; o tamanho da tabela mínima de Zorg e as suas classes de
  caracteres; o maior prefixo e a prioridade das regras; posições através de linhas, tabulações e letras
  acentuadas; erros e a recuperação depois deles; regras skip; o rastro; `.` sobre todo o Unicode; o erro
  para uma regra que casa com a palavra vazia; os avisos de regras que nunca vencem.
- **Testes de propriedade e de comparação** ([property_test.go](property_test.go)), em 400 especificações
  aleatórias tiradas de sementes fixas:
  - os tokens e as posições dos erros são os de um analisador de referência feito com o pacote `regexp` de
    Go, que tenta todas as regras, ancoradas e com o casamento mais longo à esquerda, em cada posição;
  - uma especificação deixa de compilar exatamente quando `regexp` diz que uma das suas regras casa com a
    palavra vazia;
  - os tokens e os caracteres pulados, juntos, devolvem a entrada;
  - a tabela é mínima, e dois caracteres dividem uma classe exatamente quando todo estado os trata do
    mesmo jeito.
- **Código gerado** ([gen_test.go](gen_test.go)): [tatu/lexer.go](tatu/lexer.go) é o que `lexgen go`
  escreve hoje; a saída Go de cada especificação de exemplo passa na verificação de tipos; a tabela, o
  pacote gerado e o [analisador escrito à mão](internal/handwritten/handwritten.go) dão os mesmos tokens e
  erros nos exemplos e em 3000 entradas aleatórias; só o JSON basta para um analisador chegar aos mesmos
  tokens.
- **Fluxos de tokens de referência** ([tatu/tatu_test.go](tatu/tatu_test.go)): cada programa Tatu de
  [tatu/testdata](tatu/testdata/) e dos exemplos é varrido pelo analisador gerado e comparado com o arquivo
  `.tokens` ao lado, com as fronteiras entre tokens em [edges.tatu](tatu/testdata/edges.tatu).
- **De ponta a ponta** ([internal/cli/cli_test.go](internal/cli/cli_test.go)): cada comando deste README
  roda nos arquivos de exemplo e a sua saída é comparada com um arquivo em
  [internal/cli/testdata](internal/cli/testdata/); uma especificação quebrada informa cada erro na sua
  coluna; o roteiro toca até o fim; erros na linha de comando saem com código 2 e dizem o que fazer;
  `--no-color` e `NO_COLOR` desligam as cores.

Um teste de propriedade que falha imprime a semente, a especificação e a entrada. Um teste de referência
que falha imprime a saída; quando a mudança é intencional, `go test ./tatu ./internal/cli -update` escreve
os arquivos de novo, e `git diff` mostra o que mudou.

## Limitações

- O alfabeto de um analisador são os caracteres ASCII imprimíveis, tabulação, quebra de linha, retorno de
  carro e os caracteres que as suas regras citam; todo outro caractere é um símbolo só, *other*. Uma regra
  pode citar uma letra acentuada uma a uma, mas uma classe de todas as letras do Unicode, como `\p{L}`, não
  existe.
- As expressões não têm repetição limitada (`a{2,3}`), âncoras, classes abreviadas como `\d`, casamento sem
  distinguir maiúsculas, nem lookahead; Tatu não precisa de nada disso.
- O maior prefixo leva tempo $\Theta(n^2)$ no pior caso. O algoritmo linear de Reps não está implementado.
- Depois de um erro o analisador pula um caractere. Um comentário não fechado em Tatu não é erro: ele volta
  a `/` e `*`, como manda o maior prefixo.
- Não há condições de início (estados do analisador como "dentro de uma string") nem ações ligadas às
  regras: um token é o seu tipo, o seu texto e a sua posição, e transformar `42` num número é trabalho do
  analisador sintático.
- A saída Go comporta no máximo 32767 estados e 255 classes de caracteres.
- Os números dos benchmarks abaixo vêm de uma máquina, dentro do Docker, e variaram até o dobro entre
  execuções.

## Além do trabalho

- **Três saídas e uma comparação:** a tabela, rodada pelo pacote; um arquivo Go, como em [tatu](tatu/); e
  JSON, para um analisador em outra linguagem. Os testes mostram que as três, e um analisador escrito à
  mão, dão os mesmos tokens.
- **Tamanho das tabelas antes e depois da minimização:** `lexgen stats` imprime os estados do AFN-ε, do AFD
  da construção de subconjuntos e do AFD mínimo, e as células da tabela com e sem classes de caracteres.

  | especificação | regras | AFN-ε | AFD | AFD mínimo | classes | células: AFD → mínimo → classes |
  |---|---|---|---|---|---|---|
  | [zorg.lex](examples/zorg.lex) | 7 | 31 | 11 | 11 | 10 | 1089 → 1089 → 110 |
  | [cafe.lex](examples/cafe.lex) | 10 | 141 | 61 | 54 | 27 | 6039 → 5346 → 1458 |
  | [tatu.lex](examples/tatu.lex) | 35 | 177 | 72 | 67 | 38 | 7128 → 6633 → 2546 |

- **Comparação de tempo com um analisador escrito à mão:** `go test -run '^$' -bench . -benchmem` varre
  `examples/fibonacci.tatu` repetido duzentas vezes, 118 800 bytes, com cada analisador chamando `Next` até
  `EOF`. Cinco execuções no contêiner, num Intel Core i7-13620H com Docker Desktop, deram:

  | analisador | tempo por varredura | vazão |
  |---|---|---|
  | arquivo Go gerado (`tatu`) | 1,06 – 1,36 ms | 87 – 112 MB/s |
  | escrito à mão (`internal/handwritten`) | 1,20 – 1,47 ms | 81 – 99 MB/s |
  | tabela rodada pelo pacote | 1,44 – 2,96 ms | 40 – 83 MB/s |
  | referência com `regexp` de Go, cada regra em cada posição | 118 – 136 ms | 0,9 – 1,0 MB/s |

  O analisador gerado é tão rápido quanto o escrito à mão. A tabela do próprio pacote é mais lenta porque lê
  fatias de `int` e chama um método por caractere, onde o arquivo gerado lê vetores fixos de `int16`.
  Construir o analisador de Tatu a partir da especificação levou entre 8 e 12 ms.
- **Passos do analisador:** `lexgen tokens --trace` imprime os estados do AFD em cada token e quanto ele
  passou do último estado de aceitação.
- **Avisos sobre a especificação:** uma regra que nunca vence é citada junto com a regra que a esconde,
  achada por inclusão de linguagens com a construção do produto do kit. Experimente
  `lexgen check examples/shadowed.lex`.
- **Um desenho do AFD mínimo:** `lexgen dot examples/zorg.lex | dot -Tsvg > zorg.svg`, com o token de cada
  estado de aceitação e os caracteres de cada aresta em intervalos.
- **Todo o Unicode:** `.` e as classes negadas casam com qualquer caractere, e as posições contam
  caracteres, então `[^\n]*` lê um comentário em português ou com emoji.
- **Um terminal que ajuda a ler:** tabelas alinhadas, a linha do código com um circunflexo sob cada erro,
  cores que `--no-color` e `NO_COLOR` desligam, e um roteiro que falha se um passo não mostra o que diz.

## Referências

- AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. Compiladores: princípios, técnicas e ferramentas. 2. ed.
  Pearson Addison Wesley, 2008.
- MENEZES, P. B. Linguagens formais e autômatos. 5. ed. Bookman, 2008.
- THOMPSON, K. Programming Techniques: Regular expression search algorithm. Communications of the ACM,
  11(6), 1968. DOI 10.1145/363347.363387.
- REPS, T. "Maximal-munch" tokenization in linear time. ACM Transactions on Programming Languages and
  Systems, 20(2), 1998. DOI 10.1145/276393.276394.

Veja as [referências de teoria da computação](../../docs/references/theory-of-computation.md).
