[English](README.md) · **Português**

# Exercícios de Haskell

Seis módulos pequenos de Haskell, cada um sobre uma ideia da programação funcional: funções e os seus
tipos, guardas e definições locais, tipos de dados algébricos, casamento de padrões, recursão e os números
naturais construídos a partir do zero e do sucessor. Eles são feitos para carregar no GHCi e experimentar
uma expressão de cada vez.

| | |
|---|---|
| Área | [Linguagens de programação](../README.pt-BR.md) |
| Linguagem e ferramentas | Haskell, GHC 9.14.1 e GHCi, ormolu, hlint |
| Roda em | `haskell` |

## O que pede

Um conjunto de exercícios que definem cada um algumas funções e as experimentam no interpretador. Na ordem
de leitura:

| Módulo | O que pratica |
|---|---|
| [`Basics.hs`](Basics.hs) | funções com assinatura de tipo, classes de tipos (`Num`, `Fractional`, `Floating`), guardas, `let` e `where`: dobro e quádruplo, a área de um círculo, valor absoluto e sinal, uma média de três valores, uma conta de luz com desconto e a área de um triângulo pela fórmula de Herão |
| [`ExercisesList.hs`](ExercisesList.hs) | uma lista de problemas curtos: um salário com aumento de 10% e desconto de 7%, se três medidas formam um triângulo, uma média ponderada convertida numa letra de A a E, e o filtro de uma lista de contatos pelo nome |
| [`ADT.hs`](ADT.hs) | tipos de dados algébricos: um `Client` que é um órgão de governo, uma empresa ou uma pessoa física, com uma `Person` e um `Gender` |
| [`PatternMatching.hs`](PatternMatching.hs) | `case` sobre os construtores de `Client`, com padrões aninhados, para obter o nome de qualquer cliente |
| [`Recursion.hs`](Recursion.hs) | recursão sobre números e listas: fatorial, multiplicação como soma repetida, o tamanho de uma lista, concatenação e inversão |
| [`NAT.hs`](NAT.hs) | os números naturais como `Zero` e `Suc`, com conversão de e para `Integer`, soma, subtração que para no zero, multiplicação, potência, comparações e um operador para cada uma |

- toda função tem assinatura de tipo;
- cada módulo carrega sozinho no GHCi;
- os testes registram o que cada função dá para um conjunto de entradas.

## Como rodar

### Em container

Na raiz do repositório (o [guia de execução](../../docs/running.pt-BR.md) explica a preparação da primeira vez):

```sh
./run programming-languages/exercises test     # compila com ghc -Wall, confere ormolu e hlint, roda os testes
./run programming-languages/exercises run      # abre o GHCi com os seis módulos carregados
./run programming-languages/exercises shell    # abre um terminal na imagem haskell
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos.

O `run` carrega todos os módulos, mas não põe nenhum em escopo. No GHCi, traga os que for experimentar:

```text
ghci> :module + NAT Recursion PatternMatching ExercisesList ADT
```

`Basics` e `ExercisesList` definem os dois `averageGrades`; com os dois em escopo, escreva
`Basics.averageGrades` ou `ExercisesList.averageGrades`. Para carregar um módulo só, já em escopo, abra o
terminal e passe o arquivo ao GHCi: `ghci NAT.hs`.

### Nativo

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | GHC 9.14 pelo [GHCup](https://www.haskell.org/ghcup/); `ormolu` e `hlint` para os testes | `ghci NAT.hs` (ou outro módulo), e `sh tests/run-tests.sh` |
| macOS | GHC 9.14 pelo GHCup, com o mesmo comando do Linux | `ghci NAT.hs` |
| Windows | GHC 9.14 pelo GHCup, instalado pelo PowerShell | `ghci NAT.hs` |

Os comandos foram conferidos no Linux, dentro do contêiner, e não no macOS nem no Windows. Os testes
comparam os avisos do GHC 9.14.1, e outra versão pode mostrar outros.

### Exemplo

```text
$ ./run programming-languages/exercises run
GHCi, version 9.14.1: https://www.haskell.org/ghc/  :? for help
[1 of 6] Compiling ADT              ( ADT.hs, interpreted )[main]
[2 of 6] Compiling Basics           ( Basics.hs, interpreted )[main]
[3 of 6] Compiling ExercisesList    ( ExercisesList.hs, interpreted )[main]
[4 of 6] Compiling NAT              ( NAT.hs, interpreted )[main]
[5 of 6] Compiling PatternMatching  ( PatternMatching.hs, interpreted )[main]
[6 of 6] Compiling Recursion        ( Recursion.hs, interpreted )[main]
Ok, six modules loaded.
ghci> :module + NAT Recursion PatternMatching ExercisesList ADT
ghci> factorial 20
2432902008176640000
ghci> natToInteger (integerToNat 3 *** integerToNat 4)
12
ghci> integerToNat 3
Suc (Suc (Suc Zero))
ghci> clientName' (Individual (Person "Test" "Potato" Male) True)
"Test Potato"
ghci> triangle 1 1 10
False
ghci> :type lengthList'
lengthList' :: Num p => [a] -> p
ghci> reverse'' [1,2,3]
[3,2,1]
ghci> mul 3 (-4)
-12
ghci> :quit
Leaving GHCi.
```

## Conceitos

- **Tipos e classes de tipos.** Toda expressão tem um tipo, e o GHC infere o mais geral quando não há
  assinatura. Uma restrição como `(Floating a) =>` deixa `circleArea` funcionar para todo tipo que tem
  `pi` e `*`.
- **Guardas, `let` e `where`.** As guardas escolhem um resultado pela primeira condição que vale, de cima
  para baixo; `let` e `where` dão nome às partes de uma fórmula, como $s = \frac{a + b + c}{2}$ na fórmula
  de Herão, $A = \sqrt{s(s - a)(s - b)(s - c)}$.
- **Tipos de dados algébricos.** Um tipo é uma soma de construtores, e cada construtor é um produto de
  campos. `NAT` é recursivo: `Zero` ou `Suc` de outro `NAT`, e assim `Suc (Suc (Suc Zero))` é 3.
- **Casamento de padrões.** Uma função desmonta um valor pelo seu construtor, num `case` ou em equações,
  testados em ordem. O `ghc -Wall` aponta um casamento que deixa um caso de fora.
- **Recursão.** Um caso base e uma chamada sobre um argumento menor: $0! = 1$ e $n! = n \cdot (n - 1)!$.
  O custo segue as chamadas: `lengthList'` é $\Theta(n)$ e `reverse''` é $\Theta(n^2)$, e a aritmética de
  `NAT` leva tantos passos quanto o valor dos seus argumentos.

A explicação completa, com exemplos resolvidos e uma demonstração por indução, está em
[tipos de dados algébricos, casamento de padrões e recursão](../notes/algebraic-data-types-and-recursion.pt-BR.md).

## Testes

`tests/run-tests.sh`, que o `./run … test` roda, faz dez conferências e compara cada uma com o seu arquivo
em `tests/expected/`:

- `build`: o `ghc -Wall` compila todos os módulos sem nenhum aviso;
- `format`: os módulos e `tests/Properties.hs` seguem o ormolu;
- `lint`: o hlint não tem nenhuma sugestão para eles;
- `ADT`, `Basics`, `ExercisesList`, `NAT`, `PatternMatching` e `Recursion`: o GHCi avalia cada linha de
  `tests/cases/<Módulo>.ghci` com aquele módulo carregado, e o que ele mostra é comparado com
  `tests/expected/<Módulo>.txt`;
- `properties`: `tests/Properties.hs` confere uma propriedade de cada função numa faixa pequena de valores,
  comparando com o Prelude onde ele tem a mesma função (`natAdd` com `+`, `reverse''` com `reverse`), e
  alguns exemplos.

```sh
./run programming-languages/exercises test
```

Uma conferência que falha mostra a diferença entre o arquivo esperado e o que foi mostrado; uma
propriedade que falha mostra o primeiro valor que a quebra. Os testes usam o `ghc` direto, sem o Cabal,
para não precisar de rede.

## Limitações

- `factorial` e `integerToNat` nunca chegam ao caso base com um argumento negativo, e por isso não terminam.
- `NAT` não tem divisão: `natDiv` ficou em `NAT.hs` como comentário.
- `natSub` para no `Zero`: 4 menos 9 é `Zero`.
- Os números de `NAT` são unários: `natMul a b` leva cerca de $a \cdot b$ passos, e cada número ocupa
  memória na proporção do seu valor.
- `studentGradeAsConcept` confere o limite de 10 só para o `'A'`: uma média acima de 10 dá `'B'`.
- `reverse''` põe um elemento no fim de uma lista a cada passo, o que a torna quadrática.
- O `run` não põe nenhum módulo em escopo: cada um precisa entrar com `:module +`.
- Não há `demo`: os módulos são feitos para experimentar no GHCi.

## Referências

- SEBESTA, R. W. Concepts of Programming Languages. 10. ed. Pearson, 2012.
- LOUDEN, K. C.; LAMBERT, K. A. Programming Languages: Principles and Practices. 3. ed. Cengage Learning, 2011.
- PRATT, T. W.; ZELKOWITZ, M. V. Programming Languages: Design and Implementation. 4. ed. Prentice Hall, 2001.
- Haskell 2010 Language Report e GHC User's Guide, 9.14.1, para a linguagem e o GHCi.

Onde e quando cada entrada foi conferida está nas
[referências de linguagens de programação](../../docs/references/programming-languages.md).
