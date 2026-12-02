[English](functions-and-records.md) · **Português**

# Funções e registros

Uma função dá nome a um pedaço de trabalho, e um registro dá nome a um grupo de valores. Juntos, eles deixam um
programa ser escrito com as palavras do seu problema: `fine(loan)` diz mais do que vinte linhas de contas sobre
seis variáveis soltas.

**Antes de ler:** variáveis, condicionais, laços e vetores em C, das primeiras listas de
[fundamentos de programação](../programming-fundamentals/README.pt-BR.md).
**Neste repositório:** as listas de [funções](../programming-fundamentals/c-exercises/functions/README.pt-BR.md)
e de [structs](../programming-fundamentals/c-exercises/structs/README.pt-BR.md), e o
[inventário](../programming-fundamentals/inventory/README.pt-BR.md) que as junta. As
[estruturas lineares](linear-structures.pt-BR.md) vêm a seguir: os nós delas são registros que apontam uns para
os outros.

## Dividir um programa em funções

Uma função recebe valores, faz uma coisa e devolve uma resposta. Quem a chama só precisa saber o que ela recebe e
o que ela responde, e não como ela chega à resposta. Isso permite ler, testar e mudar uma parte por vez.

### Como funciona

Comece pela pergunta do programa e escreva-a com as funções que você gostaria que existissem. Depois escreva cada
uma delas do mesmo jeito, até que o que sobra seja simples o bastante para escrever direto.

```text
classification(número):           compare sum_of_proper_divisors(número) com número
sum_of_proper_divisors(número):   some cada d de 1 a número / 2 para o qual divides(d, número)
divides(d, número):               o resto de número por d é 0
```

### Exemplo resolvido

`number_classification.c` recebe 12:

```mermaid
flowchart TD
    main["main()<br/>lê 12"] --> print["print_classification(12)<br/>imprime a linha"]
    print --> classification["classification(12)<br/>16 > 12: abundante"]
    classification --> sum["sum_of_proper_divisors(12)<br/>1 + 2 + 3 + 4 + 6 = 16"]
    sum --> divides["divides(1, 12) ... divides(6, 12)<br/>sim sim sim sim não sim"]
```

### No código

Os protótipos no alto de cada programa são o índice dele: `split_the_bill.c` tem `tip()`, `share()` e
`print_shares()`. No inventário, a mesma ideia divide arquivos: `inventory.h` lista as operações sobre os
registros, e `main.c` as usa sem saber como os itens são guardados.

## Parâmetros por valor e por ponteiro

Em C, um argumento é sempre copiado para o parâmetro. A função trabalha na sua cópia, que some quando ela
retorna, então atribuir a um parâmetro não muda nada do lado de fora. Para mudar uma variável de quem a chamou, a
função precisa receber o endereço dela. O endereço também é copiado, mas a cópia leva à mesma variável.

| | Por valor | Por ponteiro |
|---|---|---|
| Parâmetro | `long a` | `long *a` |
| Chamada | `f(left)` | `f(&left)` |
| Lá dentro, o valor é | `a` | `*a` |
| Quem chamou vê a mudança | não | sim |

### Exemplo resolvido

`swap_two_values.c` começa com 3 e 14 e chama as duas funções. Estas são as variáveis no fim de cada chamada,
logo antes de ela retornar:

```mermaid
flowchart LR
    subgraph value ["swap_copies(left, right)"]
        direction LR
        subgraph m1 ["main"]
            l1["left = 3"]
            r1["right = 14"]
        end
        subgraph f1 ["swap_copies"]
            a1["a = 14"]
            b1["b = 3"]
        end
    end
    subgraph pointer ["swap_values(&left, &right)"]
        direction LR
        subgraph f2 ["swap_values"]
            a2["a"]
            b2["b"]
        end
        subgraph m2 ["main"]
            l2["left = 14"]
            r2["right = 3"]
        end
        a2 --> l2
        b2 --> r2
    end
```

Na primeira chamada há quatro números, e os dois que foram trocados somem. Na segunda há só dois números, e a
função os alcança.

### Vetores

Um vetor não é copiado. Numa chamada, o nome dele vira o endereço do primeiro elemento, então a função trabalha
nos elementos de quem chamou e não sabe quantos são. É por isso que `statistics()` também recebe o comprimento:

```c
void statistics(const long values[], int length, long *smallest, long *largest, double *mean);
```

O `const` promete que a função só lê os elementos, e o compilador recusa uma atribuição a um deles. Os três
ponteiros sem `const` são respostas: a função os escreve.

## Devolver valores

O `return` encerra a função e devolve um valor. Quando há mais a dizer, há três jeitos:

| Jeito | Exemplo | Bom quando |
|---|---|---|
| Devolver um e escrever os outros por ponteiros | `long share(long total, long people, long *missing)` | uma resposta é a principal |
| Devolver se deu certo, e escrever a resposta por um ponteiro | `bool read_number(..., long *value)` | a resposta pode não existir |
| Devolver um registro | `struct point midpoint(struct point a, struct point b)` | os valores são uma coisa só |

### Exemplo resolvido

`share(105, 6, &missing)` divide 105 moedas entre 6 piratas. Ela devolve $\lfloor 105 / 6 \rfloor = 17$ e escreve
$105 \bmod 6 = 3$ em `missing`. Então 3 piratas pagam 18 e 3 pagam 17, e o total fecha:
$3 \cdot 18 + 3 \cdot 17 = 105$. Para qualquer total $t$ e $n$ pessoas, com $q = \lfloor t/n \rfloor$ e
$r = t \bmod n$,

```math
r\,(q + 1) + (n - r)\,q = nq + r = t .
```

Os testes de unidade conferem essa igualdade para todo total abaixo de 200 e toda mesa com menos de 30 pessoas.

## Recursão

Uma função pode chamar a si mesma. Cada chamada tem os seus próprios parâmetros e variáveis, guardados numa pilha
até ela retornar. Uma função recursiva precisa de um **caso base**, que responde sem chamar ninguém, e de um
**passo**, que chama com algo mais perto do caso base.

### Como funciona

O algoritmo de Euclides acha o máximo divisor comum de dois números. O que divide $a$ e $b$ também divide
$a - qb$ para todo inteiro $q$, e portanto o resto de $a$ por $b$. No outro sentido, o que divide $b$ e esse resto
divide $a$. Então

```math
\gcd(a, b) =
\begin{cases}
a & \text{se } b = 0 \cr
\gcd(b,\; a \bmod b) & \text{caso contrário.}
\end{cases}
```

O resto é sempre menor que $b$, então o segundo número desce até 0.

### Exemplo resolvido

`reduce_fraction.c` reduz 18/48. Cada linha é uma chamada, dentro da de cima:

```text
gcd(18, 48)            18 mod 48 = 18, então a primeira chamada só os troca de lugar
  gcd(48, 18)          48 mod 18 = 12
    gcd(18, 12)        18 mod 12 = 6
      gcd(12, 6)       12 mod 6 = 0
        gcd(6, 0) = 6  o caso base
```

A resposta 6 volta pelas cinco chamadas, e $18/48 = 3/8$.

### Duas chamadas

`pancake_tower.c` resolve a torre de Hanói. Para levar $n$ panquecas de A para C: leve as $n - 1$ menores para B,
leve a maior para C, e leve as $n - 1$ menores de B para C, em cima dela. Com 2 panquecas:

```mermaid
flowchart TD
    p2["move_pile(2, A, C)"] --> left["move_pile(1, A, B)<br/>panqueca 1: A para B"]
    p2 --> middle["panqueca 2: A para C"]
    p2 --> right["move_pile(1, B, C)<br/>panqueca 1: B para C"]
```

### Custo

Quando $a \ge b$, cada dois passos do algoritmo de Euclides ao menos dividem $a$ pela metade, então ele faz
$O(\log \min(a, b))$ chamadas. A pilha de $n$ panquecas move duas vezes a de $n - 1$:

```math
T(n) = 2\,T(n-1) + 1, \quad T(0) = 0 \quad\Rightarrow\quad T(n) = 2^n - 1 .
```

Cada panqueca a mais dobra o trabalho: 10 panquecas custam 1023 movimentos, e 30 custariam mais de um bilhão. As
chamadas abertas ao mesmo tempo são no máximo $n + 1$, então a pilha de chamadas fica pequena.

### No código

`greatest_common_divisor()` é a fórmula acima em três linhas. `print_calls()` tem a mesma recursão e um parâmetro
a mais, `depth`, que diz o quanto imprimir para a direita.

## Registros

Um registro junta valores que descrevem uma coisa, e cada valor tem um nome e um tipo próprios. Em C, `struct`
declara o tipo, e então dá para criar variáveis desse tipo:

```c
struct date {
    long day, month, year;
};

struct date opened = {28, 2, 2024};
opened.day = 29;
```

Registros podem ser atribuídos, passados e devolvidos inteiros, mas não comparados com `==`: compare os campos.

### Cópias e endereços

Um registro segue a mesma regra de um número: um argumento é uma cópia dele, com todos os campos e os vetores que
há dentro.

| Função de `recipe_scaling.c` | Recebe | Efeito na receita de quem chamou |
|---|---|---|
| `struct recipe scaled(struct recipe recipe, long servings)` | uma cópia | nenhum; a cópia mudada é devolvida |
| `void scale(struct recipe *recipe, long servings)` | o endereço | ela muda |
| `void print_recipe(const char *title, const struct recipe *recipe)` | o endereço | nenhum, e o compilador confere |

Com um ponteiro, `recipe->servings` abrevia `(*recipe).servings`. Um ponteiro também evita a cópia, o que importa
quando o registro é grande.

### Na memória

Os campos ficam na ordem da declaração, e o compilador pode deixar buracos para que cada um comece num endereço
que sirva para o seu tipo. Uma `struct item` do inventário ocupa 64 bytes com o GCC num Linux de 64 bits:

| Campo | Tipo | Começa em | Bytes |
|---|---|---|---|
| `code` | `int` | 0 | 4 |
| `name` | `char[31]` | 4 | 31, e um buraco de 1 |
| `quantity` | `int` | 36 | 4 |
| `minimum` | `int` | 40 | 4, e um buraco de 4 |
| `price` | `long` | 48 | 8 |
| `place.shelf` | `char` | 56 | 1, e um buraco de 3 |
| `place.slot` | `int` | 60 | 4 |

Os tamanhos podem ser outros em outro sistema, então um programa usa `sizeof` e nunca um número.

## Vetores de registros e registros aninhados

Um vetor de registros é uma tabela: cada elemento é uma linha, e cada campo uma coluna. `bands[2].genre` é o
gênero da terceira banda. Um campo também pode ser um registro, e então os nomes se seguem de fora para dentro.

### Exemplo resolvido

`library_fines.c` guarda os empréstimos num vetor de registros que têm registros dentro:

```mermaid
flowchart LR
    loan["struct loan<br/>reader<br/>book<br/>due<br/>returned"]
    book["struct book<br/>title<br/>price"]
    due["struct date<br/>day, month, year"]
    returned["struct date<br/>day, month, year"]
    loan -->|"loan.book"| book
    loan -->|"loan.due"| due
    loan -->|"loan.returned"| returned
```

No empréstimo do Barnacle Bob, `loans[0].due` é 27 de fevereiro de 2024 e `loans[0].returned` é 1º de março de
2024. Para subtraí-las, `day_number()` transforma cada data no número de dias desde o começo do ano 1. Depois de
$p$ anos inteiros, isso é

$$
365p + \lfloor p/4 \rfloor - \lfloor p/100 \rfloor + \lfloor p/400 \rfloor ,
$$

já que a cada quatro anos um tem um dia a mais, menos as centenas que não são múltiplas de 400. Aqui $p = 2023$
para as duas datas, então só os dias de 2024 diferem. 27 de fevereiro é o dia $31 + 27 = 58$, e 1º de março é o
dia $31 + 29 + 1 = 61$, então o livro está 3 dias atrasado e a multa é de $3 \cdot 2 = 6$ moedas.

### Custo

Achar um registro por um dos seus campos é percorrer o vetor: $\Theta(n)$ quando ele não está lá. Remover o
registro da posição $i$ de um vetor que mantém a ordem move os $n - i - 1$ que vêm depois. O texto sobre
[ordenação e busca](sorting-and-searching.pt-BR.md) mostra como uma ordem, ou uma tabela hash, deixa a busca mais
rápida.

### No código

`remove_item()`, em `inventory.c`, fecha o buraco copiando registros inteiros uma posição para trás.
`sort_items()` também move registros inteiros, e a função que compara dois deles, `goes_before()`, decide a ordem.

## Erros comuns

- **Esquecer o `&`.** `scanf("%ld", value)` usa o valor como se fosse um endereço. O GCC avisa com `-Wall`.
- **Esperar que uma cópia mude o original.** Uma função que recebe `struct recipe recipe` e não devolve nada não
  muda nada. `recipe_scaling.c` imprime a receita depois de cada chamada para mostrar isso.
- **Devolver o endereço de uma variável local.** A variável some quando a função retorna. Devolva o valor, ou
  escreva por um ponteiro que quem chamou deu.
- **Uma recursão que não chega mais perto do caso base.** `gcd(a, b)` chamando `gcd(a, b)` enche a pilha, e o
  programa para com uma falha de segmentação.
- **Comparar textos com `==`.** Isso compara dois endereços. Compare os caracteres, como fazem `same_text()` e
  `strcmp()`.
- **Guardar um ponteiro para um elemento que muda de lugar.** Depois de `remove_item()` ou `sort_items()`, o mesmo
  endereço guarda outro item. Ache-o de novo pelo código.

## Teste-se

1. O que `swap_two_values.c` imprime se `swap_values()` for chamada com `&left` duas vezes? Por que nada se perde?
2. Quantas chamadas `greatest_common_divisor(21, 13)` faz? E `(1000, 10)`? Confira com `reduce_fraction.c`.
3. Em `library_fines.c`, por que `fine()` recebe `const struct loan *` e não `struct loan`? O que mudaria no
   resultado dela?
4. Reordene os campos de `struct item` para que ela tenha menos buracos, e imprima `sizeof(struct item)` antes e
   depois. Até que tamanho ela chega?
5. Ponha um gênero seu em `tests/c-exercises/structs/favourite_bands.c.in`, preveja a saída, e rode `make test`
   para comparar.

## Referências

- FORBELLONE, A. L. V.; EBERSPÄCHER, H. F. Lógica de programação: a construção de algoritmos e estruturas de
  dados. 3. ed. Pearson Prentice Hall, 2005. A construção de algoritmos e de estruturas de dados, antes de
  qualquer linguagem.
- MANZANO, J. A. N. G.; OLIVEIRA, J. F. de. Algoritmos: lógica para desenvolvimento de programação de
  computadores. 22. ed. Érica, 2009. Programação estruturada com sub-rotinas.
- LOPES, A.; GARCIA, G. Introdução à programação: 500 algoritmos resolvidos. Campus, 2002. Exercícios resolvidos
  para praticar.

O ISBN de cada livro está nas [referências da área](../../docs/references/algorithms-and-data-structures.md).
