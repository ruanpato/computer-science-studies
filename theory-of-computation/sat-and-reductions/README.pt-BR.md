[English](README.md) · **Português**

# Resolvedor de SAT e reduções

Um pacote Go e uma ferramenta de linha de comando, `sat`, que decidem se uma fórmula pode ficar verdadeira, e
que transformam fórmulas em grafos. SAT, 3-SAT, clique e cobertura de vértices são quatro problemas que
parecem diferentes e são o mesmo: a ferramenta pega uma instância do primeiro, faz uma de cada um dos outros,
resolve todas e traz a solução da última de volta para a primeira.

| | |
|---|---|
| Área | [Teoria da computação](../README.pt-BR.md) |
| Linguagem e ferramentas | Go 1.27, só a biblioteca padrão; `gofmt`, `go vet`, `go test` |
| Roda em | `go` |

O trabalho é em Go, como os outros da área, e uma linguagem compilada leva as medições a fórmulas difíceis o
bastante para serem interessantes.

## O que pede

Construir um resolvedor de SAT e as reduções que mostram que outros problemas são tão difíceis quanto ele,
como programas que rodam nos dois sentidos.

- um leitor de fórmulas no formato DIMACS, e um resolvedor DPLL com propagação unitária e eliminação de
  literais puros;
- a redução de SAT para 3-SAT;
- as reduções de 3-SAT para clique e de clique para cobertura de vértices;
- resolvedores que tentam tudo para clique e para cobertura de vértices, em grafos pequenos;
- instâncias aleatórias a partir de uma semente, algumas com solução e outras sem;
- uma explicação de P, NP, NP-completude e de cada redução, com uma instância pequena desenhada.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run theory-of-computation/sat-and-reductions test                                    # gofmt, go vet e todos os testes
./run theory-of-computation/sat-and-reductions demo                                    # o passeio roteirizado, sem entrada
./run theory-of-computation/sat-and-reductions run help                                # os comandos do sat
./run theory-of-computation/sat-and-reductions run solve --trace examples/party.cnf    # todos os passos de uma busca
./run theory-of-computation/sat-and-reductions run chain examples/breakfast.cnf        # SAT → 3-SAT → clique → cobertura, e a volta
./run theory-of-computation/sat-and-reductions run sudoku examples/puzzle.sudoku
./run theory-of-computation/sat-and-reductions shell                                   # um shell na imagem go
```

Depois de `run`, a primeira palavra é o comando do `sat`; os caminhos são relativos a esta pasta. No Windows
PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativamente

Com Go 1.27 ou mais novo, desta pasta:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | Go de [go.dev/dl](https://go.dev/dl/) ou do gerenciador de pacotes | `go test ./...`, `go run ./cmd/sat demo`, `go build -o build/sat ./cmd/sat` |
| macOS | Go de go.dev/dl ou do Homebrew (`brew install go`) | os comandos do Linux |
| Windows | Go de go.dev/dl ou `winget install GoLang.Go` | `go test ./...`, `go run ./cmd/sat demo`, `go build -o build\sat.exe ./cmd/sat` |

Os comandos foram conferidos dentro do contêiner, e não nativamente em nenhum sistema. O `dot -Tsvg`, para
desenhar a saída de `sat dot`, vem do [Graphviz](https://graphviz.org/), que o contêiner não tem.

### Comandos

```text
solve FILE.cnf              um modelo, ou que não há nenhum (--trace, --branch RULE, --no-unit, --no-pure, --limit N)
compare FILE.cnf            a mesma fórmula por todas as variantes da busca, e por força bruta quando é pequena
reduce TO FILE              escreve a instância de outro problema: 3sat, clique ou cover; de um grafo, cover ou sat
chain FILE.cnf              SAT para 3-SAT para clique para cobertura: resolve cada um, e traz cada solução de volta
dot FILE.cnf                o grafo da clique, para o Graphviz
clique FILE.col K           K vértices ligados dois a dois
cover FILE.col K            no máximo K vértices com uma ponta de cada aresta
color FILE.col K            uma coloração com K cores, como fórmula
sudoku FILE                 a solução de um quebra-cabeça de 4×4 ou 9×9, como fórmula
generate KIND               random, sat, unsat, pigeons ou sudoku, a partir de uma --seed
sweep                       fórmulas aleatórias com cada vez mais cláusulas por variável
```

`-` no lugar de um arquivo é a entrada padrão, para juntar comandos:
`sat generate unsat --seed 7 | sat solve -`. Um comando que procura uma solução sai com status 0 quando a
encontra e 1 quando não; um erro na linha de comando ou em um arquivo sai com status 2. As cores se desligam
com `--no-color` ou com a variável `NO_COLOR`.

### Exemplo

Quem vai à festa do Café Quântico? Cada cláusula é uma exigência, e um dos seus literais tem de ser
verdadeiro.

```text
$ sat solve --trace examples/party.cnf
    1 armadillo ∨ macaw ∨ capybara ∨ sloth
    2 ¬armadillo ∨ ¬macaw
    3 ¬capybara ∨ sloth
    4 ¬sloth ∨ armadillo ∨ macaw
    5 ¬macaw ∨ capybara
    6 parrot ∨ ¬armadillo

  parrot is pure
  try ¬macaw
  │ armadillo is pure
  │ ¬capybara is pure
  │ ✔ every clause is true

  ✔ satisfiable: 5 variables, 6 clauses
  1 decision, 0 units, 3 pure literals, 0 conflicts
  true   armadillo parrot
  false  macaw capybara sloth
```

`./run theory-of-computation/sat-and-reductions demo` faz um passeio de quinze passos pelos comandos.

## Os formatos dos arquivos

Uma fórmula é um arquivo no formato DIMACS: um cabeçalho com os números de variáveis e de cláusulas, e as
cláusulas, cada uma com um 0 no fim. O literal 3 é a variável 3, e -3 é a sua negação.

```text
c Pequena o bastante para desenhar
c var 1 tea            o nome de uma variável: um comentário para outros programas
c var 2 coffee
c var 3 cake
p cnf 3 3
1 2 0
-1 2 0
-2 3 0
```

Parte do que um leitor tem de acertar está em [awkward.cnf](examples/awkward.cnf). Uma cláusula pode ocupar
várias linhas. Um literal repetido conta uma vez, uma cláusula repetida não muda nada, uma cláusula com uma
variável e a sua negação é sempre verdadeira, e uma cláusula sem nada antes do 0 é sempre falsa. Outras
coisas são erros, e a ferramenta diz quais e em que linha: nenhum cabeçalho ou dois, um literal além das
variáveis do cabeçalho, um número de cláusulas que não é o anunciado, uma última cláusula sem o seu 0.

Um grafo é um arquivo no formato DIMACS para coloração, `p edge VERTICES EDGES` e uma linha `e 1 2` para cada
aresta. Uma linha `c k 3` guarda o tamanho que se pergunta. Um sudoku é os seus dígitos, com pontos nas
células vazias.

| Arquivo | O que é |
|---|---|
| [party.cnf](examples/party.cnf), [no-party.cnf](examples/no-party.cnf) | convidados com exigências: cinco modelos, e nenhum quando a preguiça dorme |
| [breakfast.cnf](examples/breakfast.cnf) | três cláusulas, pequena o bastante para desenhar |
| [conflict.cnf](examples/conflict.cnf) | um palpite que falha, seguido de um que não falha |
| [awkward.cnf](examples/awkward.cnf) | cláusulas com tudo o que um leitor pode errar |
| [tables.col](examples/tables.col) | convidados que não podem dividir uma mesa |
| [puzzle.sudoku](examples/puzzle.sudoku) | um quebra-cabeça com uma só solução, feito por `sat generate sudoku --seed 5` |

## Conceitos

### P, NP e NP-completo

Um problema está em **P** quando um programa o responde em um tempo limitado por um polinômio no tamanho da
instância. Está em **NP** quando um sim pode ser *conferido* em um tempo assim, com o certificado certo: um
modelo para uma fórmula, os vértices para uma clique. Encontrar um certificado parece ser mais difícil do que
conferir um, e ninguém demonstrou isso.

Uma **redução** de $A$ para $B$ é um programa que leva tempo polinomial e transforma uma instância de $A$ em
uma de $B$ com a mesma resposta. Um problema de NP é **NP-completo** quando todo problema de NP se reduz a
ele. Cook demonstrou que SAT é. Daí em diante, basta uma redução para cada problema novo, e é isso que este
trabalho faz, em programas:

```mermaid
flowchart LR
    S[SAT] -- ToThreeSAT --> T[3-SAT]
    T -- ToClique --> C[clique]
    C -- ToCover --> V[cobertura de vértices]
    V -. Back .-> C
    C -. Back .-> T
    T -. Back .-> S
    C -- CliqueToSAT --> S
```

Cada redução também tem duas funções para as soluções: `Extend` vai com a seta, e `Back`, contra ela. Elas
são as duas metades da demonstração de que as respostas são iguais, e os testes conferem o que elas devolvem.

### De SAT para 3-SAT

Toda cláusula fica com três literais, com a ajuda de variáveis novas:

$$
\begin{aligned}
(a \lor b \lor c \lor d \lor e) &\quad\leadsto\quad (a \lor b \lor y)\ (\lnot y \lor c \lor z)\ (\lnot z \lor d \lor e) \\
(a \lor b) &\quad\leadsto\quad (a \lor b \lor y)\ (a \lor b \lor \lnot y)
\end{aligned}
$$

Na corrente, $y$ diz "o literal verdadeiro vem depois". Se nenhum de $a \dots e$ é verdadeiro, os elos se
forçam um ao outro até que a última cláusula é falsa.

### De 3-SAT para clique

Cada literal de cada cláusula é um vértice. Dois deles são ligados quando estão em cláusulas diferentes e não
se contradizem. Com $m$ cláusulas, uma clique de $m$ vértices é uma escolha de um literal por cláusula em que
todos podem ser verdadeiros juntos.

A construção não depende do três, e um desenho é mais fácil com dois. Para `breakfast.cnf`,
(chá ∨ café) ∧ (¬chá ∨ café) ∧ (¬café ∨ bolo), o grafo tem seis vértices e nove arestas. As grossas são uma
clique de três, que diz: café, sem chá, bolo.

```mermaid
flowchart LR
    subgraph one["cláusula 1"]
        a1[chá]
        b1[café]
    end
    subgraph two["cláusula 2"]
        a2[¬chá]
        b2[café]
    end
    subgraph three["cláusula 3"]
        b3[¬café]
        c3[bolo]
    end
    a1 --- b2
    a1 --- b3
    a1 --- c3
    b1 --- b2
    a2 --- b3
    b2 --- c3
    b1 === a2
    b1 === c3
    a2 === c3
```

### De clique para cobertura de vértices

Tome o complemento: as arestas que faltam. Nele, os vértices de uma clique não têm arestas entre si, e por
isso os outros tocam todas as arestas. Um grafo com $n$ vértices tem uma clique de $k$ se e somente se o seu
complemento tem uma cobertura de $n - k$ vértices. No desenho acima, as arestas que faltam são chá–café,
¬chá–café e ¬café–bolo dentro das cláusulas, e chá–¬chá e as duas café–¬café entre elas: seis, e os outros
três vértices, chá, o café da cláusula 2 e ¬café, tocam todas.

### A busca

O procedimento DPLL atribui o que é forçado e dá palpites para o resto:

1. uma cláusula com um só literal livre o força (*propagação unitária*);
2. um literal cuja negação não está em nenhuma cláusula aberta pode ser verdadeiro sem custo (*literal
   puro*);
3. quando não resta nenhum dos dois, tente um literal, e a sua negação se ele falhar.

No pior caso isso leva um tempo exponencial no número de variáveis, e a próxima seção mostra fórmulas em que
leva. A explicação completa, com as demonstrações e um exemplo resolvido de cada redução, está em
[NP-completude, SAT e reduções](../notes/np-completeness.pt-BR.md).

## O que a busca custa

As decisões abaixo são as mesmas em qualquer máquina, e os tempos são de uma execução no contêiner.

**Mais cláusulas por variável.** `sat sweep --vars 100 --from 3 --to 6 --step 0.5` resolve 100 fórmulas
aleatórias por linha, com três literais em cada cláusula:

| Cláusulas por variável | Com modelo | Decisões (mediana) | Máximo | Tempo médio |
|---:|---:|---:|---:|---:|
| 3,0 | 100% | 22 | 31 | 0,2 ms |
| 3,5 | 100% | 23 | 102 | 0,2 ms |
| 4,0 | 94% | 48 | 1.939 | 2,5 ms |
| 4,5 | 25% | 575 | 1.635 | 6,9 ms |
| 5,0 | 0% | 368 | 856 | 4,9 ms |
| 5,5 | 0% | 220 | 555 | 3,3 ms |
| 6,0 | 0% | 141 | 352 | 3,5 ms |

Com poucas cláusulas há muitos modelos, e com muitas uma contradição aparece logo. As fórmulas difíceis estão
no meio, onde cai a chance de haver um modelo. Crawford e Auton mediram esse ponto com mais variáveis.

**Mais variáveis.** Com 4,3 cláusulas por variável, cerca de metade das fórmulas tem modelo em todos os
tamanhos:

| Variáveis | 20 | 40 | 60 | 80 | 100 | 120 | 140 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Decisões (mediana de 100) | 8 | 23 | 57 | 160 | 387 | 1.456 | 4.176 |

Vinte variáveis a mais multiplicam o trabalho por cerca de três.

**Pombos.** `sat generate pigeons --vars 8 | sat solve -` pede para pôr nove pombos em oito casas. Com $n$
casas, a busca tem exatamente $n!$ conflitos: 5.040 para sete, 40.320 para oito e 362.880 para nove. Isso não
é fraqueza de uma regra de escolha. Haken demonstrou que toda demonstração por resolução dessas fórmulas é
exponencialmente longa, e uma busca que falha é uma demonstração desse tipo.

**Quanto valem as regras.** `sat compare` roda as doze variantes em uma fórmula. Em
`sat generate unsat --vars 60 --clauses 258 --seed 2`, a regra *weighted* precisa de 3 decisões com a
propagação unitária e de 2.508 sem nenhuma das duas regras; tomar as variáveis em ordem precisa de 123 com
ela, e sem ela não tinha terminado depois de dois milhões.

## Usando o pacote

```go
f, err := sat.ParseCNF(text)
r := sat.Solve(f, sat.Options{})
r.Status    // Satisfiable ou Unsatisfiable
r.Model     // Model[v] é o valor da variável v
r.Decisions // e Units, Pures, Conflicts, Depth

three := sat.ToThreeSAT(f)
clique := sat.ToClique(three.Formula)
cover := sat.ToCover(clique.Graph, clique.K)
set, found, err := cover.Graph.FindCover(cover.K)
model := three.Back(clique.Back(cover.Back(set))) // um modelo de f
```

O [doc.go](doc.go) tem a visão geral, e o [example_test.go](example_test.go), este exemplo como teste.

## Testes

```sh
./run theory-of-computation/sat-and-reductions test
```

- **O resolvedor** ([sat_test.go](sat_test.go), [property_test.go](property_test.go)): fórmulas de resposta
  conhecida, com cláusulas vazias, repetidas e contraditórias entre elas, e 3.000 aleatórias. As doze
  variantes da busca têm de dar a resposta da força bruta em cada uma, e todo modelo é conferido nas
  cláusulas.
- **As reduções** ([reduce_test.go](reduce_test.go)), em instâncias aleatórias com as duas respostas. Cada
  lado é resolvido pela sua própria força bruta, e as respostas são comparadas. Depois as soluções viajam:
  toda atribuição de uma fórmula é modelo dela exatamente quando a sua extensão é modelo da fórmula 3-SAT, e
  cliques, coberturas e modelos são transformados uns nos outros e conferidos de novo.
- **Os geradores:** as fórmulas insatisfazíveis por construção não têm modelo pela força bruta, uma semente
  sempre dá a mesma instância, e os pombos precisam de $n!$ conflitos.
- **Arquivos com erros,** cada um com a linha que a mensagem tem de apontar.
- **De ponta a ponta** ([internal/cli/cli_test.go](internal/cli/cli_test.go)): o passeio roteirizado vai até
  o fim, e o que `reduce` escreve é lido por `solve`, `clique` e `cover`, que dão a mesma resposta.

Um teste de propriedade que falha imprime a semente e a fórmula que o quebrou.

## Limitações

- A busca não aprende com os conflitos nem volta várias decisões de uma vez, como fazem os resolvedores em
  uso hoje. Fórmulas aleatórias na proporção difícil levam segundos a partir de cerca de 200 variáveis, e
  cada 20 a mais multiplicam o tempo por cerca de três.
- O peso de um literal é calculado de novo a cada decisão, em um tempo proporcional à fórmula.
- Um sim vem com um modelo que pode ser conferido. Um não vem sem demonstração: os testes o comparam com a
  força bruta, só em fórmulas pequenas.
- `clique` e `cover` tentam todos os conjuntos quando eles são no máximo cinquenta milhões, com 63 vértices.
  Além disso, fazem crescer uma clique com um limite, também para a cobertura, e então as duas últimas
  respostas de `chain` vêm do mesmo algoritmo.
- As fórmulas de `generate unsat` são insatisfazíveis por construção, e mais fáceis do que as aleatórias do
  mesmo tamanho que por acaso são insatisfazíveis.
- `chain` para em 300 vértices, que são 100 cláusulas de três literais.

## Além do trabalho

- **Soluções nos dois sentidos.** Cada redução transforma uma solução em uma do outro problema, e de volta:
  `sat chain examples/party.cnf`.
- **A busca, passo a passo,** com a cláusula por trás de cada literal forçado:
  `sat solve --trace examples/no-party.cnf`.
- **Clique, coloração e sudoku como fórmulas.** De clique para SAT, o círculo das reduções se fecha. Um
  sudoku são 729 variáveis e 12.000 cláusulas, e uma segunda fórmula demonstra que a solução é a única:
  `sat sudoku examples/puzzle.sudoku`.
- **Medições:** a variação das cláusulas por variável, os pombos e a comparação das variantes da busca, tudo
  pela linha de comando.
- **Fórmulas insatisfazíveis por construção:** `sat generate unsat` parte da cláusula vazia e dá passos de
  resolução para trás, e não é preciso resolver nada para saber a resposta.
- **Desenhos** para o Graphviz, com uma clique preenchida: `sat dot examples/breakfast.cnf`.
- **Um passeio roteirizado:** `./run theory-of-computation/sat-and-reductions demo`, que para com um erro se
  um passo não mostra o que diz.

A busca aqui é exata: responde com certeza e pode demorar demais. As
[heurísticas de busca para o caixeiro-viajante](../../metaheuristics/travelling-salesman/README.pt-BR.md) tomam a outra
saída, e dão uma resposta boa dentro de um orçamento fixo, sem demonstrar que é a melhor.

## Referências

- COOK, S. A. The complexity of theorem-proving procedures. STOC '71, 151–158, 1971. DOI
  10.1145/800157.805047.
- KARP, R. M. Reducibility among Combinatorial Problems. In: Complexity of Computer Computations, 85–103.
  Springer, 1972. DOI 10.1007/978-1-4684-2001-2_9.
- DAVIS, M.; PUTNAM, H. A Computing Procedure for Quantification Theory. Journal of the ACM, 7(3), 1960. DOI
  10.1145/321033.321034.
- DAVIS, M.; LOGEMANN, G.; LOVELAND, D. A machine program for theorem-proving. Communications of the ACM,
  5(7), 1962. DOI 10.1145/368273.368557.
- JEROSLOW, R. G.; WANG, J. Solving propositional satisfiability problems. Annals of Mathematics and
  Artificial Intelligence, 1, 1990. DOI 10.1007/BF01531077.
- HAKEN, A. The intractability of resolution. Theoretical Computer Science, 39, 1985. DOI
  10.1016/0304-3975(85)90144-6.
- CRAWFORD, J. M.; AUTON, L. D. Experimental results on the crossover point in random 3-SAT. Artificial
  Intelligence, 81(1–2), 1996. DOI 10.1016/0004-3702(95)00046-1.
- TOMITA, E.; SEKI, T. An Efficient Branch-and-Bound Algorithm for Finding a Maximum Clique. In: Discrete
  Mathematics and Theoretical Computer Science, 278–289. Springer, 2003. DOI 10.1007/3-540-45066-1_22.
- SIPSER, M. Introduction to the Theory of Computation. 3. ed. Cengage Learning, 2012.
- PAPADIMITRIOU, C. H. Computational Complexity. Addison-Wesley, 1994.

Veja as [referências de teoria da computação](../../docs/references/theory-of-computation.md).
