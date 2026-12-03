[English](README.md) · **Português**

# Linguagens de programação

Programação funcional em Haskell, e duas linguagens feitas com ele: módulos pequenos sobre tipos, guardas,
tipos de dados algébricos, casamento de padrões e recursão, carregados no GHCi; um interpretador de um
subconjunto de Scheme, com ambientes, closures e uma sessão; e um Prolog pequeno, com unificação, retrocesso e
a árvore de uma busca. Cada pasta abaixo é um trabalho, com o seu
README e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [exercises](exercises/README.pt-BR.md) | seis módulos de Haskell, das funções e dos seus tipos aos números naturais construídos com `Zero` e `Suc`, cada um experimentado uma expressão de cada vez no GHCi | `haskell` |
| [mini-prolog](mini-prolog/README.pt-BR.md) | um leitor de fatos, regras e consultas, a unificação com o occurs check e uma máquina que procura demonstrações em profundidade e mostra uma solução de cada vez: o corte, a negação por falha, aritmética, um rastro, a árvore de resolução como texto ou Mermaid, um limite para regras em círculo, e uma família de capivaras e dois conjuntos de regras do sistema especialista como exemplos | `haskell` |
| [scheme-interpreter](scheme-interpreter/README.pt-BR.md) | um leitor, um expansor e um avaliador de um subconjunto de Scheme: escopo léxico, closures que dividem estado, chamadas em cauda próprias, frações exatas, uma biblioteca no próprio subconjunto, erros com a linha e uma sugestão, e uma sessão com edição de linha que mostra os quadros de uma closure | `haskell` |

Da raiz do repositório:

```sh
./run programming-languages/exercises test     # compila com ghc -Wall, confere ormolu e hlint, roda os testes
./run programming-languages/exercises run      # abre o GHCi com os módulos carregados
./run programming-languages/mini-prolog test   # todos os testes do mini-Prolog
./run programming-languages/mini-prolog run examples/family.pl   # abre uma sessão com a árvore da família
./run programming-languages/mini-prolog demo   # um passeio pelo mini-Prolog, sem entrada
./run programming-languages/scheme-interpreter test    # todos os testes do interpretador
./run programming-languages/scheme-interpreter run     # abre uma sessão de Scheme
./run programming-languages/scheme-interpreter demo    # um passeio pelo interpretador, sem entrada
./run --all test                               # testa todos os trabalhos do repositório
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O README de cada trabalho dá os comandos
nativos.

## Conceitos

| Texto | O que explica |
|---|---|
| [Tipos de dados algébricos, casamento de padrões e recursão](notes/algebraic-data-types-and-recursion.pt-BR.md) | tipos e classes de tipos, guardas, `let` e `where`, somas e produtos de tipos, os naturais de Peano, casamento de padrões e a sua exaustividade, recursão com o seu custo e uma demonstração por indução |
| [Avaliadores, escopo e closures](notes/evaluation-scope-and-closures.pt-BR.md) | programas como dados, ambientes e as regras de um avaliador, escopo léxico e dinâmico, closures com estado, definições num corpo, formas derivadas e higiene, chamadas em cauda, e avaliar ao lado de compilar |
| [Unificação e resolução](notes/unification-and-resolution.pt-BR.md) | termos e cláusulas, o unificador mais geral com uma equação seguida à mão, o occurs check, a resolução SLD e a sua árvore, a renomeação, regras em círculo, o que um programa significa a partir dos fatos, o corte e a negação por falha |

Os livros e manuais estão nas [referências de linguagens de programação](../docs/references/programming-languages.md).
