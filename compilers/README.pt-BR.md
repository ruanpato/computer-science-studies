[English](README.md) · **Português**

# Compiladores

Um compilador para Tatu, a linguagem pequena da trilha que começa nos autômatos finitos da
[teoria da computação](../theory-of-computation/README.pt-BR.md): o seu analisador léxico vem do gerador
de analisadores léxicos de lá, e o seu front end constrói o autômato LR(0) e a tabela SLR(1) de uma
gramática e analisa programas em árvores sintáticas.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [front-end](front-end/README.pt-BR.md) | `slr` e os pacotes Go `grammar`, `lr`, `parser` e `tatu`: arquivos de gramática com rótulos e listas, símbolos anuláveis, FIRST e FOLLOW, a coleção canônica de conjuntos de itens LR(0), a tabela SLR(1) com cada conflito e os seus itens, LALR(1) e LR(1) canônico para comparação, um analisador guiado pela tabela com um traço da pilha, erros de sintaxe com linha, coluna e os tokens esperados, a árvore sintática e a árvore sintática abstrata, e o autômato LR(0) para o Graphviz. A gramática de Tatu tem 60 produções e uma tabela SLR(1) de 111 estados sem conflitos | `go` |

Da raiz do repositório:

```sh
./run compilers/front-end test                                                  # gofmt, go vet e todos os testes
./run compilers/front-end demo                                                  # um roteiro por todos os comandos, sem entrada
./run compilers/front-end run table examples/expr.grammar                       # a tabela SLR(1) da gramática dos livros
./run compilers/front-end run parse examples/tatu.grammar examples/burrows.tatu # um programa Tatu, como árvore
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. O README do trabalho dá os comandos
nativos.

Os trabalhos desta área são escritos em Go, como o kit de autômatos e o gerador de analisadores léxicos,
para que cada etapa do compilador importe a anterior como pacote.

## Conceitos

| Texto | O que explica |
|---|---|
| [Análise sintática ascendente: itens LR(0) e tabelas SLR](notes/bottom-up-parsing.pt-BR.md) | gramáticas e derivações mais à direita, símbolos anuláveis, FIRST e FOLLOW, itens LR(0), closure e goto, a coleção canônica, a tabela SLR(1) e o laço do analisador, conflitos empilha/reduz e reduz/reduz, itens LR(1) e LALR(1), os tokens esperados de um erro de sintaxe, e a árvore sintática abstrata, com um exemplo resolvido de cada um nas gramáticas de exemplo |

Os livros e artigos estão nas [referências de compiladores](../docs/references/compilers.md).
