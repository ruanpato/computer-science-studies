[English](collections-streams-and-lambdas.md) · **Português**

# Coleções, streams e lambdas

Um relatório é uma pergunta sobre muitos objetos de uma vez: quanto cada produto vendeu, quais foram as maiores
vendas, o que ninguém comprou. Responder a uma pede três escolhas. Onde ficam os objetos e os resultados parciais,
como se entregam as condições e as ordens, e quem percorre os objetos? Em Java as respostas são uma *coleção*, um
*lambda* ou uma *referência a método*, e um laço ou um *stream*. Este texto explica as três com as vendas de uma loja.

**Antes de ler:** classes, interfaces e `ArrayList`, como em
[Classes, herança e polimorfismo](classes-inheritance-and-polymorphism.pt-BR.md).
**Neste repositório:** o [sistema de loja](../store-system/README.pt-BR.md#relatórios), cujo menu de vendas tem seis
relatórios, um deles escrito como laço e como stream.

Os exemplos usam estas quatro vendas:

| | Dia | Tipo | Produto | Unidades | Total |
|---|---|---|---|---|---|
| $s_1$ | sexta | Drink | Corote | 10 | 15 |
| $s_2$ | sexta | Snack | Pastel | 3 | 4 |
| $s_3$ | sábado | Drink | Corote | 2 | 3 |
| $s_4$ | sábado | Drink | Whisky | 1 | 300.5 |

## Escolher uma coleção

Uma coleção se escolhe pela pergunta que vão fazer a ela, e não pelo que está dentro. Os mesmos nomes de produtos
podem estar numa lista, num conjunto ou num mapa:

| Coleção | Guarda | A pergunta a que responde | Exemplo |
|---|---|---|---|
| `List` | elementos em posições, repetidos ou não | qual é o próximo? o que está na posição $i$? | as vendas, na ordem em que foram feitas |
| `Set` | cada elemento uma vez | está aí? | os nomes que foram vendidos |
| `Map` | um valor para cada chave | o que vai com esta chave? | quanto cada produto já vendeu |

Cada uma é uma interface, com várias classes por trás. Elas diferem na ordem dos elementos e em quanto custa uma
pergunta:

| Classe | Ordem ao ser lida | Achar um elemento ou uma chave entre $n$ | Precisa dos elementos |
|---|---|---|---|
| `ArrayList` | a das posições | compara um por um, $O(n)$ | `equals` |
| `HashSet`, `HashMap` | nenhuma com que se possa contar | um lugar só para olhar, $O(1)$ esperado | `equals` e `hashCode` que concordem |
| `LinkedHashSet`, `LinkedHashMap` | a ordem em que entraram | o mesmo | o mesmo |
| `TreeSet`, `TreeMap` | ordenada | desce uma árvore balanceada, $O(\log n)$ | uma ordem: `compareTo`, ou um `Comparator` |

### Exemplo resolvido: o que ninguém comprou

A loja tem $p$ produtos e $n$ vendas, e quer os produtos sem venda. Com os nomes das vendas numa lista, cada produto é
comparado com as vendas até que uma seja igual. Um produto que ninguém comprou é comparado com todas:

```math
\text{lista: até } p \cdot n \text{ comparações} \qquad \text{conjunto: } n \text{ inserções} + p \text{ perguntas}
```

Para 500 produtos e 10.000 vendas são até 5.000.000 de comparações contra 10.500 passos. O conjunto também diz o que
importa: `Corote` está em $s_1$ e em $s_3$, e no conjunto está uma vez, porque a segunda venda não o deixa mais
vendido.

### No código

`SalesReport` usa cada tipo por uma razão. As vendas são uma `List`, porque a ordem delas é quando foram feitas. Os
nomes vendidos são um `Set`. Os totais por produto passam por um `Map` com hash, consultado uma vez por venda e cuja
ordem não importa, já que as linhas são ordenadas pelo dinheiro depois. Os totais por dia ficam num `TreeMap`, porque
a ordem das suas chaves, o calendário, é a ordem do relatório.

## Comportamento como valor

Um relatório precisa que lhe digam o que manter e em que ordem. Antes do Java 8 isso era uma classe com um método. Um
lambda é a mesma coisa sem a classe: os parâmetros, uma seta e o que fazer.

```java
Predicate<Product> inStock = product -> product.stock() > 0;
```

O tipo é uma interface com um único método abstrato, uma *interface funcional*. `Predicate` tem `test`, que recebe um
objeto e responde sim ou não, e o corpo do lambda vira esse método. O compilador tira o tipo de `product` da
interface. As que os relatórios usam:

| Interface | O seu método | Nos relatórios |
|---|---|---|
| `Predicate<T>` | `T` → `boolean` | que produtos ficam: `product -> product.stock() > 0` |
| `Function<T, R>` | `T` → `R` | o que tirar de uma venda: `Sale::kind` |
| `BinaryOperator<T>` | dois `T` → um `T` | como somar dois totais: `Totals::plus` |
| `Supplier<T>` | nada → `T` | que mapa criar: `TreeMap::new` |
| `Comparator<T>` | dois `T` → negativo, zero ou positivo | a ordem das linhas |

Quando o lambda só chamaria um método que já existe, uma *referência a método* diz o nome dele:

| Forma | Exemplo | O mesmo que |
|---|---|---|
| um método do objeto que chega | `Sale::kind` | `sale -> sale.kind()` |
| o mesmo, com um argumento | `Totals::plus` | `(a, b) -> a.plus(b)` |
| um método estático | `Totals::of` | `sale -> Totals.of(sale)` |
| um método de um certo objeto | `sold::contains` | `name -> sold.contains(name)` |
| um construtor | `ProductTotal::new` | `sale -> new ProductTotal(sale)` |

### Exemplo resolvido: uma ordem em três chamadas

Os produtos com mais dinheiro em estoque vêm primeiro, e produtos com o mesmo dinheiro seguem os seus nomes:

```java
Comparator.comparing(SalesReport::moneyInStock).reversed().thenComparing(Product::name)
```

1. `comparing` transforma "pegue o dinheiro em estoque" numa ordem por esse dinheiro, o menor primeiro.
2. `reversed` a inverte: o maior primeiro.
3. `thenComparing` só é consultado quando a resposta até ali é um empate, e vai pelo nome, de A a Z.

A ordem das chamadas importa. Com `reversed` no fim, ele inverteria os nomes também.

### O que um lambda enxerga

Um lambda pode usar as variáveis do método em volta desde que elas nunca recebam outro valor. O conjunto dos nomes
vendidos é usado assim em `product -> !sold.contains(product.name())`. Isto não compila:

```java
long units = 0;
sales.forEach(sale -> units += sale.quantity());
```

O `javac` diz que "local variables referenced from a lambda expression must be final or effectively final": só entram
variáveis que nunca mudam. O lambda pode rodar mais tarde, ou em outra thread, quando o método e as suas variáveis já
se foram, então ele recebe uma cópia do valor. Somar é o trabalho de uma redução, em
[Somar e agrupar](#somar-e-agrupar).

## Streams

Um stream é uma sequência de elementos a caminho por algumas operações. Ele não guarda nada: os elementos vêm de uma
coleção, e o resultado vai para outra. Uma cadeia tem três partes:

```mermaid
flowchart LR
    A[("lista de<br/>produtos")] -->|fonte| B["filter<br/>em estoque"]
    B --> C["filter<br/>não vendido"]
    C --> D["sorted<br/>por dinheiro"]
    D -->|operação terminal| E[("lista nova")]
```

```java
products.stream()
        .filter(product -> product.stock() > 0)
        .filter(product -> !sold.contains(product.name()))
        .sorted(MOST_MONEY_IN_STOCK_FIRST)
        .collect(Collectors.toList());
```

| Operação | O que faz | Tipo |
|---|---|---|
| `filter` | deixa passar os elementos que cumprem uma condição | intermediária |
| `map` | põe no lugar de cada elemento o que uma função faz dele | intermediária |
| `sorted` | os põe em ordem | intermediária, e precisa de todos antes |
| `limit` | deixa passar os primeiros e encerra o resto | intermediária |
| `collect`, `reduce`, `forEach`, `count` | começam tudo e dão o resultado | terminal |

### Como funciona

As operações intermediárias não fazem nada quando são chamadas. Elas guardam o que fazer para depois, e a operação
terminal puxa os elementos, **um elemento por todos os passos**, e não um passo por todos os elementos.

### Exemplo resolvido: quem é olhado

Com os nomes `Corote`, `Whisky`, `Ovo` e `Corote`, e uma mensagem em cada passo:

```java
names.stream()
        .filter(name -> name.length() == 6)
        .map(name -> name.toUpperCase())
        .limit(2)
        .collect(Collectors.toList());
```

| Elemento | `filter` | `map` | `limit(2)` |
|---|---|---|---|
| `Corote` | passa | `COROTE` | primeiro |
| `Whisky` | passa | `WHISKY` | segundo, e basta |
| `Ovo` | nunca perguntado | | |
| `Corote` | nunca perguntado | | |

Agora ponha `sorted()` antes do `limit`. Os quatro nomes passam pelo filtro, porque o menor poderia ser o último. É o
que fazem as maiores vendas da loja: ordenam $n$ vendas para mostrar $k$.

### Custo

Uma cadeia de `filter` e `map` é uma passada, $O(n)$, não importa quantos passos tenha. `sorted` faz $O(n \log n)$
comparações e usa a memória de todos os elementos. As $k$ maiores sairiam em $O(n \log k)$ com um heap de $k$ vendas;
para as vendas de uma loja a diferença não compensa as linhas.

## Somar e agrupar

Uma *redução* transforma muitos elementos em um. Ela recebe um começo e um jeito de juntar dois resultados parciais:

```math
((e \oplus t_1) \oplus t_2) \oplus t_3 \oplus \dots \oplus t_n
```

Na loja, $t_i$ é o `Totals` de uma venda, $\oplus$ é `Totals::plus` e $e$ é `Totals.NONE`:

```java
Collectors.reducing(Totals.NONE, Totals::of, Totals::plus)
```

Para o resultado não depender de como as vendas são cortadas em partes, duas regras precisam valer:

```math
e \oplus t = t \qquad\qquad (a \oplus b) \oplus c = a \oplus (b \oplus c)
```

A primeira diz que o começo não acrescenta nada. A segunda, que a operação é *associativa*: juntar primeiro o par da
esquerda ou o da direita dá no mesmo. Somas de dinheiro em decimal, somas de números inteiros, máximos e textos
emendados são associativos. A subtração não é, nem a média de duas médias, nem a soma de dois `double`, que arredonda
a cada passo.

### Exemplo resolvido: totais por dia

`groupingBy` pede a chave de cada elemento e reduz cada grupo por si:

```java
sales.stream()
        .collect(Collectors.groupingBy(
                sale -> sale.when().toLocalDate(), TreeMap::new, Totals.ofSales()));
```

Os três argumentos são a chave, o mapa a criar e o que fazer com cada grupo. Com as quatro vendas:

| Depois de | sexta | sábado |
|---|---|---|
| $s_1$ | 1 venda, 10 unidades, 15 | |
| $s_2$ | 2 vendas, 13 unidades, 19 | |
| $s_3$ | 2 vendas, 13 unidades, 19 | 1 venda, 2 unidades, 3 |
| $s_4$ | 2 vendas, 13 unidades, 19 | 2 vendas, 3 unidades, 303.5 |

Uma conferência que não custa nada: os dias somam 4 vendas, 16 unidades e 322.5, e os tipos e os produtos também. Os
testes da loja fazem isso com vendas sorteadas.

### Quando cada chave guarda um valor só

`toMap` é o caminho mais curto quando não se precisa dos grupos, só do que eles somam. Os seus argumentos são a chave,
o valor do primeiro elemento com aquela chave, e como juntar mais um:

```java
Collectors.toMap(Sale::product, ProductTotal::new, ProductTotal::plus)
```

Sem o terceiro, um segundo `Corote` é um erro: `toMap` lança uma `IllegalStateException` sobre a chave repetida.

### Dinheiro

Um stream tem `sum()` para `double`, e ele é tentador. Mas 0.1 não tem forma exata em binário, e 0.1 e 0.2 num
`DoubleStream` somam `0.30000000000000004`. A documentação permite que `sum()` compense parte do erro, e isso pode
escondê-lo: no Java 25 deste repositório, dez vezes 0.1 dá `1.0` com `sum()` e `0.9999999999999999` com
`reduce(0.0, Double::sum)`, então um teste com o exemplo errado passa. Dinheiro se soma em decimal, com uma redução:

```java
sales.stream().map(Sale::total).reduce(Money.ZERO, Money::plus)
```

## Laço ou stream

As duas formas dos totais por produto estão em `SalesReport`, e o
[README](../store-system/README.pt-BR.md#o-mesmo-relatório-duas-vezes) as mostra lado a lado. Um laço diz *como*:
pegue a próxima, olhe no mapa, devolva. Um stream diz *o quê*: os totais por produto, ordenados. Alguns sinais de qual
escrever:

| Escreva um stream quando | Escreva um laço quando |
|---|---|
| os passos têm nome: filtrar, pegar, agrupar, ordenar | um passo precisa do elemento anterior, ou da posição |
| o resultado é uma coleção nova ou um valor só | ele muda várias coisas de uma vez |
| quem lê quer mais o resultado que os passos | um passo pode falhar com uma exceção verificada, como `IOException` |
| talvez precise rodar em paralelo | ele tem de parar no meio por uma razão sua |

Um stream não é mais rápido por si: ele faz o mesmo trabalho, com algumas chamadas em volta. Na loja o stream saiu um
pouco na frente, provavelmente porque aquele laço consulta o mapa duas vezes por venda.

## Streams paralelos

`parallelStream()` no lugar de `stream()` corta a fonte em partes, dá as partes a várias threads e junta os
resultados:

```mermaid
flowchart TB
    S["s1 s2 s3 s4"] --> L["s1 s2"]
    S --> R["s3 s4"]
    L --> LT["Corote 15<br/>Pastel 4"]
    R --> RT["Corote 3<br/>Whisky 300.5"]
    LT --> J["Corote 18, Pastel 4, Whisky 300.5"]
    RT --> J
```

O resultado é o mesmo que sem as partes se as duas regras da redução valem, e essa é a razão delas. As partes são
juntadas na ordem da lista, então o tipo de um produto continua sendo o da sua primeira venda.

### Exemplo resolvido: duas regras quebradas

Com os números 10, 20, 30 e 40, cada um numa parte só dele:

| Redução | Em sequência | Em quatro partes | O que está errado |
|---|---|---|---|
| `reduce(0, (a, b) -> a - b)` | $0 - 10 - 20 - 30 - 40 = -100$ | $(-10 - (-20)) - (-30 - (-40)) = 0$ | a subtração não é associativa |
| `reduce(5, Integer::sum)` | $5 + 100 = 105$ | $4 \cdot 5 + 100 = 120$ | 5 não é neutro, e cada parte começa com ele |

Nenhuma dá erro. Quantas partes há depende da máquina, então o resultado errado pode mudar de uma para outra.

### Custo

Com $p$ processadores, o tempo é mais ou menos

```math
T_p(n) \approx T_{\text{dividir}} + \frac{T_1(n)}{p} + T_{\text{juntar}}
```

Entregar as partes e juntá-las custa alguma coisa mesmo para poucos elementos. Ali é quase todo o tempo, e o stream
paralelo perde. Com muitos elementos o termo do meio manda, e ele ganha, embora raramente por um fator de $p$: as
threads dividem a memória, e aqui cada parte tem um mapa seu para juntar aos outros. Na loja, com 500 produtos, o
stream paralelo levou várias vezes o tempo do simples com cem vendas, ainda perdeu com dez mil, e ganhou com um
milhão. O [README](../store-system/README.pt-BR.md#quando-um-stream-paralelo-compensa) tem os números e a máquina.

Então: meça primeiro, com os tamanhos que o programa vai ter.

## Erros comuns

- **Contar com a ordem de um `HashMap`.** Ela pode parecer estável até entrar uma chave. Para ter uma ordem, use um
  `TreeMap` ou um `LinkedHashMap`, ou ordene.
- **Um objeto num `HashSet` com `equals` e sem `hashCode`.** Dois objetos iguais vão para lugares diferentes, e o
  conjunto fica com os dois.
- **Encher uma lista com `forEach`.** `stream.forEach(list::add)` funciona em sequência. Em paralelo, duas threads
  escrevem na mesma posição: com 100.000 números, a `ArrayList` terminou com menos elementos na maioria de 50
  execuções aqui, e em algumas com uma exceção. `collect` dá a cada parte uma lista só dela.
- **Mudar a fonte enquanto o stream a lê.** As operações têm de deixar a fonte em paz.
- **Usar um stream duas vezes.** A segunda operação terminal lança uma `IllegalStateException`. Guarde a coleção, e
  peça a ela outro stream.
- **Esquecer a operação terminal.** A cadeia não faz nada, sem mensagem nenhuma.
- **`reversed()` no lugar errado.** Ele inverte tudo o que vem antes dele na cadeia.
- **Ordenar para achar um.** `min` e `max` percorrem os elementos uma vez.

## Teste-se

1. Que coleção você usaria para os clientes que compraram hoje, sem repetir ninguém, na ordem em que entraram pela
   primeira vez?
2. As quatro vendas passam por `sorted` pelo total, a maior primeiro, e por `limit(2)`. Que vendas saem, e quantas
   precisaram ser olhadas?
3. Calcule o total de cada tipo com as quatro vendas, e confira que eles somam 322.5.
4. "O maior dos dois totais" é associativo? Qual seria o seu começo neutro, se os totais nunca são negativos?
5. Por que a média das vendas não pode ser um `reduce` com `(a, b) -> (a + b) / 2`? Tente com 10, 20 e 60. O que é
   preciso levar junto para acertar por partes?
6. Em `SalesReport.byProduct`, troque a função que junta por `(a, b) -> b.plus(a)`. Que testes falham, e por que o
   dinheiro continua certo?
7. Rode `ReportTimes` na sua máquina. Em qual dos três tamanhos o stream paralelo começa a ganhar?

## Referências

Onde cada entrada foi conferida está nas
[referências de programação orientada a objetos](../../docs/references/object-oriented-programming.md).

- ORACLE. Java SE 25 & JDK 25 API Specification: o pacote `java.util.stream`, cuja introdução explica cadeias,
  execução preguiçosa, não interferência, associatividade e streams paralelos; `Stream`, `Collectors` e
  `DoubleStream`, para cada operação; `LinkedHashMap`, `TreeMap` e `Comparator`.
- ORACLE. The Java Language Specification, Java SE 25: seção 9.8, interfaces funcionais; 15.13, referências a métodos;
  15.27, expressões lambda.
