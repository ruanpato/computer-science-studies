[English](algebraic-data-types-and-recursion.md) · **Português**

# Tipos de dados algébricos, casamento de padrões e recursão

Um programa funcional é um conjunto de definições: cada função diz qual é o seu resultado, e não quais
passos mudam quais variáveis. Três ideias fazem a maior parte do trabalho. Os tipos de dados algébricos
dizem que formas um valor pode ter, o casamento de padrões desmonta um valor pela sua forma, e a recursão
repete uma definição sobre uma parte menor até chegar a um caso que ela responde de imediato. Este texto
explica as três, com tipos e guardas antes, usando os exercícios de Haskell desta área.

**Antes de ler:** funções da matemática, $f(x) = 2x$, e como o Haskell as escreve: `f x = 2 * x` aplica
`f` a `x` sem parênteses.
**Neste repositório:** os [exercícios de Haskell](../exercises/README.pt-BR.md).

## Tipos e inferência de tipos

Toda expressão de Haskell tem um tipo, fixado antes de o programa rodar. Uma assinatura o declara:
`double :: Int -> Int` recebe um `Int` e devolve um `Int`. Quando não há assinatura, o GHC infere o tipo
mais geral a partir do que a definição usa.

Uma **classe de tipos** dá nome a um conjunto de tipos que têm as mesmas operações. `Num` tem `+`, `-` e
`*`; `Fractional` acrescenta `/`; `Floating` acrescenta `pi`, `sqrt` e as outras funções reais. Cada
classe exige a de cima:

```mermaid
flowchart LR
    Num --> Fractional --> Floating
```

Um tipo como `(Floating a) => a -> a` se lê "para todo tipo `a` da classe `Floating`, uma função de `a`
em `a`". A mesma `circleArea` funciona então com `Float` e com `Double`.

### Exemplo resolvido

`triangleAreaWhere a b c = sqrt (s * (s - a) * (s - b) * (s - c))`, onde `s = (a + b + c) / 2`.

1. `+`, `-` e `*` pedem `Num a`.
2. `/` pede `Fractional a`.
3. `sqrt` pede `Floating a`, que já inclui as outras duas.

O tipo mais geral é então `(Floating a) => a -> a -> a -> a`, a assinatura que `Basics.hs` lhe dá. No
GHCi, `:type` mostra o tipo de qualquer expressão:

```text
ghci> :type lengthList'
lengthList' :: Num p => [a] -> p
```

### No código

`Basics.hs` dá a `double` o tipo `Int -> Int` e a `circleArea` o tipo `(Floating a) => a -> a`. A
`averageGrades` de `Basics.hs` é `Fractional`, porque divide, e a de `ExercisesList.hs` é fixa em `Double`.

## Guardas, `let` e `where`

Uma **guarda** é uma condição escrita depois de `|`. As guardas de uma equação são testadas de cima para
baixo, e a primeira que vale dá o resultado. `otherwise` é só `True`, e por isso pega todo caso que sobrou.

```haskell
sign n
  | n < 0 = -1
  | n == 0 = 0
  | otherwise = 1
```

`sign (-7)`: `-7 < 0` vale, então o resultado é `-1` e as outras guardas nem são testadas.

`let … in` dá nome a um valor dentro de uma expressão; `where` dá nome a valores para uma equação inteira,
guardas incluídas. `triangleAreaIn` e `triangleAreaWhere` calculam a mesma área pela fórmula de Herão, uma
com cada um:

```math
s = \frac{a + b + c}{2}, \qquad A = \sqrt{s\,(s - a)\,(s - b)\,(s - c)}
```

Para os lados 3, 4 e 5: $s = 6$ e $A = \sqrt{6 \cdot 3 \cdot 2 \cdot 1} = 6$.

### Exemplo resolvido

`whereUsage x` dá nome a quatro coisas no seu `where`: $c = 20x$, $a = 3c = 60x$, uma função
$f(y) = y + 7c = y + 140x$ e $b = f(2) = 2 + 140x$. O resultado é

$$
3 + f(x) + f(a) + f(b) = 3 + 141x + 200x + (2 + 280x) = 5 + 621x,
$$

e portanto `whereUsage 1` é 626. As definições de um `where` podem vir em qualquer ordem: `a` usa `c`, que
vem depois dele.

## Tipos de dados algébricos

Uma declaração `data` lista os **construtores** de um tipo novo. Cada construtor é uma alternativa, e cada
um leva uma lista fixa de campos. As alternativas somam (uma **soma**) e os campos multiplicam (um
**produto**), daí o nome:

$$
|A + B| = |A| + |B|, \qquad |A \times B| = |A| \cdot |B|
$$

onde $|T|$ é o número de valores de $T$. `Gender` tem três construtores sem campos e, portanto, três
valores. Um construtor com um `Gender` e um `Bool` teria $3 \cdot 2 = 6$.

```haskell
data Gender = Male | Female | Other
data Person = Person String String Gender
data Client
  = OrgGov String
  | Company String Integer String String
  | Individual Person Bool
```

```mermaid
flowchart TD
    Client --> OrgGov["OrgGov: String"]
    Client --> Company["Company: String, Integer, String, String"]
    Client --> Individual["Individual: Person, Bool"]
    Individual --> Person["Person: String, String, Gender"]
    Person --> Gender["Gender: Male | Female | Other"]
```

`deriving (Show, Eq)` pede ao GHC que escreva as funções que mostram um valor como ele é escrito e que
comparam dois valores construtor por construtor.

### Tipos recursivos

Um construtor pode ter um campo do próprio tipo que está sendo declarado. `NAT` escreve os números naturais
como fez Peano: um natural é o zero ou o sucessor de um natural.

```haskell
data NAT = Zero | Suc NAT
```

O número que um `NAT` representa é a quantidade de `Suc` que ele tem:

```math
[\![\mathtt{Zero}]\!] = 0, \qquad [\![\mathtt{Suc}\ n]\!] = 1 + [\![n]\!]
```

e assim `Suc (Suc (Suc Zero))` é 3. `natToInteger` é essa definição, palavra por palavra, e `integerToNat`
faz o caminho inverso.

## Casamento de padrões

Um **padrão** descreve a forma de um valor; casar um valor com ele ou falha ou liga os nomes do padrão às
partes do valor. Padrões são construtores com padrões para os seus campos, nomes, e `_`, que casa com
qualquer coisa e não liga nome nenhum.

```haskell
clientName' client =
  case client of
    OrgGov name -> name
    Company name _ _ _ -> name
    Individual (Person pName pSurname _) _ -> pName ++ " " ++ pSurname
```

### Exemplo resolvido

`clientName' (Individual (Person "Test" "Potato" Male) True)`:

1. `OrgGov name` falha: o construtor é `Individual`.
2. `Company name _ _ _` falha pelo mesmo motivo.
3. `Individual (Person pName pSurname _) _` casa: `pName` é `"Test"`, `pSurname` é `"Potato"`, e `Male` e
   `True` vão para os dois `_`.

O resultado é `"Test Potato"`.

### Equações e ordem

Uma função também pode ser escrita como várias equações, um padrão em cada, como em `natIsZero Zero = True`
e `natIsZero _ = False`. As equações, como as alternativas de um `case`, são testadas em ordem, e o
primeiro casamento vence. `natMul` depende disso: `Suc Zero` vem antes de `Suc sucFirst`, que também casaria
com ele.

As listas têm dois construtores, `[]` e `:`, e por isso `[]` e `(first : rest)` cobrem todas as listas. É
assim que `lengthList'` e `++++` são escritas.

### Exaustividade

Um casamento que nenhum padrão nem guarda cobre para o programa com uma exceção. `ghc -Wall` liga
`-Wincomplete-patterns`, que aponta os casos que nenhum padrão cobre quando consegue encontrá-los. Só com
as guardas `n > 0` e `n < 0`, `vAbs` não teria nada para o zero, e `vAbs 0` levantaria essa exceção;
`vAbs` tem `n >= 0` e `otherwise`, que cobrem todos os números. O GHC não deduz que condições como `n > 0` e `n <= 0` cobrem
todos os números entre elas, e por isso aponta guardas assim como incompletas, a menos que a última seja
`otherwise`.

## Recursão

Uma função recursiva chama a si mesma sobre um argumento menor. Ela precisa de pelo menos um **caso base**,
respondido sem chamada, e cada chamada recursiva tem de chegar mais perto dele.

$$
0! = 1, \qquad n! = n \cdot (n - 1)! \quad (n > 0)
$$

### Exemplo resolvido

`factorial 3` é reduzido, um passo de cada vez, até não restar chamada:

```text
factorial 3
= 3 * factorial 2
= 3 * (2 * factorial 1)
= 3 * (2 * (1 * factorial 0))
= 3 * (2 * (1 * 1))
= 6
```

### Aritmética com os naturais de Peano

Em `NAT`, cada operação faz a recursão sobre um argumento até ele ser `Zero`. Com $S$ para `Suc`:

$$
\begin{aligned}
0 + b &= b, & S(a) + b &= S(a + b) \\
0 \cdot b &= 0, & S(a) \cdot b &= b + a \cdot b \\
a \mathbin{\dot{-}} 0 &= a, & a \mathbin{\dot{-}} S(b) &= P(a) \mathbin{\dot{-}} b
\end{aligned}
$$

onde $P$ é o antecessor, com $P(0) = 0$ (`removeOneSuc`). A subtração $\dot{-}$ para no zero: `natSub` de
4 e 9 é `Zero`.

`natAdd (Suc (Suc Zero)) (Suc Zero)`, isto é, $2 + 1$:

```text
natAdd (Suc (Suc Zero)) (Suc Zero)
= Suc (natAdd (Suc Zero) (Suc Zero))
= Suc (Suc (natAdd Zero (Suc Zero)))
= Suc (Suc (Suc Zero))
```

### Demonstração por indução

Recursão e indução têm a mesma forma, e é assim que se mostra que uma função recursiva está certa.
Afirmação: $`[\![a + b]\!] = [\![a]\!] + [\![b]\!]`$ para todo `a` e `b`. Por indução em `a`:

- $a = 0$: $`[\![0 + b]\!] = [\![b]\!] = 0 + [\![b]\!]`$.
- $a = S(a')$: $`[\![S(a') + b]\!] = [\![S(a' + b)]\!] = 1 + [\![a' + b]\!] = 1 + [\![a']\!] + [\![b]\!] = [\![S(a')]\!] + [\![b]\!]`$,
  usando a afirmação para $a'$.

`tests/Properties.hs` confere a mesma igualdade, `natAdd is +`, para cada par de naturais de 0 a 12.

### Custo

Cada chamada faz uma quantidade constante de trabalho mais a sua chamada recursiva, e o custo segue a
recursão. `lengthList'` faz uma chamada por elemento, $T(n) = T(n - 1) + c$, que é $\Theta(n)$. `++++`
percorre só a primeira lista e custa $\Theta(m)$ para uma primeira lista de $m$ elementos. `reverse''`
põe um elemento no fim de uma lista invertida de $n - 1$ elementos, o que custa $n - 1$ passos de `++++`:

$$
T(n) = T(n - 1) + \Theta(n) \quad\Rightarrow\quad T(n) = \sum_{k=1}^{n} \Theta(k) = \Theta(n^2)
$$

Em `NAT`, `natAdd a b` leva $a$ passos, e `natMul a b` soma `b` a si mesmo $a$ vezes, cerca de $a \cdot b$
passos: um número custa memória e tempo na proporção do seu valor, e não do seu número de dígitos.

### No código

- `Recursion.hs`: `factorial`, `mul` (multiplicação como soma repetida, com $a \cdot b = -(a \cdot (-b))$
  para $b < 0$), `lengthList`, `lengthList'`, `++++` e `reverse''`.
- `NAT.hs`: `natAdd`, `natSub`, `natMul`, `natPow`, as comparações e os seus operadores `+++`, `-=-`, `***`,
  `^^^`, `>>>` e `<<<`.

## Listas e funções como valores

Uma lista é um tipo de dados algébrico com uma sintaxe especial: `[]` é a lista vazia, `x : xs` põe `x` na
frente de `xs`, e `[1, 2, 3]` é `1 : 2 : 3 : []`. `lengthList` e `lengthList'` contam os mesmos elementos,
uma com `null` e `tail` e a outra com padrões.

Funções são valores: podem ser passadas a outras funções. `filter` fica com os elementos para os quais uma
função dá `True`, e `filterContactsNames` lhe passa uma lambda cujo argumento é um padrão:

```haskell
type Contact = (String, String)

filterContactsNames list specificName = filter (\(contactName, _) -> contactName == specificName) list
```

`type` dá um nome novo a um tipo que já existe, aqui um par de nome e telefone.
`filterContactsNames contacts "Maria"` é `[("Maria","2222")]`.

## Erros comuns

- **Falta o caso base**, ou uma chamada não chega mais perto dele. `factorial (-1)` chama
  `factorial (-2)` e nunca chega ao 0, e o mesmo vale para `integerToNat (-1)`.
- **Guardas com um buraco.** Duas condições como `n > 0` e `n < 0` deixam um valor de fora; o `ghc -Wall`
  avisa, e um `otherwise` no fim fecha o buraco.
- **Padrões na ordem errada.** Um padrão geral antes de um específico o esconde: com `Suc sucFirst` antes,
  a equação de `Suc Zero` de `natMul` nunca rodaria.
- **Pôr no fim de uma lista dentro de um laço.** `xs ++ [x]` percorre `xs` inteira, e isso torna
  `reverse''` quadrática.
- **Dois módulos com o mesmo nome em escopo.** `Basics` e `ExercisesList` definem os dois `averageGrades`;
  com os dois em escopo, o GHCi pede `Basics.averageGrades` ou `ExercisesList.averageGrades`.

## Teste-se

1. Por que `circleArea` precisa de `Floating`, e não só de `Num`?
2. Quantos valores tem `data Pair = Pair Gender Bool`, pela fórmula dos produtos?
3. Escreva `natAdd (Suc Zero) (Suc (Suc Zero))` passo a passo, como no exemplo resolvido.
4. Demonstre por indução em `a` que $`[\![a \cdot b]\!] = [\![a]\!] \cdot [\![b]\!]`$, usando a afirmação da
   soma. Depois carregue `NAT.hs` no GHCi e compare `natToInteger (integerToNat 6 *** integerToNat 7)`
   com `6 * 7`.
5. Escreva `reverse` com um acumulador, `go acc (x : xs) = go (x : acc) xs`, e compare o seu custo com o
   de `reverse''`.

## Referências

- SEBESTA, R. W. Concepts of Programming Languages. 10. ed. Pearson, 2012. Tipos de dados e linguagens
  funcionais, comparadas com os outros paradigmas.
- LOUDEN, K. C.; LAMBERT, K. A. Programming Languages: Principles and Practices. 3. ed. Cengage Learning,
  2011. Programação funcional e tipos de dados.
- PRATT, T. W.; ZELKOWITZ, M. V. Programming Languages: Design and Implementation. 4. ed. Prentice Hall,
  2001. Tipos de dados e como as linguagens os implementam.
- MARLOW, S. (ed.). Haskell 2010 Language Report. Capítulo 3 para `case` e padrões, capítulo 4 para as
  declarações `data`.
- GHC TEAM. GHC User's Guide, 9.14.1. O GHCi e os avisos que o `-Wall` liga.

Onde e quando cada entrada foi conferida está nas
[referências de linguagens de programação](../../docs/references/programming-languages.md).
