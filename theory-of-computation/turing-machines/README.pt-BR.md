[English](README.md) · **Português**

# Simulador de máquinas de Turing

Um pacote Go e uma ferramenta de linha de comando, `tm`, que rodam máquinas de Turing escritas em arquivos
de texto. A ferramenta imprime cada configuração de uma execução, mostra-a como uma animação, conta os
passos e reconhece algumas das execuções que nunca terminam. Entre os exemplos há uma máquina universal: ela
lê o código de outra máquina e faz o que essa faria, e é aí que começa a demonstração de que nenhum programa
resolve o problema da parada.

| | |
|---|---|
| Área | [Teoria da computação](../README.pt-BR.md) |
| Linguagem e ferramentas | Go 1.27, só a biblioteca padrão; `gofmt`, `go vet`, `go test` |
| Roda em | `go` |

O trabalho é em Go, como os kits de [autômatos finitos](../automata/README.pt-BR.md) e de
[gramáticas livres de contexto e autômatos com pilha](../context-free-grammars/README.pt-BR.md). Os três
percorrem a hierarquia das linguagens: autômatos finitos, autômatos com uma pilha e autômatos com uma fita.

## O que pede

Construir um simulador de máquinas de Turing e algumas máquinas para ele, e explicar o que as máquinas não
conseguem fazer.

- um formato de texto para máquinas: estados, alfabeto, transições, estado inicial e estados de parada;
- um simulador com uma fita sem fim e um limite de passos;
- um modo que imprime cada configuração: a fita, a cabeça e o estado;
- três máquinas de exemplo com as suas palavras de teste: a soma de números em unário, a cópia de uma
  palavra e o reconhecimento de $a^n b^n c^n$;
- um texto sobre decidibilidade, reconhecibilidade e o problema da parada, com o argumento da diagonal e
  referências.

O texto é [Máquinas de Turing, decidibilidade e o problema da parada](../notes/decidability.pt-BR.md).

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run theory-of-computation/turing-machines test                                       # gofmt, go vet e todos os testes
./run theory-of-computation/turing-machines demo                                       # o passeio roteirizado, sem entrada
./run theory-of-computation/turing-machines run help                                   # os comandos do tm
./run theory-of-computation/turing-machines run run --trace examples/anbncn.tm aabbcc  # todas as configurações de uma execução
./run theory-of-computation/turing-machines run play examples/copy.tm abb              # a mesma coisa, animada
./run theory-of-computation/turing-machines run universal examples/unary-addition.tm 11+1
./run theory-of-computation/turing-machines shell                                      # um shell na imagem go
```

Depois de `run`, a primeira palavra é o comando do `tm`; os caminhos são relativos a esta pasta. No Windows
PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativamente

Com Go 1.27 ou mais novo, desta pasta:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | Go de [go.dev/dl](https://go.dev/dl/) ou do gerenciador de pacotes | `go test ./...`, `go run ./cmd/tm demo`, `go build -o build/tm ./cmd/tm` |
| macOS | Go de go.dev/dl ou do Homebrew (`brew install go`) | os comandos do Linux |
| Windows | Go de go.dev/dl ou `winget install GoLang.Go` | `go test ./...`, `go run ./cmd/tm demo`, `go build -o build\tm.exe ./cmd/tm` |

Os comandos foram conferidos dentro do contêiner, e não nativamente em nenhum sistema. O `dot -Tsvg`, para
desenhar a saída de `tm dot`, vem do [Graphviz](https://graphviz.org/), que o contêiner não tem.

### Comandos

```text
run MACHINE WORD...     o veredito, os passos e o que fica na fita (--trace: todas as configurações)
play MACHINE WORD       uma animação no terminal (--delay MS entre os passos, 150 por padrão)
steps MACHINE... WORD...  os passos de cada máquina em cada palavra, lado a lado
info MACHINE            fitas, alfabeto, estados e regras
dot MACHINE             um desenho para o Graphviz
encode MACHINE [WORD]   o código de uma máquina, e de uma palavra depois dele, sobre 0 e 1 (--table: explicado)
universal MACHINE WORD  roda a máquina universal no código, e a compara com a execução direta
diagonal MACHINE...     o que cada máquina diz sobre o código de cada uma, e a máquina que discorda de todas
--limit N               os passos depois dos quais uma execução para sem veredito (1000000, e 200 com --trace)
```

Uma execução termina de um de quatro jeitos: aceita, rejeitada, *never halts*, nunca para, quando uma
configuração voltou, ou *no verdict*, sem veredito, quando o limite de passos acabou. `run`, `play` e
`universal` saem com status 0 quando a palavra é aceita e 1 quando não é; um erro na linha de comando ou em
um arquivo sai com status 2. As cores se desligam com `--no-color` ou com a variável `NO_COLOR`.

### Exemplo

Dois bandos de araras se encontram em um fio. A máquina transforma o `+` em um `1`, o que dá uma arara a
mais, e tira uma do fim. A cabeça está entre colchetes.

```text
$ tm run --trace examples/unary-addition.tm 11+1
   step  state   tape
      0  first    _[1]1 + 1 _
      1  first    _ 1[1]+ 1 _
      2  first    _ 1 1[+]1 _
      3  second   _ 1 1 1[1]_
      4  second   _ 1 1 1 1[_]
      5  shoo     _ 1 1 1[1]_
      6  home     _ 1 1[1]_ _
      7  home     _ 1[1]1 _ _
      8  home     _[1]1 1 _ _
      9  home    [_]1 1 1 _ _
     10  done     _[1]1 1 _ _
  11+1  ✔ accepted after 10 steps, with 111 on the tape

$ tm run examples/anbncn.tm aabbcc aabbc
  aabbcc  ✔ accepted after 23 steps, with XXYYZZ on the tape
  aabbc   ✘ rejected after 13 steps, in state find-c, which has no rule for _

$ tm run examples/pacing.tm ...
  ...  ↻ never halts: the configuration of step 2 comes back at step 4

$ tm run examples/coffee.tm ...
  ...  ? no verdict after 1,000,000 steps: it may halt later, or never
```

`./run theory-of-computation/turing-machines demo` faz um passeio de quinze passos por todos os comandos.

## O formato de texto

O formato segue o do [kit de autômatos finitos](../automata/README.pt-BR.md):

```text
# soma um a um número em unário
alphabet  1            # os símbolos das palavras
blank     _            # opcional: o branco, _ quando não há esta linha
tapes     1            # opcional: quantas fitas
states    find done    # opcional: a ordem dos estados
start     find
accept    done         # a máquina para nestes estados e aceita
reject    no           # opcional: para nestes e rejeita
find 1 -> find 1 R     # estado, símbolo lido -> estado, símbolo escrito, movimento: L, R ou S (fica)
find _ -> done 1 S
```

- Um símbolo é um caractere. O asterisco `*` casa com qualquer símbolo quando é lido, e deixa o símbolo como
  está quando é escrito; `\*` é o próprio asterisco, e `\#`, o sustenido.
- Quando várias regras casam, vale a primeira, de modo que uma regra com `*` depois das outras quer dizer
  "em qualquer outro caso". Duas regras para o mesmo estado e os mesmos símbolos são um erro: as máquinas
  são determinísticas.
- Um estado e símbolos sem regra param a máquina, e ela rejeita.
- Com `tapes k`, uma regra tem $k$ símbolos lidos, $k$ escritos e $k$ movimentos, na ordem das fitas:
  `listen a _ -> listen a a R R`. A palavra está na primeira fita, e as outras começam em branco.

| Arquivo | O que faz |
|---|---|
| [unary-addition.tm](examples/unary-addition.tm) | `111+11` vira `11111` |
| [copy.tm](examples/copy.tm), [copy-two-tapes.tm](examples/copy-two-tapes.tm) | o papagaio do Café Quântico transforma um pedido `abb` em `abb#abb`, com uma fita e com duas |
| [anbncn.tm](examples/anbncn.tm) | aceita tantos `a` quantos `b` quantos `c`, nessa ordem: as capivaras atravessam o lago de três em três |
| [coffee.tm](examples/coffee.tm) | aceita as palavras com um `c`, e anda para sempre nas outras |
| [pacing.tm](examples/pacing.tm) | volta à mesma configuração a cada dois passos |
| [busy-beaver-4.tm](examples/busy-beaver-4.tm), [busy-beaver-5.tm](examples/busy-beaver-5.tm) | começam em uma fita vazia e param depois de 107 e de 47.176.870 passos |
| [universal.tm](examples/universal.tm) | roda o código de qualquer máquina de uma fita |
| [diagonal/](examples/diagonal/) | cinco máquinas pequenas que leem códigos |

## Conceitos

### Configurações e vereditos

Uma configuração é o estado, as fitas e os lugares das cabeças, e uma execução é uma sequência delas. Um
autômato finito sempre para no fim da palavra. Uma máquina de Turing pode nunca parar, e essa é a razão do
limite de passos.

Um tipo de execução sem fim pode ser reconhecido com certeza. A máquina é determinística, e, depois que uma
configuração volta, ela se repete para sempre. O simulador guarda uma cópia de uma configuração e sabe, a
cada passo, quantas células diferem dela: uma escrita muda a contagem em no máximo um, e o teste custa tempo
constante. A cópia é renovada nos passos 1, 2, 4, 8 e assim por diante, para que em algum momento ela esteja
dentro do ciclo e não seja mais velha do que o tamanho dele.

`coffee.tm` mostra por que isso não basta. Ela vai para uma célula nova a cada passo, e nenhuma configuração
volta. Nenhum método cobre todos os casos, e é isso que diz a indecidibilidade do problema da parada.

### Mais fitas

Uma segunda fita não reconhece nada de novo, mas pode poupar passos. `tm steps` nas duas máquinas que copiam
uma palavra de $n$ letras:

```text
$ tm steps examples/copy.tm examples/copy-two-tapes.tm ab abab abababab abababababababab
  word              length  copy  copy-two-tapes
  ──────────────────────────────────────────────
  ab                2       21    9
  abab              4       55    15
  abababab          8       171   27
  abababababababab  16      595   51
```

Os testes conferem os números exatos, $2n^2 + 5n + 3$ e $3n + 3$, em todas as palavras de até 6 letras.

### Uma máquina que roda máquinas

`tm encode` escreve uma máquina como uma palavra: os estados, os símbolos e os movimentos ganham números, e
uma regra vira cinco deles, em zeros, com um 1 entre dois.

```text
$ tm encode --table examples/unary-addition.tm 1+1
  states   first=1 done=2 second=4 shoo=5 home=6
  symbols  _=1 1=2 +=3
  moves    L=1 R=2 S=3
  rules
    010010100100
    0100010000100100
    0000101000001010
    000010010000100100
    0000010010000001010
    0000001010010100
    000000100100000010010
  133 symbols, the 111 at the end included
  word   001000100
```

A primeira regra, `0 1 00 1 0 1 00 1 00`, diz: no estado 1 (*first*) com o símbolo 2 (`1`), vá para o estado
1, escreva o símbolo 2 e ande para a direita. `examples/universal.tm` lê uma palavra assim. Ela tem cinco
fitas: o código, duas pilhas com as células à esquerda e à direita da cabeça simulada, o estado simulado e o
símbolo sob a cabeça simulada.

```mermaid
flowchart LR
    M[máquina] -- encode --> C["⟨M, w⟩ sobre 0 e 1"]
    W[palavra] -- encode --> C
    C --> U[máquina universal]
    U --> E["último estado e fitas, em código"]
    M --> D[execução direta]
    W --> D
    D --> S["último estado e fita"]
    E -. o mesmo .- S
```

```text
$ tm universal examples/unary-addition.tm 11+1
  unary-addition on 11+1 is 145 symbols of 0 and 1, with 7 rules
  directly   ✔ accepted after 10 steps, with 111 on the tape
  universal  ✔ accepted after 2,199 steps, in state done with 111 on its tapes
  the same end; about 219 steps of the universal machine for each step of unary-addition
```

### A diagonal

Como uma máquina é uma palavra, ela pode receber o próprio código. `tm diagonal examples/diagonal/*.tm`
imprime o que cada uma de cinco máquinas diz sobre o código de cada uma, e depois uma linha $D$ que inverte
a diagonal. $D$ é diferente de cada máquina da lista em um lugar, seja qual for a lista. Se um programa
conseguisse preencher a tabela para toda máquina, com os pontos de interrogação, $D$ seria ela mesma uma
máquina, e teria de discordar de si própria.

A explicação completa está em
[Máquinas de Turing, decidibilidade e o problema da parada](../notes/decidability.pt-BR.md): as definições,
a simulação de muitas fitas por uma, a máquina universal, as demonstrações sobre $A_{TM}$ e o problema da
parada, os castores ocupados e o teorema de Rice.

## Usando o pacote

```go
m, err := turing.Parse(text)
word, err := m.Word("111+11")
r := m.Run(word, turing.DefaultLimit, nil) // ou uma função que recebe cada configuração
r.Verdict   // Accepted, Rejected, Loops ou Unsettled
r.Steps
r.Output(m) // "11111"

code, encoding, err := turing.Encode(m) // o código da máquina
input := code + encoding.Word(word)     // o que universal.tm lê
```

O [doc.go](doc.go) tem a visão geral, e o [example_test.go](example_test.go), um exemplo que roda.

## Testes

```sh
./run theory-of-computation/turing-machines test
```

- **As máquinas de exemplo** ([turing_test.go](turing_test.go)), em palavras de resultado conhecido: todas
  as somas até 12 + 12, com a fita conferida, e palavras que não são somas; a cópia de todas as palavras de
  até 6 letras, com a fita e o número exato de passos; todas as palavras sobre `a`, `b` e `c` de até 9
  letras, das quais exatamente quatro são aceitas; os castores ocupados, com os seus passos e os seus uns; e
  as máquinas que nunca param. O mesmo arquivo testa o formato de texto e os seus erros, o limite de passos,
  as configurações e o código.
- **Testes de propriedade** ([property_test.go](property_test.go)), em milhares de máquinas aleatórias de
  sementes fixas:
  - o simulador passa pelas mesmas configurações que uma transcrição direta da definição, com uma, duas e
    três fitas, e dá o mesmo veredito; quando diz que uma máquina nunca para, as duas configurações que ele
    aponta são iguais;
  - a máquina universal termina com o mesmo veredito, o mesmo estado e a mesma fita que a máquina
    codificada.
- **De ponta a ponta** ([internal/cli/cli_test.go](internal/cli/cli_test.go)): o passeio roteirizado vai até
  o fim, a saída de `encode` é uma entrada de `universal.tm`, `play` desenha por cima de si mesmo em um
  terminal, e os erros dizem o que fazer.

Um teste de propriedade que falha imprime a semente e a máquina que o quebrou.

## Limitações

- *No verdict* é tudo o que o `tm` diz da maioria das execuções sem fim: ele só reconhece aquelas em que uma
  configuração volta.
- As máquinas são determinísticas. Não há busca pelas escolhas de uma máquina não determinística.
- Um símbolo é um caractere, e uma fita tem 255 deles no máximo. A impressão das configurações é alinhada
  para caracteres que ocupam uma coluna.
- `encode` recebe máquinas de uma fita, e a máquina universal tem cinco, de modo que ela não consegue rodar
  o próprio código.
- Os números do código estão em unário, e por isso o código cresce com o quadrado do tamanho de uma máquina,
  e o tempo da máquina universal também.
- `diagonal` escreve `?` para uma execução sem veredito e deixa $D$ tomá-lo como "nunca aceita". Um
  `--limit` maior pode transformar um `?` em uma resposta.
- `play` desenha um quadro por passo, também em execuções de milhões de passos; escolha uma palavra curta,
  ou um `--limit`.

## Além do trabalho

- **Máquinas de várias fitas,** até nove, e a comparação dos passos com uma fita:
  `tm steps examples/copy.tm examples/copy-two-tapes.tm ab abab`.
- **Uma máquina universal escrita no mesmo formato,** com o codificador que a alimenta e um comando que
  compara o seu fim com o da execução direta: `tm universal examples/copy.tm ab`.
- **Execuções sem fim reconhecidas** quando uma configuração volta: `tm run examples/pacing.tm ...`.
- **O argumento da diagonal em códigos reais:** `tm diagonal examples/diagonal/*.tm`.
- **Castores ocupados:** `tm run --limit 50000000 examples/busy-beaver-5.tm ''` leva cerca de um segundo
  para os seus 47.176.870 passos.
- **Uma fita animada:** `tm play examples/copy.tm abb`.
- **Um passeio roteirizado:** `./run theory-of-computation/turing-machines demo`, que para com um erro se um
  passo não mostra o que diz.

## Referências

- SIPSER, M. Introduction to the Theory of Computation. 3. ed. Cengage Learning, 2012.
- DAVIS, M. D.; SIGAL, R.; WEYUKER, E. J. Computability, Complexity, and Languages. 2. ed. Academic Press, 1994.
- TURING, A. M. On Computable Numbers, with an Application to the Entscheidungsproblem. Proceedings of the
  London Mathematical Society, s2-42(1), 1937. DOI 10.1112/plms/s2-42.1.230.
- RADO, T. On Non-Computable Functions. Bell System Technical Journal, 41(3), 1962. DOI
  10.1002/j.1538-7305.1962.tb00480.x.

Veja as [referências de teoria da computação](../../docs/references/theory-of-computation.md).
