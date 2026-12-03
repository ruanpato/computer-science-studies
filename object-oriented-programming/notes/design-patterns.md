**English** · [Português](design-patterns.pt-BR.md)

# Design patterns

Some problems of design come back in program after program: an algorithm that has to be exchanged while the
program runs, an object that has to warn others it does not know, a place that has to create objects of a class it
should not name. A *design pattern* is a known arrangement of classes for one of these problems, with a name, so
that two people can talk about it in one word. This note explains three of them, Strategy, Observer and Factory
Method, with the store of this area.

**Before reading:** interfaces, abstract classes and dynamic dispatch, as in
[Classes, inheritance and polymorphism](classes-inheritance-and-polymorphism.md).
**In this repository:** the [store system](../store-system/README.md#design-patterns), whose README shows the code
before each pattern and what each one cost.

## What a pattern is, and what it is not

A pattern has four parts: a name, a problem, an arrangement of classes and objects, and its consequences. The
arrangement is not a library to call. Each program writes its own classes, with names from its own subject: the
Strategy of the store is called `PricingPolicy`, because that is what it is for whoever reads the store.

The patterns here are three of the 23 in the book by Gamma, Helm, Johnson and Vlissides, which sorts them by what
they are about:

| Group | What it is about | In this note |
|---|---|---|
| creational | who creates the objects, and of which class | Factory Method |
| structural | how objects are put together into larger ones | Decorator, in passing |
| behavioural | who does what, and who calls whom | Strategy, Observer and, in passing, Template Method |

The three share one move: the part that changes goes behind an interface, and the part that stays calls the
interface. What differs is what changes: how something is computed, who wants to know, or what is created.

A pattern has a price too: more classes, and a call that goes through an interface instead of straight to the code.
It pays when the change it prepares for happens, and it is a burden when that change never comes.

## Strategy

An algorithm goes in an object of its own, behind an interface, and the object that needs it, the *context*, holds
one of them. To change the algorithm, give the context another object.

### How it works

1. Declare an interface with the operation that has several versions.
2. Write one class for each version.
3. The context keeps a reference of the type of the interface and calls the operation through it.
4. Someone outside the context chooses the version and can change it later.

```mermaid
classDiagram
    direction LR
    class Store {
        -PricingPolicy prices
        +changePrices(PricingPolicy prices)
    }
    class PricingPolicy {
        <<interface>>
        +priceFor(Priced item, int quantity) Money
        +ruleFor(Priced item, int quantity) String
    }
    Store o-- "1" PricingPolicy
    PricingPolicy <|.. RegularPrices
    PricingPolicy <|.. PercentOff
    PricingPolicy <|.. NoCoins
```

### Why not inheritance

In the store, the price already changed with the class of the product: a snack is three for the price of two. Why
not write a subclass for the happy hour as well? There are two reasons.

The first is the number of classes. With $k$ kinds of product and $p$ ways to price a day, inheritance needs one
class for each pair, and the strategy one for each kind and one for each way:

```math
\text{subclasses: } k \cdot p \qquad \text{with a strategy: } k + p
```

For three kinds and three policies that is 9 against 6, and a fourth policy adds three classes to the first and one
to the second.

The second reason is time. The class of an object is fixed when `new` runs. The bottles on the shelf at six o'clock
are the same objects that were there at five, and an object cannot become a `HappyHourDrink`. A field can change.

### Worked example: three bottles at happy hour

The Litrão costs 8.9, plus a deposit of 1.5 that the customer gets back with the empty bottle. The policy is
`PercentOff` with 20%:

```java
public Money priceFor(Priced item, int quantity) {
    Money deposit = item.depositFor(quantity);
    return item.priceFor(quantity).minus(deposit).percent(100 - percent).plus(deposit);
}
```

| Step | Who answers | Value |
|---|---|---|
| `item.depositFor(3)` | `ReturnableDrink` | $3 \times 1.5 = 4.5$ |
| `item.priceFor(3)` | `ReturnableDrink` | $3 \times 8.9 + 4.5 = 31.2$ |
| `minus(deposit)` | `Money` | 26.7 |
| `percent(80)` | `Money` | 21.36 |
| `plus(deposit)` | `Money` | 25.86 |

Two choices were made in one sale: the object in `prices` chose the policy, and the class of the product chose the
rule of the kind. Neither looked at the class of the other.

A discount has to be rounded somewhere. Taking 20% off 21.99 gives 17.592, and the cent is the smallest coin: the
policy rounds once, on the total, and `Money.percent` says how, to the nearest cent with half a cent going up.
Rounding each unit before multiplying would give another total for 100 bottles: 1759 instead of 1759.2.

### Cost

A call goes through one more object. Whoever chooses has to know that the versions exist, so the list of them lives
somewhere, in the store in `ProductsMenu`. In Java, when the interface has a single method, a lambda can stand for a
whole class; `PricingPolicy` has three methods, because a policy also has to say its name and its rule.

### In the code

`Store.changePrices` exchanges the policy, `Product.sell(int, PricingPolicy)` uses it, and
[PricingPolicyTest.java](../store-system/tests/PricingPolicyTest.java) tests each one alone, with products made for
the test.

## Observer

An object whose state changes, the *subject*, keeps a list of objects that want to know, the *observers*, and calls
the same method on each of them after a change. The subject knows the interface and nothing else.

### How it works

```text
add(observer):      put observer at the end of the list
remove(observer):   take observer out of the list

when the state changes:
    change the state
    for each observer in a copy of the list:
        call observer.stockChanged(what changed)
        if it failed: report the failure and go on
```

The order matters. The state changes first, so an observer that looks at it sees the new one; and the loop goes over
a copy, for the reason in the worked example.

### Worked example: the last coxinhas

Twelve `Coxinha de Ontem` in stock, a limit of 5, and two observers: the log and the alert. Someone buys 8 and then
4:

```mermaid
sequenceDiagram
    participant S as Store.sell
    participant P as Product
    participant L as StockLog
    participant A as LowStockAlert
    S->>P: sell(8, prices)
    Note over P: stock: 12 → 4
    P->>L: stockChanged(12 → 4)
    Note over L: keeps it
    P->>A: stockChanged(12 → 4)
    Note over A: 12 > 5 and 4 ≤ 5:<br>"Low stock: 4"
    P-->>S: total
    Note over S: records the sale
    S->>P: sell(4, prices)
    Note over P: stock: 4 → 0
    P->>L: stockChanged(4 → 0)
    P->>A: stockChanged(4 → 0)
    Note over A: 0: "Sold out"
    P-->>S: total
```

The alert gets the stock before and after, and not only after. With the new value alone, it could not tell a product
that has just crossed the limit from one that has been below it for a week, and it would warn at every sale.

Now let the list be Ana, Bia and Caio, and let Bia remove herself when she is told. A `for` over the `ArrayList`
itself keeps a position and compares it with the size of the list:

| Step | Position | List | What the loop does |
|---|---|---|---|
| tell Ana | 1 | Ana, Bia, Caio | 1 ≠ 3: goes on |
| tell Bia, who leaves | 2 | Ana, Caio | 2 = 2: ends |

Caio was never told, and nothing failed. Had Bia been the first, the position would be 1 and the size 2, so the loop
would go on and the next step would throw a `ConcurrentModificationException`. Java promises that exception only on a
best-effort basis, so a program cannot count on it to find the mistake. With a copy, the loop does not see the change,
and Bia is out from the next one on.

### What an observer must not do

The code of an observer runs in the middle of an operation that belongs to someone else. In the store that operation
is a sale, and the subject protects it:

- an exception of an observer is caught, so the sale is recorded and the others are told. It is not thrown away: it
  goes to the same handler that gets the exceptions nobody catches, which prints it;
- an observer that sells or restocks while a change is being told is refused. Otherwise the change it made would be
  told too, which could lead to another one, without end: with the check taken out, the test that restocks from an
  observer ends in a `StackOverflowError`;
- what it receives, a `StockChange`, has the name of the product and two numbers, and no way to change anything.

### Cost

With $n$ observers, each change costs $n$ calls, made one after the other inside the operation, plus the copy of the
list. The larger cost is in reading: the code that changes the stock no longer says what happens next. And an observer
that is never removed stays alive as long as the subject does, even when nobody else remembers it.

### In the code

[StockObservers.java](../store-system/StockObservers.java) is the list with its protections, `Product.changeStock` is
the only place that tells, and `MainMenu.open` adds the two observers to each store that is opened.

## Factory Method

A method whose job is to create an object is declared where the objects are used, with the type of the interface or of
the base class, and each *creator* fills it in with the class it creates. The code that asks for the object never
writes `new` with a concrete class.

### How it works

In Java an `enum` can give a body to each of its constants, so the store has one creator for each kind of product:

```java
enum ProductFactory {
    DRINK("Drink", 2) {
        @Override
        Product create(String name, ProductData data) {
            return new Drink(
                    name,
                    data.text("Alcohol content"),
                    data.measure("Quantity (In ml)", "volume"),
                    data.stock(),
                    data.price());
        }
    },
    ...
    abstract Product create(String name, ProductData data);
```

Polymorphism cannot help before the object exists: someone has to go from "the user typed 3" or "the file says
Snack" to a class. The factory is the one place that does it. `values()[2]` and `ofKind("Snack")` give the same
creator, and after that nobody asks about the kind again.

### Worked example: one snack, two sources

The kinds need different values, and the values come from two places that could hardly be less alike. `ProductData`
hides the difference. The creator asks, and the source answers:

| `SNACK.create` asks for | `ProductQuestions`, at the console | `ProductFields`, from `product;Snack;Pastel de Vento;30;2.0;air` |
|---|---|---|
| `text("Filling")` | prints `Filling: ` and reads a line | the next value after the shared ones: `air` |
| `stock()` | prints `Quantity in stock: ` and reads a number | the fourth field: 30 |
| `price()` | prints `Price: $` and reads an amount | the fifth field: 2.0 |

The console needs the questions in a sensible order, and the file has its fields in an order of its own. Both work
because the values of the kind alone, such as the filling, are asked for in the order in which they are saved.

The order of the questions comes from the order of the arguments: Java evaluates them from left to right, and the
language specification says so (15.7.4). In C the order of the arguments is not specified, and the same code would
need a variable for each value.

### Cost

One more class for each place the values come from, and an interface between them. With one place that creates
objects and two or three kinds, a `switch` is shorter and as clear. The store had two places, and each kind appeared
in both, in the text of the menu and in an error message.

Other things are also called a factory. A static method that returns an object, such as `Money.of("8.9")`, is one; it
gives a name to the creation, and no subclass changes it. An *Abstract Factory* creates whole families of objects that
go together.

## Two more patterns nearby

- **Template Method.** A method of a base class fixes the steps and leaves some of them to the subclasses.
  `Product.toString` writes the data card and calls `details`, which each kind fills in. It changes a part of an
  algorithm by inheritance, where Strategy changes the whole of it by composition.
- **Decorator.** An object with the same interface as the one it wraps, which adds something to what the inner one
  answers. A `NoCoins` that took another `PricingPolicy` in its constructor and dropped the cents of *its* total would
  be one, and would allow a happy hour without coins.

## Common mistakes

- **A pattern for a change that never comes.** Three classes and an interface for one algorithm that has one version.
  Start with the plain code, and bring the pattern in when the second version arrives.
- **A strategy that asks for the class of what it gets.** A policy with `if (item instanceof Snack)` has taken back
  the rule of the kind. The store gave `Priced` a `depositFor` so that `PercentOff` did not have to ask which products
  have a deposit.
- **Telling before changing.** An observer told before the stock changes reads the old value.
- **Looping over the list of observers itself.** It works until one of them leaves, and then it may skip another one
  without a word.
- **Forgetting to add the observers again.** They belong to an object. When the store is replaced by one read from a
  file, the new one has none.
- **A `switch` left behind.** After the factory, any other place that still tests the kind is a place that a new kind
  will break.

## Check yourself

1. A store has 5 kinds of product and 4 pricing policies. How many classes does inheritance need for every combination,
   and how many does a strategy?
2. What does `PercentOff` with 20% charge for seven `Pastel de Vento` at 2 each, three for the price of two? Check it
   in the products menu, with options 8 and 6.
3. Four observers are in the list, and the third removes itself while it is told. Who is not told, if the loop goes
   over the list itself? And if it is the second that leaves?
4. In the worked example of the alert, someone restocks 3 units after the stock reaches 4, and then 5 are sold. Which
   warnings come up?
5. Write a `LowStockAlert` that does not need the stock before the change. What does it have to remember?
6. Add a kind of product of your own to the store. Which file tells you how many values your kind has, and which test
   fails if you write the wrong number there?

## References

The ISBNs and where each entry was checked are in the
[object-oriented programming references](../../docs/references/object-oriented-programming.md).

- GAMMA, E.; HELM, R.; JOHNSON, R.; VLISSIDES, J. Design patterns: elements of reusable object-oriented software.
  Addison-Wesley, 1995. Chapters 3 to 5 are the catalogue: creational, structural and behavioural patterns, each with
  its problem, structure and consequences.
- WEISFELD, M. A. The object-oriented thought process. 3. ed. Addison-Wesley, 2009. Chapter 15: what patterns are for,
  and the three groups.
- ORACLE. The Java Language Specification, Java SE 25, sections 8.9.1, for the constants of an `enum` with a body, and
  15.7.4, for the order of the arguments.
- ORACLE. Java SE 25 & JDK 25 API Specification: `ConcurrentModificationException` and
  `Thread.UncaughtExceptionHandler`.
