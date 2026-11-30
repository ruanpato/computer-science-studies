[English](README.md) · **Português**

# Linguagens de programação

Programação funcional em Haskell: módulos pequenos sobre tipos, guardas, tipos de dados algébricos,
casamento de padrões e recursão, carregados no GHCi. A pasta abaixo é um trabalho, com o seu README e os
seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [exercises](exercises/README.pt-BR.md) | seis módulos de Haskell, das funções e dos seus tipos aos números naturais construídos com `Zero` e `Suc`, cada um experimentado uma expressão de cada vez no GHCi | `haskell` |

Da raiz do repositório:

```sh
./run programming-languages/exercises test     # compila com ghc -Wall, confere ormolu e hlint, roda os testes
./run programming-languages/exercises run      # abre o GHCi com os módulos carregados
./run --all test                               # testa todos os trabalhos do repositório
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O README do trabalho dá os comandos
nativos.

## Conceitos

| Texto | O que explica |
|---|---|
| [Tipos de dados algébricos, casamento de padrões e recursão](notes/algebraic-data-types-and-recursion.pt-BR.md) | tipos e classes de tipos, guardas, `let` e `where`, somas e produtos de tipos, os naturais de Peano, casamento de padrões e a sua exaustividade, recursão com o seu custo e uma demonstração por indução |

Os livros e manuais estão nas [referências de linguagens de programação](../docs/references/programming-languages.md).
