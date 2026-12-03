[English](README.md) · **Português**

# Mini-Prolog

Um interpretador de um Prolog pequeno, escrito em Haskell: um leitor de fatos, regras e consultas, a unificação com o
occurs check e uma máquina que procura demonstrações, volta à última escolha quando uma falha e mostra uma solução de cada vez.
A sessão sabe rastrear uma consulta ou desenhar a sua árvore de resolução. Lê-lo mostra o que uma linguagem lógica faz com
um programa que só diz o que é verdade.

| | |
|---|---|
| Área | [Linguagens de programação](../README.pt-BR.md) |
| Linguagem e ferramentas | Haskell, GHC 9.14.1 e Cabal, com os pacotes que vêm com o GHC; ormolu, hlint |
| Roda em | `haskell` |

O trabalho é em Haskell, como o resto da área, porque uma busca que ninguém olhou ainda é um valor preguiçoso, e voltar a uma
escolha mais antiga é usar de novo um valor mais antigo.

## O que pede

Um interpretador que responde a consultas sobre um programa feito de fatos e regras:

- Um leitor de fatos, regras e consultas com átomos, variáveis, termos compostos e listas.
- Unificação, com substituições.
- Resolução SLD, em profundidade, com retrocesso e variáveis novas em cada uso de uma cláusula.
- Um prompt que mostra uma solução e procura a próxima quando pedem.
- Uma árvore genealógica e um sistema especialista pequeno como exemplos.
- O corte, a negação por falha, um rastro e a aritmética com `is`.

## Como rodar

### Em container

Na raiz do repositório (o [guia de execução](../../docs/running.pt-BR.md) explica a preparação da primeira vez):

```sh
./run programming-languages/mini-prolog test                        # formato, dicas e todos os testes
./run programming-languages/mini-prolog run                         # abre uma sessão
./run programming-languages/mini-prolog run examples/family.pl      # abre uma com um programa
./run programming-languages/mini-prolog run -g 'father(tonico, X)' examples/family.pl   # imprime todas as soluções
./run programming-languages/mini-prolog demo                        # um passeio em doze passos, sem entrada
./run programming-languages/mini-prolog shell                       # abre um terminal na mesma imagem
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. Um programa seu pode ficar em qualquer lugar desta
pasta, como `build/mine.pl`, com o caminho a partir daqui.

### Nativo

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | GHC 9.10 ou mais novo e Cabal, do [GHCup](https://www.haskell.org/ghcup/) | `cabal run prolog`, `cabal run prolog -- examples/family.pl` e `cabal test` |
| macOS | os mesmos | os mesmos comandos |
| Windows | os mesmos, instalados pelo PowerShell | os mesmos comandos |

O pacote não precisa de nada do Hackage, mas o Cabal procura o índice dele na primeira vez que roda numa máquina:
`cabal update` o baixa. `sh tests/program.sh`, que testa o programa por fora, precisa dele em `build/prolog`. Os comandos
foram conferidos no Linux com o GHC 9.14.1, dentro do container, e não no macOS nem no Windows.

### Exemplo

```text
$ ./run programming-languages/mini-prolog run -g 'ancestor(Who, jilo), habit(Who, What)' examples/family.pl
Who = jaci, What = 'naps on the pedal boats'
Who = tonico, What = 'has been waiting for the same bus since spring'
```

Numa sessão, `?- ` é o prompt e `|  ` pede o resto de uma consulta, que termina com um ponto final. Depois de uma solução, `;`
procura a próxima e Enter para:

```text
?- ,load examples/silent-car.pl
75 clauses from examples/silent-car.pl
?- fault(farofa, Fault).
Fault = 'an unplugged cable' .
?- said(Case, loudspeaker, silence).
Case = corn_cob ;
Case = farofa ;
Case = flat_battery.
?- said(two_faults, engine, Engine),
|  remedy(two_faults, Remedy).
Engine = coughs, Remedy = 'a hair dryer and patience' .
?- falt(farofa, Fault).
error: falt/2 is not defined; did you mean fault/2?
```

Uma resposta que termina em `.` logo depois do valor era a última, e a busca sabe disso. Com um espaço antes do `.`, sobravam
escolhas quando alguém parou. Elas poderiam dar outra solução ou não.

| Comando da sessão | O que faz |
|---|---|
| `,help` | lista os comandos |
| `,load ARQUIVO` | lê um programa; um arquivo que já foi lido é substituído |
| `,add CLÁUSULAS` | acrescenta cláusulas ao programa |
| `,list`, `,list NOME` | mostra o programa, ou as cláusulas de um predicado, também da biblioteca |
| `,trace CONSULTA` | roda uma consulta e mostra cada chamada, saída, nova tentativa e falha |
| `,tree CONSULTA` | desenha a árvore de resolução de uma consulta, com todas as soluções |
| `,limit`, `,limit NÚMERO` | mostra ou muda quantos passos uma consulta pode dar sem uma resposta |
| `,quit` | sai, como Ctrl-D e `halt.` |

Num terminal, `;` e a barra de espaço valem sem Enter, as setas andam na linha e nas linhas anteriores, Tab completa o nome de um
predicado, e Ctrl-C larga o que está sendo digitado ou para a consulta que roda. `--history ARQUIVO` guarda as linhas entre
sessões. `--no-color` e a variável `NO_COLOR` desligam as cores.

Com `-g CONSULTA`, o código de saída é 0 quando há uma solução, 1 quando não há nenhuma e 2 depois de um erro. `--first NÚMERO`
para depois de algumas soluções, e `--tree CONSULTA` escreve a árvore de resolução como um diagrama Mermaid.

### Programas de exemplo

| Arquivo em [examples/](examples/) | O que mostra |
|---|---|
| [family.pl](examples/family.pl) | quatro gerações das capivaras do lago municipal: relações que rodam em todas as direções, recursão, negação, contagem e um corte no jeito como os patos cumprimentam cada uma |
| [five-capybaras.pl](examples/five-capybaras.pl) | um canto dessa família, para a árvore abaixo |
| [silent-car.pl](examples/silent-car.pl) | o carro que vende pamonhas e ficou mudo: as [regras do sistema especialista](../../artificial-intelligence/expert-system/knowledge/pamonha-car.rules) com o caso como argumento, e um interpretador desta linguagem nesta linguagem que explica uma conclusão |
| [gossip.pl](examples/gossip.pl) | quem sabe da festa surpresa: [regras que andam em círculo](../../artificial-intelligence/expert-system/knowledge/gossip.rules), e a lista que sai dele |

## Uma consulta, passo a passo

[five-capybaras.pl](examples/five-capybaras.pl) tem quatro fatos e esta regra, que diz que os avós de alguém são os pais dos
seus pais:

```prolog
parent(jaci, bento).
parent(goiaba, hortensia).
parent(bento, hortensia).
parent(hortensia, jilo).

grandparent(Grandparent, Child) :- parent(Grandparent, Parent), parent(Parent, Child).
```

Uma consulta é uma lista de **objetivos** a provar. Cada passo pega o primeiro objetivo e uma cláusula cuja cabeça unifica com
ele, e põe o corpo da cláusula no lugar do objetivo. Um fato não tem corpo, então o objetivo apenas some. Quando não sobram
objetivos, os valores das variáveis da consulta são uma **solução**. Para `grandparent(Who, jilo)`:

1. A única cláusula de `grandparent/2` ganha variáveis novas, `Grandparent_1`, `Parent_1` e `Child_1`. A cabeça unifica com o
   objetivo: `Grandparent_1` representa `Who`, e `Child_1` é `jilo`. Os objetivos agora são `parent(Who, Parent_1), parent(Parent_1, jilo)`.
2. O primeiro objetivo unifica com o primeiro fato, com `Who = jaci` e `Parent_1 = bento`. Sobra `parent(bento, jilo)`, e nenhum fato
   unifica com ele. A busca **volta** à última escolha, onde esses dois valores ainda não existiam.
3. O segundo fato dá `Who = goiaba` e `Parent_1 = hortensia`. `parent(hortensia, jilo)` é o quarto fato, não sobram objetivos, e a
   solução é `Who = goiaba`.
4. Um `;` volta à mesma escolha. O terceiro fato dá `Who = bento`, e outra solução.
5. O quarto fato dá `Who = hortensia` e `Parent_1 = jilo`. `parent(jilo, jilo)` falha, não há mais escolhas, e a resposta é `false`.

Cada jeito de continuar é um ramo da **árvore de resolução**. A busca a percorre da esquerda para a direita e de cima para baixo. Este
diagrama é o que `--tree 'grandparent(Who, jilo)'` escreve:

```mermaid
flowchart TD
    n0["?- grandparent(Who, jilo)"]
    n1["parent(Who, Parent_1), parent(Parent_1, jilo)"]
    n0 -->|"clause 1"| n1
    n2["parent(bento, jilo)<br/><i>fails</i>"]
    n1 -->|"clause 1, Who = jaci, Parent_1 = bento"| n2
    n3["parent(hortensia, jilo)"]
    n1 -->|"clause 2, Who = goiaba, Parent_1 = hortensia"| n3
    n4(["Who = goiaba"])
    n3 -->|"clause 4"| n4
    n5["parent(hortensia, jilo)"]
    n1 -->|"clause 3, Who = bento, Parent_1 = hortensia"| n5
    n6(["Who = bento"])
    n5 -->|"clause 4"| n6
    n7["parent(jilo, jilo)<br/><i>fails</i>"]
    n1 -->|"clause 4, Who = hortensia, Parent_1 = jilo"| n7
```

O rastro é o mesmo caminho com uma linha a cada vez que se entra num objetivo ou se sai dele, e a sua profundidade:

```text
?- ,load examples/five-capybaras.pl
6 clauses from examples/five-capybaras.pl
?- ,trace grandparent(Who, jilo).
Call  1  grandparent(Who, jilo)
Call  2    parent(Who, Parent_1)
Exit  2    parent(jaci, bento)
Call  2    parent(bento, jilo)
Fail  2    parent(bento, jilo)
Redo  2    parent(Who, Parent_1)
Exit  2    parent(goiaba, hortensia)
Call  2    parent(hortensia, jilo)
Exit  2    parent(hortensia, jilo)
Exit  1  grandparent(goiaba, jilo)
Who = goiaba ;
Redo  2    parent(Who, Parent_1)
Exit  2    parent(bento, hortensia)
Call  2    parent(hortensia, jilo)
Exit  2    parent(hortensia, jilo)
Exit  1  grandparent(bento, jilo)
Who = bento ;
Redo  2    parent(Who, Parent_1)
Exit  2    parent(hortensia, jilo)
Call  2    parent(jilo, jilo)
Fail  2    parent(jilo, jilo)
Fail  1  grandparent(Who, jilo)
false.
```

### O corte

`some_grandparent/2`, no mesmo arquivo, é a mesma regra com um `!` no fim. Um corte sempre tem sucesso, e esquece todas as escolhas
feitas desde que se entrou na cláusula, com as outras cláusulas do predicado. Os dois ramos da direita não são mais falhas: ninguém
olha para eles.

```text
?- ,tree some_grandparent(Who, jilo).
some_grandparent(Who, jilo)
└── [clause 1]  parent(Who, Parent_1), parent(Parent_1, jilo), !
    ├── [clause 1, Who = jaci, Parent_1 = bento]  parent(bento, jilo), !  fails
    └── [clause 2, Who = goiaba, Parent_1 = hortensia]  parent(hortensia, jilo), !
        └── [clause 4]  !
            └── [cut]  solution: Who = goiaba
```

As escolhas de quem chamou o predicado ficam. [cut.session](tests/sessions/cut.session) tem os casos em que é fácil errar, como um
corte num predicado que uma negação chama.

### Regras em círculo

Em [gossip.pl](examples/gossip.pl), Clodoaldo sabe o que Neide sabe, Neide sabe o que Clodoaldo sabe, e só uma terceira regra diz de onde
a notícia veio. `informed(cake, zuleide)` segue das regras, e a busca nunca a encontra: o primeiro ramo da árvore desce para sempre, e a
resposta está à direita dele. Um limite de passos encerra a consulta:

```text
?- ,load examples/gossip.pl
20 clauses from examples/gossip.pl
?- informed(cake, zuleide).
error: stopped after 1,000,000 steps without an answer; the rules may go round in a circle
  the next goals were informed(cake, neide), informed(cake, neide)
?- knows(cake, zuleide).
true .
?- knows(bread, zuleide).
false.
```

`knows/2` tem as mesmas regras com uma lista dos objetivos que esperam pelo atual, e falha quando um objetivo está na sua própria lista. O
[sistema especialista](../../artificial-intelligence/expert-system/README.pt-BR.md) faz isso sozinho. Lá um fato não tem variáveis, então dois
objetivos são o mesmo quando são iguais, e o programa pode lembrar os que estão sendo provados. Aqui um objetivo num círculo muitas vezes não é
o mesmo: em `n(s(X)) :- n(X).` cada chamada tem outro termo. Um limite de passos não distingue um círculo de uma busca longa, e por isso a
mensagem diz "may", "talvez".

| | Sistema especialista | Aqui |
|---|---|---|
| Regras na ordem da fofoca | descobre que Zuleide sabe | para no limite |
| Um círculo sem nada para achar | falha | para no limite, ou falha com uma lista como em `knows/2` |
| Soluções | uma demonstração de cada fato | todas, uma de cada vez |
| Variáveis | nenhuma; uma regra para cada caso | uma regra para todos os casos, e consultas com a incógnita em qualquer lugar |

## A linguagem

Os programas são uma parte do Prolog padrão, e a maioria deve rodar em outros sistemas. Nenhum outro Prolog foi usado para conferir este: as
[respostas esperadas](#testes) foram calculadas à mão ou vêm de jeitos independentes de chegar nelas.

### O que dá para escrever

| Termo | Exemplos |
|---|---|
| Átomos | `jaci`, `[]`, `+`, `:-`; entre aspas, quaisquer caracteres: `'Dona Zuleide'`, `'it''s'`, `'two\nlines'`, `'\xe7\'` |
| Inteiros de qualquer tamanho | `42`, `-7` |
| Variáveis | `Who`, `_Who` e `_`, uma nova a cada vez |
| Termos compostos | `parent(jaci, bento)`, sem espaço antes do `(` |
| Listas | `[a, b, c]`, `[First, Second\|Others]` |
| Operadores | `1 + 2 * 3` é `+(1, *(2, 3))` |
| Comentários | `%` até o fim da linha, `/* … */` |

Uma cláusula é `cabeça.` ou `cabeça :- objetivo, objetivo.`, e termina com um ponto final e um espaço ou uma linha nova. Estes são os
operadores, dos que unem menos aos que unem mais. Parênteses mudam a ordem.

| Prioridade | Operadores |
|---|---|
| 1200 | `:-` entre e antes, `?-` antes |
| 1150 | `dynamic` antes |
| 1100 | `;`, para a direita |
| 1050 | `->`, para a direita |
| 1000 | `,`, para a direita |
| 900 | `\+` antes |
| 700 | `=` `\=` `==` `\==` `@<` `@=<` `@>` `@>=` `=..` `is` `=:=` `=\=` `<` `=<` `>` `>=` |
| 500 | `+` `-`, para a esquerda |
| 400 | `*` `/` `//` `mod` `rem`, para a esquerda |
| 200 | `^`, para a direita; `-` e `+` antes |

### O que um objetivo pode ser

| Grupo | Predicados |
|---|---|
| Controle | `,` `;` `->` com e sem `;`, `!`, `\+`, `call/1` a `call/8`, `true`, `fail`, `false`, `halt` |
| Unificação e comparação | `=` `\=` `unify_with_occurs_check/2`, e `==` `\==` `@<` `@=<` `@>` `@>=`, que não dão valores |
| Aritmética | `is` `=:=` `=\=` `<` `=<` `>` `>=`, com `+` `-` `*` `//` `mod` `rem` `^` `min` `max` `abs` `sign` |
| Tipos de termos | `var` `nonvar` `atom` `integer` `number` `atomic` `compound` |
| Termos, programas e soluções | `=..`, `clause/2`, `findall/3`, `sort/2` |
| Saída | `write/1`, `writeq/1`, `nl/0` |
| A biblioteca, em [lists.pl](library/lists.pl) | `append/3` `member/2` `select/3` `permutation/2` `reverse/2` `last/2` `length/2` `sum_list/2` `between/3` `once/1` `forall/2` `maplist/2` `maplist/3` |

Um programa que define um predicado da biblioteca usa o seu próprio. Os outros são da linguagem, e definir um deles é um erro.

### O occurs check

Existe um valor de `X` que torna `X` e `f(X)` iguais? Não: ele seria `f(f(f(…)))`, sem fim, e um termo é finito. A unificação precisa
procurar `X` dentro do outro termo antes de dar um valor a `X`, e isso é o **occurs check**. Ele pode custar tanto quanto o tamanho do
termo.

O Prolog padrão não exige essa verificação em `=`, e tem `unify_with_occurs_check/2` para quando ela importa. O SWI-Prolog a pula por
padrão e tem uma opção para ligá-la. **Aqui a verificação está sempre ligada**, então `=` e `unify_with_occurs_check/2` são a mesma coisa, e o
que a busca demonstra a partir de fatos e regras de fato segue deles:

```text
?- X = f(X).
false.
?- ,add younger(X, child(X)).
?- younger(Me, Me).
false.
```

Sem a verificação, `younger(Me, Me)` teria sucesso, e ninguém é filho de si mesmo. Ela é pulada num lugar onde não pode achar nada: quando uma
variável da cabeça de uma cláusula aparece pela primeira vez, ela é nova e não está em nenhum outro lugar. Isso cobre a maioria dos passos.
Juntar uma lista com `append/3`, por exemplo, não percorre o resto da lista a cada passo.

### Em que ela difere do padrão

- **O occurs check está sempre ligado**, como acima.
- **Um erro encerra a consulta.** Não há `catch/3` nem `throw/1`.
- **Os números são inteiros.** `/` é um erro que sugere `//`, que joga a fração fora.
- **O programa não muda enquanto roda.** Não há `assertz/1` nem `retract/1`. `clause/2` lê as cláusulas de todo predicado do programa, e não só as dos
  declarados com `dynamic`.
- **Os operadores são fixos**, sem `op/3`, e um nome entre aspas nunca é um deles.
- **A única diretiva é `:- dynamic`**, que diz que um predicado pode não ter cláusulas. Um objetivo de um predicado que não foi definido nem declarado
  é um erro.
- **Uma consulta tem um limite de passos** entre duas respostas, 1.000.000 a menos que `--limit` ou `,limit` o mude.
- **O que falta**: strings entre aspas duplas, códigos de caracteres, chaves e regras de gramática (`-->`), `bagof/3`, `setof/3`,
  `functor/3`, `arg/3`, `copy_term/2`, entrada, arquivos e módulos.

## Como funciona

```mermaid
flowchart LR
    Text["texto"] -->|Reader| Clauses["cláusulas"]
    Text -->|Reader| Query["consulta"]
    Clauses --> Machine
    Query --> Machine
    Machine -->|"uma de cada vez"| Solutions["soluções"]
    Machine -->|"cada passo"| Views["rastro e árvore"]
    Solutions -->|Printer| Answers["respostas como texto"]
```

| Módulo de [src/Prolog/](src/Prolog/) | O que faz |
|---|---|
| [Term](src/Prolog/Term.hs), [Operators](src/Prolog/Operators.hs), [Token](src/Prolog/Token.hs), [Reader](src/Prolog/Reader.hs), [Printer](src/Prolog/Printer.hs) | termos; texto em termos, pela prioridade de cada operador; termos em texto que, lido de novo, dá o mesmo termo |
| [Unify](src/Prolog/Unify.hs) | substituições, unificação e o occurs check |
| [Resolve](src/Prolog/Resolve.hs) | um passo: uma cláusula com variáveis novas, e a sua cabeça unificada com um objetivo |
| [Program](src/Prolog/Program.hs), [library/lists.pl](library/lists.pl) | cláusulas por predicado, e a biblioteca, que vai dentro do programa |
| [Machine](src/Prolog/Machine.hs), [Builtins](src/Prolog/Builtins.hs) | a busca, com as suas construções de controle; os predicados que dão uma resposta ou nenhuma |
| [Tree](src/Prolog/Tree.hs), [Answer](src/Prolog/Answer.hs) | a árvore de resolução a partir dos passos de uma busca; soluções como texto |
| [Interpreter](src/Prolog/Interpreter.hs), [Session](src/Prolog/Session.hs), [Transcript](src/Prolog/Transcript.hs) | lê programas e descreve erros; recebe linhas e comandos; toca sessões gravadas |

A máquina tem duas coisas: os **objetivos** que sobram, com os valores até ali, e uma pilha de **escolhas**, cada uma com os objetivos e os
valores de quando foi feita. Nada muda no lugar. Voltar é pegar a escolha do topo, e um corte é pegar a pilha que havia quando se entrou na
cláusula, que cada objetivo leva consigo.

`search` dá uma lista preguiçosa de eventos: um passo, uma linha do rastro, uma saída, uma solução. A sessão lê a lista até uma solução e guarda o
resto sem calculá-lo, e é isso que significa "mais quando pedem". O limite conta os passos, o rastro mostra as linhas, e a árvore é feita dos
passos.

## Conceitos

- **Unificação.** Encontra os valores mais gerais que tornam dois termos iguais. `f(X, b)` e `f(a, Y)` dão `X = a, Y = b`. As equações que sobram são uma
  lista, e cada uma é resolvida, dividida em menores ou impossível.
- **Substituições.** Um mapa de variáveis para termos cujas variáveis também podem ter valores. Acrescentar um valor custa $O(\log n)$ com $n$ valores, e
  deixa o mapa antigo como estava.
- **Resolução SLD.** O primeiro objetivo é trocado pelo corpo de uma cláusula cuja cabeça unifica com ele. Cada solução é uma consequência do
  programa.
- **Busca em profundidade com retrocesso.** Gasta pouca memória, e pode perder uma solução que está à direita de um ramo sem fim.
- **Renomeação.** Cada uso de uma cláusula tem variáveis só dele. Sem isso, uma regra recursiva misturaria os valores de duas chamadas.
- **Negação por falha.** `\+ G` tem sucesso quando a busca por `G` termina sem uma solução. Só é seguro ler isso como "não" quando `G` não tem
  variáveis sem valor naquele momento.
- **O corte.** Faz um programa esquecer escolhas. Ele pode poupar trabalho, e pode mudar o significado de um programa também.

A explicação completa está em [unificação e resolução](../notes/unification-and-resolution.pt-BR.md), com uma equação seguida à mão.

## Testes

`./run … test` compila com `-Wall`, em que um aviso é um erro, confere o formato com o ormolu e as dicas do hlint, e roda
dois conjuntos de testes.

As respostas esperadas não saíram de outro Prolog, que as imagens deste repositório não têm. As das tabelas e das sessões gravadas foram
**calculadas à mão** a partir do programa e das regras da linguagem. Os casos aleatórios são comparados com outro jeito de chegar à resposta.

`cabal test` roda os de [tests/](tests/) que usam os módulos:

- o leitor, com o termo ou o erro, a sua linha e a sua coluna para cada texto, e termos aleatórios que são impressos e lidos de novo;
- a unificação à mão, com o occurs check, e em pares aleatórios de termos: o resultado torna os termos iguais, é o mais geral, não depende da ordem dos
  dois, e existe sempre que experimentar todos os valores pequenos encontra um;
- um passo da máquina contra renomear a cláusula e unificar, em objetivos e cláusulas aleatórios;
- a lista inteira de respostas, em ordem, de consultas pequenas: a busca, a biblioteca, 18 usos do corte, a negação e os erros;
- 4.000 programas aleatórios com cortes, condições e negações contra um [interpretador com outro desenho](tests/Reference.hs), em que um objetivo é a
  lista das suas respostas; e 1.500 só com fatos e regras contra tudo o que segue dos fatos;
- 1.500 desses programas com o rastro ligado, e 1.500 cuja árvore de resolução precisa ter as mesmas soluções;
- o conjunto inteiro de soluções de consultas à [família](examples/family.pl);
- [silent-car.pl](examples/silent-car.pl) e [gossip.pl](examples/gossip.pl) contra as regras e os casos do sistema especialista, que os testes leem de lá:
  as mesmas conclusões em cada caso, e em 400 aleatórios;
- as sessões gravadas de [tests/sessions/](tests/sessions/): o que foi digitado e o que a sessão respondeu, cada grupo com uma
  frase que diz o que ele mostra. A demonstração e as sessões deste README e do texto de conceitos também são tocadas.

Os valores aleatórios vêm de um gerador com semente fixa ([tests/Generator.hs](tests/Generator.hs)), então toda execução
confere os mesmos. [tests/program.sh](tests/program.sh) roda o programa por fora: consultas na linha de comando e o seu código de saída, arquivos com
erros, um pipe, os limites de passos e de memória, uma interrupção, o diagrama desta página e um terminal com Tab, as setas e as cores.

```sh
./run programming-languages/mini-prolog test
```

Uma verificação que falha imprime o que era esperado e o que veio. `build/prolog --play ARQUIVO` mostra uma sessão até a
resposta que mudou, e `build/prolog --record ARQUIVO` grava as respostas de agora no arquivo, para comparar com `git diff`.

## Limitações

- A linguagem é pequena, e [em que ela difere do padrão](#em-que-ela-difere-do-padrão) lista o que falta.
- Uma consulta em círculo termina no limite de passos, e não porque o círculo é encontrado. Não há tabulação.
- Os valores das variáveis são guardados até o fim de uma consulta, também os que nada mais usa, a menos que a máquina volte. Então uma consulta que roda por
  muito tempo sem voltar precisa de cada vez mais memória. Uma contagem até um milhão usou 160 MiB, e uma até dez milhões 1,2 GiB. O heap é limitado a 2 GiB.
- Uma recursão com trabalho a fazer depois de cada chamada também precisa de pilha, que é limitada a 64 MiB: o comprimento de uma lista com um milhão de itens, escrito
  sem um acumulador, coube, e um com três milhões não. `+RTS -K256m -M4g -RTS` no fim da linha de comando dá mais dos dois a um programa.
- Ele é lento perto de um Prolog compilado. A contagem até um milhão levou 2,1 segundos, a mediana de cinco execuções no container com outros programas rodando na
  máquina.
- As cláusulas para um objetivo são tentadas uma a uma, depois de uma olhada no nome mais externo de cada argumento. Não há índice, então um predicado com milhares de
  fatos é lento.
- Uma árvore é desenhada até 200 nós.
- As linhas de uma sessão só ficam guardadas entre sessões com `--history`.
- A sessão no terminal foi experimentada no Linux, dentro do container, e não no macOS nem no Windows.

## Além do enunciado

- **O corte e a negação por falha**, também um dentro do outro, `->` e `;`, e `findall/3`.
- **O rastro**, com `,trace CONSULTA`, e **a árvore de resolução**, com `,tree CONSULTA` na sessão e `--tree CONSULTA` para um diagrama que o GitHub mostra.
- **Inteiros de qualquer tamanho** com `is`, em que um valor que falta é um erro que diz o nome da variável. [arithmetic.session](tests/sessions/arithmetic.session)
  tem os casos.
- **Uma biblioteca na própria linguagem**, [library/lists.pl](library/lists.pl).
- **A explicação de uma demonstração** na própria linguagem: `how/1` em [silent-car.pl](examples/silent-car.pl) lê as cláusulas com `clause/2`.
- **Erros com a linha, uma marca e uma sugestão**, e um aviso para uma variável que uma cláusula tem uma vez só.
- **Edição de linha, histórico e completação**, com a haskeline, que vem com o GHC.
- **Um limite de passos e um de memória**, para que uma regra em círculo seja um erro e não uma máquina que para de responder.
- **Sessões gravadas** que são documentação e teste ao mesmo tempo: `build/prolog --play demo/tour.session`.

## Referências

- ROBINSON, J. A. A machine-oriented logic based on the resolution principle. Journal of the ACM, 12(1), p. 23-41, 1965. A unificação, e a
  resolução que a usa.
- MARTELLI, A.; MONTANARI, U. An efficient unification algorithm. ACM Transactions on Programming Languages and Systems, 4(2), p. 258-282,
  1982. A unificação como equações resolvidas uma a uma.
- VAN EMDEN, M. H.; KOWALSKI, R. A. The semantics of predicate logic as a programming language. Journal of the ACM, 23(4), p. 733-742, 1976. O que um
  programa significa, como tudo o que segue dos seus fatos.
- CLARK, K. L. Negation as failure. In: Logic and data bases. Springer, 1978. p. 293-322. Quando dá para ler `\+` como "não".
- NILSSON, U.; MAŁUSZYŃSKI, J. Logic, programming and Prolog. 2. ed. Wiley, 1995. Programas definidos, resolução SLD, negação e o corte.
- SWI-PROLOG. Reference manual. O occurs check num sistema que muita gente usa.

Onde e quando cada entrada foi conferida está nas
[referências de linguagens de programação](../../docs/references/programming-languages.md).
