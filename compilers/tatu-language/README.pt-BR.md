[English](README.md) · **Português**

# Tatu: referência da linguagem e programas de exemplo

A definição de Tatu, a pequena linguagem que o compilador deste repositório cava até o RISC-V: os tokens, a
gramática e o que os programas significam, com exemplos que os testes compilam e rodam. Ao lado dela, programas de
exemplo, o comando `tatu`, que compila e roda um arquivo num passo só, e uma comparação do código que o compilador
escreve com as mesmas rotinas escritas à mão: instruções, pilha e taxa de acerto da cache.

| | |
|---|---|
| Área | [Compiladores](../README.pt-BR.md) |
| Linguagem e ferramentas | Tatu; Go 1.27, só a biblioteca padrão, no comando e nos testes; assembly RISC-V (RV32IM), RARS 1.6 e `rars-trace`; o simulador de cache, em Python |
| Roda em | `riscv` |

O comando é em Go porque importa os estágios do compilador, que são pacotes em Go:
[front end](../front-end/README.pt-BR.md), [análise semântica](../semantic-analysis/README.pt-BR.md) e
[back end](../back-end/README.pt-BR.md). Este trabalho não acrescenta outro compilador.

## O que pede

Uma linguagem com variáveis, `if`, `while` e funções, descrita bem o bastante para se programar nela, e uma medida
do código que o compilador dela escreve:

- Uma referência com as regras léxicas, a gramática e a semântica, num README só.
- Programas de exemplo: fatorial, Fibonacci, máximo divisor comum e os triângulos dos números de Stirling.
- Cada programa compilado pelo compilador deste repositório e rodado num simulador de RISC-V.
- Para o fatorial e os números de Stirling, o assembly gerado ao lado do escrito à mão: quantas instruções cada um
  tem, quantas executa e quanta pilha usa.
- Os acessos à memória dos dois reproduzidos no simulador de cache, com as taxas de acerto comparadas.
- Um script que compila e roda todos os exemplos e confere o que imprimem.

## Conteúdo

| Arquivo | O que tem |
|---|---|
| [A linguagem](#a-linguagem) | a referência, neste README |
| [samples/](samples/) | os programas de exemplo e, em [samples/expected/](samples/expected/), o que cada um imprime |
| [samples.sh](samples.sh) | compila e roda todos os exemplos e confere as saídas |
| [hand/](hand/) | dois arquivos de assembly à mão: um programa que imprime fatoriais e o fatorial com `mul` |
| [measure/](measure/) | roda uma comparação: endereços das rotinas, contagens tiradas dos traços de memória, o simulador de cache |
| [diagnose/](diagnose/) | mensagens de erro com a linha, uma marca sob o lugar e uma dica; o código em cores |
| [editor/vscode/](editor/vscode/) | realce de sintaxe para editores que leem gramáticas TextMate |
| [reference/](reference/) | os testes que compilam, rodam e conferem este README |
| [internal/cli/](internal/cli/) | o comando `tatu` e a sua demonstração |

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para preparar a máquina na primeira vez):

```sh
./run compilers/tatu-language test                          # todos os testes e todos os exemplos
./run compilers/tatu-language demo                          # um passeio por todos os comandos, sem entrada
./run compilers/tatu-language run run samples/gcd.tatu      # compila um programa e roda no RARS
./run compilers/tatu-language run samples                   # compila, roda e confere todos os exemplos
./run compilers/tatu-language run compare stirling-second   # o compilado e o feito à mão, medidos
./run compilers/tatu-language shell                         # abre um shell na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. `./run <pasta> run` inicia o `tatu` e acrescenta os
próprios argumentos, daí o `run run`. Um programa seu pode ficar em qualquer lugar desta pasta, como
`build/mine.tatu`, com o caminho a partir daqui.

### Nativamente

O módulo precisa do resto do compilador ao lado, como neste repositório: o `go.mod` aponta para os outros módulos com
linhas `replace`. Sem o RARS, `tatu run --interpret`, `tatu show` e `tatu beside` funcionam, e os testes que rodam o
RARS são pulados.

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | Go 1.27 ou mais novo; para tudo além dos três comandos acima, Java, o jar do RARS 1.6, os dois scripts abaixo e Python 3.10 ou mais novo | `cd compilers/tatu-language && go test ./... && go run ./cmd/tatu run --interpret samples/gcd.tatu` |
| macOS | o mesmo (`brew install go openjdk python`) | o comando do Linux |
| Windows | o mesmo (`winget install GoLang.Go`), e um shell que rode os scripts, como o Git Bash | `cd compilers\tatu-language; go test ./...; go run ./cmd/tatu run --interpret samples/gcd.tatu` |

Os dois scripts são `rars`, que roda `java -jar rars1_6.jar nc` com os seus argumentos, e `rars-trace`; o
[back end](../back-end/README.pt-BR.md#nativamente) diz como fazer os dois. Os comandos nativos não foram
rodados: a máquina onde este trabalho foi escrito não tem Go fora dos contêineres.

### Comandos

```text
$ tatu help
tatu, the playground of the Tatu language

Usage: tatu <command> [options] [FILE]

  run FILE           compile a program and run it in RARS; its exit status is the one of the command
    --interpret      run it with the interpreter of the semantic analysis, which needs no RARS
    --no-opt         compile without the optimiser
    --stats          then say what the run cost: instructions, loads, stores and stack
  show FILE          print a program in colours
  samples [NAME...]  compile and run the sample programs and check what each prints
  compare [NAME]     a compiled sample next to the same routine written by hand in RISC-V: instructions,
                     stack and hit rates in the cache simulator; NAME is factorial, stirling-first or
                     stirling-second, and all three without it
    --size N         up to N! or N rows, instead of the size in the sample
    --traces DIR     keep the memory traces in DIR
  beside NAME        the two routines of a comparison, side by side
  demo               a scripted tour of every command, without input
  help               this text

FILE is a Tatu program, a sample such as samples/gcd.tatu, or - for standard input; --text TEXT gives the
program on the command line. --no-color turns colours off, and the NO_COLOR variable does the same.

Exit status: 0 when all is well, 1 when a program has errors or a sample prints something else, 2 for a
mistake on the command line; run gives the exit status of the program.
```

### Exemplo

```text
$ tatu run samples/gcd.tatu
48 36 12 12 3
1071 462 21 1122 4
610 377 1 229970 14
1000 1 1 1000 2
252 252 252 1 2
12
```

Cada linha tem os lados de um piso, o lado do maior ladrilho quadrado que o cobre, os ladrilhos necessários e as
chamadas do `gcd` recursivo; a última, quantos dos números de 1 a 36 não têm divisor em comum com 36. Um programa com
um erro não roda:

```text
$ tatu run --text 'void main() { int snacks = 7; while (snacks) { snacks = snacks - 1; } }'
text:1:38: semantic error: the condition of while must be bool, not int
  1 │ void main() { int snacks = 7; while (snacks) { snacks = snacks - 1; } }
    │                                      ^^^^^^
    = hint: an int is not a condition: compare it, as in x != 0.
✘ text: 1 error; the program did not run
```

## A linguagem

Tatu tem inteiros, booleanos, funções, variáveis, `if` e `while`, e um jeito de mostrar um resultado, `print`. O resto
desta seção diz o que é um programa e o que ele faz. Cada exemplo é um programa inteiro, seguido do que ele imprime, ou
dos erros que o compilador dá; os testes rodam todos.

```tatu
// The armadillo digs two rooms a night until it has enough for the family and the in-laws.
int rooms = 0;

void dig(int nights) {
    while (nights > 0) {
        rooms = rooms + 2;
        nights = nights - 1;
    }
}

int main() {
    int family = 4;
    bool in_laws = true;
    if (in_laws) {
        family = family * 2 + 1;
    }
    dig(5);
    print(rooms, family);
    if (rooms >= family) {
        return 0;
    }
    return 1;
}
```

```text output
10 9
```

### Regras léxicas

Um programa é um texto em UTF-8. Ele é lido da esquerda para a direita como uma lista de tokens; espaços e
comentários separam tokens e não significam mais nada.

- **Espaço em branco** são espaços, tabulações e fins de linha.
- **Comentários** são `// …`, até o fim da linha, e `/* … */`, que pode ocupar várias linhas. Um comentário de bloco
  termina no primeiro `*/`, então comentários de bloco não se aninham. Um `/*` que nunca fecha não é um comentário: são
  os operadores `/` e `*`, e o programa não passa da análise sintática.
- **Palavras-chave** são reservadas: `int`, `bool`, `void`, `if`, `else`, `while`, `return`, `true` e `false`.
  Maiúsculas e minúsculas são diferentes, então `If` é um nome. `print` não é uma palavra-chave; é uma função declarada
  antes de o programa começar.
- **Nomes** começam com uma letra de A a Z, maiúscula ou minúscula, ou `_`, e seguem com letras, dígitos e `_`. Outros
  caracteres, como as letras acentuadas, só entram em comentários.
- **Números** são dígitos decimais. Zeros à esquerda não mudam nada: `007` é 7. Um número não tem sinal: `-3` é o
  operador `-` e o número 3. O maior é $2^{31} - 1$, o maior `int`; um número maior é um erro.
- **Casamento mais longo.** Em cada lugar vence o token mais longo: `<=` é um token e `< =` são dois; `int1` é um nome,
  e `1int` é um número e uma palavra-chave. Quando duas regras casam com o mesmo texto, vence a primeira, e é por isso
  que `if` é uma palavra-chave e não um nome.

Estas são as regras que o [gerador de analisadores léxicos](../../theory-of-computation/lexer-generator/README.pt-BR.md)
lê, na ordem delas. `skip` é um token descartado, e `{letter}` é a definição acima dele.

```text tokens
let digit  = [0-9]
let letter = [A-Za-z_]

skip  SPACE          [\ \t\r\n]+
skip  LINE_COMMENT   //[^\n]*
skip  BLOCK_COMMENT  /\*([^*]|\*+[^*/])*\*+/

token INT      int
token BOOL     bool
token VOID     void
token IF       if
token ELSE     else
token WHILE    while
token RETURN   return
token TRUE     true
token FALSE    false

token IDENT    {letter}({letter}|{digit})*
token NUMBER   {digit}+

token EQ       ==
token NE       !=
token LE       <=
token GE       >=
token AND      &&
token OR       \|\|
token ASSIGN   =
token LT       <
token GT       >
token NOT      !
token PLUS     \+
token MINUS    -
token STAR     \*
token SLASH    /
token PERCENT  %

token LPAREN   \(
token RPAREN   \)
token LBRACE   \{
token RBRACE   }
token COMMA    ,
token SEMI     ;
```

```tatu
/* A block comment ends here: /* */ // and this one with the line, ção included.
void main() {
    int If = 007;
    int int1=If+-3;
    print(If,int1);
}
```

```text output
7 4
```

```tatu
void main() {
    int água = 1;
    print(1 & 2);
}
```

```text errors
program.tatu:2:9: lexical error: unexpected 'á'
  2 │     int água = 1;
    │         ^
    = hint: a name has the letters A to Z and a to z, digits and _; other letters go only in comments.
program.tatu:3:13: lexical error: unexpected '&'
  3 │     print(1 & 2);
    │             ^
    = hint: Tatu has && and || for bools, and no operators on bits.
```

### Gramática

A gramática está na notação do [front end](../front-end/README.pt-BR.md#o-arquivo-de-gramática): um nome é uma regra,
um texto entre aspas é escrito como está, `|` separa alternativas, `ε` é nada, e os nomes em maiúsculas são os tokens
acima. `program` é onde começa. São 59 produções, 60 com a que o analisador
acrescenta no topo, e nenhum programa tem duas leituras: a tabela SLR(1) dela não tem conflitos.

```text grammar
program  -> decls

decls    -> decls decl
          | decl

decl     -> type IDENT "(" params ")" block
          | type IDENT "(" ")" block
          | type IDENT "=" expr ";"

type     -> INT | BOOL | VOID

params   -> params "," param
          | param
param    -> type IDENT

block    -> "{" stmts "}"

stmts    -> stmts stmt
          | ε

stmt     -> type IDENT "=" expr ";"
          | type IDENT ";"
          | IDENT "=" expr ";"
          | call ";"
          | if
          | "while" "(" expr ")" block
          | "return" expr ";"
          | "return" ";"
          | block

if       -> "if" "(" expr ")" block
          | "if" "(" expr ")" block "else" block
          | "if" "(" expr ")" block "else" if

expr     -> expr "||" and
          | and
and      -> and "&&" equality
          | equality
equality -> equality "==" relation
          | equality "!=" relation
          | relation
relation -> sum "<" sum
          | sum "<=" sum
          | sum ">" sum
          | sum ">=" sum
          | sum
sum      -> sum "+" product
          | sum "-" product
          | product
product  -> product "*" unary
          | product "/" unary
          | product "%" unary
          | unary
unary    -> "!" unary
          | "-" unary
          | primary
primary  -> NUMBER
          | TRUE
          | FALSE
          | IDENT
          | call
          | "(" expr ")"

call     -> IDENT "(" args ")"
          | IDENT "(" ")"
args     -> args "," expr
          | expr
```

Em palavras:

- Um **programa** são uma ou mais funções e variáveis globais, em qualquer ordem.
- Uma **função** tem o tipo do resultado, um nome, parâmetros e um bloco. Uma função sem parâmetros não tem nada entre
  os parênteses.
- Uma **global** tem um tipo, um nome e sempre um valor. Uma **local** pode ficar sem valor, e pode ser declarada em
  qualquer ponto de um bloco.
- Os corpos de `if`, `else` e `while` são sempre blocos, então um `else` pertence ao único `if` antes dele. `else if`
  encadeia sem mais chaves.
- A única expressão que é um comando é uma chamada. Uma atribuição é um comando e não tem valor, então `a = b = 1;` e
  `if (a = 1)` são erros.
- Não há `for`, `break`, `++`, `+=`, vetor, texto nem número com fração.

Os operadores, do mais fraco para o mais forte. Um operador de uma linha mais abaixo pega os seus operandos primeiro, e
parênteses agrupam de outro jeito:

| Operadores | Operandos | Resultado | Em sequência |
|---|---|---|---|
| `\|\|` | `bool` | `bool` | pela esquerda |
| `&&` | `bool` | `bool` | pela esquerda |
| `==` `!=` | dois do mesmo tipo | `bool` | pela esquerda |
| `<` `<=` `>` `>=` | `int` | `bool` | um erro |
| `+` `-` | `int` | `int` | pela esquerda |
| `*` `/` `%` | `int` | `int` | pela esquerda |
| `!` `-`, com um operando | `bool` para `!`, `int` para `-` | o mesmo | pela direita |

```tatu
void main() {
    print(1 - 2 - 3, 100 / 10 / 5, 2 + 3 * 4 % 5, - -4);
    bool same = 1 < 2 == 3 < 4;
    if (same && !false || 1 / 1 == 7) {
        print(1);
    }
}
```

```text output
-4 2 4 4
1
```

```tatu
void main() {
    if (1 < 2 < 3) {
        print(1);
    }
}
```

```text errors
program.tatu:2:15: syntax error: unexpected "<"; expected ")", "||", "&&", "==", "!=", "+", "-", "*", "/" or "%"
  2 │     if (1 < 2 < 3) {
    │               ^
    = hint: comparisons do not chain: write a < b && b < c.
```

### Tipos

Um valor é um `int` ou um `bool`, e o tipo de cada variável, parâmetro e resultado é escrito onde ele é declarado. `void`
é só o resultado de uma função que não devolve nada.

- Um **int** é um número inteiro com sinal, de 32 bits, de $-2^{31}$ a $2^{31} - 1$.
- Um **bool** é `true` ou `false`. Nada transforma um `int` em `bool` nem um `bool` em `int`: uma condição é sempre uma
  comparação ou outro `bool`, e `print` não aceita `bool`.
- `=`, `return` e um argumento precisam de um valor do tipo da variável, do resultado ou do parâmetro.

O compilador confere todas as regras desta seção e da próxima antes de o programa rodar, e mostra todos os erros que
acha. Uma expressão com um erro casa com qualquer tipo, então um engano dá um erro só.

```tatu
int nap(int hours) {
    return hours > 8;
}

void main() {
    bool rested = nap(9);
    rested = nap(true, 9) == 1;
    print(1 + rested);
}
```

```text errors
program.tatu:2:5: semantic error: nap returns int, but this value is bool
  2 │     return hours > 8;
    │     ^^^^^^
program.tatu:6:10: semantic error: rested is bool, but its initial value is int
  6 │     bool rested = nap(9);
    │          ^^^^^^
program.tatu:7:14: semantic error: nap takes 1 argument, not 2
  7 │     rested = nap(true, 9) == 1;
    │              ^^^
program.tatu:8:13: semantic error: the operands of + must be int, but the right one is bool
  8 │     print(1 + rested);
    │             ^
```

### Nomes e escopos

- O **escopo do programa** tem `print`, todas as funções e todas as globais. Uma função pode ser chamada acima do lugar
  onde é declarada, então duas funções podem chamar uma à outra.
- Cada função abre um escopo para os parâmetros e as locais do corpo; cada bloco de dentro abre mais um, até o seu `}`.
- Um nome significa a declaração do escopo mais interno que o tem. Uma local pode esconder uma global, uma função,
  `print` ou uma local de um bloco de fora. Duas declarações de um nome no mesmo escopo são um erro, e também uma local do
  corpo com o nome de um parâmetro.
- Uma local existe a partir do fim da sua declaração, então em `int naps = naps + 1;` o segundo `naps` é o de fora.
- Uma global pode ser usada em todas as funções, também nas que estão acima dela. O valor dela tem que ser constante:
  literais e operadores, sem nomes nem chamadas.
- `main` tem que existir, não ter parâmetros e devolver `int` ou `void`.

```tatu
void main() {
    print(naps, even(7));
    int naps = naps + 1;
    while (naps > 10) {
        int naps = 3;
        print(naps);
        return;
    }
}

int naps = 10;

// Each of the two calls the other, and main calls even from above.
int even(int n) {
    if (n == 0) {
        return 1;
    }
    return odd(n - 1);
}

int odd(int n) {
    if (n == 0) {
        return 0;
    }
    return even(n - 1);
}
```

```text output
10 0
3
```

```tatu
int deep = 3;
int deeper = deep + 1;

void nap(int hours) {
    int hours = 2;
    { int crumbs = 4; }
    print(crumbs);
}

void main() {
    int print = 1;
    print(print);
}
```

```text errors
program.tatu:2:5: semantic error: the initial value of the global deeper must be a constant: literals and operators, without names or calls
  2 │ int deeper = deep + 1;
    │     ^^^^^^
    = hint: give the global a constant, and assign the rest at the start of main.
program.tatu:5:9: semantic error: hours is already declared in this scope, as the parameter at 4:14
  5 │     int hours = 2;
    │         ^^^^^
program.tatu:7:11: semantic error: crumbs is not declared
  7 │     print(crumbs);
    │           ^^^^^^
program.tatu:12:5: semantic error: print is a local variable, not a function
  12 │     print(print);
     │     ^^^^^
```

### O que um programa faz

Uma execução dá a cada global o seu valor e chama `main`. Os comandos rodam na ordem em que estão escritos.

**Expressões.** Os operandos são calculados da esquerda para a direita, e os argumentos de uma chamada também, então a
mudança que uma chamada faz numa global é vista pelo que está à direita da chamada, e não pelo que está à esquerda.

- `+`, `-`, `*` e o `-` de um operando guardam os 32 bits mais baixos do resultado: a aritmética dá a volta, e nunca é um
  erro.
- `/` dá o quociente sem a fração, na direção do zero, e `%` o resto com o sinal do operando da esquerda:
  `a == a / b * b + a % b` para todo `b` que não é 0. O menor `int` dividido por -1 é ele mesmo, com resto 0.
- Dividir por 0, com `/` ou `%`, para o programa com um erro durante a execução. Quando o operando da direita é uma
  constante, o compilador já recusa.
- `&&` e `||` calculam o operando da direita só quando o da esquerda não decide: `false && f()` e `true || f()` não
  chamam `f`.

```tatu
int crumbs = 6;

int eat(int n) {
    crumbs = crumbs - n;
    return n;
}

bool bite() {
    print(0 - 1);
    return true;
}

void main() {
    print(crumbs + eat(1) + crumbs);
    print(-7 / 2, -7 % 2, 7 / -2, 7 % -2);
    print(65536 * 65536, 65537 * 65537);
    bool full = false && bite() || true || bite();
    if (full) {
        print(crumbs);
    }
}
```

```text output
12
-3 -1 -3 1
0 131073
5
```

A primeira linha é $6 + 1 + 5$. A terceira tem $2^{32}$, que dá a volta e vira 0, e
$(2^{16} + 1)^2 = 2^{32} + 2^{17} + 1$, que dá a volta e vira $2^{17} + 1$. `bite` nunca é chamada.

**Comandos.**

- Uma local com valor recebe esse valor cada vez que a sua declaração roda. Uma local sem valor começa em 0, ou `false`,
  também a cada vez: num laço, ela é 0 de novo em cada volta.
- `if` roda o seu bloco, ou o do seu `else`, conforme o valor da condição. `while` testa a condição antes de cada volta.
- `return` sai da função na hora. Uma função `void` também volta no fim do corpo. Uma função que devolve `int` ou `bool`
  tem que chegar a um `return` em todos os caminhos. O compilador olha a forma do corpo, que precisa ter, em algum
  ponto, um `return`, um bloco que retorna, um `if` cujos blocos retornam todos, com um `else` no fim, ou um `while`
  cuja condição é uma constante verdadeira.

**Chamadas.** Os parâmetros são variáveis novas que começam com os valores dos argumentos, então mudar um deles não muda
nada para quem chamou. Uma chamada de função que devolve um valor pode ficar como comando, e o valor é descartado.
Funções podem chamar a si mesmas; cada chamada tem os seus próprios parâmetros e locais.

**`print`** recebe um ou mais ints e os escreve em decimal numa linha, com um espaço entre eles.

**O fim.** Quando `main` devolve um `int`, os 8 bits mais baixos dele são o status de saída do programa, que é 0 quando
`main` não devolve nada. Um erro de execução termina o programa com status 1 e uma mensagem na saída de erro.

```tatu
int grow(int tail) {
    tail = tail * 2;
    return tail;
}

int main() {
    int tail = 4;
    print(grow(tail), tail);
    grow(tail);
    while (tail > 2) {
        int scratches;
        scratches = scratches + tail;
        print(scratches);
        tail = tail - 1;
    }
    return 300 - 1;
}
```

```text output
8 4
4
3
exit status 43
```

```tatu
int share(int snacks, int guests) {
    return snacks / guests;
}

void main() {
    int guests = 2;
    while (true) {
        print(share(12, guests));
        guests = guests - 1;
    }
}
```

```text output
6
12
program.tatu:2:19: runtime error: division by zero
  2 │     return snacks / guests;
    │                   ^
```

### O que o compilador e o simulador limitam

A linguagem não põe limite no tamanho de um programa; a implementação põe.

- **Pilha.** O RARS dá a um programa cerca de 4 MiB de pilha, que são umas 260 mil chamadas aninhadas com o menor quadro.
  Além disso a execução para, e o `tatu` diz que a pilha acabou. O interpretador de `--interpret` para em 10 mil chamadas
  aninhadas.
- **Passos.** Uma execução para depois de 20 milhões de instruções no RARS, ou de 10 milhões de passos do interpretador.
- **Tamanho de uma função.** Um quadro tem até 2032 bytes; uma função que precisa de mais, com uns 500 valores vivos
  através de chamadas, é recusada. Uma função com mais de umas mil instruções pode ter um salto longe demais para um
  desvio de RISC-V, e aí o RARS não a monta.

## Os programas de exemplo

| Exemplo | O que calcula | O que usa |
|---|---|---|
| [factorial.tatu](samples/factorial.tatu) | de $0!$ a $12!$, o último que cabe num `int`: as ordens em que capivaras podem formar fila | recursão, um laço |
| [fibonacci.tatu](samples/fibonacci.tatu) | os números de Fibonacci, por recursão, com a contagem das chamadas, e por um laço | uma global, duas chamadas recursivas, o status de saída |
| [gcd.tatu](samples/gcd.tatu) | máximos divisores comuns, pelo algoritmo de Euclides e por subtração: ladrilhos quadrados para o piso de uma cozinha | `%`, `else`, funções `bool`, `&&` |
| [stirling-first.tatu](samples/stirling-first.tatu) | 8 linhas dos números de Stirling do primeiro tipo: capivaras em mesas redondas | `\|\|`, laços aninhados, recursão |
| [stirling-second.tatu](samples/stirling-second.tatu) | 8 linhas do segundo tipo: meias sem par em gavetas iguais | o mesmo |

Os dois triângulos imprimem um valor por linha, uma linha do triângulo depois da outra, porque `print` termina a linha;
esse é também o formato do programa escrito à mão com que eles são comparados.

```text
$ tatu samples
✔ factorial        Factorials by recursion: in how many orders can n capybaras queue for one hot tub?
                   13 lines as expected, with and without the optimiser
✔ fibonacci        Fibonacci numbers, by recursion and by a loop: the armadillo that digs slowly and the one in a hurry.
                   17 lines as expected, with and without the optimiser
✔ gcd              The greatest common divisor, two ways: the largest square tile that covers the armadillo's kitchen floor.
                   6 lines as expected, with and without the optimiser
✔ stirling-first   Stirling numbers of the first kind: the ways to seat n capybaras at k round tables, none of them empty.
                   36 lines as expected, with and without the optimiser
✔ stirling-second  Stirling numbers of the second kind: the ways to put n odd socks in k equal drawers, none of them empty.
                   36 lines as expected, with and without the optimiser
✔ 5 samples compiled, ran in RARS and printed what they should
```

`samples.sh` compila o comando e roda isso, e o status de saída é 1 quando um exemplo não compila, para com um erro ou
imprime outra coisa. Um nome confere um exemplo só: `sh samples.sh gcd`.

## Compilado e escrito à mão

Três exemplos calculam o mesmo que uma rotina escrita à mão em RISC-V, com a mesma recursão:

- os números de Stirling, contra `stirling1_word` e `stirling2_word` dos
  [triângulos de Stirling](../../computer-organization/stirling-triangles/README.pt-BR.md)
  ([lib/words.s](../../computer-organization/stirling-triangles/lib/words.s));
- o fatorial, contra `factorial` dos [exercícios de RISC-V](../../computer-organization/riscv/README.pt-BR.md)
  ([lib/recursion.s](../../computer-organization/riscv/lib/recursion.s)). Aquela rotina fica no conjunto base de
  instruções, que não tem multiplicação, e chama um `multiply` feito de deslocamentos e somas. O compilador escreve `mul`,
  da extensão M. Para a comparação não ser só sobre isso, há uma terceira versão,
  [hand/factorial_mul.s](hand/factorial_mul.s), à mão e com `mul`.

`tatu compare` roda cada versão com `rars-trace`, confere que todas imprimem o mesmo e conta a partir dos traços. "The
routine" conta o que a própria rotina executou, com `multiply` para a versão que o chama; "the whole program" soma os
laços, a impressão e, nas versões à mão, a leitura do tamanho. As instruções são instruções de máquina, um quadro
(*frame*) está em bytes, e a pilha (*stack*) é quanto `sp` desceu abaixo do seu primeiro valor, em pedaços inteiros de 16
bytes.

### Os números de Stirling do segundo tipo

```text
$ tatu compare stirling-second
━━ Stirling numbers of the second kind, 8 rows
✔ the 3 versions print the same 36 lines

  the routine             instructions  frame  calls    run  run per call  loads  stores
  ──────────────────────────────────────────────────────────────────────────────────────
  by hand                           27     16    968  12471          12.9   1864    1864
  compiled                          36     32    968  24697          25.5   4840    4840
  compiled, no optimiser            37     32    968  25163          26.0   4840    4840

  the whole program         run  loads  stores  stack
  ───────────────────────────────────────────────────
  by hand                 12939   1864    1864    112
  compiled                25226   4845    4845    288
  compiled, no optimiser  25692   4845    4845    288

  hit rate by cache size                accesses     64 B    128 B    256 B    512 B   1024 B
  ───────────────────────────────────────────────────────────────────────────────────────────
  by hand, all accesses                    16667  62.41 %  82.28 %  99.04 %  99.84 %  99.84 %
  compiled, all accesses                   34916  67.18 %  82.71 %  96.25 %  99.89 %  99.89 %
  compiled, no optimiser, all accesses     35382  64.89 %  80.74 %  94.87 %  99.89 %  99.90 %
  by hand, fetches                         12939  64.29 %  85.91 %  99.10 %  99.86 %  99.86 %
  compiled, fetches                        25226  69.94 %  83.65 %  97.86 %  99.92 %  99.92 %
  compiled, no optimiser, fetches          25692  66.74 %  81.03 %  96.74 %  99.92 %  99.93 %
  by hand, data                             3728  55.87 %  69.66 %  98.82 %  99.79 %  99.79 %
  compiled, data                            9690  60.00 %  80.27 %  92.07 %  99.79 %  99.81 %
  compiled, no optimiser, data              9690  60.00 %  79.98 %  89.91 %  99.79 %  99.81 %

  misses by cache size    accesses   64 B  128 B  256 B  512 B  1024 B
  ────────────────────────────────────────────────────────────────────
  by hand                    16667   6265   2954    160     26      26
  compiled                   34916  11460   6036   1308     40      37
  compiled, no optimiser     35382  12421   6813   1815     40      37
```

- **Instruções.** A rotina compilada tem 36 instruções contra 27, e executa 1,98 vez o que a outra executa. O otimizador
  economiza uma: o segundo `n - 1`.
- **Para onde elas vão.** São 968 chamadas, e 502 delas voltam na hora, porque $k = n$ ou $k = 0$. À mão, uma chamada
  dessas testa e volta, em 3 ou 4 instruções, sem quadro. A rotina compilada monta o quadro antes de olhar qualquer coisa,
  e gasta 19 ou 20. Uma chamada que continua gasta 23 à mão e 32 compilada. O
  [texto de conceitos](../notes/compiled-and-hand-written-code.pt-BR.md) conta cada uma, e um teste confere que as somas dão
  exatamente os números da tabela.
- **Pilha.** A rotina compilada salva cinco registradores, com o ponteiro de quadro entre eles, e a feita à mão, quatro.
  Cinco palavras não cabem em 16 bytes, então o quadro compilado tem 32. As chamadas que voltam na hora também têm
  quadro, então a pilha desce um quadro a mais, e `main` também tem um.
- **Leituras e escritas.** 5 de cada em toda chamada, contra 4 nas chamadas que continuam: 2,6 vezes.
- **Cache.** Com 512 bytes ou mais, os dois programas cabem quase inteiros e mais de 99,8 % dos acessos acertam. A taxa do
  programa compilado é até um pouco maior, e mesmo assim ele tem mais faltas, porque faz o dobro de acessos. Com 256
  bytes o código e os quadros feitos à mão ainda cabem, com 160 faltas; os do programa compilado não, com 1308. Com 64
  bytes o programa compilado tem de novo a taxa maior, e quase o dobro das faltas.

`tatu beside stirling-second` imprime as duas rotinas lado a lado. Os números do primeiro tipo executam o mesmo número de
instruções, 12471 à mão e 24697 compilado: `tatu compare stirling-first`.

### O fatorial

```text
$ tatu compare factorial
━━ Factorials by recursion, 0! to 12!
✔ the 4 versions print the same 13 lines

  the routine               instructions  frame  calls   run  run per call  loads  stores
  ───────────────────────────────────────────────────────────────────────────────────────
  by hand, shifts and adds            26     16     79  2611          33.1    158     158
  by hand, with mul                   15     16     79   910          11.5    132     132
  compiled                            21     16     79  1449          18.3    237     237
  compiled, no optimiser              21     16     79  1449          18.3    237     237

  the whole program          run  loads  stores  stack
  ────────────────────────────────────────────────────
  by hand, shifts and adds  2748    158     158    192
  by hand, with mul         1047    132     132    176
  compiled                  1624    241     241    208
  compiled, no optimiser    1624    241     241    208

  hit rate by cache size                  accesses     64 B    128 B    256 B    512 B   1024 B
  ─────────────────────────────────────────────────────────────────────────────────────────────
  by hand, shifts and adds, all accesses      3064  79.37 %  91.42 %  96.41 %  99.22 %  99.22 %
  by hand, with mul, all accesses             1311  83.30 %  88.79 %  97.48 %  98.55 %  98.55 %
  compiled, all accesses                      2106  74.07 %  87.80 %  95.25 %  98.77 %  98.77 %
  compiled, no optimiser, all accesses        2106  74.07 %  87.80 %  95.25 %  98.77 %  98.77 %
  by hand, shifts and adds, fetches           2748  82.28 %  95.27 %  97.67 %  99.56 %  99.56 %
  by hand, with mul, fetches                  1047  91.69 %  93.12 %  98.19 %  99.24 %  99.24 %
  compiled, fetches                           1624  75.49 %  91.81 %  96.31 %  99.20 %  99.20 %
  compiled, no optimiser, fetches             1624  75.49 %  91.81 %  96.31 %  99.20 %  99.20 %
  by hand, shifts and adds, data               316  54.11 %  57.91 %  85.44 %  96.20 %  96.20 %
  by hand, with mul, data                      264  50.00 %  71.59 %  94.70 %  95.83 %  95.83 %
  compiled, data                               482  69.29 %  74.27 %  91.70 %  97.30 %  97.30 %
  compiled, no optimiser, data                 482  69.29 %  74.27 %  91.70 %  97.30 %  97.30 %

  misses by cache size      accesses  64 B  128 B  256 B  512 B  1024 B
  ─────────────────────────────────────────────────────────────────────
  by hand, shifts and adds      3064   632    263    110     24      24
  by hand, with mul             1311   219    147     33     19      19
  compiled                      2106   546    257    100     26      26
  compiled, no optimiser        2106   546    257    100     26      26
```

- O fatorial compilado executa 0,55 vez as instruções da versão com deslocamentos e somas, porque um `mul` substitui um
  laço sobre os bits de $n$. Contra a versão com `mul`, ele executa 1,59 vez as instruções.
- O otimizador não muda nada: a rotina não tem constante para dobrar nem expressão calculada duas vezes.
- As três têm quadros de 16 bytes. A compilada usa três palavras dele, com um ponteiro de quadro, e as outras duas. A
  versão com `mul` não monta quadro para a última chamada, e são esses os 16 bytes de pilha entre as duas feitas à mão; os
  outros 16 são o quadro do `main` compilado.
- Com 64 bytes de cache, os dados do programa compilado acertam mais do que os dos outros, e as instruções dele, menos. Ele
  faz mais acessos aos mesmos quadros, que acertam depois que o quadro está na cache.

### Mais e menos linhas

A diferença não some quando o triângulo cresce, porque quase todo o trabalho está nas chamadas:

| Linhas do segundo tipo | Chamadas | Executadas à mão | Executadas, compilado | Razão | Pilha à mão | Pilha, compilado |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 42 | 457 | 1017 | 2,23 | 48 | 160 |
| 8 | 968 | 12471 | 24697 | 1,98 | 112 | 288 |
| 12 | 16278 | 214917 | 418665 | 1,95 | 176 | 416 |

As colunas das executadas contam só a rotina, e vêm de `tatu compare --size N stirling-second`; a razão tende a
$103/53 \approx 1{,}94$.

## Realce num editor

[editor/vscode/](editor/vscode/) é uma extensão do Visual Studio Code com uma gramática TextMate, os pares de parênteses e
chaves e os comentários de Tatu. Para usar, copie a pasta para as extensões do editor, como
`~/.vscode/extensions/tatu-language`, e abra o editor de novo; os arquivos `.tatu` passam a abrir com cores. Outros
editores que leem gramáticas TextMate usam só o
[syntaxes/tatu.tmLanguage.json](editor/vscode/syntaxes/tatu.tmLanguage.json).

## Conceitos

- **A definição de uma linguagem.** As regras léxicas dizem quais caracteres formam um token; a gramática, quais tokens
  formam um programa; a semântica, quais desses programas são válidos e o que cada um faz. Uma referência tem que decidir
  o que a gramática não decide, como a ordem do cálculo e o que dá um estouro.
- **Precedência na gramática.** Uma regra por nível, cada uma escrita com a seguinte, faz o `*` pegar os operandos antes do
  `+`; a recursão à esquerda faz `1 - 2 - 3` agrupar pela esquerda.
- **Contagens estáticas e dinâmicas.** As instruções escritas são o tamanho do código; as executadas são o trabalho dele, e
  um trecho curto dentro de uma recursão conta milhares de vezes.
- **Quadros.** Um quadro montado só onde uma chamada precisa dele não custa nada às chamadas que não precisam; um compilador
  que o monta na entrada paga por ele em todas.
- **Taxa de acerto e faltas.** A taxa de acerto é uma fração dos acessos. Entre programas com números diferentes de acessos,
  o de taxa maior ainda pode ter mais faltas.

A explicação completa está em dois textos:
[Definir uma linguagem: tokens, gramática e significado](../notes/language-definition.pt-BR.md) e
[Código compilado e código escrito à mão, medidos](../notes/compiled-and-hand-written-code.pt-BR.md).

## Testes

- **A referência** ([reference/reference_test.go](reference/reference_test.go)) lê este README e a versão em inglês. Cada
  programa deles é compilado e rodado no RARS, com e sem o otimizador, e pelo interpretador, e tem que imprimir o que vem
  depois dele, ou dar aqueles erros. Os tokens têm que ser as regras de
  [tatu.lex](../../theory-of-computation/lexer-generator/examples/tatu.lex), na ordem delas; a gramática tem que ter as
  produções de [tatu.grammar](../front-end/examples/tatu.grammar); a tabela de operadores é conferida com as árvores do
  analisador sintático e os tipos da análise semântica, para todos os pares de operadores. Cada comando `$ tatu` é rodado e
  tem que imprimir o texto abaixo dele, então os números medidos são os deste compilador.
- **Os exemplos** ([samples/samples_test.go](samples/samples_test.go)): os textos esperados são calculados de outro jeito, com
  os inteiros de `math/big`, e os dos triângulos são os gravados para os programas escritos à mão.
- **As medidas** ([measure/measure_test.go](measure/measure_test.go)): endereços, quadros e contagens num programa resolvido à
  mão; todas as versões de cada comparação imprimem o mesmo nos tamanhos 1, 4 e 8; as chamadas são as que a aritmética
  dá; as instruções executadas são as da contagem à mão do texto de conceitos; o programa à mão custa o que os triângulos
  de Stirling gravaram.
- **Erros e cores** ([diagnose/diagnose_test.go](diagnose/diagnose_test.go)): a marca sob tabulações, acentos e o fim do
  programa; um programa para cada dica; as cores não mudam nada além das cores.
- **Realce** ([editor/editor_test.go](editor/editor_test.go)): a gramática TextMate é aplicada como um editor a aplica e
  comparada com o analisador léxico, em todos os programas do compilador e em milhares de listas aleatórias de tokens.
- **O comando** ([internal/cli/cli_test.go](internal/cli/cli_test.go)): de onde vem um programa, status de saída, enganos, cores
  e `NO_COLOR`. `TestDemo` toca a demonstração, a execução de ponta a ponta, cujos nove passos falham quando a saída deles
  não é o que descrevem.

```sh
./run compilers/tatu-language test
```

Quando a mudança numa saída é desejada, `go test ./reference -update` escreve de novo as saídas nos dois READMEs, e
`git diff` mostra o que mudou. `test.sh` liga `TATU_REQUIRE_RARS`, para que na imagem a falta do RARS faça os testes
falharem em vez de serem pulados.

## Limitações

- Um programa em Tatu não lê entrada, e `print` escreve linhas inteiras de ints: um triângulo com uma linha por linha não
  pode ser impresso sem um `print` para cada comprimento.
- A comparação é entre um compilador e um jeito de escrever cada rotina à mão, nos exemplos deste trabalho. Ela conta
  instruções e faltas na cache, e não ciclos: não há pipeline, e toda instrução conta o mesmo, `mul` também.
  O [simulador de pipeline](../../computer-organization/pipeline-simulator/README.pt-BR.md) conta os ciclos de
  `factorial`, `gcd` e `stirling-second`.
- As versões escritas à mão leem o tamanho da entrada padrão e os exemplos o têm no código, então os programas inteiros
  diferem em algumas instruções além da rotina; a tabela da rotina não tem essa diferença.
- `tatu compare` conhece três exemplos. `gcd` não tem versão à mão neste repositório, e o `fibonacci` dos exercícios de
  RISC-V conta as chamadas dentro da rotina, então não é comparado.
- Quando a pilha acaba ou os passos terminam, `tatu run` diz isso e não mostra o que o programa já tinha impresso.
- O realce pinta como comentário um `/*` que nunca fecha, onde o analisador léxico lê dois operadores. A extensão não foi
  aberta num editor: os testes aplicam as expressões dela linha a linha, com as regras de gramáticas TextMate que ela usa.
- O assembly foi rodado só no RARS, e não no Ripes.

## Além do trabalho

- **Um lugar para experimentar.** `tatu run` compila e roda um arquivo, um exemplo, a entrada padrão ou `--text` num passo
  só, com erros coloridos, uma marca sob o lugar e dicas para catorze enganos comuns. `--stats` acrescenta o que a
  execução custou, e `--interpret` roda sem o RARS. `tatu show` imprime um programa em cores.
- **Realce de sintaxe** para o Visual Studio Code e outros editores, conferido com o analisador léxico.
- **Uma referência testada.** Os exemplos, a gramática, os tokens, os operadores e as tabelas medidas são conferidos cada vez
  que os testes rodam.
- **Um segundo fatorial à mão**, com `mul`, para o conjunto de instruções e o compilador não se misturarem num número só.
- **Cinco tamanhos de cache, e as faltas ao lado das taxas de acerto**, `--size N` para outros tamanhos e `--traces DIR` para
  guardar os traços para o [simulador de cache](../../computer-organization/cache-simulator/README.pt-BR.md):

  ```sh
  ./run compilers/tatu-language run compare --traces build/traces stirling-second
  ./run computer-organization/cache-simulator run compare ../../compilers/tatu-language/build/traces/stirling-second-8-compiled.trace --cache-size 256
  ```

- **As duas rotinas lado a lado**, com `tatu beside factorial`.
- **Uma demonstração.** `./run compilers/tatu-language demo` toca nove passos, de um programa em cores até a comparação. Ela
  para se um passo imprime outra coisa além do que descreve; `--no-color` ou `NO_COLOR` desliga as cores.

## Referências

- AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. *Compiladores: princípios, técnicas e ferramentas*. 2. ed.
  Pearson Addison Wesley, 2008. Tokens e definições regulares, gramáticas e precedência, escopos, quadros e sequências
  de chamada.
- PATTERSON, D. A.; HENNESSY, J. L. *Computer organization and design RISC-V edition: the hardware software
  interface*. 2nd ed. Morgan Kaufmann/Elsevier, 2021. Procedimentos, registradores e a pilha do RISC-V, e caches.

Veja as [referências de compiladores](../../docs/references/compilers.md).
