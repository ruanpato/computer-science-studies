[English](README.md) · **Português**

# Teoria da computação

Autômatos, gramáticas e as linguagens que eles descrevem, escritos como código que roda: um kit que lê
autômatos finitos de arquivos de texto, roda palavras neles, converte entre os modelos, minimiza, combina e
desenha, e os constrói a partir de expressões regulares; uma página que desenha um autômato e anima a leitura
de uma palavra; um gerador de analisadores léxicos que põe o kit para trabalhar nos tokens de uma linguagem de
programação; um kit de gramáticas livres de contexto e autômatos com pilha; um simulador de máquinas de
Turing, com uma universal entre elas; um resolvedor de SAT com reduções entre problemas NP-completos; e
exercícios resolvidos passo a passo, cujos autômatos, gramáticas e máquinas essas ferramentas leem.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [automata](automata/README.pt-BR.md) | o `fa` e o pacote Go `automata`: AFD, AFN e AFN-ε, o fecho-ε, a construção de subconjuntos, a minimização por refinamento de partições, união, concatenação, estrela, complemento, interseção e diferença, a construção de Thompson a partir de expressões regulares, a eliminação de estados de volta a uma expressão, a equivalência com uma palavra mais curta que distingue, e desenhos em Graphviz. `fa regex --to min '(a\|b)*abb'` imprime o AFD de quatro estados | `go` |
| [automata-visualiser](automata-visualiser/README.pt-BR.md) | uma página que lê o formato de texto do `automata`, desenha os estados e os movimentos em SVG com uma disposição em camadas, e anima uma palavra um símbolo por vez, com o conjunto de estados em que um AFN ou um AFN-ε pode estar; os autômatos de exemplo numa lista, o AFD, o AFD mínimo e a tabela de transições de cada um, autômatos a partir de expressões regulares, o teclado, e cada passo contado em palavras. São três arquivos que abrem do disco ou de qualquer hospedagem estática | `node` |
| [lexer-generator](lexer-generator/README.pt-BR.md) | o `lexgen` e o pacote Go `lexgen`: especificações de tokens com definições, regras e prioridades, um só AFD mínimo para todas as regras por autômatos de Thompson com etiquetas, a construção de subconjuntos e a minimização, classes de caracteres, o maior prefixo com linha e coluna de cada token e erro, avisos de regras que nunca vencem, e o analisador escrito como tabela, como arquivo Go ou como JSON. É o analisador léxico de Tatu, a linguagem da trilha do compilador; `lexgen tokens examples/tatu.lex examples/fibonacci.tatu` imprime 130 tokens | `go` |
| [context-free-grammars](context-free-grammars/README.pt-BR.md) | o `cfg` e o pacote Go `cfg`: gramáticas no formato do front end do compilador, a remoção da recursão à esquerda direta, indireta e escondida, a forma normal de Chomsky etapa por etapa, a tabela do CYK com uma árvore de derivação, a contagem de árvores e a busca por palavras ambíguas, e autômatos com pilha que aceitam por estado final ou por pilha vazia, com conversões entre gramáticas e autômatos nos dois sentidos. `cfg cyk examples/arithmetic.grammar 'x+x*x'` imprime a tabela e a árvore | `go` |
| [turing-machines](turing-machines/README.pt-BR.md) | o `tm` e o pacote Go `turing`: máquinas de uma fita ou mais em arquivos de texto, todas as configurações de uma execução, uma fita animada, um limite de passos e as execuções sem fim em que uma configuração volta, a soma em unário, a cópia de uma palavra com uma fita e com duas, o reconhecimento de aⁿbⁿcⁿ, castores ocupados, o código de uma máquina sobre 0 e 1, uma máquina universal que o roda, e o argumento da diagonal em códigos reais. `tm universal examples/unary-addition.tm 11+1` roda uma máquina diretamente e pela universal | `go` |
| [sat-and-reductions](sat-and-reductions/README.pt-BR.md) | o `sat` e o pacote Go `sat`: fórmulas e grafos nos formatos DIMACS, um resolvedor DPLL com propagação unitária, literais puros e três regras de escolha, todos os passos de uma busca, as reduções de SAT para 3-SAT para clique para cobertura de vértices com as funções que transformam uma solução de um problema em uma do outro, a coloração de grafos e o sudoku como fórmulas, e o custo da busca em fórmulas aleatórias e no princípio da casa dos pombos. `sat chain examples/breakfast.cnf` resolve os quatro problemas e traz a última solução de volta para o primeiro | `go` |
| [exercises](exercises/README.pt-BR.md) | vinte e dois exercícios sobre linguagens regulares, linguagens livres de contexto e computabilidade, cada um resolvido passo a passo: autômatos e gramáticas com as suas demonstrações, propriedades de fechamento, os dois lemas do bombeamento, a tabela de CYK à mão, máquinas que decidem e que só reconhecem, reduções, e perguntas que o teorema de Rice responde ou não. Os testes rodam os comandos dos textos, desenham os diagramas a partir dos arquivos e comparam cada autômato, gramática e máquina com uma definição da sua linguagem | `go` |

Da raiz do repositório:

```sh
./run theory-of-computation/automata test                                     # gofmt, go vet e todos os testes
./run theory-of-computation/automata demo                                     # um passeio por todos os comandos, sem entrada
./run theory-of-computation/automata run run examples/coffee-machine.fa qhq   # roda uma palavra num AFD: aceita
./run theory-of-computation/automata-visualiser test                          # todos os testes da página, também no Chromium
./run theory-of-computation/automata-visualiser demo                          # uma sessão na página, sem entrada
./run theory-of-computation/lexer-generator test                              # todos os testes do gerador
./run theory-of-computation/lexer-generator demo                              # um passeio pelo lexgen, sem entrada
./run theory-of-computation/context-free-grammars test                        # todos os testes do kit de gramáticas
./run theory-of-computation/context-free-grammars demo                        # um passeio pelo cfg, sem entrada
./run theory-of-computation/turing-machines test                              # todos os testes do simulador
./run theory-of-computation/turing-machines demo                              # um passeio pelo tm, sem entrada
./run theory-of-computation/sat-and-reductions test                           # todos os testes do resolvedor e das reduções
./run theory-of-computation/sat-and-reductions demo                           # um passeio pelo sat, sem entrada
./run theory-of-computation/exercises test                                    # as soluções contra as ferramentas
./run theory-of-computation/exercises run fa run regular/lake-gate.fa oi ooo  # uma palavra de um exercício no seu AFD
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O README do trabalho dá os comandos
nativos.

Os trabalhos desta área são escritos em Go, menos a página, que é em TypeScript. Go é a linguagem da trilha
que vai destes autômatos, por um gerador de analisadores léxicos e por um compilador, até RISC-V; o pacote
`automata` é feito para ser importado pelos próximos trabalhos dessa trilha.

## Conceitos

| Texto | O que explica |
|---|---|
| [Autômatos finitos](notes/finite-automata.pt-BR.md) | AFD, AFN e AFN-ε, o fecho-ε, a construção de subconjuntos e o seu pior caso exponencial, a minimização por refinamento de partições, expressões regulares e a construção de Thompson, propriedades de fechamento e a construção do produto, eliminação de estados, equivalência, o lema do bombeamento e os prefixos que um AFD tem de distinguir, e o desenho de um autômato em camadas, com um exemplo resolvido de cada um nos autômatos de exemplo |
| [Análise léxica com autômatos finitos](notes/lexical-analysis.pt-BR.md) | tokens e especificações, um AFD para todas as regras com a menor etiqueta como prioridade, a minimização que mantém as regras separadas, o maior prefixo e o seu laço de varredura com o pior caso quadrático, classes de caracteres, erros léxicos, regras que nunca vencem, e tabela, código gerado ou analisador escrito à mão, com um exemplo resolvido de cada um nas especificações de exemplo |
| [Gramáticas livres de contexto e autômatos com pilha](notes/context-free-grammars.pt-BR.md) | derivações e árvores de derivação, a ambiguidade e os números de Catalan, a recursão à esquerda e como removê-la, a forma normal de Chomsky, o algoritmo CYK, autômatos com pilha com os seus dois jeitos de aceitar, por que gramáticas e autômatos descrevem as mesmas linguagens, e o lema do bombeamento, com um exemplo resolvido de cada um nos arquivos de exemplo |
| [Máquinas de Turing, decidibilidade e o problema da parada](notes/decidability.pt-BR.md) | configurações e vereditos, máquinas com mais fitas, o código de uma máquina e a máquina universal, linguagens reconhecíveis e decidíveis, o argumento da diagonal, o problema da parada e o que um simulador pode fazer com ele, castores ocupados, reduções e o teorema de Rice, com um exemplo resolvido nas máquinas de exemplo |
| [NP-completude, SAT e reduções](notes/np-completeness.pt-BR.md) | P, NP e certificados, a busca DPLL com propagação unitária e literais puros, reduções polinomiais e o teorema de Cook, as demonstrações das reduções de SAT para 3-SAT para clique para cobertura de vértices, com as soluções nos dois sentidos, e onde estão as fórmulas difíceis, com um exemplo resolvido de cada um nos arquivos de exemplo |

Os livros e artigos estão nas [referências de teoria da computação](../docs/references/theory-of-computation.md).
