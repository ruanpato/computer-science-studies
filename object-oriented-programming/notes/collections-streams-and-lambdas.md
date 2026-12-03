**English** · [Português](collections-streams-and-lambdas.pt-BR.md)

# Collections, streams and lambdas

A report is a question about many objects at once: how much did each product sell, which sales were the largest, what
did nobody buy. Answering one takes three choices. Where do the objects and the partial results stay, how are the
conditions and the orders handed over, and who goes through the objects? In Java the answers are a *collection*, a
*lambda* or a *method reference*, and a loop or a *stream*. This note explains the three with the sales of a store.

**Before reading:** classes, interfaces and `ArrayList`, as in
[Classes, inheritance and polymorphism](classes-inheritance-and-polymorphism.md).
**In this repository:** the [store system](../store-system/README.md#reports), whose sales menu has six reports, one
of them written as a loop and as a stream.

The examples use these four sales:

| | Day | Kind | Product | Units | Total |
|---|---|---|---|---|---|
| $s_1$ | Friday | Drink | Corote | 10 | 15 |
| $s_2$ | Friday | Snack | Pastel | 3 | 4 |
| $s_3$ | Saturday | Drink | Corote | 2 | 3 |
| $s_4$ | Saturday | Drink | Whisky | 1 | 300.5 |

## Choosing a collection

A collection is chosen by the question it will be asked, not by what is in it. The same names of products can be in a
list, in a set or in a map:

| Collection | Keeps | The question it answers | Example |
|---|---|---|---|
| `List` | elements in positions, repeated or not | what is next? what is in position $i$? | the sales, in the order they were made |
| `Set` | each element once | is it there? | the names that were sold |
| `Map` | a value for each key | what goes with this key? | what each product has sold so far |

Each of them is an interface, with several classes behind it. They differ in the order of the elements and in how much
a question costs:

| Class | Order when it is read | Find an element or a key among $n$ | Needs from the elements |
|---|---|---|---|
| `ArrayList` | by position | compares one by one, $O(n)$ | `equals` |
| `HashSet`, `HashMap` | none that can be counted on | one place to look, $O(1)$ expected | `equals` and `hashCode` that agree |
| `LinkedHashSet`, `LinkedHashMap` | the order in which they came in | the same | the same |
| `TreeSet`, `TreeMap` | sorted | goes down a balanced tree, $O(\log n)$ | an order: `compareTo`, or a `Comparator` |

### Worked example: what nobody bought

The store has $p$ products and $n$ sales, and wants the products without a sale. With the names of the sales in a
list, each product is compared with the sales until one of them is equal. A product that nobody bought is compared
with all:

```math
\text{list: up to } p \cdot n \text{ comparisons} \qquad \text{set: } n \text{ insertions} + p \text{ questions}
```

For 500 products and 10,000 sales that is up to 5,000,000 comparisons against 10,500 steps. The set also says what
matters: `Corote` is in $s_1$ and in $s_3$, and in the set it is once, because the second sale does not make it more
sold.

### In the code

`SalesReport` uses each kind for one reason. The sales are a `List`, because their order is when they were made. The
names that were sold are a `Set`. The totals per product go through a hashed `Map`, which is asked once for each sale
and whose order does not matter, since the rows are sorted by money afterwards. The totals per day are in a `TreeMap`,
because the order of its keys, the calendar, is the order of the report.

## Behaviour as a value

A report needs to be told what to keep and in which order. Before Java 8 that was a class with one method. A lambda is
the same thing without the class: the parameters, an arrow and what to do.

```java
Predicate<Product> inStock = product -> product.stock() > 0;
```

The type is an interface with a single abstract method, a *functional interface*. `Predicate` has `test`, which gets
an object and answers yes or no, and the body of the lambda becomes that method. The compiler takes the type of
`product` from the interface. The ones that the reports use:

| Interface | Its method | In the reports |
|---|---|---|
| `Predicate<T>` | `T` → `boolean` | which products stay: `product -> product.stock() > 0` |
| `Function<T, R>` | `T` → `R` | what to take from a sale: `Sale::kind` |
| `BinaryOperator<T>` | two `T` → one `T` | how to add two totals: `Totals::plus` |
| `Supplier<T>` | nothing → `T` | which map to create: `TreeMap::new` |
| `Comparator<T>` | two `T` → negative, zero or positive | the order of the rows |

When the lambda would only call a method that exists, a *method reference* names it:

| Form | Example | The same as |
|---|---|---|
| a method of the object that arrives | `Sale::kind` | `sale -> sale.kind()` |
| the same, with an argument | `Totals::plus` | `(a, b) -> a.plus(b)` |
| a static method | `Totals::of` | `sale -> Totals.of(sale)` |
| a method of a certain object | `sold::contains` | `name -> sold.contains(name)` |
| a constructor | `ProductTotal::new` | `sale -> new ProductTotal(sale)` |

### Worked example: an order in three calls

The products with the most money in stock come first, and products with the same money follow their names:

```java
Comparator.comparing(SalesReport::moneyInStock).reversed().thenComparing(Product::name)
```

1. `comparing` turns "take the money in stock" into an order by that money, the smallest first.
2. `reversed` turns it round: the largest first.
3. `thenComparing` is asked only when the answer so far is a tie, and goes by name, from A to Z.

The order of the calls matters. With `reversed` at the end, it would turn the names round as well.

### What a lambda can see

A lambda may use the variables of the method around it as long as they are never assigned again. The set of the sold
names is used like that in `product -> !sold.contains(product.name())`. This does not compile:

```java
long units = 0;
sales.forEach(sale -> units += sale.quantity());
```

`javac` says that "local variables referenced from a lambda expression must be final or effectively final". The lambda
may run later, or in another thread, when the method and its variables are gone, so it gets a copy of the value. A sum
is the job of a reduction, in [Adding up and grouping](#adding-up-and-grouping).

## Streams

A stream is a sequence of elements on its way through some operations. It keeps nothing: the elements come from a
collection, and the result goes into another one. A pipeline has three parts:

```mermaid
flowchart LR
    A[("list of<br/>products")] -->|source| B["filter<br/>in stock"]
    B --> C["filter<br/>not sold"]
    C --> D["sorted<br/>by money"]
    D -->|terminal operation| E[("new list")]
```

```java
products.stream()
        .filter(product -> product.stock() > 0)
        .filter(product -> !sold.contains(product.name()))
        .sorted(MOST_MONEY_IN_STOCK_FIRST)
        .collect(Collectors.toList());
```

| Operation | What it does | Kind |
|---|---|---|
| `filter` | lets through the elements that pass a condition | intermediate |
| `map` | puts in the place of each element what a function makes of it | intermediate |
| `sorted` | puts them in order | intermediate, and needs all of them first |
| `limit` | lets the first ones through and ends the rest | intermediate |
| `collect`, `reduce`, `forEach`, `count` | start everything and give the result | terminal |

### How it works

The intermediate operations do nothing when they are called. They keep what to do for later, and the terminal
operation pulls the elements through, **one element through all the steps**, and not one step over all the elements.

### Worked example: who is looked at

With the names `Corote`, `Whisky`, `Ovo` and `Corote`, and a message in each step:

```java
names.stream()
        .filter(name -> name.length() == 6)
        .map(name -> name.toUpperCase())
        .limit(2)
        .collect(Collectors.toList());
```

| Element | `filter` | `map` | `limit(2)` |
|---|---|---|---|
| `Corote` | passes | `COROTE` | first |
| `Whisky` | passes | `WHISKY` | second, and that is enough |
| `Ovo` | never asked | | |
| `Corote` | never asked | | |

Now put `sorted()` before the `limit`. All four names go through the filter, because the smallest could be the last.
That is what the largest sales of the store do: they sort $n$ sales to show $k$.

### Cost

A pipeline of `filter` and `map` is one pass, $O(n)$, however many steps it has. `sorted` takes $O(n \log n)$
comparisons and the memory for all the elements. The largest $k$ could be had in $O(n \log k)$ with a heap of $k$
sales; for the sales of a store the difference is not worth the lines.

## Adding up and grouping

A *reduction* turns many elements into one. It takes a start and a way to join two partial results:

```math
((e \oplus t_1) \oplus t_2) \oplus t_3 \oplus \dots \oplus t_n
```

In the store, $t_i$ is the `Totals` of a sale, $\oplus$ is `Totals::plus` and $e$ is `Totals.NONE`:

```java
Collectors.reducing(Totals.NONE, Totals::of, Totals::plus)
```

For the result not to depend on how the sales are cut into pieces, two rules have to hold:

```math
e \oplus t = t \qquad\qquad (a \oplus b) \oplus c = a \oplus (b \oplus c)
```

The first says that the start adds nothing. The second, that the operation is *associative*: joining the left pair or
the right pair first is the same. Sums of money in decimal, sums of whole numbers, maxima and joined texts are
associative. Subtraction is not, nor the mean of two means, nor the sum of two `double`, which rounds at each step.

### Worked example: totals per day

`groupingBy` asks each element for its key and reduces each group by itself:

```java
sales.stream()
        .collect(Collectors.groupingBy(
                sale -> sale.when().toLocalDate(), TreeMap::new, Totals.ofSales()));
```

The three arguments are the key, the map to create and what to do with each group. With the four sales:

| After | Friday | Saturday |
|---|---|---|
| $s_1$ | 1 sale, 10 units, 15 | |
| $s_2$ | 2 sales, 13 units, 19 | |
| $s_3$ | 2 sales, 13 units, 19 | 1 sale, 2 units, 3 |
| $s_4$ | 2 sales, 13 units, 19 | 2 sales, 3 units, 303.5 |

A check that costs nothing: the days add up to 4 sales, 16 units and 322.5, and so do the kinds and the products. The
tests of the store do it with drawn sales.

### When each key keeps one value

`toMap` is the shorter way when the groups are not needed, only what they add up to. Its arguments are the key, the
value of the first element with that key, and how to join one more:

```java
Collectors.toMap(Sale::product, ProductTotal::new, ProductTotal::plus)
```

Without the third one, a second `Corote` is an error: `toMap` throws an `IllegalStateException` about the duplicate
key.

### Money

A stream has `sum()` for `double`, and it is tempting. But 0.1 has no exact form in binary, and 0.1 and 0.2 in a
`DoubleStream` add up to `0.30000000000000004`. The documentation allows `sum()` to make up for part of the error, and
that can hide it: on the Java 25 of this repository, ten times 0.1 gives `1.0` with `sum()` and `0.9999999999999999`
with `reduce(0.0, Double::sum)`, so a test with the wrong example passes. Money is added in decimal, with a reduction:

```java
sales.stream().map(Sale::total).reduce(Money.ZERO, Money::plus)
```

## Loop or stream

Both forms of the totals per product are in `SalesReport`, and the
[README](../store-system/README.md#the-same-report-twice) has them next to each other. A loop says *how*: take the
next one, look in the map, put it back. A stream says *what*: the totals by product, sorted. Some signs of which one
to write:

| Write a stream when | Write a loop when |
|---|---|
| the steps have names: filter, take, group, sort | a step needs the element before, or the position |
| the result is a new collection or a single value | it changes several things at once |
| the reader wants the result more than the steps | a step can fail with a checked exception, such as `IOException` |
| it may have to run in parallel | it has to stop in the middle for a reason of its own |

A stream is not quicker by itself: it does the same work, with some calls around it. In the store the stream came out
a little ahead, probably because that loop asks the map twice for each sale.

## Parallel streams

`parallelStream()` in the place of `stream()` cuts the source into pieces, gives the pieces to several threads and
joins the results:

```mermaid
flowchart TB
    S["s1 s2 s3 s4"] --> L["s1 s2"]
    S --> R["s3 s4"]
    L --> LT["Corote 15<br/>Pastel 4"]
    R --> RT["Corote 3<br/>Whisky 300.5"]
    LT --> J["Corote 18, Pastel 4, Whisky 300.5"]
    RT --> J
```

The result is the same as without the pieces if the two rules of the reduction hold, and that is the reason for them.
The pieces are joined in the order of the list, so the kind of a product is still the one of its first sale.

### Worked example: two rules broken

With the numbers 10, 20, 30 and 40, each in a piece of its own:

| Reduction | In sequence | In four pieces | What is wrong |
|---|---|---|---|
| `reduce(0, (a, b) -> a - b)` | $0 - 10 - 20 - 30 - 40 = -100$ | $(-10 - (-20)) - (-30 - (-40)) = 0$ | subtraction is not associative |
| `reduce(5, Integer::sum)` | $5 + 100 = 105$ | $4 \cdot 5 + 100 = 120$ | 5 is not neutral, and each piece starts with it |

Neither gives an error. How many pieces there are depends on the machine, so the wrong result can change from one to
another.

### Cost

With $p$ processors, the time is roughly

```math
T_p(n) \approx T_{\text{split}} + \frac{T_1(n)}{p} + T_{\text{join}}
```

Handing out the pieces and joining them costs something even for few elements. There it is nearly all of the time, and
the parallel stream loses. With many elements the middle term rules, and it wins, though seldom by a factor of $p$:
the threads share the memory, and here each piece has its own map to join to the others. In the store, with 500
products, the parallel stream took several times as long as the plain one for a hundred sales, still lost with ten
thousand, and won with a million. The [README](../store-system/README.md#when-a-parallel-stream-pays) has the numbers
and the machine.

So: measure first, with the sizes that the program will have.

## Common mistakes

- **Counting on the order of a `HashMap`.** It may look stable until a key comes in. For an order, use a `TreeMap` or
  a `LinkedHashMap`, or sort.
- **An object in a `HashSet` with `equals` and no `hashCode`.** Two equal objects go to different places, and the set
  has both.
- **Filling a list from `forEach`.** `stream.forEach(list::add)` works in sequence. In parallel, two threads write to
  the same position: with 100,000 numbers, the `ArrayList` ended with fewer elements in most of 50 runs here, and in
  some with an exception. `collect` gives each piece a list of its own.
- **Changing the source while the stream reads it.** The operations have to leave the source alone.
- **Using a stream twice.** The second terminal operation throws an `IllegalStateException`. Keep the collection, and
  ask it for another stream.
- **Forgetting the terminal operation.** The pipeline does nothing, without a message.
- **`reversed()` in the wrong place.** It turns round everything before it in the chain.
- **Sorting to find one.** `min` and `max` go through the elements once.

## Check yourself

1. Which collection would you use for the customers who bought today, without repeating anyone, in the order in which
   they first came in?
2. The four sales go through `sorted` by total, the largest first, and `limit(2)`. Which sales come out, and how many
   had to be looked at?
3. Write the total of each kind with the four sales, and check that they add up to 322.5.
4. Is "the larger of the two totals" associative? What would be its neutral start, if totals are never negative?
5. Why can the mean of the sales not be a `reduce` with `(a, b) -> (a + b) / 2`? Try it with 10, 20 and 60. What do
   you have to carry along to get it right in pieces?
6. In `SalesReport.byProduct`, swap the merge function for `(a, b) -> b.plus(a)`. Which tests fail, and why does the
   money stay right?
7. Run `ReportTimes` on your machine. At which of the three sizes does the parallel stream start to win?

## References

Where each entry was checked is in the
[object-oriented programming references](../../docs/references/object-oriented-programming.md).

- ORACLE. Java SE 25 & JDK 25 API Specification: the package `java.util.stream`, whose introduction explains
  pipelines, laziness, non-interference, associativity and parallel streams; `Stream`, `Collectors` and
  `DoubleStream`, for each operation; `LinkedHashMap`, `TreeMap` and `Comparator`.
- ORACLE. The Java Language Specification, Java SE 25: section 9.8, functional interfaces; 15.13, method references;
  15.27, lambda expressions.
