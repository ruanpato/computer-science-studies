[English](README.md) · **Português**

# Análise semântica: árvore sintática anotada e esquema de tradução

A segunda etapa do compilador deste repositório: ela recebe a árvore de derivação que o
[front end](../front-end/README.pt-BR.md) constrói para um programa Tatu e avalia sobre ela um esquema de
tradução dirigida pela sintaxe. Cada produção da gramática tem as suas regras semânticas; atributos
herdados levam o escopo e a função em volta para baixo na árvore, atributos sintetizados levam tipos,
valores constantes e nós para cima. No caminho, as regras preenchem uma tabela de símbolos com escopos
aninhados, checam os tipos, informam cada erro semântico com a linha e a coluna e constroem a árvore
sintática anotada a partir da qual o back end gera código. O comando `sema` mostra cada peça: os
atributos, as regras, os seus grafos de dependência, o cálculo passo a passo, a tabela de símbolos e a
árvore anotada.

| | |
|---|---|
| Área | [Compiladores](../README.pt-BR.md) |
| Linguagem e ferramentas | Go 1.27, só a biblioteca padrão; o analisador sintático de `compilers/front-end` |
| Roda em | `go` |

O trabalho é em Go, como o front end e o gerador de analisadores léxicos antes dele, para importar o
analisador sintático como pacote e ser importado, por sua vez, pelo back end.

## O que pede

A análise semântica do compilador: o que a gramática não consegue dizer sobre um programa é checado por
regras presas às suas produções.

- Definir os atributos de cada símbolo da gramática e as regras semânticas de cada produção.
- Manter uma tabela de símbolos com escopos aninhados para variáveis e funções.
- Avaliar atributos sintetizados e herdados sobre a árvore sintática.
- Checar os tipos de expressões, atribuições, condições e chamadas.
- Informar nomes não declarados, nomes declarados duas vezes e tipos incompatíveis, com a linha e a coluna.
- Imprimir a árvore anotada com os valores dos atributos de cada nó.
- Explicar o esquema de tradução, acompanhando um programa da árvore até as suas anotações.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.md) para a primeira configuração):

```sh
./run compilers/semantic-analysis test     # gofmt, go vet e todos os testes
./run compilers/semantic-analysis demo     # um roteiro por todos os comandos, sem entrada
./run compilers/semantic-analysis run tree examples/winter.tatu        # a árvore sintática anotada
./run compilers/semantic-analysis run check examples/mistakes.tatu     # cada erro semântico, com o seu lugar
./run compilers/semantic-analysis shell    # abre um shell na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativamente

O módulo precisa do front end, do gerador de analisadores léxicos e do kit de autômatos ao lado dele, como
neste repositório: o seu `go.mod` aponta para eles com linhas `replace`.

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | Go 1.27 ou mais novo | `cd compilers/semantic-analysis && go test ./... && go run ./cmd/sema demo` |
| macOS | Go 1.27 ou mais novo (`brew install go`) | `cd compilers/semantic-analysis && go test ./... && go run ./cmd/sema demo` |
| Windows | Go 1.27 ou mais novo (`winget install GoLang.Go`) | `cd compilers\semantic-analysis; go test ./...; go run ./cmd/sema demo` |

### Comandos

```text
check FILE...      the semantic errors of each program, or a summary (exit status 1 on errors)
tree FILE          the annotated syntax tree (--positions; --cst: the annotated parse tree)
symbols FILE       the symbol table: each scope, with its symbols, their kinds, types and slots
trace FILE         the evaluation node by node (--copies: the copy rules too)
dot FILE           the annotated syntax tree for Graphviz
run FILE           run main by walking the annotated tree
attributes         the attributes of each grammar symbol, inherited or synthesized
scheme [WHICH]     the semantic rules of a production, a non-terminal or all (--inline: in braces)
deps N             the dependency graph of production N and an order of evaluation (--dot)
```

`--text TEXT` lê um programa da linha de comando em vez de um arquivo. Erros saem com status 1 (um
programa com erros) ou 2 (uma linha de comando errada) e dizem o que fazer em seguida. As cores se desligam
com `--no-color` ou com a variável `NO_COLOR`. Os programas de exemplo estão em [examples](examples/) e nos
[exemplos do front end](../front-end/examples/); os dois conjuntos vêm embutidos no `sema`, então um nome
como `examples/first-burrow.tatu` que não está no disco é lido deles.

## As regras de Tatu

A gramática é a do [front end](../front-end/README.pt-BR.md#a-gramática-de-tatu). A análise semântica
acrescenta:

- **Tipos.** `int` é um inteiro com sinal de 32 bits em complemento de dois, cujas operações dão a volta;
  a divisão trunca em direção a zero. `bool` é `true` ou `false`. `void` é só o resultado de uma função.
- **Operadores.** `+ - * / %` e o `-` unário recebem ints e dão um int; `< <= > >=` recebem ints e dão um
  bool; `== !=` recebem dois valores do mesmo tipo; `&& || !` recebem bools. Uma divisão ou um resto pela
  constante 0 é erro.
- **Escopos.** O escopo do programa guarda `print` e todas as funções e globais, então uma função pode
  chamar outra declarada abaixo dela, e duas funções podem chamar uma à outra. Cada função tem um escopo
  para os seus parâmetros e o seu corpo; cada bloco dentro dela abre mais um. Uma declaração interna
  esconde uma externa de mesmo nome; duas declarações de um nome no mesmo escopo são erro, e uma local que
  repete um parâmetro também. Uma local existe a partir do fim da sua declaração: `int naps = naps + 1;`
  lê um `naps` de fora.
- **Globais** têm um valor inicial constante: literais e operadores, sem nomes nem chamadas. A análise o
  calcula. **Locais** sem valor começam em 0.
- **Funções.** Uma chamada recebe tantos argumentos quantos parâmetros a função tem, cada um do tipo do
  parâmetro. Uma função que retorna `int` ou `bool` precisa retornar um valor desse tipo em todo caminho;
  uma função `void` retorna sem valor e não pode fazer parte de uma expressão.
- **`print`** é embutida: recebe um ou mais ints e os escreve numa linha, separados por espaços.
- **`main`** precisa existir, não ter parâmetros e retornar `int` ou `void`.

## O esquema de tradução

### Atributos

| Símbolo | Herdados | Sintetizados |
|---|---|---|
| `program` | | `node` |
| `decls` | `env`: o escopo do programa | `sigs`: o nome e o tipo de cada declaração; `nodes` |
| `decl` | `env` | `sig`, `node` |
| `type` | | `type` |
| `params`, `param` | `env`: o escopo da função | `types` ou `type`; `nodes` ou `node` |
| `block` | `env`; `fn`: a função; `fresh`: se abre um escopo | `returns`: todo caminho retorna; `node` |
| `stmts`, `stmt`, `if` | `env`, `fn` | `returns`; `nodes` ou `node` |
| `expr` … `primary` (8 níveis) | `env` | `type`; `val`: o valor constante ou ⊥; `node` |
| `call`, `args` | `env` | `type` ou `types`; `node` ou `nodes` |
| `IDENT`, `NUMBER` | | `lexeme`, `lexval`, vindos do analisador léxico |

`sema attributes` os imprime com os seus significados.

### Regras

As 60 produções têm as suas regras em [sema/rules.go](sema/rules.go), escritas como equações: `X.a = …`
define um atributo, e as outras linhas são ações, uma checagem que informa um erro ou uma declaração na
tabela de símbolos. `sema scheme` as imprime; `sema scheme --inline` as escreve como esquema de tradução,
com cada ação onde uma passada da esquerda para a direita a encontra. Três delas:

```text
$ sema scheme 16
 16  stmt → type IDENT "=" expr ";"  @Local
       before expr    expr.env = stmt.env
       at the end     check type.type ≠ void and expr.type = type.type
                      declare(stmt.env, IDENT.lexeme, local, type.type)
                      stmt.returns = false
                      stmt.node = Local(expr.node)

$ sema scheme 40
 40  sum → sum₁ "+" product  @Add
       before sum₁    sum₁.env = sum.env
       before product product.env = sum.env
       at the end     check sum₁.type = int and product.type = int
                      sum.type = int
                      sum.val = fold(+, sum₁.val, product.val)
                      sum.node = Add(sum₁.node, product.node)

$ sema scheme 13
 13  block → "{" stmts "}"  @Block
       before stmts   stmts.env = if block.fresh then scope(block.env) else block.env
                      stmts.fn = block.fn
       at the end     block.returns = stmts.returns
                      block.node = Block(stmts.nodes)
```

A definição é L-atribuída: nenhum atributo herdado depende de um símbolo à sua direita, o que um teste
verifica nas 60 produções, então uma passada em profundidade da esquerda para a direita calcula quase tudo.
A exceção é `program → decls`: o escopo do programa, `decls.env`, é construído a partir de `decls.sigs`,
que o próprio `decls` sintetiza. É isso que deixa uma função chamar outra declarada abaixo dela, e custa uma
passada: o avaliador primeiro visita as declarações só pelas suas assinaturas, depois por todo o resto.
`sema deps 1` mostra isso, e `sema deps 40` o grafo de dependência de uma soma.

### Um programa, da árvore às suas anotações

A primeira toca do tatu, do front end:

```text
// The armadillo's first burrow: two rooms, and three more on each of four levels.
int main() {
    int rooms = 2 + 3 * 4;
    return rooms;
}
```

`sema trace` acompanha o cálculo. `→` entra num nó da árvore de derivação com os atributos herdados que o
pai lhe deu, `←` sai dele com os sintetizados; as regras que só copiam atributos, como `expr → and`, ficam
de fora (`--copies` as mostra).

```text
$ sema trace examples/first-burrow.tatu
→ 1 program → decls
  pass 1: decls.sigs, the names and types of the declarations
  function main: int()
  pass 2: every other attribute, depth first, from left to right
  → 3 decls → decl  ↓ env=program
    → 5 decl → type IDENT "(" ")" block  ↓ env=program
      → 7 type → INT
      ← 7 type → INT  ↑ type=int
      → 13 block → "{" stmts "}"  ↓ env=function main fn=main fresh=false
        → 14 stmts → stmts stmt  ↓ env=function main fn=main
          → 14 stmts → stmts stmt  ↓ env=function main fn=main
            → 15 stmts → ε  ↓ env=function main fn=main
            ← 15 stmts → ε  ↑ returns=false nodes=[]
            → 16 stmt → type IDENT "=" expr ";"  ↓ env=function main fn=main
              → 7 type → INT
              ← 7 type → INT  ↑ type=int
              → 40 sum → sum "+" product  ↓ env=function main
                → 50 primary → NUMBER  ↓ env=function main
                ← 50 primary → NUMBER  ↑ type=int val=2 node=Number 2
                → 43 product → product "*" unary  ↓ env=function main
                  → 50 primary → NUMBER  ↓ env=function main
                  ← 50 primary → NUMBER  ↑ type=int val=3 node=Number 3
                  → 50 primary → NUMBER  ↓ env=function main
                  ← 50 primary → NUMBER  ↑ type=int val=4 node=Number 4
                ← 43 product → product "*" unary  ↑ type=int val=12 node=Mul
              ← 40 sum → sum "+" product  ↑ type=int val=14 node=Add
              declare(function main, rooms, local, int): slot 0
            ← 16 stmt → type IDENT "=" expr ";"  ↑ returns=false node=Local rooms
          ← 14 stmts → stmts stmt  ↑ returns=false nodes=[Local rooms]
          → 22 stmt → "return" expr ";"  ↓ env=function main fn=main
            → 53 primary → IDENT  ↓ env=function main
            ← 53 primary → IDENT  ↑ type=int val=⊥ node=Name rooms
          ← 22 stmt → "return" expr ";"  ↑ returns=true node=Return
        ← 14 stmts → stmts stmt  ↑ returns=true nodes=[Local rooms, Return]
      ← 13 block → "{" stmts "}"  ↑ returns=true node=Block
    ← 5 decl → type IDENT "(" ")" block  ↑ sig=main: int() node=Function main
  ← 3 decls → decl  ↑ sigs=[main] nodes=[Function main]
← 1 program → decls  ↑ node=Program
```

Passo a passo:

1. A passada 1 lê a única declaração e põe `main: int()` no escopo do programa.
2. `decl → type IDENT "(" ")" block` abre o escopo de `main` e o entrega ao corpo com `fn=main` e
   `fresh=false`, então o corpo divide o escopo dos parâmetros (que aqui não existem).
3. Em `int rooms = 2 + 3 * 4;` a expressão recebe `env` primeiro. As folhas sintetizam `type=int` e os
   seus valores; `product` calcula `3 * 4` como 12 e `sum` calcula `2 + 12` como 14. Só então `rooms` é
   declarada, na posição 0 de `main`, e a checagem `int = int` passa.
4. `return rooms;` procura `rooms` em `env` e acha a local; o seu valor não é conhecido antes de o
   programa rodar (`val=⊥`). A checagem compara o seu tipo com `fn`, que retorna int, e o comando sintetiza
   `returns=true`.
5. `stmts` junta `returns=false` e `returns=true` em true, então o corpo de `main` sempre retorna, e a
   checagem da função passa.

O resultado é a árvore sintática anotada:

```text
$ sema tree --positions examples/first-burrow.tatu
Program  @2:1
└── Function main  type=int()  locals=1  returns=true  @2:5
    └── Block  scope=function main  returns=true  @2:12
        ├── Local rooms  type=int  slot=0  @3:9
        │   └── Add  type=int  value=14  @3:19
        │       ├── Number 2  type=int  value=2  @3:17
        │       └── Mul  type=int  value=12  @3:23
        │           ├── Number 3  type=int  value=3  @3:21
        │           └── Number 4  type=int  value=4  @3:25
        └── Return  returns=true  @4:5
            └── Name rooms  type=int  of=local rooms (slot 0)  @4:12

$ sema symbols examples/first-burrow.tatu
  scope            name   kind      type            slot  declared
  ────────────────────────────────────────────────────────────────
  program          print  built-in  void(int, ...)  —     —
                   main   function  int()           0     2:5
    function main  rooms  local     int             0     3:9

parameters+locals of each function: main 0+1
```

`sema tree --cst` imprime a árvore de derivação anotada: cada nó da árvore de derivação com `↓` os seus
atributos herdados e `↑` os sintetizados.

### Erros

```text
$ sema check examples/mistakes.tatu
examples/mistakes.tatu:3:6: semantic error: the initial value of the global deep must be a constant: literals and operators, without names or calls
  bool deep = burrows > 2;
       ^
examples/mistakes.tatu:6:9: semantic error: the condition of if must be bool, not int
      if (depth) { return 1; }
          ^
examples/mistakes.tatu:7:5: semantic error: depth is int, but the value assigned to it is bool
      depth = true;
      ^
examples/mistakes.tatu:8:12: semantic error: the function snore is not declared
      return snore(depth);
             ^
examples/mistakes.tatu:12:19: semantic error: dig takes 1 argument, not 2
      int burrows = dig(1, 2);
                    ^
examples/mistakes.tatu:13:9: semantic error: burrows is already declared in this scope, as the local at 12:9
      int burrows = 0;
          ^
examples/mistakes.tatu:14:19: semantic error: the operands of + must be int, but the right one is bool
      print(burrows + deep);
                    ^
✘ examples/mistakes.tatu: 7 semantic errors
```

A análise continua depois de um erro e informa todos. Uma expressão cujo erro já foi informado recebe o
tipo de erro, escrito `?`, que combina com qualquer tipo, então um nome não declarado dá um erro só, e não
mais um para cada operador acima dele. Um programa que não passa pelo analisador sintático recebe o erro do
front end.

## Usando a árvore anotada no back end

O pacote [sema](sema/) analisa um programa numa chamada. Outro módulo Go do repositório o importa com
linhas `replace` para este módulo, o front end, o gerador de analisadores léxicos e o kit de autômatos,
como o [go.mod](go.mod) deste módulo faz para os três últimos.

```go
res, err := sema.Analyse(src, sema.Options{})
// err is a tatu.LexicalErrors or a *parser.SyntaxError from the front end (res is nil), or
// sema.Errors, each with Pos and Message (res holds the tree, with types.Error where mistakes are).
if err != nil {
	return err
}
tree := res.Tree    // *annotated.Node, kind annotated.Program
table := res.Table  // *symtab.Table
```

[annotated.Node](annotated/annotated.go) tem um `Kind`, uma `Pos`, `Children` e as anotações:

| Kind | Filhos | Anotações |
|---|---|---|
| `Program` | os nós `Global` e `Function`, na ordem do código | `Scope`: o escopo do programa |
| `Global` | o seu valor inicial | `Sym`: a global, com `Slot` e `Value`; `Type`; `Const`, `Value` |
| `Function` | um `Param` por parâmetro, depois o `Block` do corpo | `Sym`: a função, com `Sig`, `Params` e `Locals`; `Type`: o resultado; `Scope`; `Returns` |
| `Param` | nenhum | `Sym`, `Type` |
| `Block` | os seus comandos | `Scope`: o escopo que abre (o corpo de uma função tem o escopo da função); `Returns` |
| `Local` | o seu valor inicial, ou nenhum, e então começa em 0 | `Sym`: a local, com `Slot`; `Type` |
| `Assign` | o valor | `Sym`: a variável; `Type` |
| `If` | a condição, o `Block` e o else: um `Block`, um `If` ou nada | `Returns` |
| `While` | a condição e o `Block` | `Returns` |
| `Return` | o valor, ou nada | `Sym`: a função de onde retorna; `Returns` |
| `Call` | os argumentos | `Sym`: a função, ou a embutida `print`; `Type`: o resultado |
| `Or` … `Ge` | os dois operandos | `Type`: bool; `Const`, `Value` quando o valor é conhecido |
| `Add` … `Mod` | os dois operandos | `Type`: int; `Const`, `Value` |
| `Not`, `Neg` | o operando | `Type`; `Const`, `Value` |
| `Name` | nenhum | `Sym`: a variável; `Type` |
| `Number`, `True`, `False` | nenhum | `Type`; `Const`; `Value` (um bool é 1 ou 0) |

Todo nó tem a posição do seu operador, palavra-chave ou nome, a mesma da árvore abstrata do front end. Um
[symtab.Symbol](symtab/symtab.go) diz onde uma variável mora: uma global pelo seu `Slot` entre as globais,
com o seu `Value` inicial; um parâmetro pelo seu `Slot` entre os parâmetros da sua função; uma local pelo
seu `Slot` entre todas as locais da sua função, qualquer que seja o bloco que a declara, então
`len(f.Locals)` é o número de palavras que o registro de ativação precisa para as locais. Duas variáveis
de mesmo nome são símbolos diferentes, então o back end as distingue pelo ponteiro ou pelo `ID`.

[annotated.Fold](annotated/annotated.go) calcula um operador sobre dois ints como o RV32 faz, e o
[interpretador](interp/interp.go) executa um programa percorrendo a árvore: `sema run` o usa, e o
[back end](../back-end/README.pt-BR.md) compara com ele a saída do seu código RISC-V.

## Conceitos

- **Atributos sintetizados e herdados.** Um atributo sintetizado de um nó é calculado a partir dos seus
  filhos, como o tipo de uma soma a partir dos tipos dos operandos; um herdado, a partir do pai e dos
  irmãos, como o escopo de um comando.
- **SDD e SDT.** Uma definição dirigida pela sintaxe prende equações às produções; um esquema de tradução
  as coloca como ações dentro dos corpos. Uma definição L-atribuída vira um esquema de tradução que uma
  passada em profundidade da esquerda para a direita executa.
- **Grafos de dependência.** As equações de uma produção dizem que atributo é calculado a partir de qual;
  uma ordem topológica do grafo é uma ordem de cálculo, e um ciclo quer dizer que não há nenhuma.
- **Tabela de símbolos.** Uma árvore de escopos, cada um um mapa de nomes para símbolos; um nome é
  procurado do escopo mais interno para fora. Entrar num bloco abre um escopo; sair dele o fecha.
- **Checagem de tipos.** Cada operador, atribuição, condição, chamada e retorno checa os tipos que as
  regras sintetizaram; o tipo de erro impede que um engano cause outros.

A explicação completa está em [Análise semântica: atributos, esquemas de tradução e checagem de tipos](../notes/semantic-analysis.pt-BR.md).

## Testes

- **O esquema** ([sema/scheme_test.go](sema/scheme_test.go)): cada uma das 60 produções tem uma regra;
  cada regra define cada atributo sintetizado da sua cabeça e cada atributo herdado do seu corpo
  exatamente uma vez e só lê atributos que os seus símbolos têm; a definição é L-atribuída, com a única
  equação que precisa de uma passada antes; os índices dos símbolos repetidos; o grafo de dependência de
  uma soma e o lugar das ações de uma local, desenhados à mão.
- **Programas válidos** ([sema/sema_test.go](sema/sema_test.go)): as árvores anotadas esperadas, com cada
  atributo e posição, dos programas de [sema/testdata/valid](sema/testdata/valid/), dos exemplos deste
  trabalho e do front end, e do programa do gerador de analisadores léxicos.
- **Erros semânticos**: os 43 programas de [sema/testdata/errors.txt](sema/testdata/errors.txt), cada um com
  os erros escritos à mão: nomes não declarados, nomes declarados duas vezes, cada tipo de incompatibilidade
  de tipos, chamadas, retornos, retornos que faltam, `main`, globais que não são constantes, divisão por
  zero e números grandes demais.
- **Atributos calculados à mão**: valores constantes em 32 bits, que declaração cada uso de um nome
  significa em quatro escopos aninhados, as posições, e o atributo `returns` de cada tipo de comando.
- **Comparação com o front end**: a árvore anotada de cada programa válido tem a forma e as posições da
  árvore abstrata que o front end deriva da mesma árvore de derivação.
- **Comparação com uma referência**: 600 expressões constantes aleatórias dos dois tipos dão o valor
  calculado fora da análise, em 64 bits cortados para 32; 300 operações aleatórias imprimem, ao rodar, o
  valor que a análise calcula para a mesma operação sobre constantes.
- **Uma propriedade**: trocar o nome de qualquer uso de um nome em qualquer programa válido dá exatamente
  um erro, naquele uso: todo uso passa pela tabela de símbolos, e os erros não se propagam.
- **Interpretador** ([interp/interp_test.go](interp/interp_test.go)): o que cada programa de exemplo
  imprime, calculado à mão; recursão, `&&` e `||` que pulam o operando da direita, locais que começam em 0;
  erros de execução.
- **Comando** ([internal/cli/cli_test.go](internal/cli/cli_test.go)): cada comando, as cores e o
  `NO_COLOR`, as mensagens e o status de saída dos enganos. `TestDemo` toca a demonstração, que é a execução
  de ponta a ponta: cada passo falha quando a saída não é o que ele descreve.
- **Unidades**: tipos e assinaturas, escopos e posições, a aritmética de `Fold`, os desenhos.

```sh
./run compilers/semantic-analysis test
```

Quando uma mudança nas árvores é intencional, `go test ./sema -update` escreve as árvores esperadas de
novo, e `git diff` mostra o que mudou.

## Limitações

- A análise precisa de um programa que passe pelo analisador sintático: um erro de sintaxe para o front
  end, e então nenhuma regra semântica roda.
- Tatu tem dois tipos e nenhuma conversão, vetor, string ou ponteiro, então checar tipos é comparar tipos
  por igualdade; não há sobrecarga, inferência nem coerção.
- O atributo `returns` não olha os valores das condições, a não ser em `while (true)`: uma função cujo
  corpo termina em `if (true) { return 1; }` é informada como sem retorno.
- Literais `int` vão até 2147483647; o menor int se escreve `-2147483647 - 1`.
- Expressões constantes só são calculadas quando os dois operandos são constantes: `x * 0` não é 0 para a
  análise. As otimizações ficam com o back end.
- Sem avisos: uma variável não usada, um valor nunca lido ou código depois de um return passam em silêncio.
- O interpretador para depois de dez milhões de passos ou dez mil chamadas aninhadas; é uma referência
  para programas pequenos, não um jeito rápido de rodá-los.

## Além do trabalho

- **O grafo de dependência de qualquer produção.** `sema deps 40` lista de onde cada atributo é calculado e
  uma ordem de cálculo, e diz se a produção é L-atribuída; `sema deps --dot 40 | dot -Tsvg` o desenha,
  com os atributos de cada símbolo numa caixa e os herdados tracejados.
- **O esquema de tradução, impresso a partir das regras.** `sema scheme --inline stmt` escreve as ações
  entre chaves onde uma passada da esquerda para a direita as encontra, colocadas pelo programa a partir
  das equações.
- **Uma verificação do próprio esquema.** Os testes leem as equações e verificam que a definição é completa
  e L-atribuída, então uma regra acrescentada à gramática sem as suas equações falha.
- **A árvore de derivação anotada e um traço.** `sema tree --cst` e `sema trace` mostram os atributos na
  árvore de derivação, como os livros os desenham.
- **Graphviz.** `sema dot examples/winter.tatu | dot -Tsvg > winter.svg` desenha a árvore anotada.
- **Um interpretador.** `sema run` executa um programa sobre a sua árvore anotada, como referência para o
  back end.
- **Recuperação de erros.** O tipo de erro reduz um engano a uma mensagem, e todos os erros de um programa
  são informados de uma vez.
- **Uma demonstração.** `./run compilers/semantic-analysis demo` toca dezesseis passos, dos atributos até
  rodar um programa, sem entrada.

## Referências

- AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. Compiladores: princípios, técnicas e ferramentas. 2. ed.
  Pearson Addison Wesley, 2008. Veja as [referências de compiladores](../../docs/references/compilers.md).
- KNUTH, D. E. Semantics of context-free languages. Mathematical Systems Theory, 2(2), 1968.
