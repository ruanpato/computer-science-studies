[English](README.md) · **Português**

# Teoria da computação

Autômatos finitos e linguagens regulares, escritos como código que roda: um kit que lê autômatos de
arquivos de texto, roda palavras neles, converte entre os modelos, minimiza, combina e desenha, e os
constrói a partir de expressões regulares; e um gerador de analisadores léxicos que põe o kit para
trabalhar nos tokens de uma linguagem de programação.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [automata](automata/README.pt-BR.md) | o `fa` e o pacote Go `automata`: AFD, AFN e AFN-ε, o fecho-ε, a construção de subconjuntos, a minimização por refinamento de partições, união, concatenação, estrela, complemento, interseção e diferença, a construção de Thompson a partir de expressões regulares, a eliminação de estados de volta a uma expressão, a equivalência com uma palavra mais curta que distingue, e desenhos em Graphviz. `fa regex --to min '(a\|b)*abb'` imprime o AFD de quatro estados | `go` |
| [lexer-generator](lexer-generator/README.pt-BR.md) | o `lexgen` e o pacote Go `lexgen`: especificações de tokens com definições, regras e prioridades, um só AFD mínimo para todas as regras por autômatos de Thompson com etiquetas, a construção de subconjuntos e a minimização, classes de caracteres, o maior prefixo com linha e coluna de cada token e erro, avisos de regras que nunca vencem, e o analisador escrito como tabela, como arquivo Go ou como JSON. É o analisador léxico de Tatu, a linguagem da trilha do compilador; `lexgen tokens examples/tatu.lex examples/fibonacci.tatu` imprime 130 tokens | `go` |

Da raiz do repositório:

```sh
./run theory-of-computation/automata test                                     # gofmt, go vet e todos os testes
./run theory-of-computation/automata demo                                     # um passeio por todos os comandos, sem entrada
./run theory-of-computation/automata run run examples/coffee-machine.fa qhq   # roda uma palavra num AFD: aceita
./run theory-of-computation/lexer-generator test                              # todos os testes do gerador
./run theory-of-computation/lexer-generator demo                              # um passeio pelo lexgen, sem entrada
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O README do trabalho dá os comandos
nativos.

Os trabalhos desta área são escritos em Go, a linguagem da trilha que vai destes autômatos, por um gerador
de analisadores léxicos e por um compilador, até RISC-V; o pacote `automata` é feito para ser importado
pelos próximos trabalhos dessa trilha.

## Conceitos

| Texto | O que explica |
|---|---|
| [Autômatos finitos](notes/finite-automata.pt-BR.md) | AFD, AFN e AFN-ε, o fecho-ε, a construção de subconjuntos e o seu pior caso exponencial, a minimização por refinamento de partições, expressões regulares e a construção de Thompson, propriedades de fechamento e a construção do produto, eliminação de estados e equivalência, com um exemplo resolvido de cada um nos autômatos de exemplo |
| [Análise léxica com autômatos finitos](notes/lexical-analysis.pt-BR.md) | tokens e especificações, um AFD para todas as regras com a menor etiqueta como prioridade, a minimização que mantém as regras separadas, o maior prefixo e o seu laço de varredura com o pior caso quadrático, classes de caracteres, erros léxicos, regras que nunca vencem, e tabela, código gerado ou analisador escrito à mão, com um exemplo resolvido de cada um nas especificações de exemplo |

Os livros e artigos estão nas [referências de teoria da computação](../docs/references/theory-of-computation.md).
