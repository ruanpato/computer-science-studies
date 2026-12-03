**English** · [Português](classes-inheritance-and-polymorphism.pt-BR.md)

# Classes, inheritance and polymorphism

Object-oriented programming groups data with the code that changes it. A class describes a kind of thing,
its objects are the things, and classes can build on one another, so that code written for a general kind
also works for every more specific one. This note follows those ideas through the Java programs of this
area.

**Before reading:** variables, methods, conditionals and loops in Java or in C.
**In this repository:** the works of [object-oriented programming](../README.md): the bank account, the
students and courses, the zoo, the publications, the payroll and the store.

## Classes and objects

A class declares fields, the data each object keeps, and methods, the operations on that data. `new` makes
an object of the class with its own copy of every field, and a method called on an object reads and
changes the fields of that object, which the method names `this`.

### Worked example

`Account` in `exercises/bank-account` has a number, an owner and a balance, and a method that takes money
out:

```java
public boolean withdraw(double amount) {
    if (amount <= this.balance) {
        this.balance -= amount;
        ...
        return true;
    }
    ...
    return false;
}
```

Two accounts made with `new Account()` have two balances. With 100 in the first and 50 in the second,
`first.withdraw(30)` leaves 70 in the first and does not touch the second; `second.withdraw(80)` returns
`false` and leaves 50, because the condition fails.

```mermaid
classDiagram
    class Account {
        int number
        String owner
        double balance
        withdraw(double amount) boolean
    }
```

## Encapsulation

A field declared `private` can be read and changed only by the methods of its own class. Other classes go
through methods, getters and setters or operations with rules, so the class decides which changes are
allowed.

### Worked example

`Material` in `exercises/review` keeps its stock in a private field. Another class cannot write a negative
stock; it calls `takeOut`, which checks the request:

| Call | Stock before | What happens | Stock after |
|---|---|---|---|
| `takeOut(4)` | 10 | prints "Taken out" | 6 |
| `takeOut(9)` | 6 | prints "Not enough in stock!!" and the stock | 6 |
| `takeOut(-1)` | 6 | prints "Invalid quantity requested to take out!!!" | 6 |
| `restock(5)` | 6 | prints the new stock | 11 |

## Composition

An object can keep references to other objects in its fields. The outer object does not copy the inner
ones: it holds the same objects that were handed to it.

### Worked example

The `main` of `exercises/students-and-courses` enrols a student in three courses and then closes the second
course through the student:

```java
student.enrol(new Course(11, "Algoritmos e Programação", 4, true));
student.enrol(new Course(13, "Programação I", 4, false));
student.enrol(new Course(14, "Programação II", 4, false));
student.courses[1].close();
```

```mermaid
classDiagram
    Student o-- "0..4" Course : courses
    class Student {
        int enrolmentNumber
        String name
        Course[] courses
        int courseCount
        enrol(Course d)
        listCourses()
    }
    class Course {
        int code
        String name
        int credits
        boolean completed
        close()
    }
```

`courses[1]` is the very object made for course 13, so after `close()` the list printed by `listCourses`
shows that course as completed. The array has four places, and `courseCount` says how many are in use.

## Inheritance and overriding

A class can extend another one. The subclass has every field and method of its superclass and adds its
own; its constructor calls the constructor of the superclass with `super(...)` before anything else. A
subclass can also override a method, declaring one with the same name and parameters, and then its objects
answer that call with the new code. `@Override` asks the compiler to check that a method of the superclass
is really being replaced.

```mermaid
classDiagram
    Animal <|-- Mammal
    Animal <|-- Fish
    class Animal {
        -String name
        -int length
        -String colour
        -String environment
        -double speed
        -int legs
        +printData()
    }
    class Mammal {
        -String food
        +printData()
    }
    class Fish {
        -String feature
        +printData()
    }
```

In the zoo, `Mammal` passes `"Terra"` as the environment to the constructor of `Animal`, and `Fish` passes
the colour `"Cinzenta"`, the environment `"Mar"` and zero legs; each of them overrides `printData` to add
its own field.

### Worked example: the annual fee

In `inheritance/publications`, a monthly `Publication` with an issue price $p$ costs twelve issues a year,
and a `WeeklyPublication` overrides `calculateAnnualFee` to charge 52 issues plus a delivery fee of 5% of
each issue:

```math
F_{\text{monthly}} = 12\,p \qquad F_{\text{weekly}} = 52\,(p + 0.05\,p) = 54.6\,p
```

| Publication | Kind | $p$ | Fee per delivery | Annual fee |
|---|---|---|---|---|
| Analitica do zentido | monthly | 15.32 | none | $12 \times 15.32 = 183.84$ |
| Engenharia da Engenharia | weekly | 1000.32 | 50.016 | $52 \times 1050.336 = 54617.47$ |

The menu of the publications calls `calculateAnnualFee` on each object, and the object's own class
decides which formula runs.

`User` in `inheritance/payroll` overrides `toString` and reuses the one of `Person` with `super`:

```java
@Override
public String toString() {
    return super.toString() + " Email: " + this.email;
}
```

## Polymorphism

A variable whose type is a superclass can hold an object of any of its subclasses. A call through that
variable runs the method of the class of the object, chosen while the program runs: this is dynamic
dispatch. Code written for the superclass then works for every subclass, including ones written later.

### Worked example: the payroll

`Employee` in `inheritance/payroll/company` is abstract: it defines the salary and leaves the benefits to
its subclasses. `Payroll.calculatePayroll` only knows employees:

```java
public double calculatePayroll(Employee emp) {
    double total = 0.0;
    total = emp.defineSalary();
    total = emp.defineBenefits(total); // polymorphic call
    return total;
}
```

```mermaid
classDiagram
    Employee <|-- Programmer
    Employee <|-- Analyst
    Employee <|-- Manager
    class Employee {
        <<abstract>>
        +defineSalary() double
        +defineBenefits(double total)* double
    }
    class Programmer {
        +defineBenefits(double total) double
    }
    class Analyst {
        +defineBenefits(double total) double
    }
    class Manager {
        +defineBenefits(double total) double
    }
```

With a salary of 1000 typed each time, the same call gives three totals:

| Object in `emp` | Second answer typed | `defineBenefits` computes | Total |
|---|---|---|---|
| `Programmer` | productivity 10 | $1000 + 1000 \times 10 / 100$ | 1100.0 |
| `Analyst` | 500 saved in the project | $1000 + 0.10 \times 500$ | 1050.0 |
| `Manager` | bonus 200 | $1000 + 200$ | 1200.0 |

The `main` stores each new object in a variable of type `Employee` (an upcast), and `Company` keeps them in
an `Employee[]`; neither needs to know the three subclasses.

## Abstract classes and interfaces

An abstract class cannot be instantiated, and its abstract methods have no body: each concrete subclass
must give one. An interface goes further: it only lists methods, and a class that `implements` it promises
to give a body to each. The compiler holds classes to that promise.

`inheritance/payroll/shapes` shows the promise being checked. `AreaCalculable` declares
`double calculateArea()`, and `Circle`, `Square` and `Rectangle` declare that they implement it without
giving the method, so the folder does not build:

```text
Circle is not abstract and does not override abstract method calculateArea() in AreaCalculable
```

A square that kept the promise would look like this (this code is not in the repository):

```java
class Square implements AreaCalculable {
    float sides;

    public double calculateArea() {
        return sides * sides;
    }
}
```

### Worked example: the store

The [store system](../store-system/README.md) uses both. `Product` is abstract: it holds the name, the
unit price and the stock that every product has, sells and restocks, and leaves `kind` and `details`
without a body. `Priced` is an interface whose `priceFor` has a *default method*, a body written in the
interface (Java 8 and later):

```java
interface Priced {
    Money unitPrice();

    default Money priceFor(int quantity) {
        return unitPrice().times(quantity);
    }
    ...
}

abstract class Product implements Priced, Printable {
    ...
    public Money sell(int amount) {
        stock -= amount;
        return priceFor(amount); // which priceFor? the one of the object's class
    }
}
```

`Drink` keeps the default, `ReturnableDrink` adds a deposit to each bottle and calls the body it
overrides through `super`, and `Snack` gives every third snack away:

```java
class ReturnableDrink extends Drink {
    @Override
    public Money priceFor(int quantity) {
        return super.priceFor(quantity).plus(depositFor(quantity));
    }
}

class Snack extends Product {
    @Override
    public Money priceFor(int quantity) {
        return unitPrice().times(quantity - quantity / 3);
    }
}
```

When someone buys three units on a day with regular prices, `Store` calls `sell` on a variable of type `Product`. `sell` is
written once, in `Product`, but its call to `priceFor` is resolved at run time by the class of the object,
a mechanism called *dynamic dispatch*:

```mermaid
sequenceDiagram
    participant M as Store
    participant P as Product (a Snack)
    M->>P: sell(3)
    Note over P: stock -= 3
    P->>P: priceFor(3), looked up from Snack upwards
    Note over P: Snack.priceFor: 2 × (3 − 3 / 3) = 4
    P-->>M: 4
```

For three units, with a unit price $p$ and a deposit $d$:

| Class of the object | Body that runs | Product | `priceFor(3)` |
|---|---|---|---|
| `Drink` | the default of `Priced`: $p \cdot q$ | Corote, $p = 1.5$ | 4.5 |
| `ReturnableDrink` | its own: $(p + d) \cdot q$ | Litrão Estupidamente Gelado, $p = 8.9$, $d = 1.5$ | 31.2 |
| `Snack` | its own: $p \cdot (q - \lfloor q / 3 \rfloor)$ | Pastel de Vento, $p = 2$ | 4 |

`Printable` works the same way across classes that share no parent: `Product`, `Customer`, `Employee` and
`Company` all implement `kind`, `name` and `summary`, so one `List<Printable>` holds all four, and
`Printable.table` prints a row for each without knowing which class it is.

### Polymorphic calls instead of type checks

Without the overriding methods, pricing would have to ask each object what it is (this code is not in the
repository):

```java
Money total;
if (product instanceof ReturnableDrink) {
    ReturnableDrink returnable = (ReturnableDrink) product;
    total = returnable.unitPrice().plus(returnable.deposit()).times(quantity);
} else if (product instanceof Snack) {
    total = product.unitPrice().times(quantity - quantity / 3);
} else {
    total = product.unitPrice().times(quantity);
}
```

The order of the tests matters (`ReturnableDrink` is also a `Drink`), the chain is repeated wherever a
price is needed, and a new kind of product means finding every chain. With `product.priceFor(quantity)`,
the rule lives in the class of the product, and a new kind is a new class. The store still chooses by kind
in one place, `ProductFactory`, where the kind typed in the menu or read from a file picks the constructor: an
object has to exist before it can answer a call. [Design patterns](design-patterns.md#factory-method) follows that
choice, and the [prices of the day](design-patterns.md#strategy), which no class of product could change.

### Interfaces or an abstract class

| | Abstract class (`Product`) | Interface (`Priced`, `Printable`) |
|---|---|---|
| State | has fields: `name`, `price`, `stock` | no instance fields, only constants |
| Constructor | yes; `Drink` calls `super(name, price, stock)` | none |
| Bodies | concrete and abstract methods | abstract methods; default and static methods since Java 8 |
| How many per class | one: `ReturnableDrink` extends only `Drink` | many: `Product` implements `Priced` and `Printable` |
| Who can use it | subclasses, which become a kind of it | any class, whatever it extends: `Customer` and `Company` implement `Printable` |

A rule of thumb from the store: what the products *are* and *have* went into the abstract class, and what
several unrelated classes *can do* went into interfaces. A customer is not a product, but it can be
printed in the same table.

## Static members

A field declared `static` belongs to the class, not to each object: there is one copy, shared by all
objects. The `Employee` of the store numbers its objects with one:

```java
public static int employeeIdSequence = 0;
...
this.employeeId = Require.atLeast("id of an employee", 0, employeeId);
Employee.employeeIdSequence = Math.max(Employee.employeeIdSequence, employeeId + 1);
```

A new employee takes the value of the counter as the id, and one loaded from a file already has an id; both
leave the counter after the largest id so far. The three sample employees get the ids 0, 1 and 2, and the
one hired through the menu gets 3. Reading the field as `this.employeeIdSequence` also works, but hides that
the field is shared; `javac -Xlint` warns about it.

## Common mistakes

All of these were in the programs of this area. The first five were fixed and are covered by tests; the
last one is described in the limitations of the works that have it.

- **A setter that writes another field.** `setPublisherCode(double annualFee)` stored its argument in the
  annual fee, so every publication had publisher code 0. A setter's parameter and field should share a
  name and a type.
- **A missing local variable.** `addCustomer` read the new phone into `customerPhone` without declaring
  it, and Java took the field of the object whose method was running: the first customer got the phone
  of the new one.
- **A constructor that ignores its parameter.** One `Animal` constructor set four legs whatever it was
  given, so a fish had four legs.
- **`nextInt` followed by `nextLine`.** `nextInt` leaves the end of the line in the scanner, and the next
  `nextLine` returns that empty rest instead of the line the user types next: the publications lost the
  name of every publication after the first.
- **A format with no precision digit.** `"%2.f"` is not a valid format, and `printf` stops the program
  with an exception; two decimals are `"%.2f"`.
- **Several `Scanner` objects on `System.in`.** Each scanner reads ahead into its own buffer. At a
  terminal a read returns one line, so it works; with the input in a file, the first scanner takes it all.

## Check yourself

1. In the students and courses example, why does closing `student.courses[1]` change what `listCourses`
   prints, although `close()` was not called on a field of `Student`?
2. A `WeeklyPublication` costs 2 per issue. What annual fee does it pay, and how much of it is delivery?
   Check it by registering it through the menu of `inheritance/publications`.
3. Add a fourth kind of employee to the payroll in your head: which methods must it have, and which line of
   `calculatePayroll` changes?
4. Give `Circle` a radius, and `Circle`, `Square` and `Rectangle` a `calculateArea` method. Once the
   folder builds, `build.sh` reports it as changed until `inheritance/payroll/shapes` leaves
   `known-build-failures.txt`.
5. The zoo keeps animals, mammals and fish in three lists. Which `printData` would run for each object if
   all of them were kept in one `ArrayList<Animal>`?
6. What does a `ReturnableDrink` with a unit price of 3.25 and a deposit of 0.5 cost for four bottles, and
   which bodies of `priceFor` run to compute it? Check it by registering one in the products menu of the
   store and pricing four of each product with option 6.
7. Add a kind of product sold by weight to the store in your head. Which class do you write, which methods
   must it have, and which lines of `ProductFactory` change?

## References

The ISBNs and where each entry was checked are in the
[object-oriented programming references](../../docs/references/object-oriented-programming.md).

- DEITEL, P. J.; DEITEL, H. M. Java: como programar. 8. ed. Pearson Prentice Hall, 2010. For classes,
  inheritance, polymorphism and interfaces, with `Scanner`, `printf` and `ArrayList`.
- HORSTMANN, C. S.; CORNELL, G. Core Java, volume 1: fundamentos. 8. ed. Pearson Education do Brasil, 2010.
  The same topics, for readers who already program.
- SANTOS, R. Introdução à programação orientada a objetos usando Java. Elsevier, 2003. Classes, objects,
  composition and inheritance, in a book written in Portuguese.
- BORATTI, I. C. Programação orientada a objetos em Java. Visual Books, 2007. The same topics, also written
  in Portuguese.
- WEISFELD, M. A. The object-oriented thought process. 3. ed. Addison-Wesley, 2009. The ideas without a
  language: composition against inheritance, abstract classes and interfaces.
- ORACLE. The Java Language Specification, Java SE 25, chapters 8 and 9, and the Java SE 25 API pages of
  `Scanner`, `Formatter` and `ArrayList`.
