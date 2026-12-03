[English](README.md) · **Português**

# Kit de autômatos finitos

Um pacote Go e uma ferramenta de linha de comando, `fa`, para autômatos finitos: determinísticos (AFD),
não determinísticos (AFN) e com movimentos vazios (AFN-ε). Ela lê um autômato de um arquivo de texto e
roda palavras nele, transforma um AFN-ε em AFD pela construção de subconjuntos, minimiza um AFD, combina
autômatos por união, concatenação, estrela, complemento e interseção, e constrói um AFN-ε a partir de uma
expressão regular pela construção de Thompson. Cada algoritmo pode imprimir os seus passos, então a
ferramenta também serve para acompanhar a teoria em exemplos pequenos. O
[visualizador](../automata-visualiser/README.pt-BR.md) é uma página que lê o mesmo formato de texto, desenha o autômato e
mostra uma execução um símbolo por vez.

| | |
|---|---|
| Área | [Teoria da computação](../README.pt-BR.md) |
| Linguagem e ferramentas | Go 1.27, só a biblioteca padrão; `gofmt`, `go vet`, `go test` |
| Roda em | `go` |

O kit é escrito em Go, a linguagem de toda a trilha que começa aqui e passa por um gerador de
analisadores léxicos e por um compilador até RISC-V: Go tem tipos estáticos, um motor de expressões
regulares na biblioteca padrão para comparar os resultados, um binário único para distribuir, e compila
para WebAssembly para uma página no navegador.

## O que pede

Construir uma biblioteca e uma ferramenta de linha de comando para os três modelos de autômatos finitos,
de modo que um leitor possa escrever um autômato num arquivo de texto e testar palavras nele.

- tipos para AFD, AFN e AFN-ε, e um formato de texto para carregá-los e salvá-los;
- aceitação de palavras em cada um dos três modelos;
- o fecho-ε, e a construção de subconjuntos de AFN-ε para AFD;
- a minimização de um AFD;
- união, concatenação, estrela de Kleene, complemento e interseção;
- um analisador de expressões regulares e a construção de Thompson;
- um comando para cada operação, e um desenho em Graphviz de qualquer autômato.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run theory-of-computation/automata test                                             # gofmt, go vet e todos os testes
./run theory-of-computation/automata demo                                             # o passeio roteirizado, sem entrada
./run theory-of-computation/automata run help                                         # os comandos do fa
./run theory-of-computation/automata run run examples/coffee-machine.fa qhq qhh       # roda duas palavras
./run theory-of-computation/automata run regex --to min --table --rename '(a|b)*abb'  # da expressão ao AFD mínimo
./run theory-of-computation/automata shell                                            # um shell na imagem go
```

Depois de `run`, a primeira palavra é o comando do `fa`; os caminhos são relativos a esta pasta. No
Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativamente

Com Go 1.27 ou mais novo, desta pasta:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | Go de [go.dev/dl](https://go.dev/dl/) ou do gerenciador de pacotes | `go test ./...`, `go run ./cmd/fa demo`, `go build -o build/fa ./cmd/fa` |
| macOS | Go de go.dev/dl ou do Homebrew (`brew install go`) | os comandos do Linux |
| Windows | Go de go.dev/dl ou `winget install GoLang.Go` | `go test ./...`, `go run ./cmd/fa demo`, `go build -o build\fa.exe ./cmd/fa` |

Os comandos foram conferidos dentro do contêiner, e não nativamente em nenhum sistema. O `dot -Tsvg`, para
desenhar a saída de `fa dot`, vem do [Graphviz](https://graphviz.org/), que o contêiner não tem.

### Exemplo

A máquina de espresso do Café Quântico aceita moedas de 25 centavos (`q`) e de 50 centavos (`h`) e serve
com exatamente um real:

```text
$ fa info examples/coffee-machine.fa
dfa · 5 states, 1 accepting · alphabet {h, q}

  state       │ h          q
  ────────────┼────────────────────
  →  broke    │ c50        c25
   * espresso │ ·          ·
     c25      │ c75        c50
     c50      │ espresso   c75
     c75      │ ·          espresso

$ fa run examples/coffee-machine.fa qqqq hh qhh ''
  qqqq  ✔ accepted
  hh    ✔ accepted
  qhh   ✘ rejected
  ε     ✘ rejected
```

`→` marca o estado inicial, `*` os de aceitação e `·` um movimento que falta. Um AFN-ε, passo a passo: os
números do planeta Zorg têm um sinal opcional, bits, e uma parte fracionária opcional.

```text
$ fa run --trace examples/zorg-numbers.fa -10.1 1.
  -10.1  ✔ accepted
      start    {begin,sign}
      read -   {sign}
      read 1   {int}
      read 0   {int}
      read .   {point}
      read 1   {frac}
  1.     ✘ rejected
      start    {begin,sign}
      read 1   {int}
      read .   {point}
```

De uma expressão regular ao AFD mínimo, e de volta:

```text
$ fa regex --to min --rename '(a|b)*abb'
kind     dfa
alphabet a b
states   q0 q1 q2 q3
start    q0
accept   q3
q0 a -> q1
q0 b -> q0
q1 a -> q1
q1 b -> q2
q2 a -> q1
q2 b -> q3
q3 a -> q1
q3 b -> q0

$ fa toregex examples/zorg-numbers.fa
([01]|[+\-][01])[01]*(\.[01]+)?

$ fa equiv 're:a*b*' 're:(ab)*'
✘ different: a is accepted by re:a*b* only
```

`./run theory-of-computation/automata demo` mostra um passeio de quinze passos que cobre todos os
comandos; a saída está em [internal/cli/testdata/demo.golden](internal/cli/testdata/demo.golden).

## O formato de texto

```text
# The turnstile of the Parque das Capivaras: c is a coin, p a push.
kind      dfa          # optional: dfa, nfa or enfa; the automaton must fit it
alphabet  c p          # optional: the symbols, also those no move uses
states    locked open  # optional: the order of the states
start     locked
accept    open
tag       open 0       # optional: a number on an accepting state (see "Tags")
locked c -> open
open   p -> locked
```

Um movimento é um estado, um símbolo, `->` e um ou mais estados de destino; vários destinos o tornam não
determinístico. O símbolo `ε` (ou `eps`) é um movimento vazio. Um símbolo é um caractere, e `\s`, `\t`,
`\n`, `\#`, `\\` e `\ε` valem por um espaço, uma tabulação, uma quebra de linha, `#`, `\` e a letra ε. Um
`#` no início de um campo começa um comentário. Todo comando que imprime um autômato o imprime neste
formato, a menos que `--table` ou `--dot` peçam uma tabela ou um desenho em Graphviz; a pasta
[examples](examples/) tem seis autômatos.

As expressões regulares têm união `|`, concatenação, `*`, `+`, `?`, parênteses, classes como `[a-z]` e
`[^ab]`, `.` para qualquer símbolo, `ε`, `∅`, e `\n`, `\t` e uma barra invertida antes de pontuação. `.` e
`[^…]` significam os símbolos do alfabeto dado com `--alphabet`, ou os caracteres ASCII imprimíveis, a
tabulação e a quebra de linha quando nenhum é dado. Onde um comando recebe um autômato, `re:EXPR` constrói
um a partir de uma expressão.

## O pacote

`import "github.com/ruanpato/computer-science-studies/theory-of-computation/automata"`

| Função ou método | O que faz |
|---|---|
| `NewNFA`, `AddState`, `AddTransition`, `NewDFA`, `SetTransition` | constroem um autômato no código |
| `Parse`, `(*NFA).Format`, `(*DFA).Format` | leem e escrevem o formato de texto |
| `(*NFA).Accepts`, `(*DFA).Accepts`, `Trace`, `(*DFA).Run` | rodam uma palavra, com os passos, ou até o estado em que ela chega |
| `(*NFA).EpsilonClosure`, `Move` | as duas metades de um passo de um AFN-ε |
| `Determinize`, `DeterminizeTrace` | a construção de subconjuntos |
| `Minimize`, `MinimizeComplete`, `MinimizeTrace` | refinamento de partições; o resultado é numerado numa ordem canônica |
| `Union`, `Concat`, `Star` | operações de fechamento em AFN, com movimentos vazios |
| `Complement`, `Intersect`, `Difference`, `Product` | operações de fechamento em AFD, pela construção do produto |
| `ParseRegex`, `Thompson`, `ToRegex` | de expressões regulares para AFN-ε, e de AFD de volta para expressões |
| `Equivalent` | se dois AFD aceitam as mesmas palavras, e uma palavra mais curta se não aceitam |
| `(*NFA).Dot`, `(*DFA).Dot` | desenhos em Graphviz |

`go doc` mostra a documentação de cada um, e [example_test.go](example_test.go) tem exemplos que rodam
como testes.

### Tags

Um estado de aceitação pode levar uma tag, um número de 0 em diante. `Union` mantém as tags dos
operandos, `Determinize` dá a um estado do AFD a menor tag entre os seus estados do AFN, e `Minimize`
nunca junta dois estados com tags diferentes. É o que o [gerador de analisadores léxicos](../lexer-generator/README.pt-BR.md) faz: marca
cada regra de token com a sua prioridade, une as regras, determiniza e minimiza, e o estado em que uma
palavra termina diz qual regra a reconheceu.

```go
keyword := automata.Thompson(automata.MustParseRegex("if"), nil).SetTag(0)
ident := automata.Thompson(automata.MustParseRegex("[a-z]+"), nil).SetTag(1)
lexer := automata.Minimize(automata.Determinize(automata.Union(keyword, ident)))
q, _ := lexer.Run("if") // lexer.Tags[q] == 0, a palavra-chave vence
```

### A partir de outro trabalho

Outro módulo Go deste repositório usa o pacote por uma diretiva `replace` no seu `go.mod`, com o caminho
relativo até esta pasta:

```text
require github.com/ruanpato/computer-science-studies/theory-of-computation/automata v0.0.0
replace github.com/ruanpato/computer-science-studies/theory-of-computation/automata => ../automata
```

## Conceitos

- **AFD, AFN e AFN-ε.** Um AFD tem um movimento por estado e símbolo; um AFN pode ter vários ou nenhum, e
  aceita quando alguma escolha de movimentos termina num estado de aceitação; um AFN-ε também pode se
  mover sem ler. Um AFN roda guardando o conjunto de estados em que poderia estar, a um custo de
  $O(|w| \cdot |Q|^2)$ para uma palavra $w$.
- **Construção de subconjuntos.** Cada estado do AFD representa um conjunto de estados do AFN: o fecho-ε
  dos movimentos por um símbolo. Só os conjuntos alcançáveis a partir do início são construídos, o que
  costuma ser pouco, embora possa chegar a $2^n$.
- **Minimização.** O refinamento de partições de Moore separa os estados primeiro em de aceitação ou não,
  depois sempre que dois estados de um bloco vão para blocos diferentes. Os blocos que sobram são os
  estados do menor AFD, que é único a menos dos nomes dos estados.
- **Construção de Thompson.** Cada símbolo e operador de uma expressão vira um fragmento com uma entrada
  e uma saída, ligados por movimentos vazios; o AFN-ε tem no máximo dois estados por símbolo e operador.
- **Propriedades de fechamento.** União, concatenação e estrela juntam autômatos com movimentos vazios;
  interseção e complemento rodam AFDs em paralelo, em pares de estados.

A explicação completa, com exemplos resolvidos, está em [Autômatos finitos](../notes/finite-automata.pt-BR.md).

## Testes

```sh
./run theory-of-computation/automata test
```

- **Testes de unidade** ([automata_test.go](automata_test.go)): o formato de texto e os seus erros, a
  aceitação nos três modelos, o fecho-ε, a construção de subconjuntos de $`(a|b)^*abb`$ (cinco estados no
  AFD), a minimização com e sem o estado morto, as operações de fechamento, o analisador de expressões e
  os seus erros, o tamanho dos autômatos de Thompson, a eliminação de estados e a saída em Graphviz.
- **Testes de propriedade** ([property_test.go](property_test.go)), em centenas de autômatos e
  expressões aleatórios sorteados a partir de sementes fixas:
  - um AFN-ε, o seu AFD e o seu AFD mínimo aceitam as mesmas palavras, até o comprimento 7;
  - os autômatos construídos a partir de expressões aleatórias concordam com o pacote `regexp` do Go em
    toda palavra até o comprimento 5 e em palavras aleatórias mais longas;
  - dois autômatos diferentes para uma mesma linguagem minimizam para a mesma tabela de transições, e o
    AFD mínimo não tem dois estados equivalentes;
  - união, concatenação, estrela, complemento, interseção e diferença aceitam o que as suas definições
    dizem;
  - a eliminação de estados devolve uma expressão para o mesmo AFD mínimo, e uma expressão impressa é
    lida de volta como a mesma linguagem;
  - a palavra que `Equivalent` devolve distingue os autômatos, e nenhuma palavra mais curta distingue;
  - a menor tag entre as expressões que reconhecem uma palavra é a tag do estado em que a palavra termina.
- **De ponta a ponta** ([internal/cli/cli_test.go](internal/cli/cli_test.go)): cada comando deste README
  roda num arquivo de exemplo e a saída é comparada com um arquivo em
  [internal/cli/testdata](internal/cli/testdata/); o passeio roteirizado roda até o fim; os erros saem com
  status 2 e dizem o que fazer; `--no-color` e `NO_COLOR` desligam as cores.
- **Respostas para outras linguagens** ([answers_test.go](answers_test.go)): o que o pacote responde para
  os autômatos de exemplo, para arquivos e expressões com erros, e para autômatos, palavras e expressões
  sorteados a partir de sementes fixas fica em [testdata/answers.json](testdata/answers.json), para que uma
  implementação em outra linguagem possa ser comparada com o pacote sem Go. O teste falha quando o arquivo
  não é o que o pacote responde.

Um teste de propriedade que falha imprime a semente e a entrada que quebraram a propriedade. Um teste
golden que falha imprime a saída; quando a mudança é intencional, `go test ./internal/cli -update` escreve
de novo os arquivos golden, `go test . -update` escreve `testdata/answers.json`, e `git diff` mostra o que
mudou.

## Limitações

- O alfabeto é um conjunto de caracteres Unicode. Um símbolo é um caractere, então um símbolo de vários
  caracteres, como uma palavra-chave, tem de ser soletrado letra a letra.
- As expressões não têm repetição limitada (`a{2,3}`), âncoras nem classes abreviadas como `\d`.
- A minimização é o refinamento de Moore, que leva tempo $O(k \cdot n^2)$ para $n$ estados e $k$
  símbolos no pior caso; o algoritmo de Hopcroft, em $O(k \cdot n \log n)$, não está implementado.
- `toregex` devolve uma expressão correta, mas não curta: para o autômato do terceiro bit a partir do fim,
  ele imprime centenas de caracteres onde $`(0|1)^*1(0|1)(0|1)`$ bastaria.
- A construção de subconjuntos pode levar tempo e memória exponenciais no número de estados do AFN; nada
  a interrompe num autômato grande.
- O `fa` só lê arquivos; não tem modo interativo.

## Além do trabalho

- **Equivalência com testemunha:** `fa equiv A B` diz se dois autômatos aceitam as mesmas palavras e,
  quando não aceitam, imprime uma palavra mais curta que os distingue; o status de saída é 1 nesse caso,
  para scripts. Experimente `fa equiv 're:a*b*' 're:(ab)*'`.
- **De volta a uma expressão por eliminação de estados:** `fa toregex examples/zorg-numbers.fa`.
- **Passos dos algoritmos:** `fa determinize --trace` imprime cada passo da construção de subconjuntos,
  `fa minimize --trace` cada rodada do refinamento, e `fa run --trace` os estados depois de cada símbolo.
- **Diferença e a construção do produto em geral:** `fa difference A B`, e `Product` no pacote, com
  qualquer regra para os pares de aceitação.
- **Tags para análise léxica:** veja [Tags](#tags).
- **AFD mínimos canônicos:** os estados de um AFD mínimo são numerados em ordem de busca em largura, então
  dois autômatos para a mesma linguagem minimizam para a mesma tabela.
- **Um terminal que ajuda a ler:** tabelas de transição alinhadas, cores que `--no-color` e `NO_COLOR`
  desligam, e mensagens de erro que dizem o que fazer em seguida.
- **Um passeio roteirizado:** `./run theory-of-computation/automata demo` mostra cada comando nos
  autômatos de exemplo e para com erro se um passo não mostra o que diz.

## Referências

- HOPCROFT, J. E. An n log n algorithm for minimizing states in a finite automaton. 1971. DOI
  10.1016/B978-0-12-417750-5.50022-1.
- THOMPSON, K. Programming Techniques: Regular expression search algorithm. Communications of the ACM,
  11(6), 1968. DOI 10.1145/363347.363387.
- MENEZES, P. B. Linguagens formais e autômatos. 5. ed. Bookman, 2008.
- DAVIS, M. D.; SIGAL, R.; WEYUKER, E. J. Computability, Complexity, and Languages. 2. ed. Academic
  Press, 1994.

Veja as [referências de teoria da computação](../../docs/references/theory-of-computation.md).
