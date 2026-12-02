[English](README.md) · **Português**

# Compiladores

Um compilador para Tatu, a linguagem pequena da trilha que começa nos autômatos finitos da
[teoria da computação](../theory-of-computation/README.pt-BR.md): o seu analisador léxico vem do gerador
de analisadores léxicos de lá, o seu front end constrói o autômato LR(0) e a tabela SLR(1) de uma
gramática e analisa programas em árvores sintáticas, a sua análise semântica avalia um esquema de
tradução sobre essas árvores e chega a uma árvore sintática anotada, e o seu back end transforma essa árvore
em código de três endereços, otimiza-o e escreve assembly RISC-V que roda no RARS. A
[referência de Tatu](tatu-language/README.pt-BR.md) define a linguagem em si, com programas de exemplo.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [front-end](front-end/README.pt-BR.md) | `slr` e os pacotes Go `grammar`, `lr`, `parser` e `tatu`: arquivos de gramática com rótulos e listas, símbolos anuláveis, FIRST e FOLLOW, a coleção canônica de conjuntos de itens LR(0), a tabela SLR(1) com cada conflito e os seus itens, LALR(1) e LR(1) canônico para comparação, um analisador guiado pela tabela com um traço da pilha, erros de sintaxe com linha, coluna e os tokens esperados, a árvore sintática e a árvore sintática abstrata, e o autômato LR(0) para o Graphviz. A gramática de Tatu tem 60 produções e uma tabela SLR(1) de 111 estados sem conflitos | `go` |
| [semantic-analysis](semantic-analysis/README.pt-BR.md) | `sema` e os pacotes Go `sema`, `symtab`, `types`, `annotated` e `interp`: os atributos de cada símbolo da gramática e as regras semânticas de cada uma das 60 produções de Tatu, impressas como esquema de tradução, os seus grafos de dependência e uma verificação de que a definição é L-atribuída; um avaliador que percorre a árvore de derivação em duas passadas, uma tabela de símbolos com escopos aninhados e posições, checagem de tipos de expressões, atribuições, condições, chamadas e retornos, erros semânticos com linha e coluna, cálculo de constantes em 32 bits, a árvore de derivação anotada, um traço do cálculo, a árvore sintática anotada que o back end lê, também para o Graphviz, e um interpretador que a executa | `go` |
| [back-end](back-end/README.pt-BR.md) | `tatuc` e os pacotes Go `tac`, `opt`, `riscv`, `sim` e `check`: código de três endereços gerado a partir da árvore anotada, com código de desvio para as condições, um interpretador dele, blocos básicos, o grafo de fluxo de controle e a vivacidade; quatro passes de otimização, dobramento de constantes com propagação, eliminação de subexpressões comuns, eliminação de código morto e a limpeza dos saltos, cada um podendo ser desligado; assembly RV32IM com seleção de instruções, quadros de pilha, a convenção de chamada do RISC-V e alocação de registradores por varredura linear com spill; execuções no RARS comparadas com o interpretador da análise semântica, contagem de instruções com e sem o otimizador, e traços de memória reproduzidos no simulador de cache | `riscv` |
| [tatu-language](tatu-language/README.pt-BR.md) | `tatu` e a referência de Tatu: as regras léxicas, a gramática, os escopos, os tipos e o que cada construção faz, com exemplos que os testes compilam e rodam; programas de exemplo para fatoriais, números de Fibonacci, máximos divisores comuns e os dois triângulos de números de Stirling, e um script que os confere; um comando que compila e roda um arquivo num passo só, com erros coloridos e dicas; o código do compilador ao lado das mesmas rotinas escritas à mão em RISC-V, com instruções, quadros, pilha, leituras, escritas e taxas de acerto em cinco tamanhos de cache; e realce de sintaxe para editores | `riscv` |

Da raiz do repositório:

```sh
./run compilers/front-end test                                                  # gofmt, go vet e todos os testes
./run compilers/front-end demo                                                  # um roteiro por todos os comandos, sem entrada
./run compilers/front-end run table examples/expr.grammar                       # a tabela SLR(1) da gramática dos livros
./run compilers/front-end run parse examples/tatu.grammar examples/burrows.tatu # um programa Tatu, como árvore
./run compilers/semantic-analysis test                                         # todos os testes da análise semântica
./run compilers/semantic-analysis demo                                         # um roteiro pela análise, sem entrada
./run compilers/semantic-analysis run tree examples/winter.tatu                 # a árvore sintática anotada
./run compilers/back-end test                                                  # o back end, com os programas rodando no RARS
./run compilers/back-end demo                                                  # um roteiro pelo back end, sem entrada
./run compilers/back-end run path examples/pantry.tatu                         # um programa, da fonte ao RISC-V
./run compilers/tatu-language test                                              # a referência e todos os programas de exemplo
./run compilers/tatu-language run run samples/gcd.tatu                          # compila um programa e roda, num passo só
./run compilers/tatu-language run compare stirling-second                       # o compilado e o feito à mão, medidos
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. O README do trabalho dá os comandos
nativos.

Os trabalhos desta área são escritos em Go, como o kit de autômatos e o gerador de analisadores léxicos,
para que cada etapa do compilador importe a anterior como pacote.

## Conceitos

| Texto | O que explica |
|---|---|
| [Análise sintática ascendente: itens LR(0) e tabelas SLR](notes/bottom-up-parsing.pt-BR.md) | gramáticas e derivações mais à direita, símbolos anuláveis, FIRST e FOLLOW, itens LR(0), closure e goto, a coleção canônica, a tabela SLR(1) e o laço do analisador, conflitos empilha/reduz e reduz/reduz, itens LR(1) e LALR(1), os tokens esperados de um erro de sintaxe, e a árvore sintática abstrata, com um exemplo resolvido de cada um nas gramáticas de exemplo |
| [Análise semântica: atributos, esquemas de tradução e checagem de tipos](notes/semantic-analysis.pt-BR.md) | atributos sintetizados e herdados, a árvore de derivação anotada, definições dirigidas pela sintaxe e esquemas de tradução, definições S-atribuídas e L-atribuídas, grafos de dependência e ordens de cálculo, tabelas de símbolos com escopos aninhados, regras de tipos, o tipo de erro, caminhos que retornam e cálculo de constantes em 32 bits, com um exemplo resolvido de cada um em Tatu |
| [Geração de código: código de três endereços, otimização e RISC-V](notes/code-generation.pt-BR.md) | código de três endereços e a sua tradução a partir de uma árvore, código de desvio para condições, blocos básicos, grafos de fluxo de controle e vivacidade, dobramento e propagação de constantes, eliminação de subexpressões comuns, eliminação de código morto, seleção de instruções, a convenção de chamada e os quadros do RISC-V, e alocação de registradores por varredura linear com spill, com um exemplo resolvido de cada um |
| [Definir uma linguagem: tokens, gramática e significado](notes/language-definition.pt-BR.md) | as camadas da definição de uma linguagem e o que cada uma consegue dizer, o casamento mais longo e a ordem das regras, precedência e associatividade escritas numa gramática, regras de tipos como inferências, escopos, e o que uma semântica dinâmica decide: a ordem de cálculo, curtos-circuitos, estouro, divisão e a passagem de parâmetros, com Tatu como exemplo |
| [Código compilado e código escrito à mão, medidos](notes/compiled-and-hand-written-code.pt-BR.md) | contagens estáticas e dinâmicas, uma recursão contada pelos tipos de chamada, com fórmulas que dão os números medidos, de onde vêm as instruções a mais de um compilador simples, quadros montados cedo demais, registradores e cópias, o papel do conjunto de instruções, e como ler juntas as taxas de acerto e as faltas |

Os livros e artigos estão nas [referências de compiladores](../docs/references/compilers.md).
