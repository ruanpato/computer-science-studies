[English](README.md) · **Português**

# Interpretador de Scheme

Um interpretador de um subconjunto de Scheme, escrito em Haskell: um leitor que transforma texto em dados, um expansor
que escreve todas as formas com umas poucas formas centrais e um avaliador com ambientes e closures. Ele roda arquivos e
tem uma sessão que edita linhas, mostra onde está um erro e deixa olhar os quadros que uma closure guarda. Lê-lo mostra
como uma linguagem precisa de pouco: o avaliador tem oito casos.

| | |
|---|---|
| Área | [Linguagens de programação](../README.pt-BR.md) |
| Linguagem e ferramentas | Haskell, GHC 9.14.1 e Cabal, com os pacotes que vêm com o GHC; ormolu, hlint |
| Roda em | `haskell` |

O trabalho é em Haskell, como os [exercícios](../exercises/README.pt-BR.md) da área, porque tipos de dados algébricos e
casamento de padrões combinam com árvores de sintaxe.

## O que pede

Um interpretador que lê, avalia e imprime os programas de um Scheme pequeno:

- Um leitor de números, símbolos, strings, listas e dados citados.
- Um avaliador com `define`, `lambda`, `if`, `let`, `quote` e `set!`.
- Ambientes léxicos, e closures que os guardam.
- Procedimentos primitivos de aritmética, comparação, listas e predicados.
- Uma sessão que imprime o valor de cada expressão e sobrevive a todo erro.
- Programas de exemplo que rodam a partir de arquivos.

## Como rodar

### Em container

Na raiz do repositório (o [guia de execução](../../docs/running.pt-BR.md) explica a preparação da primeira vez):

```sh
./run programming-languages/scheme-interpreter test                          # formato, dicas e todos os testes
./run programming-languages/scheme-interpreter run                           # abre uma sessão
./run programming-languages/scheme-interpreter run examples/factorial.scm    # roda um arquivo
./run programming-languages/scheme-interpreter run -e '(map square (iota 5))' # imprime um valor
./run programming-languages/scheme-interpreter demo                          # um passeio em doze passos, sem entrada
./run programming-languages/scheme-interpreter shell                         # abre um terminal na mesma imagem
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. Um programa seu pode ficar em qualquer lugar desta
pasta, como `build/mine.scm`, com o caminho a partir daqui.

### Nativo

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | GHC 9.10 ou mais novo e Cabal, do [GHCup](https://www.haskell.org/ghcup/) | `cabal run scheme`, `cabal run scheme -- examples/factorial.scm` e `cabal test` |
| macOS | os mesmos | os mesmos comandos |
| Windows | os mesmos, instalados pelo PowerShell | os mesmos comandos |

O pacote não precisa de nada do Hackage, mas o Cabal procura o índice dele na primeira vez que roda numa máquina:
`cabal update` o baixa. `sh tests/program.sh`, que testa o programa por fora, precisa dele em `build/scheme`. Os comandos
foram conferidos no Linux com o GHC 9.14.1, dentro do container, e não no macOS nem no Windows.

### Exemplo

```text
$ ./run programming-languages/scheme-interpreter run examples/ant-bank.scm
Antonia brings 10 crumbs: 10
Antonio brings 3: 3
Antonia takes 4: 6
Antonio wants 50: not-enough-crumbs
Antonia has: 6
Antonio has: 3
statement: ("Antonia" (in 10) (out 4))
transfer of 2: 5
transfer of 200: not-enough-crumbs
balances: (4 5)
```

Uma sessão mostra o valor de cada expressão, e a linha de um erro com uma marca sob o lugar. `> ` é o seu prompt, e `. `
pede o resto de uma forma:

```text
> (define (area width height)
.   (* width height))
> (area 6 7)
42
> (area 6 "seven")
error: *: expected a number, got "seven"
  at input 1, line 2, column 3
      (* width height))
      ^
> (aera 6 7)
error: aera is not defined; did you mean area?
  at input 4, line 1, column 2
    (aera 6 7)
     ^
```

| Comando da sessão | O que faz |
|---|---|
| `,help` | lista os comandos |
| `,env` | lista os nomes que você definiu, com os seus valores |
| `,env NOME` | mostra o código do procedimento `NOME` e os quadros que ele fecha |
| `,expand FORMA` | mostra a forma central em que `FORMA` se transforma, sem rodá-la |
| `,load ARQUIVO` | roda um arquivo na sessão |
| `,quit` | sai, como Ctrl-D |

Num terminal, as setas andam na linha e nas linhas anteriores, Tab completa um nome, e Ctrl-C descarta o que está sendo
digitado ou para o programa que está rodando. `--history ARQUIVO` guarda as linhas entre sessões. `--no-color` e a variável
`NO_COLOR` desligam as cores.

### Programas de exemplo

| Arquivo em [examples/](examples/) | O que mostra |
|---|---|
| [factorial.scm](examples/factorial.scm) | batatas em fila para uma foto: o fatorial como recursão e como laço, com 2568 dígitos para 1000! |
| [pantry.scm](examples/pantry.scm) | a despensa de uma família de guaxinins: operações de listas escritas a partir de `car` e `cdr`, árvores e listas de associação |
| [higher-order.scm](examples/higher-order.scm) | uma pizzaria: `map`, `filter`, folds, procedimentos que fazem comparações e descontos, composição |
| [ant-bank.scm](examples/ant-bank.scm) | contas cujo saldo só os seus próprios procedimentos alcançam: closures que dividem um quadro |
| [sofa-cats.scm](examples/sofa-cats.scm) | oito gatos que não podem se ver: as rainhas num tabuleiro de xadrez, com listas de listas |
| [tiny-eval.scm](examples/tiny-eval.scm) | um avaliador de um Scheme menor, rodando dentro deste |

## O subconjunto

A referência é o [Revised⁷ Report on the Algorithmic Language Scheme](https://standards.scheme.org/corrected-r7rs/r7rs.html)
(R7RS), na sua linguagem pequena. Esta é a parte dele que o interpretador tem.

### O que dá para escrever

| Dado | Exemplos |
|---|---|
| Números | inteiros de qualquer tamanho `42`, `-7`; frações `1/3`; reais `1.5`, `.5`, `2e-3`, `+inf.0`, `-inf.0`, `+nan.0` |
| Booleanos | `#t`, `#f`, `#true`, `#false`; tudo menos `#f` conta como verdadeiro |
| Símbolos | `potato`, `list->string`, `+`; com barras, quaisquer caracteres: `\|two words\|` |
| Strings | `"text"`, com `\n`, `\t`, `\r`, `\a`, `\b`, `\"`, `\\`, `\x3bb;`, e uma `\` no fim de uma linha para seguir na próxima |
| Caracteres | `#\a`, `#\space`, `#\newline`, `#\tab`, `#\x3bb` e os outros nomes do padrão |
| Listas e pares | `(a b c)`, `()`, `(a . b)`, `(a b . c)` |
| Marcas | `'x` é `(quote x)`, `` `x `` é `(quasiquote x)`, `,x` é `(unquote x)` e `,@x` é `(unquote-splicing x)` |
| Comentários | `;` até o fim da linha, `#\| … \|#`, que se aninha, e `#;`, que esconde o próximo dado |

### Formas

| Forma | Significado |
|---|---|
| `(quote datum)` | o dado, sem avaliar |
| `(lambda (a b) body ...)`, `(lambda (a . rest) ...)`, `(lambda all ...)` | um procedimento, com um parâmetro de resto nos dois últimos |
| `(if test then else)`, `(if test then)` | um dos dois; sem `else` e com um teste falso, nada para imprimir |
| `(define name value)`, `(define (name a b) body ...)` | um nome novo, no nível de cima ou num corpo |
| `(set! name value)` | outro valor para um nome que existe |
| `(begin expression ...)` | as expressões em ordem, com o valor da última |
| `(let ((name value) ...) body ...)`, `(let name (...) ...)`, `let*`, `letrec`, `letrec*` | variáveis locais, e laços com o `let` com nome |
| `cond` com `else` e `=>`, `case` com `else`, `and`, `or`, `when`, `unless` | escolhas |
| `quasiquote` com `unquote` e `unquote-splicing` | moldes, também um dentro do outro |

Um corpo é feito de definições e expressões, e termina com uma expressão. Chamadas em posição de cauda, como o padrão as
define na seção 3.5, não gastam pilha.

### Procedimentos

| Grupo | Nomes |
|---|---|
| Aritmética | `+` `-` `*` `/` `quotient` `remainder` `modulo` `abs` `max` `min` `gcd` `lcm` `numerator` `denominator` `floor` `ceiling` `truncate` `round` `expt` `sqrt` `square` `exp` `log` `sin` `cos` `tan` `atan` `exact` `inexact` |
| Comparação | `=` `<` `>` `<=` `>=` `eq?` `eqv?` `equal?` `not` |
| Predicados | `number?` `real?` `rational?` `integer?` `exact?` `inexact?` `exact-integer?` `nan?` `zero?` `positive?` `negative?` `even?` `odd?` `boolean?` `symbol?` `string?` `char?` `pair?` `null?` `list?` `procedure?` |
| Listas | `cons` `car` `cdr` `caar` `cadr` `cdar` `cddr` `caddr` `cdddr` `list` `length` `append` `reverse` `list-tail` `list-ref` `memq` `memv` `member` `assq` `assv` `assoc`, e `last` `iota` `list-sort` |
| Procedimentos sobre procedimentos | `apply` `map` `for-each`, e `filter` `fold-left` `fold-right` `reduce` `any` `every` `compose` `identity` |
| Caracteres e strings | `char->integer` `integer->char` `char-upcase` `char-downcase` `char-alphabetic?` `char-numeric?` `char-whitespace?` `char=?` `char<?` `string` `string-length` `string-ref` `substring` `string-append` `string=?` `string<?` `string-upcase` `string-downcase` `string->symbol` `symbol->string` `string->list` `list->string` `string->number` `number->string`, e `string-join` |
| Saída e controle | `display` `write` `newline` `error` `exit` |

Os nomes depois do "e" não estão no padrão. `string-join` recebe uma lista de strings e um separador, e `iota`, `reduce`,
`any` e os outros fazem o que os seus exemplos em [library.session](tests/sessions/library.session) mostram.

### Em que ele difere do padrão

- **Pares e strings nunca mudam.** Não há `set-car!`, `set-cdr!` nem `string-set!`, então uma lista não tem ciclo, e
  imprimi-la ou compará-la com `equal?` sempre termina. `set!` só muda variáveis.
- **`eq?` e `eqv?` fazem a mesma coisa**, e comparam strings pelos seus caracteres. Duas strings que não podem mudar não se
  distinguem de outro jeito. Pares são comparados por identidade, como no padrão.
- **Os operandos de uma chamada são avaliados da esquerda para a direita.** O padrão deixa a ordem em aberto.
- **Definições e expressões podem se misturar num corpo.** O padrão quer as definições primeiro. Ler uma variável antes de
  a sua definição rodar é um erro.
- **Um erro termina o programa ou a entrada.** Não há `guard` nem outro jeito de pegar um erro.
- **Uma palavra-chave não pode ser um nome global**, embora um parâmetro ou uma variável local possa ter o nome de uma.
- **O que falta**: macros (`define-syntax`), `do`, continuações (`call/cc`), `values`, registros, vetores, entrada, portas,
  promessas, parâmetros, bibliotecas (`import`), números complexos, `#e` e `#x` antes de um número, e o resto dos
  procedimentos. A sessão avisa quando um programa usa uma das palavras-chave que faltam.

## Como funciona

```mermaid
flowchart LR
    Text["texto"] -->|Reader| Datum["dados, com posições"]
    Datum -->|Expander| Core["expressão central"]
    Core -->|Evaluator| Value["valor"]
    Value -->|Printer| Text
    Environment[("ambientes")] <--> Core
```

| Módulo de [src/Scheme/](src/Scheme/) | O que faz |
|---|---|
| [Datum](src/Scheme/Datum.hs), [Reader](src/Scheme/Reader.hs), [Printer](src/Scheme/Printer.hs) | o que dá para escrever; caracteres em tokens e tokens em dados; dados em texto que é lido de volta como os mesmos dados |
| [Number](src/Scheme/Number.hs) | inteiros e frações exatos, e reais |
| [Types](src/Scheme/Types.hs) | expressões, valores e ambientes |
| [Expander](src/Scheme/Expander.hs) | confere o formato de cada forma e escreve as formas derivadas com as centrais |
| [Evaluator](src/Scheme/Evaluator.hs) | `evaluate` e `apply` |
| [Primitives](src/Scheme/Primitives.hs), [library/prelude.scm](library/prelude.scm) | a biblioteca: uma parte em Haskell e uma em Scheme, que vai dentro do programa |
| [Interpreter](src/Scheme/Interpreter.hs), [Session](src/Scheme/Session.hs), [Transcript](src/Scheme/Transcript.hs) | roda textos e descreve erros; recebe linhas e comandos; toca sessões gravadas |

### Avaliar

O valor de uma expressão depende da expressão e do ambiente, que diz o que os seus nomes significam. O avaliador é uma
função, com um caso para cada expressão central:

| Expressão | O seu valor no ambiente $E$ |
|---|---|
| uma constante ou `(quote d)` | ela mesma, ou o dado `d` |
| um nome | o valor no quadro mais interno de $E$ que tem o nome |
| `(if a b c)` | `a` em $E$; depois só `b`, ou só `c`, em $E$ |
| `(lambda (p ...) body)` | uma closure: os parâmetros, o corpo e $E$ |
| `(define x e)` | `e` em $E$, guardado sob `x` no quadro mais interno |
| `(set! x e)` | `e` em $E$, guardado na célula onde `x` é encontrado |
| `(begin e ...)` | cada uma em $E$, e o valor da última |
| `(f a ...)` | `f` e cada `a` em $E$, e depois a chamada |

Para chamar uma closure, o avaliador faz um quadro com os argumentos sob os nomes dos parâmetros, põe esse quadro na frente
do ambiente **da closure** e avalia o corpo ali.

As outras formas são abreviações dessas. `,expand` mostra em que elas se transformam:

```text
> ,expand (let ((crumbs 3)) (* crumbs 2))
((lambda (crumbs) (* crumbs 2)) 3)
> ,expand (cond ((= ants 0) 'picnic) (else 'run))
(if (= ants 0) 'picnic 'run)
```

### Escopo

O escopo é léxico: um nome significa o que significa onde o procedimento está escrito, e não onde ele é chamado. `season`
dentro de `forecast` é o global, não importa o que quem chama tenha sob o mesmo nome:

```text
> (define season "winter")
> (define (forecast) (string-append season " is coming"))
> (define (holiday season) (forecast))
> (holiday "summer")
"winter is coming"
```

Isso vem de uma linha do avaliador: o quadro de uma chamada vai na frente do ambiente da closure. Com o ambiente de quem
chama ali, a resposta seria `"summer is coming"`, que é o escopo dinâmico.

### Closures

Um quadro vive enquanto algo o alcança, e uma closure alcança os quadros de onde ela foi feita. Assim um procedimento pode
guardar uma variável que nada mais vê, e duas closures da mesma chamada a dividem:

```text
> (define (make-cookie-jar cookies)
.   (list (lambda () cookies)
.         (lambda (n) (set! cookies (- cookies n)) 'crunch)))
> (define jar (make-cookie-jar 12))
> (define look (car jar))
> (define eat! (cadr jar))
> (eat! 5)
crunch
> (look)
7
> ,env look
#<procedure>
  code: (lambda () cookies)
  frame 1: cookies = 7
  frame 2: the global names
```

Um desenho dessas closures, o passo que faz um quadro e um programa pequeno seguido à mão estão em
[avaliadores, escopo e closures](../notes/evaluation-scope-and-closures.pt-BR.md).

### Avaliar e compilar

Dois trabalhos deste repositório rodam programas do outro jeito. O compilador de Tatu traduz um programa inteiro antes de
qualquer parte rodar: o seu [back end](../../compilers/back-end/README.pt-BR.md) transforma a árvore em código de três
endereços e em assembly RISC-V, e a [referência de Tatu](../../compilers/tatu-language/README.pt-BR.md) define a linguagem.
Este interpretador percorre a árvore, e o significado de cada nó é o que o avaliador faz quando chega nele.

| | Aqui | No compilador de Tatu |
|---|---|---|
| Um programa vira | uma árvore que o avaliador percorre a cada vez | instruções que o processador executa |
| Uma variável é | um nome, procurado numa cadeia de quadros enquanto o programa roda | um registrador ou um lugar no quadro de pilha, escolhido antes |
| Uma chamada faz | um quadro no heap, que uma closure pode guardar | um quadro na pilha, que some quando a chamada retorna |
| Os tipos são conferidos | quando uma operação recebe um valor | antes de o programa rodar |
| Um engano numa linha que nunca roda | não é notado, a não ser que a forma tenha o formato errado | é um erro de compilação |
| Experimentar uma expressão | digitá-la na sessão | compilar e rodar um programa |

Uma linguagem com closures também pode ser compilada; as variáveis de que uma closure precisa têm então de morar fora da
pilha.

## Conceitos

- **Homoiconicidade.** Um programa é feito de listas, símbolos e constantes, os dados com que os programas trabalham. O
  leitor não sabe nada de `if` nem de `lambda`; o expansor lhes dá um significado, e um programa citado é só uma lista.
- **Ambientes e quadros.** Uma cadeia de tabelas de nomes para células. Procurar um nome custa uma busca em cada quadro, de
  dentro para fora, $O(d \log n)$ para $d$ quadros de no máximo $n$ nomes, porque um quadro é uma árvore balanceada.
- **Closures.** Um procedimento com o ambiente onde foi feito, que dá significado às variáveis livres e guarda estado entre
  chamadas.
- **Formas derivadas e higiene.** `let`, `cond`, `or` e as outras são escritas com as centrais. As variáveis que o expansor
  acrescenta recebem nomes que a forma não usa, e uma variável local chamada `if` esconde a palavra-chave.
- **Chamadas em cauda próprias.** O avaliador chama a si mesmo para avaliar o corpo de uma closure, e essa é a última coisa
  que ele faz, então o Haskell reaproveita a sua própria pilha. Um laço de $n$ voltas gasta $O(1)$ de pilha, enquanto uma
  recursão com trabalho pendente depois de cada chamada gasta $O(n)$.
- **Aritmética exata.** Inteiros de qualquer tamanho e frações irredutíveis: $\frac{1}{3} + \frac{1}{6} = \frac{1}{2}$, sem
  arredondar até que um número real entre na conta.

A explicação completa, com um programa seguido passo a passo, está em
[avaliadores, escopo e closures](../notes/evaluation-scope-and-closures.pt-BR.md).

## Testes

`./run … test` compila com `-Wall`, em que um aviso é um erro, confere o formato com o ormolu e as dicas do hlint, e roda
dois conjuntos de testes.

`cabal test` roda os de [tests/](tests/) que usam os módulos:

- o leitor, com o dado ou o erro, a sua linha e a sua coluna para cada texto;
- 5.000 dados aleatórios que são impressos e lidos de novo, e 2.000 que são citados, avaliados e impressos: o resultado é o
  mesmo dado. As strings e os símbolos têm os caracteres em que é fácil errar;
- 3.000 programas aleatórios com `let`, `let*`, `lambda`, `if`, `cond`, `and`, `or` e `set!`, em que poucos nomes se
  escondem com frequência, contra um avaliador pequeno em Haskell que passa a memória adiante; e mais 1.000 cuja forma
  central, impressa por `,expand` e rodada de novo, dá o mesmo valor;
- listas, inteiros, frações e raízes quadradas contra as funções do Haskell;
- as sessões gravadas de [tests/sessions/](tests/sessions/): o que foi digitado e o que a sessão respondeu, cada grupo com uma
  frase que diz o que ele mostra. A demonstração e as sessões deste README e do texto de conceitos também são tocadas.

Os valores aleatórios vêm de um gerador com semente fixa ([tests/Generator.hs](tests/Generator.hs)), então toda execução
confere os mesmos. [tests/program.sh](tests/program.sh) roda o programa por fora: os exemplos contra
[examples/expected/](examples/expected/), arquivos com erros e o seu código de saída, um pipe, o limite da memória, uma
interrupção e um terminal com Tab, as setas e as cores.

```sh
./run programming-languages/scheme-interpreter test
```

Uma verificação que falha imprime o que era esperado e o que veio. `build/scheme --play ARQUIVO` mostra uma sessão até a
resposta que mudou, e `build/scheme --record ARQUIVO` grava as respostas de agora no arquivo, para comparar com `git diff`.

## Limitações

- O subconjunto é pequeno, e [em que ele difere do padrão](#em-que-ele-difere-do-padrão) lista o que falta. Não há como
  escrever uma macro nem pegar um erro.
- Os nomes são procurados enquanto o programa roda, então ele é lento perto de um compilador: um laço de um milhão de voltas
  levou entre 0,3 e 0,7 segundo na máquina onde isto foi escrito.
- Uma recursão que não está em posição de cauda é limitada por uma pilha de 64 MiB: 700.000 chamadas que somam 1 à
  próxima couberam, e 1.000.000 não. O heap é limitado a 1 GiB. `+RTS -K256m -M4g -RTS` no fim da linha de comando dá mais a
  um programa.
- Um erro tem o lugar da chamada e não as chamadas que levaram a ela. Um erro dentro da biblioteca mostra o lugar do programa
  onde a biblioteca foi chamada. Uma recursão funda demais e uma interrupção mostram só a forma que estava rodando.
- `list-sort` ordena listas encadeadas com um merge sort que roda no interpretador: 100.000 números levaram 2,6 segundos.
- As linhas de uma sessão só ficam guardadas entre sessões com `--history`.
- A sessão no terminal foi experimentada no Linux, dentro do container, e não no macOS nem no Windows.

## Além do enunciado

- **Chamadas em cauda próprias**, também através de `cond`, `and`, `or`, `case`, `when`, `apply` e de procedimentos que se
  chamam. Um laço de 10 milhões de voltas manteve vivos os mesmos 198 mil bytes que um de 100 mil, medidos com:

  ```sh
  ./run programming-languages/scheme-interpreter run -e '(define (spin n) (if (= n 0) (quote dizzy) (spin (- n 1)))) (spin 10000000)' +RTS -s
  ```

- **Edição de linha, histórico e completação** na sessão, com a haskeline, que vem com o GHC.
- **Uma biblioteca no próprio subconjunto**, [library/prelude.scm](library/prelude.scm): 33 procedimentos, como `map`, os
  folds e `list-sort`. Um programa que define o seu próprio `reverse` não a quebra, porque a biblioteca tem um quadro global
  só dela.
- **Quadros que dá para olhar**, com `,env NOME`, e a forma central de qualquer expressão, com `,expand`.
- **Erros com a linha, uma marca e uma sugestão** para um nome quase certo.
- **Frações exatas**, quasiquotes que se aninham e mais formas derivadas do que a issue pede.
- **Sessões gravadas** que são documentação e teste ao mesmo tempo: `build/scheme --play demo/tour.session`.

## Referências

- SHINN, A.; COWAN, J.; GLECKLER, A. A. (ed.). Revised⁷ Report on the Algorithmic Language Scheme. A sintaxe, o significado
  de cada forma e procedimento, e a recursão em cauda própria, na seção 3.5.
- McCARTHY, J. Recursive functions of symbolic expressions and their computation by machine, Part I. Communications
  of the ACM, 3(4), p. 184-195, 1960. Um avaliador de uma linguagem, escrito na própria linguagem.
- CLINGER, W. D. Proper tail recursion and space efficiency. In: ACM SIGPLAN Conference on Programming Language
  Design and Implementation, 1998. p. 174-185. O que significa para uma implementação ter chamadas em cauda próprias.
- SEBESTA, R. W. Concepts of Programming Languages. 10. ed. Pearson, 2012. Escopo, vinculação e linguagens funcionais.
- LOUDEN, K. C.; LAMBERT, K. A. Programming Languages: Principles and Practices. 3. ed. Cengage Learning, 2011.
  Programação funcional e semântica.

Onde e quando cada entrada foi conferida está nas
[referências de linguagens de programação](../../docs/references/programming-languages.md).
