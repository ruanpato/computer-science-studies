[English](evaluation-scope-and-closures.md) · **Português**

# Avaliadores, escopo e closures

O que um programa significa? Um jeito de responder é escrever um avaliador: uma função que recebe uma expressão e dá o seu
valor. Para um Scheme pequeno essa função cabe numa página, e escrevê-la obriga a responder a todas as perguntas sobre
nomes: onde um nome é procurado, quanto tempo ele vive e o que um procedimento lembra. Este texto constrói esse avaliador
em regras, segue programas por ele e mostra o que sai de uma única decisão, o ambiente em que o corpo de um procedimento
roda.

**Antes de ler:** recursão e árvores, de
[tipos de dados algébricos, casamento de padrões e recursão](algebraic-data-types-and-recursion.pt-BR.md).
**Neste repositório:** o [interpretador de Scheme](../scheme-interpreter/README.pt-BR.md), cujas sessões são os exemplos
daqui.

## Programas como dados

Em Scheme uma chamada é uma lista com o procedimento primeiro: `(+ 1 2)` é 3, e `(* 2 (+ 1 2))` é 6. Não há precedência para
lembrar, porque os parênteses dizem tudo. Uma lista de dados se escreve do mesmo jeito, e `quote`, ou a sua forma curta `'`,
diz ao avaliador para deixá-la em paz:

```text
> (+ 1 (* 2 3))
7
> '(+ 1 (* 2 3))
(+ 1 (* 2 3))
> (cdr '(+ 1 (* 2 3)))
(1 (* 2 3))
```

Então ler e avaliar são dois passos. O **leitor** transforma texto em dados: números, símbolos, strings e listas feitas de
pares. O **avaliador** dá um significado a esses dados. O leitor não sabe que `if` é especial.

Um **par** guarda duas coisas, e uma lista é uma cadeia de pares que termina na lista vazia. `(a b . c)` é uma cadeia que
termina em `c`:

```mermaid
flowchart LR
    subgraph proper["(a b)"]
        p1["par: a"] --> p2["par: b"] --> e["()"]
    end
    subgraph dotted["(a b . c)"]
        q1["par: a"] --> q2["par: b"] --> c["c"]
    end
```

### Exemplo resolvido

`'(a . (b . ()))` tem os pontos escritos por extenso. O par de `b` e da lista vazia é `(b)`, e o par de `a` e dessa lista é
`(a b)`:

```text
> '(a . (b . ()))
(a b)
> '(a . (b . c))
(a b . c)
```

## Ambientes

O valor de `(* n 2)` depende do que `n` é. Um **ambiente** responde a isso: ele leva nomes a valores. É uma cadeia de
**quadros**, um para cada procedimento cujo corpo está em volta da expressão, com o quadro global no fim. Para procurar um
nome, vá do quadro mais interno para fora e fique com o primeiro que o tem.

$E[x \mapsto v]$ é o ambiente $E$ com um quadro novo na frente, em que $x$ é $v$. $E \vdash e \Downarrow v$ se lê "no
ambiente $E$, a expressão $e$ tem o valor $v$".

### Como funciona

Cada tipo de expressão tem uma regra. Acima da linha está o que é preciso descobrir antes:

$$
\frac{}{E \vdash c \Downarrow c}
\qquad
\frac{E(x) = v}{E \vdash x \Downarrow v}
\qquad
\frac{}{E \vdash (\mathtt{quote}\ d) \Downarrow d}
$$

```math
\frac{E \vdash a \Downarrow v \quad v \neq \mathtt{\#f} \quad E \vdash b \Downarrow w}{E \vdash (\mathtt{if}\ a\ b\ c) \Downarrow w}
\qquad
\frac{E \vdash a \Downarrow \mathtt{\#f} \quad E \vdash c \Downarrow w}{E \vdash (\mathtt{if}\ a\ b\ c) \Downarrow w}
```

`if` precisa de uma regra própria porque não pode avaliar os dois braços. Se ele fosse um procedimento,
`(if (= n 0) 1 (f (- n 1)))` chamaria `f` para todo `n`, e nunca terminaria.

Um `lambda` dá uma **closure**, escrita $\langle x, b, E \rangle$: o parâmetro, o corpo e o ambiente onde o `lambda` foi
avaliado. Chamá-la avalia o corpo nesse ambiente com mais um quadro:

$$
\frac{}{E \vdash (\mathtt{lambda}\ (x)\ b) \Downarrow \langle x, b, E \rangle}
\qquad
\frac{E \vdash f \Downarrow \langle x, b, E' \rangle \quad E \vdash a \Downarrow v \quad E'[x \mapsto v] \vdash b \Downarrow w}{E \vdash (f\ a) \Downarrow w}
$$

O operando `a` é avaliado em $E$, onde a chamada está escrita, e o corpo em $E'[x \mapsto v]$, que vem de onde o
procedimento está escrito. A seção sobre escopo é toda sobre essa linha depois do $E$.

### Exemplo resolvido

```text
> (define (scale k) (lambda (n) (* k n)))
> ((scale 3) 14)
42
```

Seja $G$ o ambiente global, em que `scale` é $`\langle \mathtt{k},\ \mathtt{(lambda\ (n)\ (*\ k\ n))},\ G \rangle`$.

1. O operador de `((scale 3) 14)` é ele mesmo uma chamada, então vai primeiro. `scale` é procurado em $G$, e 3 é 3.
2. O corpo de `scale` é avaliado em $G[\mathtt{k} \mapsto 3]$. Ele é um `lambda`, então o seu valor é a closure
   $`\langle \mathtt{n},\ \mathtt{(*\ k\ n)},\ G[\mathtt{k} \mapsto 3] \rangle`$.
3. O operando 14 é 14.
4. `(* k n)` é avaliado em $G[\mathtt{k} \mapsto 3][\mathtt{n} \mapsto 14]$: `n` está no primeiro quadro, `k` no segundo e
   `*` em $G$. O valor é 42.

### No código

Em [Types.hs](../scheme-interpreter/src/Scheme/Types.hs), `Environment` é `Local frame outer` ou `Global`, e uma `Closure`
guarda o seu `Lambda` e o seu `Environment`. `evaluate`, em
[Evaluator.hs](../scheme-interpreter/src/Scheme/Evaluator.hs), tem um caso para cada regra, e `apply` tem a regra da
chamada: ela faz o quadro novo na frente do ambiente da closure.

### Custo

Com $d$ quadros de no máximo $n$ nomes cada um, uma busca leva $O(d \log n)$ aqui, porque um quadro é uma árvore balanceada.
A posição de um nome na cadeia é a mesma todas as vezes, já que só depende de onde o nome está escrito. Um compilador conta
os quadros uma vez, antes de o programa rodar, e a busca desaparece.

## Escopo léxico e dinâmico

Um nome que um procedimento usa e não vincula é **livre** nele. `k` é livre em `(lambda (n) (* k n))`. Quem decide o que ele
significa?

- Com **escopo léxico**, o lugar onde o procedimento está escrito. O corpo roda em $E'[x \mapsto v]$.
- Com **escopo dinâmico**, o lugar onde ele é chamado. O corpo roda em $E[x \mapsto v]$.

Um símbolo de uma regra muda, e todo programa com um nome livre pode mudar de significado.

### Exemplo resolvido

```text
> (define size 10)
> (define (grow n) (+ n size))
> (define (party size) (grow 1))
> (party 500)
11
```

`grow` é chamado do corpo de `party`, onde `size` é 500:

| | Ambiente do corpo de `grow` | `size` | Valor |
|---|---|---|---|
| léxico | $G[\mathtt{n} \mapsto 1]$ | 10 | 11 |
| dinâmico | $G[\mathtt{size} \mapsto 500][\mathtt{n} \mapsto 1]$ | 500 | 501 |

Com escopo dinâmico, quem escreve `party` tem de conhecer todos os nomes livres de todos os procedimentos que chama, em
qualquer profundidade. Com escopo léxico, trocar o nome de um parâmetro não muda nada fora do seu procedimento. É por isso que
a maioria das linguagens o escolheu, e é também o que deixa um compilador saber onde está cada variável.

## Closures e estado

`set!` dá outro valor a um nome, então um nome não pode representar só um valor: ele representa uma **célula**, e a célula
guarda o valor. Dois ambientes que dividem um quadro dividem as suas células.

### Exemplo resolvido

```text
> (define (make-counter count)
.   (lambda (step)
.     (set! count (+ count step))
.     count))
> (define sheep (make-counter 0))
> (define goats (make-counter 100))
> (sheep 1)
1
> (sheep 1)
2
> (goats 5)
105
```

Cada chamada de `make-counter` faz um quadro com uma célula para `count`. A chamada termina, mas a closure que ela deu ainda
aponta para o quadro, então o quadro fica. São duas chamadas, logo duas células:

```mermaid
flowchart RL
    G["quadro global: make-counter, sheep, goats"]
    F1["quadro: count = 2"] --> G
    F2["quadro: count = 105"] --> G
    sheep["sheep: (step) → set! count …"] --> F1
    goats["goats: (step) → set! count …"] --> F2
```

`,env` mostra a mesma coisa na sessão:

```text
> ,env sheep
#<procedure>
  code: (lambda (step) (set! count (+ count step)) count)
  frame 1: count = 2
  frame 2: the global names
```

Duas closures feitas pela **mesma** chamada apontam para o mesmo quadro, então o que uma muda a outra vê. É tudo de que um
objeto precisa: dados privados num quadro, e os procedimentos que o alcançam. As contas de
[ant-bank.scm](../scheme-interpreter/examples/ant-bank.scm) são feitas assim.

Um quadro que sobrevive à sua chamada não pode ficar numa pilha, onde o fim da chamada o libera. Ele mora no heap, e um coletor
de lixo o libera quando nada mais o alcança. Aqui esse coletor é o do Haskell.

## Definições num corpo

Dois procedimentos que se chamam precisam dos dois nomes ao mesmo tempo, não importa qual esteja escrito primeiro. No nível de
cima isso é fácil: os nomes são procurados quando os corpos rodam, e então os dois já estão definidos. Num corpo, as definições
fazem um quadro com uma célula para cada nome, vazia no começo, e depois rodam em ordem:

```text
> (define (pair-up? n)
.   (define (even-left? n) (if (= n 0) #t (odd-left? (- n 1))))
.   (define (odd-left? n) (if (= n 0) #f (even-left? (- n 1))))
.   (even-left? n))
> (pair-up? 10)
#t
> (define (impatient)
.   (define dessert (list 'more dinner))
.   (define dinner 'soup)
.   dessert)
> (impatient)
error: dinner is used before its definition runs
  at input 20, line 2, column 31
      (define dessert (list 'more dinner))
                                  ^
```

Os corpos de `even-left?` e `odd-left?` rodam depois que as duas células têm um valor. `dessert` precisa do valor de `dinner`
enquanto a célula dele ainda está vazia.

## Formas derivadas

`let` não precisa de regra. Uma variável com um valor é o parâmetro de um procedimento que é chamado na hora:

```text
> ,expand (let ((a 1) (b 2)) (+ a b))
((lambda (a b) (+ a b)) 1 2)
```

Isso também diz o que os valores de um `let` podem ver: eles são operandos, então são avaliados do lado de fora, onde `a` e `b`
ainda não estão vinculados. `let*` é um `let` dentro do outro, e `cond` é uma cadeia de `if`.

`or` é mais difícil. `(or a b)` é `a` quando ele não é falso, e `(if a a b)` avaliaria `a` duas vezes. Ele precisa de uma variável
para o valor, e essa variável não pode capturar um nome do programa:

```text
> ,expand (or (careful) value)
((lambda (value2) (if value2 value2 value)) (careful))
```

Com `value` como nome, o `value` do programa significaria a variável nova, e daria `#f`. Uma expansão que nunca confunde os nomes
do programa com os seus é **higiênica**. Aqui o expansor pega um nome que a forma não usa.

## Chamadas em cauda

Uma chamada está em **posição de cauda** quando o seu valor é o valor do corpo onde ela está: não sobra nada a fazer depois dela.
Os braços de um `if` em posição de cauda estão em posição de cauda, e o teste não está.

### Exemplo resolvido

Dois jeitos de contar, e o que espera enquanto eles rodam:

```text
(define (pile n) (if (= n 0) 0 (+ 1 (pile (- n 1)))))      (define (walk n so-far)
                                                             (if (= n 0) so-far (walk (- n 1) (+ so-far 1))))
(pile 3)                                                   (walk 3 0)
= (+ 1 (pile 2))                                           = (walk 2 1)
= (+ 1 (+ 1 (pile 1)))                                     = (walk 1 2)
= (+ 1 (+ 1 (+ 1 (pile 0))))                               = (walk 0 3)
= (+ 1 (+ 1 (+ 1 0)))                                      = 3
= 3
```

A chamada de `pile` é um operando de `+`, então cada chamada espera pela próxima, e $n$ somas esperam no ponto mais fundo. A
chamada de `walk` está em posição de cauda: quando ela começa, quem chamou não tem mais nada a fazer, e o seu lugar pode ser dado
à chamada. O número de passos é o mesmo e o espaço não é:

| | Passos | Pilha |
|---|---|---|
| `pile` | $\Theta(n)$ | $\Theta(n)$ |
| `walk`, com chamadas em cauda próprias | $\Theta(n)$ | $\Theta(1)$ |
| `walk`, sem elas | $\Theta(n)$ | $\Theta(n)$ |

```text
> (define (pile n) (if (= n 0) 0 (+ 1 (pile (- n 1)))))
> (define (walk n so-far) (if (= n 0) so-far (walk (- n 1) (+ so-far 1))))
> (walk 1000000 0)
1000000
> (pile 5000000)
error: the recursion is too deep: too many calls wait for another to end
  at input 25, line 1, column 1
    (pile 5000000)
    ^
```

O padrão de Scheme exige o $\Theta(1)$, e assim uma linguagem sem `while` pode ter laços: um laço é um procedimento que chama a si
mesmo em posição de cauda.

### No código

`evaluate` chama `apply`, e `apply` termina com uma chamada de `evaluate` para o corpo. As duas são a última coisa que as suas
funções fazem, e o GHC transforma chamadas assim em saltos, então o interpretador pega as suas chamadas em cauda do Haskell. Um
interpretador escrito numa linguagem sem elas precisa de um laço próprio em volta dos casos.

## Avaliar e compilar

Um avaliador e um compilador dão a um programa o mesmo significado em momentos diferentes. O avaliador encontra a regra de um nó
cada vez que chega nele. O compilador a encontra uma vez e escreve instruções com o mesmo efeito, como o
[back end](../../compilers/back-end/README.pt-BR.md) do compilador deste repositório faz para
[Tatu](../../compilers/tatu-language/README.pt-BR.md):

| Pergunta | Um avaliador de árvores | Um compilador |
|---|---|---|
| O que este nó faz? | perguntado cada vez que o nó roda | perguntado uma vez |
| Onde está esta variável? | procurada nos quadros | um registrador ou um deslocamento, achado antes |
| Os tipos estão certos? | visto quando a operação roda | em Tatu, conferido antes |
| O que sobra em tempo de execução? | a árvore, as regras e os ambientes | instruções e uma pilha |

A busca de um nome e a escolha de uma regra acontecem de novo a cada volta de um laço, e é por isso que avaliar gasta mais tempo. O
avaliador é mais curto, começa na hora, e os seus ambientes estão ali para ser olhados.

## Enganos comuns

- **Esquecer o quote.** `(1 2 3)` chama 1 com dois argumentos. A lista é `'(1 2 3)` ou `(list 1 2 3)`.
- **Parênteses a mais.** `((f))` chama `f` e depois chama o que ele deu. Parênteses são chamadas, e nunca agrupamento.
- **Trocar `set!` por `define`.** `set!` muda um nome que existe, no quadro onde ele é encontrado; `define` faz um, no quadro
  onde está escrito.
- **Usar um nome de um `let` em outro valor do mesmo `let`.** Eles são avaliados do lado de fora. Para isso há o `let*`.
- **Achar que uma closure copia valores.** Ela guarda o quadro, então vê toda mudança que vem depois.
- **Achar que uma recursão é um laço porque parece curta.** `(+ 1 (f …))` não está em posição de cauda. Pergunte o que sobra a
  fazer depois da chamada.

## Confira você mesmo

1. Em qual ambiente é avaliado o operando de uma chamada, e em qual o corpo?
2. O que `(party 500)` daria se `party` fosse `(define (party n) (grow n))`, com cada um dos dois escopos?
3. Desenhe os quadros depois de `(define a (make-counter 0))`, `(define b a)`, `(a 1)` e `(b 1)`. O que `(a 1)` dá em seguida?
   Confira com `,env a`.
4. Expanda `(let* ((x 1) (y (+ x 1))) (* x y))` à mão, e compare com `,expand`.
5. Defina `(define (sum items) …)` com a chamada em posição de cauda. Ele se parece com `pile` ou com `walk`?
6. Passe o ambiente de quem chama para `apply`, em [Evaluator.hs](../scheme-interpreter/src/Scheme/Evaluator.hs), e rode o corpo
   nele. Quais sessões de [tests/sessions/](../scheme-interpreter/tests/sessions/) falham, e por que o `fold-right` da biblioteca
   nunca termina?

## Referências

- SHINN, A.; COWAN, J.; GLECKLER, A. A. (ed.). Revised⁷ Report on the Algorithmic Language Scheme. A seção 3.5 para as posições
  de cauda, o capítulo 4 para as formas e a seção 5.3 para as definições num corpo.
- McCARTHY, J. Recursive functions of symbolic expressions and their computation by machine, Part I. Communications of the
  ACM, 3(4), p. 184-195, 1960. Programas como listas, e um avaliador escrito na própria linguagem.
- CLINGER, W. D. Proper tail recursion and space efficiency. In: ACM SIGPLAN Conference on Programming Language Design and
  Implementation, 1998. p. 174-185. O que as chamadas em cauda próprias prometem, como um limite de espaço.
- SEBESTA, R. W. Concepts of Programming Languages. 10. ed. Pearson, 2012. Escopo léxico e dinâmico, e o tempo de vida das
  variáveis.
- LOUDEN, K. C.; LAMBERT, K. A. Programming Languages: Principles and Practices. 3. ed. Cengage Learning, 2011. Programação
  funcional, escopo e semântica.

Onde e quando cada entrada foi conferida está nas
[referências de linguagens de programação](../../docs/references/programming-languages.md).
