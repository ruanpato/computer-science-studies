**English** · [Português](README.pt-BR.md)

# Store system

A small store in Java that sells drinks, returnable drinks and snacks, keeps its customers and employees,
reports its sales with collections and streams, and saves everything to a text file, with a menu for each. The
prices of the day, the warnings about the stock and the creation of products each follow a design pattern. Every
product extends the abstract class `Product` and implements the interfaces `Priced` and `Printable`, so the
menus handle all of them through the same calls, and each class answers those calls in its own way. The classes
are split into three layers, what the store is, its files and its menus, and the rules of each one have their
tests.

| | |
|---|---|
| Area | [Object-oriented programming](../README.md) |
| Language and tools | Java 25, with sources that also build with `javac --release 8`; JUnit 6 and google-java-format |
| Runs in | `java` |

The sources keep to Java 8, the version the work asks for, and the tests use JUnit 6 (Jupiter), the
JUnit of the `java` image and of the other works of the area.

## What it asks

The store:

- Model drinks, customers, employees and the company of a store, each in a class with its fields and a
  `toString`.
- Keep the drinks, the customers and the employees in lists, starting with sample data.
- Offer a main menu and a menu for each list: register, list and search drinks, sell and restock them;
  register and list customers and change their credit; hire and list employees.

Its type hierarchy:

- An abstract base class for the products the store sells, with the state they share and abstract
  operations that each kind of product fills in.
- Interfaces for behaviours such as pricing and printing, implemented by the concrete classes.
- Calls through the interface or the base class wherever the code would otherwise depend on the class of
  an object.
- JUnit tests that call each operation through the interface type and check the result for each
  concrete class.
- A class diagram of the hierarchy, in Mermaid.

Its errors:

- Exception classes of its own for the failures of the store, among them a product that does not exist,
  a stock too small for a sale, and a price or a quantity that is not valid.
- Constructors and methods that check their arguments and throw the matching exception.
- Menus that catch the exceptions, print a message that says what happened, and keep the program running.
- Try-with-resources or `finally` around every resource that is opened.
- JUnit tests that expect each exception and check that the state did not change after the failed
  operation.
- A description of the exception hierarchy and of when each exception is thrown.

The complete system:

- Products, stock and sales saved to a text file, in a documented format, and loaded back.
- A menu for every operation: registering, listing, restocking, selling and reporting.
- The classes of the store apart from the menus and from the access to files.
- JUnit tests for the rules of the store, and for a store that is saved and read back identical.
- One command that compiles, tests and starts the system in a container.
- The architecture as a class diagram, and a short guide for whoever uses it.

Its [design patterns](#design-patterns):

- Strategy for the calculation of prices, with policies that can be chosen while the program runs.
- Observer for the changes of the stock, so that whoever is interested hears of them, such as a warning of a
  low stock.
- Factory for creating the kinds of product, from what is typed and from a file.
- One commit per pattern, and for each one the problem in the code before it, the structure and the trade-offs.
- JUnit tests for each pricing policy, each notification and each product of the factory.

Its [reports](#reports):

- The list of the reports, the collections each one reads, and the type of collection of each use, a list, a set or a
  map, with the reason.
- Each report as a stream that filters, maps, sorts, groups and adds up, with lambdas and method references as its
  conditions and comparators.
- One report as a loop and as a stream, next to each other.
- JUnit tests of every report on a fixed set of sales, and of the loop against the stream.

## Contents

The domain, which knows no console and no file:

| File | What it holds |
|---|---|
| [Priced.java](Priced.java) | interface: the unit price, and the price of a quantity, its deposit and its rule as default methods |
| [Printable.java](Printable.java) | interface: kind, name and summary, and a table of items of any class |
| [Product.java](Product.java) | abstract class: name, unit price and stock, selling, restocking and the data card; `kind`, `details` and `ownValues` are abstract |
| [Drink.java](Drink.java) | a drink: alcohol content and volume, at the unit price |
| [ReturnableDrink.java](ReturnableDrink.java) | a drink in a returnable bottle, with a deposit on each bottle |
| [Snack.java](Snack.java) | a snack with a filling, three for the price of two |
| [ProductFactory.java](ProductFactory.java) and [ProductData.java](ProductData.java) | one factory per kind of product, and where it gets the values from |
| [PricingPolicy.java](PricingPolicy.java), [RegularPrices.java](RegularPrices.java), [PercentOff.java](PercentOff.java) and [NoCoins.java](NoCoins.java) | the prices of the day: the interface and three policies |
| [StockObserver.java](StockObserver.java), [StockChange.java](StockChange.java) and [StockObservers.java](StockObservers.java) | who watches the stock, what each one hears, and the list that tells them |
| [LowStockAlert.java](LowStockAlert.java) and [StockLog.java](StockLog.java) | two observers: a warning about the last units, and every change of the stock |
| [Catalog.java](Catalog.java) | the products of the store, each under a name of its own: add, find, list and let someone watch the stock |
| [Customer.java](Customer.java), [Employee.java](Employee.java) and [Company.java](Company.java) | who buys, who works, with an id from a static counter, and who runs the store |
| [Sale.java](Sale.java) | a sale that was made: date, product, units, rule and total; it never changes |
| [SalesReport.java](SalesReport.java) | the six [reports](#reports), as lists, maps and tables; the totals per product also as a loop |
| [Totals.java](Totals.java) and [ProductTotal.java](ProductTotal.java) | what a group of sales adds up to, and the same for one product; neither ever changes |
| [Store.java](Store.java) | everything above in one object, and the prices of the day; `sell` takes the stock and records the sale |
| [Money.java](Money.java) | an amount of money in decimal, with exact sums |
| [Table.java](Table.java) | rows laid out in columns as wide as their widest cell, inside the frame of the menus |
| [Require.java](Require.java) | the rules of the values: a name not blank, an amount of money of 0 or more, a quantity of at least a minimum, a measure above 0 |
| [StoreException.java](StoreException.java) and its subclasses | checked exceptions: [UnknownProductException](UnknownProductException.java), [DuplicateProductException](DuplicateProductException.java) and [InsufficientStockException](InsufficientStockException.java), and [StoreFileException](StoreFileException.java), of the layer of the files |
| [InvalidValueException.java](InvalidValueException.java) and its subclasses | unchecked exceptions: [InvalidPriceException](InvalidPriceException.java), [InvalidQuantityException](InvalidQuantityException.java) and [InvalidNameException](InvalidNameException.java) |

The files, which know the domain and no console:

| File | What it holds |
|---|---|
| [StoreFile.java](StoreFile.java) | saves a store and loads it back, in the [format below](#the-store-file) |
| [Fields.java](Fields.java) | the fields of one line, with the characters that would break it escaped |
| [TextFile.java](TextFile.java) | reads the lines of a file in UTF-8, and replaces a file in one step |
| [PriceList.java](PriceList.java) | the price table, and its copy in a text file |
| [SalesCsv.java](SalesCsv.java) | the sales as comma-separated values |

The menus, which know the rest:

| File | What it holds |
|---|---|
| [Program.java](Program.java) and [SampleStore.java](SampleStore.java) | the start of the program, and the store it starts with |
| [MainMenu.java](MainMenu.java) | the main menu and the list of everything in the store |
| [ProductsMenu.java](ProductsMenu.java), [CustomersMenu.java](CustomersMenu.java), [EmployeesMenu.java](EmployeesMenu.java), [SalesMenu.java](SalesMenu.java) and [FilesMenu.java](FilesMenu.java) | one menu each |
| [Input.java](Input.java) | reads numbers and amounts from the console and asks again when a line is not one |
| [ProductQuestions.java](ProductQuestions.java) | the values of a new product, asked for at the console |
| [FileQuestion.java](FileQuestion.java) | asks for the name of a file, writes it and reports what went wrong |
| [Line.java](Line.java) | a title, something done or a problem, with a colour at a terminal |
| [ReportTimes.java](ReportTimes.java) | a program of its own: the [time](#when-a-parallel-stream-pays) of the loop, the stream and the parallel stream |

And the scripts:

| File | What it holds |
|---|---|
| [demo.sh](demo.sh) | a scripted session in sixteen steps |
| [check-layers.sh](check-layers.sh) | compiles each layer with the layers below it only |
| [check-colours.sh](check-colours.sh) | plays a session at a pseudo-terminal and looks for the colours |

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run object-oriented-programming/store-system test     # compile, run every test and start the store in the demo
./run object-oriented-programming/store-system run      # compile and open the store
./run object-oriented-programming/store-system demo     # play a scripted session, without input
./run object-oriented-programming/store-system shell    # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. At a terminal the titles and the messages have
colours; `./run --no-color`, or the variable `NO_COLOR`, turns them off.

### Natively

In the folder of the area, `object-oriented-programming`, with the tools listed in
[its README](../README.md#shared-scripts):

| System | Requirements | Build and run |
|---|---|---|
| Linux | a JDK 25, such as Temurin; the JUnit and google-java-format jars | `sh build.sh store-system && sh run-main.sh store-system Program` |
| macOS | the same, and GNU coreutils for `timeout` | the same |
| Windows | WSL, with the Linux requirements | the same |

`sh store-system/demo.sh` plays the demo after `sh build.sh store-system`, and
`JUNIT_JAR=<path to the jar> sh test-work.sh store-system` runs the recorded cases, the unit tests and the
format check. `check-colours.sh` also needs the command `script` of util-linux. The native commands were
checked on Linux, inside the container, and not on macOS or Windows.

### Using the store

The program opens with a sample store. Each menu lists its options with a number: type the number and
Enter. Option `0` goes back, and `1938` closes the program from any menu but the main one, where `0` does.

| To | Go to |
|---|---|
| register, sell or restock a product, or see its data | 1) Products menu, options 1, 2, 3 and 5 |
| list every product | 1) Products menu, option 4 |
| price a number of units of every product, on the screen or in a file | 1) Products menu, options 6 and 7 |
| change the prices of the day | 1) Products menu, option 8 |
| see the sales and the restocks since the store was opened | 1) Products menu, option 9 |
| register and list customers, or change who buys on credit | 2) Customers menu |
| hire and list employees | 3) Employees menu |
| see everything in one table | 4) See everything in the store |
| see every sale, or the largest ones | 5) Sales menu, options 1 and 5 |
| see the totals per product, per kind or per day | 5) Sales menu, options 2, 3 and 4 |
| see the products that nobody bought | 5) Sales menu, option 6 |
| save the store, or open one that was saved | 6) Files menu, options 1 and 2 |
| take the sales to a spreadsheet | 6) Files menu, option 3 |

- A product is found by its whole name, with the same capital letters and accents. Prices and volumes have a
  decimal point, as in `8.9`.
- **Nothing is saved by itself.** Save the store before closing the program, with option 1 of the files menu,
  and load the file with option 2 next time. Loading replaces the open store, so save that one first if you
  want to keep it.
- The prices of the day are the regular ones until option 8 changes them, and again after a store is loaded.
- A warning comes up when a sale takes a product to five units or fewer, and another one when it sells out.
- File names are relative to the folder the program runs in, which for `./run` is
  `object-oriented-programming`. `build/store.txt` is a good name: Git ignores that folder. But the `clean`
  command and other builds may touch it, so keep elsewhere what you want to keep.

### Examples

The price of three units of each product, with the numbered options of the menus filtered by `grep` and
the empty lines squeezed by `cat -s`:

```text
$ printf '1\n6\n3\n0\n0\n' | ./run object-oriented-programming/store-system run | grep -v '^|   [0-9]*) ' | cat -s
|   Main menu|

|   Products menu|

|   Enter the quantity: |

|   Price of 3 of each product|
|   Kind              Name                                         Rule                       Total|
|   Drink             Whisky                                       unit price                 901.5|
|   Drink             Mixtus Artis Cabernet Sauvignon Merlot 2017  unit price                 65.97|
|   Drink             Corote                                       unit price                   4.5|
|   Returnable drink  Litrão Estupidamente Gelado                  plus 1.5 deposit a bottle   31.2|
|   Snack             Pastel de Vento                              3 for the price of 2           4|
|   Snack             Coxinha de Ontem                             3 for the price of 2           7|
|   Snack             Ovo Colorido                                 3 for the price of 2         2.5|

|   Products menu|

|   Main menu|

|   Exiting...|
```

Four units of a snack that has twelve, at happy hour, after a sale of five:

```text
$ printf '1\n8\n2\n2\nCoxinha de Ontem\n5\n2\nCoxinha de Ontem\n4\n0\n0\n' | ./run object-oriented-programming/store-system run | grep -E 'changed|found|Low|Total'
|   Prices changed: Happy hour, 20% off.|
|   Product found, quantity in stock: 12|
|   Total: 11.2 (20% off, 3 for the price of 2)|
|   Product found, quantity in stock: 7|
|   Low stock: 3 of Coxinha de Ontem.|
|   Total: 8.4 (20% off, 3 for the price of 2)|
```

The sales of a store loaded from [tests/files/festa.txt](tests/files/festa.txt), with the totals per product and per
day and the largest sale:

```text
$ printf '6\n2\nstore-system/tests/files/festa.txt\n0\n5\n2\n4\n5\n1\n0\n0\n' | ./run object-oriented-programming/store-system run | grep -v '^|   [0-9]*) ' | cat -s
|   Main menu|

|   Files menu|

|   Enter the name of the file: |

|   Store with 3 products, 2 customers, 1 employee and 3 sales loaded from store-system/tests/files/festa.txt.|

|   Files menu|

|   Main menu|

|   Sales menu|

|   Totals per product|
|   Kind        Product               Sales  Units  Total|
|   Drink       Quentão do Pajé           2     14     91|
|   Snack       Pé de Moleque Adulto      1      9    7.5|
|   Everything                            3     23   98.5|

|   Sales menu|

|   Totals per day|
|   Day         Sales  Units  Total|
|   2026-06-23      2     21   85.5|
|   2026-06-24      1      2     13|

|   Sales menu|

|   How many sales: |

|   Largest sales|
|   When              Kind   Product          Rule        Units  Total|
|   2026-06-23 19:05  Drink  Quentão do Pajé  unit price     12     78|

|   Sales menu|

|   Main menu|

|   Exiting...|
```

## Concepts

### Architecture

Each layer uses only the ones below it: the menus use the files and the domain, the files use the domain,
and the domain uses nothing but the Java library. `check-layers.sh` compiles them in that order.

```mermaid
classDiagram
    direction TB
    class MainMenu {
        -Store store
        +show()
    }
    class ProductsMenu
    class CustomersMenu
    class EmployeesMenu
    class SalesMenu
    class FilesMenu {
        +show() Store
    }
    class StoreFile {
        +save(Path file, Store store)$
        +load(Path file)$ Store
    }
    class SalesCsv {
        +save(Path file, List~Sale~ sales)$
    }
    class PriceList {
        +table(List~Product~ items, int quantity)$ Table
        +save(Path file, List~Product~ products, int quantity)$
    }
    class TextFile {
        +read(Path file)$ List~String~
        +replace(Path file, List~String~ lines)$
    }
    class Store {
        -PricingPolicy prices
        +changePrices(PricingPolicy prices)
        +sell(String name, int quantity) Sale
        +sales() List~Sale~
        +everything() List~Printable~
    }
    class Catalog {
        +add(Product product)
        +find(String name) Product
        +products() List~Product~
    }
    class Sale {
        -LocalDateTime when
        -String product
        -int quantity
        -Money total
    }
    class SalesReport {
        +byProduct(List~Sale~ sales)$ List~ProductTotal~
        +byKind(List~Sale~ sales)$ SortedMap~String, Totals~
        +byDay(List~Sale~ sales)$ SortedMap~LocalDate, Totals~
        +largest(List~Sale~ sales, int count)$ List~Sale~
        +neverSold(List~Sale~ sales, List~Product~ products)$ List~Product~
    }
    MainMenu ..> ProductsMenu
    MainMenu ..> CustomersMenu
    MainMenu ..> EmployeesMenu
    MainMenu ..> SalesMenu
    MainMenu ..> FilesMenu
    MainMenu --> Store
    ProductsMenu ..> PriceList
    SalesMenu ..> SalesReport
    FilesMenu ..> StoreFile
    FilesMenu ..> SalesCsv
    StoreFile ..> TextFile
    SalesCsv ..> TextFile
    StoreFile ..> Store
    SalesReport ..> Sale
    Store *-- "1" Catalog
    Store *-- "1" Company
    Store *-- "*" Customer
    Store *-- "*" Employee
    Store *-- "*" Sale
    Catalog *-- "*" Product
```

The products and their interfaces:

```mermaid
classDiagram
    class Priced {
        <<interface>>
        +unitPrice() Money
        +priceFor(int quantity) Money
        +depositFor(int quantity) Money
        +pricingRule() String
    }
    class Printable {
        <<interface>>
        +kind() String
        +name() String
        +summary() String
        +table(List~Printable~ items)$ Table
    }
    class Product {
        <<abstract>>
        -String name
        -Money price
        -int stock
        +checkStock(int amount) boolean
        +sell(int amount) Money
        +restock(int amount)
        +kind()* String
        +ownValues()* List~String~
        #details()* String
        +toString() String
    }
    class Drink {
        -String alcoholContent
        -double volume
    }
    class ReturnableDrink {
        -Money deposit
        +priceFor(int quantity) Money
        +depositFor(int quantity) Money
        +pricingRule() String
    }
    class Snack {
        -String filling
        +priceFor(int quantity) Money
        +pricingRule() String
    }
    Priced <|.. Product
    Printable <|.. Product
    Product <|-- Drink
    Drink <|-- ReturnableDrink
    Product <|-- Snack
    Printable <|.. Customer
    Printable <|.. Employee
    Printable <|.. Company
```

- **An abstract class.** `Product` holds what every product has: a name, a unit price and a stock, the
  stock check, selling and restocking. It cannot be instantiated: `kind`, `details` and `ownValues` have no
  body, and each concrete class gives one. Its `toString` is `final` and builds the data card around `details`, so
  every card has the same shared lines and the lines of its own kind in the middle.
- **Interfaces with default methods.** `Priced` declares `unitPrice` and gives `priceFor`, `depositFor` and
  `pricingRule` a body: the unit price times the quantity, with no deposit. `Drink` keeps the defaults;
  `ReturnableDrink` overrides the three, and `Snack` the first and the last.
- **Polymorphism.** `Store` only knows a `Catalog` of `Product`. A sale calls `product.sell`, which
  reaches `priceFor` through the prices of the day, and the class of the object picks the body at run time. For three units, with a
  unit price $p$ and a deposit $d$:

  | Class | `priceFor(q)` | Product | `priceFor(3)` |
  |---|---|---|---|
  | `Drink` | $p \cdot q$ | Corote, $p = 1.5$ | 4.5 |
  | `ReturnableDrink` | $(p + d) \cdot q$ | Litrão Estupidamente Gelado, $p = 8.9$, $d = 1.5$ | 31.2 |
  | `Snack` | $p \cdot (q - \lfloor q / 3 \rfloor)$ | Pastel de Vento, $p = 2$ | 4 |

- **One call for every class.** `Printable.table` takes a list of `Printable` and asks each item for its
  kind, name and summary. Option 4 of the main menu puts products, customers, employees and the company
  in one `List<Printable>` and prints it. The store tells the kinds apart in one place only, where a product
  is created: the kind typed in the registration menu, or read from a file, picks the factory.
- **Static members.** `Employee` numbers its objects with a static counter, read through the class name.
- **Exceptions of the store.** A value that breaks a rule of a class throws an unchecked exception, a
  subclass of `InvalidValueException`, which extends `IllegalArgumentException`. An operation that cannot
  be done with valid values throws a checked one, a subclass of `StoreException`, which each caller has to
  catch or declare; a store file with a line that breaks the format is one of these too. Every check comes
  before any change, so a failed operation leaves the objects as they were.

  ```mermaid
  classDiagram
      Exception <|-- RuntimeException
      RuntimeException <|-- IllegalArgumentException
      IllegalArgumentException <|-- InvalidValueException
      InvalidValueException <|-- InvalidPriceException
      InvalidValueException <|-- InvalidQuantityException
      InvalidValueException <|-- InvalidNameException
      Exception <|-- StoreException
      StoreException <|-- UnknownProductException
      StoreException <|-- DuplicateProductException
      StoreException <|-- InsufficientStockException
      StoreException <|-- StoreFileException
      class StoreException {
          <<abstract>>
      }
  ```

  | Exception | Kind | Thrown by | When |
  |---|---|---|---|
  | `InvalidPriceException` | unchecked | the constructors of the products, of `Employee` and of `Sale`, `Money.of`, and `sell` when a pricing policy gives a negative total | a price, a deposit, a salary or a total is negative, a price is of a trillion or more, or an amount is not a number with at most two decimals |
  | `InvalidQuantityException` | unchecked | the constructors of the products, of `Employee` and of `Sale`, `sell`, `restock`, `priceFor` | a negative stock or id, a volume not above 0, a sale or restock of less than one unit, a price for a negative quantity |
  | `InvalidNameException` | unchecked | the constructors of every class, `FileQuestion` | a blank name, trade name, filling or file name |
  | `UnknownProductException` | checked | `Catalog.find` | no product has the name typed |
  | `DuplicateProductException` | checked | `Catalog.add` | another product already has the name |
  | `InsufficientStockException` | checked | `Product.sell`, `Store.sell` | the stock holds fewer units than the sale asks for |
  | `StoreFileException` | checked | `StoreFile.load` | a line of the file is not what the format asks for; the message starts with its number |

  `IOException` from a file and `InputMismatchException` from a word where a number goes come from the Java
  library; `FileQuestion` and `FilesMenu` catch the first, and `Input` the second.
- **Money in decimal.** `Money` keeps an amount as a `BigDecimal` with two decimals, so a total is exactly the
  sum of its sales, on the screen and in a file. Only the volume of a drink is a `double`.

### Design patterns

A design pattern is a known way to arrange classes for a problem that keeps coming back. The store uses three,
and each one came in a commit that names it. What each one touched, counting the lines of the sources and not
of the tests:

| Pattern | New classes | Lines added | Lines removed | What the program prints |
|---|---|---|---|---|
| Strategy | 4 | 226 | 29 | one more option in the products menu |
| Observer | 5 | 234 | 11 | one more option in the same menu, and the warnings about the stock |
| Factory Method | 3 | 230 | 70 | the same as before |

None of them made the program shorter. They moved a decision to a place of its own, and the trade-offs below say
when that pays. The [concept note](../notes/design-patterns.md) explains the three patterns from the start.

#### Strategy: the prices of the day

**The problem before.** A price depended on the class of the product and on nothing else. This was the sale, in
`Product`:

```java
Money total = priceFor(amount);
stock -= amount;
return total;
```

`priceFor` has three bodies, in `Priced`, `ReturnableDrink` and `Snack`, and `pricingRule` has three more. The
class of an object never changes, so a happy hour meant an `if` in each of the six, or a second class for each
kind of product.

**The structure.** The store holds an object that knows how to price, and exchanges it for another one:

```mermaid
classDiagram
    direction LR
    class Store {
        -PricingPolicy prices
        +changePrices(PricingPolicy prices)
        +sell(String name, int quantity) Sale
    }
    class PricingPolicy {
        <<interface>>
        +title() String
        +priceFor(Priced item, int quantity) Money
        +ruleFor(Priced item, int quantity) String
    }
    class PercentOff {
        -int percent
    }
    Store o-- "1" PricingPolicy
    PricingPolicy <|.. RegularPrices
    PricingPolicy <|.. PercentOff
    PricingPolicy <|.. NoCoins
    PricingPolicy ..> Priced : asks for the rule of the kind
```

The sale now asks the policy, and the policy asks the product:

```java
Money total = Require.notNegative("total of a sale", prices.priceFor(this, amount));
```

| Policy | What it charges | 3 Corotes | 3 Litrões, 4.5 of it deposit | 3 Pastéis |
|---|---|---|---|---|
| `RegularPrices` | the rule of each kind | 4.5 | 31.2 | 4 |
| `PercentOff` | 20% less, except for the deposit, which the customer gets back | 3.6 | 25.86 | 3.2 |
| `NoCoins` | a total of 1 or more without its cents | 4 | 31 | 4 |

**The trade-offs.**

- A new policy is a class and an item in the list of `ProductsMenu`. No product changes, and each policy is
  tested alone.
- The kinds keep their own rules in their classes, so a price now has two places to look at: the policy of the
  day and the class of the product. Moving the rules of the kinds to policies too would have needed a list of
  which kind uses which, and they never change while the program runs.
- Only one policy is in force. A happy hour without coins would need a policy that wraps another one, the
  Decorator pattern; nothing in the store asks for it yet.
- For two policies that never grew, one `if` in `Store.sell` would have been less to read.

#### Observer: who watches the stock

**The problem before.** A change of the stock was one line inside `Product`, and nobody heard of it:

```java
stock += amount;
```

Whoever wanted to know that a product was ending had to open its data card. The domain cannot print a warning,
because it knows no console; and a check after each sale in `ProductsMenu` would have to be written again
wherever the stock changes, and would miss the place where someone forgot it.

**The structure.** Whoever is interested asks the catalog to be told, and `Product` tells all of them without
knowing who they are:

```mermaid
classDiagram
    direction LR
    class Catalog {
        +addStockObserver(StockObserver observer)
        +removeStockObserver(StockObserver observer)
    }
    class StockObservers {
        -List~StockObserver~ observers
        +tell(StockChange change)
    }
    class StockObserver {
        <<interface>>
        +stockChanged(StockChange change)
    }
    class StockChange {
        -String product
        -int before
        -int after
    }
    Catalog *-- "1" StockObservers
    Product --> "1" StockObservers : tells every change
    StockObservers o-- "*" StockObserver
    StockObserver <|.. LowStockAlert
    StockObserver <|.. StockLog
    StockObserver ..> StockChange
```

`LowStockAlert` speaks when a product crosses the limit and when it sells out, and not at every sale below it. It
gets the function that prints from `MainMenu`, so it belongs to the domain and is tested without a console.
`StockLog` keeps the changes, and it is the only place where a restock leaves a trace.

An observer is code that the sale does not know, so `StockObservers` limits what it can do:

| What an observer does | What happens |
|---|---|
| throws an exception | the sale goes on and the others are told; the exception goes to the uncaught exception handler of the thread, which prints it |
| removes itself, or another one, during the warning | the list is copied before the loop, so everybody who was in it is told, and the change counts from the next one on |
| sells or restocks during the warning | it gets an `IllegalStateException`, and the stock does not change |

The copy is there for a reason that does not show itself. In a loop over the list itself, an observer that is second
to last and removes itself makes the loop end one step early: the last one is not told, and there is no error.
`StockObserverTest` has exactly that case.

**The trade-offs.**

- The stock has one place that tells, and the menu, the tests and any code to come are covered by it.
- Reading `Product.sell` no longer says everything that a sale does: what happens next depends on who was added,
  in `MainMenu.open`. A store loaded from a file has no observers until `open` adds them, and nothing would
  complain if it did not.
- The observers run inside the sale. The warning is printed before the total, and a slow observer would make the
  sale slow.
- For this menu alone, two lines after each sale and each restock would do the same. The pattern paid for the
  layers, and `StockObservers`, with its care for observers that misbehave, is a quarter of the new lines.

#### Factory Method: one way to create a product

**The problem before.** The menu and the file each knew every kind, with its values and their order. In
`ProductsMenu`:

```java
if (kind == 1) {
    return new Drink(name, content, volume, stock, price);
}
System.out.print("|\n|   Bottle deposit: $");
Money deposit = Input.nextMoney(in);
return new ReturnableDrink(name, content, volume, stock, price, deposit);
```

and in `StoreFile`:

```java
case "Returnable drink":
    need(fields, 8);
    return new ReturnableDrink(
            name,
            fields.get(5),
            volume(fields.get(6)),
            stock,
            price,
            Money.of(fields.get(7)));
```

A new kind meant a class, a branch in each of the two, the limit in `kind < 1 || kind > 3`, and the names of the
kinds in the text of the menu and in the message for a kind that does not exist.

**The structure.** `ProductFactory` has a constant per kind, and each one fills in the factory method `create`. It
asks a `ProductData` for each value, without knowing where it comes from:

```mermaid
classDiagram
    direction LR
    class ProductFactory {
        <<enumeration>>
        DRINK
        RETURNABLE_DRINK
        SNACK
        +create(String name, ProductData data)* Product
        +kind() String
        +ofKind(String kind)$ ProductFactory
    }
    class ProductData {
        <<interface>>
        +text(String question) String
        +measure(String question, String name) double
        +money(String question) Money
        +stock() int
        +price() Money
    }
    ProductsMenu ..> ProductFactory : by number
    StoreFile ..> ProductFactory : by name
    ProductFactory ..> Product : creates
    ProductFactory ..> ProductData : asks
    ProductData <|.. ProductQuestions : typed
    ProductData <|.. ProductFields : read from a record
```

```java
SNACK("Snack", 1) {
    @Override
    Product create(String name, ProductData data) {
        return new Snack(name, data.text("Filling"), data.stock(), data.price());
    }
};
```

**The trade-offs.**

- A new kind is a class and a constant. This was tried with a cheese that has an age in months: the menu
  registered it, and the file kept it and gave it back, with no other change.
- The menu and the file cannot disagree about a kind, because the code that builds it is the same.
- The questions of the menu are now texts in a class of the domain, which the file ignores.
- The order of the questions is the order of the arguments of the constructor, which Java evaluates from left to
  right. Someone who puts an argument in a variable to tidy up the line may change the order of the questions;
  the recorded sessions would notice.
- The number of values of a kind is written by hand in the constant, so that the file can refuse a record with one
  too many; a test compares it with the product.
- It was three kinds in two places, and the code that replaced them is longer. With a single place that creates
  products, the `switch` would have been the better code: `SampleStore`, which knows the kind of each product
  when it is written, still calls the constructors.

#### A pattern that was already here

`Product.toString` is a Template Method: it is `final`, writes the shared lines of the data card in their order and
calls `details`, which each kind fills in. It came with the hierarchy, and nothing had to change for it.

### Reports

The store has six reports, one in each option of the sales menu. A method of `SalesReport` works each one out as a
list or a map, and another lays it out as a table. They read the lists of the store and change nothing.

| Report | Reads | Gives | Stream operations |
|---|---|---|---|
| every sale | the sales | a row per sale, in the order they were made | `map` |
| totals per product | the sales | `List<ProductTotal>`, the most money first | `collect` with `toMap`, `sorted` |
| totals per kind | the sales | `SortedMap<String, Totals>` | `collect` with `groupingBy` and `reducing` |
| totals per day | the sales | `SortedMap<LocalDate, Totals>` | the same |
| largest sales | the sales | `List<Sale>`, the largest total first | `sorted`, `limit` |
| products that nobody bought | the sales and the products | `List<Product>`, the most money in stock first | `map` and `collect` with `toSet`; then `filter` twice, `sorted` |

#### The collection for each use

| Collection | Where | Why |
|---|---|---|
| `List`, an `ArrayList` | the sales and the products of the store, and the rows of a report | The order says something: when a sale was made, or which row comes first. Two equal sales are two sales. The reports read it from the start to the end, which is what a list is quickest at. |
| `Map`, hashed | what each product has sold so far, by name | Every sale asks what its product has so far, and the map goes straight to the answer instead of comparing names one by one. Its order does not matter, because the rows are sorted by money afterwards. |
| `TreeMap` | the totals per kind and per day | The same question, and the keys come out in order: the alphabet for the kinds, the calendar for the days. That is the order of the report, so nothing is left to sort. |
| `Set` | the names that were sold | The only question is whether a name is there. A product sold forty times is in it once, and with a list, each product in stock would go through the sales again. |

#### The same report twice

The totals per product as a loop, which `SalesReport` keeps as `byProductInALoop`:

```java
Map<String, ProductTotal> totals = new HashMap<>();
for (Sale sale : sales) {
    ProductTotal ofSale = new ProductTotal(sale);
    ProductTotal before = totals.get(sale.product());
    totals.put(sale.product(), before == null ? ofSale : before.plus(ofSale));
}
List<ProductTotal> rows = new ArrayList<>(totals.values());
Collections.sort(rows);
return rows;
```

And as a stream, which is the one that the menu uses:

```java
return sales
        .collect(Collectors.toMap(Sale::product, ProductTotal::new, ProductTotal::plus))
        .values()
        .stream()
        .sorted()
        .collect(Collectors.toList());
```

The three arguments of `toMap` are the three decisions inside the loop: the key of a sale, what its product has when
the sale is the first, and how to add a sale to what was there.

| | Loop | Stream |
|---|---|---|
| reads as | what to do with each sale, in order | what the result is made of |
| the map | created here, and its class is chosen here | created by `toMap`, which promises no class |
| without the line that adds | `put` replaces the total, and the report is wrong without a word | `toMap` without its third argument throws an exception at the second sale of a product |
| in a debugger | stops at a sale and shows the map so far | stops inside `plus`, with the calls of the library around it |
| in parallel | would have to be written again | the same code, from `sales.parallelStream()` |

Neither is better everywhere. The stream wins when the report is a chain of steps with names, as the products that
nobody bought are. The loop would win if a step needed the sale before it, or had to stop and explain an error.

#### Conditions and comparators

A condition or an order is a value here, with a name when it deserves one:

```java
private static final Comparator<Product> MOST_MONEY_IN_STOCK_FIRST =
        Comparator.comparing(SalesReport::moneyInStock).reversed().thenComparing(Product::name);
```

A method that already exists goes in as a reference, such as `Sale::kind`. A lambda is for what has no method, such as
`product -> product.stock() > 0`. Products with the same money in stock follow their names, and sales with the same
total stay in the order they were made, because `sorted` is stable for a stream that comes from a list.

#### Money in a stream

The sums add `Totals` with `Totals::plus`, and `Totals` adds `Money`. `summingDouble` and `mapToDouble(...).sum()`
would be shorter and wrong: in `double`, `0.1 + 0.2` is `0.30000000000000004`. `Totals` starts at `NONE`, which
changes nothing it is added to, and its `plus` gives the same result however the sales are grouped. Those are the
two conditions for a stream to add in pieces, in parallel or not.

#### When a parallel stream pays

`ReportTimes` times the three forms on invented sales of 500 products, always the same ones. In the shell of
`./run object-oriented-programming/store-system shell`:

```text
$ cd .. && sh build.sh store-system && sh run-main.sh store-system ReportTimes
Totals per product, 500 products, median of 31 runs, 16 processors
    sales          loop        stream      parallel
      100      135.5 us      113.8 us     1042.8 us
    10000     2613.3 us     1807.2 us     3973.8 us
  1000000   160903.3 us   118742.3 us    56001.3 us
```

This is one of five runs in a row, the one with the middle time for the loop with a million sales, on a notebook with
an Intel Core i7-13620H, in the container, while other programs kept the processors busy. Your numbers will be
others. What was the same in the five runs is the shape:

- **With a hundred sales the parallel stream lost, and by a lot:** it took from 5 to 13 times as long as the stream.
  Splitting a list, handing the pieces to other threads and waiting for them costs more than the sums.
- **With ten thousand it still lost,** at 1.5 to 3.7 times the time of the stream. In two earlier runs, with the
  machine quieter, it was 1.1 and 2.6 times.
- **With a million it won,** in 46% to 73% of the time of the stream. That is far from a sixteenth: each piece
  builds a map of its own with the 500 products, the maps are merged, and the threads share the memory and, here, the
  processors with everyone else.
- **With ten thousand sales or more the plain stream was never slower than the loop.** One likely reason is that this
  loop asks the map twice for each sale, with `get` and with `put`, and `toMap` asks once.

A store with a counter has hundreds of sales a day. The menu uses the plain stream.

### The store file

`StoreFile` writes a store as text in UTF-8, one record per line. This is
[tests/files/festa.txt](tests/files/festa.txt), which the tests load:

```text
store-system 1
company;Bodega do Joãozin;none;none
product;Drink;Quentão do Pajé;38;6.5;13;200.0
product;Returnable drink;Guaraná Jurássico;20;4.0;0;600.0;0.5
product;Snack;Pé de Moleque Adulto;91;1.25;peanuts\; or so they say
customer;Noiva da Quadrilha;none;yes;none
customer;Noivo em Fuga;none;no;none
employee;12;Sinhá Sanfona;Forrozeira;none;none;1212.5;24/06/1980
sale;2026-06-23T19:05:00;Drink;Quentão do Pajé;12;unit price;78.0
sale;2026-06-23T19:40:10;Snack;Pé de Moleque Adulto;9;3 for the price of 2;7.5
sale;2026-06-24T00:15:59;Drink;Quentão do Pajé;2;unit price;13.0
end;10
```

The first line is the name of the format, a space and its version, which is 1. Then each line is a record,
with its fields separated by semicolons:

| Record | Fields, in order | How many |
|---|---|---|
| `company` | trade name, CNPJ, phone | one, on the second line |
| `product` | kind, name, stock, unit price, and the values of the kind: for a `Drink`, alcohol content and volume in ml; for a `Returnable drink`, the same two and the deposit; for a `Snack`, the filling | any |
| `customer` | name, CPF, whether they buy on credit (`yes` or `no`), phone | any |
| `employee` | id, name, role, phone, CPF, salary, hiring date | any |
| `sale` | date and time, kind, name of the product, units, rule, total | any |
| `end` | how many records come before it | one, on the last line |

- Numbers have a decimal point, amounts of money at most two decimals, and the date of a sale is
  `year-month-dayThour:minute:second`, in the time of the computer that sold.
- Inside a field, `\;` is a semicolon, `\\` a backslash, `\n` and `\r` the ends of a line. A backslash before
  anything else is a mistake.
- The program writes the records in the order of the table. It reads them in any order, as long as the
  company comes first and the end last.
- Line ends of Windows and the byte order mark that some editors write are accepted.
- Every line is checked as if it had been typed in a menu. The first one that breaks a rule stops the loading
  with its number, and the open store stays as it was.
- Saving writes to a file of the same name with `.tmp` at the end, waits for it to be on the disk and only then
  puts it in the place of the old one. If the program or the disk fails halfway, the old file is whole.

### Where a change goes

| To change | Look at |
|---|---|
| how a kind of product is priced | `priceFor` and `pricingRule` of its class |
| the prices of a day | a class that implements `PricingPolicy`, and the list `PRICES` of `ProductsMenu` |
| what happens when the stock changes | a class that implements `StockObserver`, and `MainMenu.open`, which adds it; only `Product.changeStock` changes the stock |
| the kinds of product | a class, and a constant in `ProductFactory` |
| what is reported about the sales | `SalesReport`, which gets a `List<Sale>` and returns a list, a map or a `Table`, and an option in `SalesMenu` |
| what a store file holds | `StoreFile`, with a new version in its first line |

The full explanation, with a comparison of interfaces and abstract classes in this store, is in
[Classes, inheritance and polymorphism](../notes/classes-inheritance-and-polymorphism.md#abstract-classes-and-interfaces);
the patterns are in [Design patterns](../notes/design-patterns.md),
the reports in [Collections, streams and lambdas](../notes/collections-streams-and-lambdas.md),
the exceptions are in [Exceptions and input validation](../notes/exceptions-and-input-validation.md), and the
layers, the file and the money in [Saving objects to files](../notes/saving-objects-to-files.md).

## Tests

```sh
./run object-oriented-programming/store-system test
```

- Nineteen recorded cases, in [tests/Program](tests/Program/), each a session typed into the menus; the
  [shared scripts](../README.md#shared-scripts) explain how they run.
  - `drinks`: listing, showing, selling, restocking and registering drinks works for drinks that exist and
    says when one does not.
  - `kinds`: the same quantity costs what the rule of each kind says, and a snack and a returnable drink
    registered through the menu get the data card of their kind.
  - `everything`: one table lists the products, the customers, the employees and the company.
  - `product-errors`: an unknown name, a sale of 0 and one larger than the stock, a negative restock, a
    name already taken and six values that break a rule each get a message, and the products stay as
    they were.
  - `bad-input`: words typed where the menus ask for numbers are refused one by one, and a blank customer
    name and a negative salary are not registered.
  - `save-prices`: the price table is saved to a file, and a missing folder, a negative quantity and a
    blank file name are reported.
  - `sales-report`: four sales, two of them of the same product, give the totals worked out by hand, and a sale
    that was refused is in none of them.
  - `save-and-load`: a store saved after one sale and loaded after a second one has the stock and the sales of
    the first.
  - `loaded-sales`: a store file written by hand gives its products, its people and its dated sales.
  - `load-errors`: a missing file, a file with a word in the place of a stock, a folder and a blank name are
    reported, and the open store stays as it was.
  - `export-sales`: the sales go to a CSV file, and a missing folder is reported.
  - `end-of-input`: the program closes by itself when the input ends in the middle of a sale.
  - `prices-of-the-day`: the same three units of each product with regular prices and at happy hour, three sales
    with three policies, and a policy that does not exist.
  - `stock-changes`: the warnings of a low stock and of a product that sold out, the log with a restock, and a
    loaded store that starts with an empty log and still warns.
  - `reports`: the reports of a store without sales and of the store in `festa.txt`, a request for the 0 largest
    sales, which is refused, and a sale of the last product that nobody had bought.
  - `customers`: registering a customer, listing them and changing the credit of one.
  - `employees`: hiring an employee and listing them.
  - `invalid-option`: an option that does not exist shows the menu again.
  - `exit-from-submenu`: option `1938` closes the program from a menu.

  The patterns changed the older cases in two ways only. The two new options of the products menu show in every
  case that opens it. And `drinks` typed 9 as an option that does not exist; now that 9 exists, it types 99, and
  the store gives the same answer. The reports added their four options to every case that opens the sales menu, and
  changed no other line.
- Unit tests, in [tests](tests/):
  - [PricingPolicyTest.java](tests/PricingPolicyTest.java) prices each kind with each policy by hand, and checks
    for up to 200 units that no policy charges less for more nor more than the regular prices. A policy that gives
    a negative total or no rule sells nothing.
  - [StockObserverTest.java](tests/StockObserverTest.java): what each observer hears and in which order, and that a
    refused sale tells nobody. An observer that fails, one that leaves during the warning and one that tries to sell
    change neither the sale nor what the others hear.
  - [ProductFactoryTest.java](tests/ProductFactoryTest.java) builds each kind from typed lines and from a record of a
    file and compares the two products.
  - [PricingTest.java](tests/PricingTest.java) prices each kind through `Priced`, compares the rule of
    the snacks with counting the snacks one by one for every quantity up to 100, and checks for each kind
    that zero units cost 0 and that more units never cost less.
  - [ProductTest.java](tests/ProductTest.java) checks the kind, the data card and the restocking of each
    kind through `Product`, and the alignment of the price table.
  - [PrintableTest.java](tests/PrintableTest.java) asks a drink, a returnable drink, a snack, two
    customers, an employee and the company for their kind, name and summary through `Printable`, and
    checks the table of everything.
  - [StoreTest.java](tests/StoreTest.java): the stock check of a drink, consecutive employee ids, the
    credit shown for a customer and a new customer that leaves the others as they were.
  - [ProductErrorsTest.java](tests/ProductErrorsTest.java) breaks each rule of the products and of the
    catalog once, expects the exception of that rule and its message, and checks that the stock and the
    catalog did not change; it also checks which exceptions are checked and which are not.
  - [InputAndPeopleTest.java](tests/InputAndPeopleTest.java) types words where `Input` reads numbers, and
    breaks the rules of customers, employees and the company; a refused employee takes no id.
  - [MoneyTest.java](tests/MoneyTest.java) adds ten times 0.1 in binary and in decimal, and writes amounts in
    two ways and reads them back.
  - [SalesTest.java](tests/SalesTest.java), with a clock that stands still, checks what a sale keeps, that a
    refused one is not recorded, the report and its order. After 300 random sales and restocks, the stock is
    what the sales say it should be, and the sales in another order give the same report.
  - [SalesReportTest.java](tests/SalesReportTest.java) has nine sales with the result of every report worked out by
    hand, among them a sale at midnight, ties, and a product that ran out. The loop, the stream and the parallel
    stream agree on 200 drawn sets of sales and on one of 20,000. The totals per kind, per day and per product add up
    to the whole, to the cent.
  - [StoreFileTest.java](tests/StoreFileTest.java) saves stores and reads them back identical: the sample one,
    one with the largest sale possible, and 200 whose names are made of separators, backslashes, line ends,
    accents and emoji. A file cut short at each of its bytes is refused, and 25 bad lines are reported with
    their number.
  - [TextFileTest.java](tests/TextFileTest.java) makes a write fail after a hundred thousand lines and finds
    the old file whole and no other; it also replaces a file through a symbolic link.
  - [SalesCsvTest.java](tests/SalesCsvTest.java) checks the header, the values and the quotation marks.
  - [LineTest.java](tests/LineTest.java) checks when colours are used and what they add to a line.
  - [PriceListTest.java](tests/PriceListTest.java) saves the price table to a temporary folder and reads
    it back, and checks that a missing folder and a negative quantity create no file.
- `check-layers.sh`, which fails if a class of the domain uses a menu, a file or the console, or a class of the
  files uses a menu or the console.
- `check-colours.sh`, which plays a session at a pseudo-terminal, at one with `NO_COLOR` set and into a file,
  and finds colours only in the first.
- The demo, which stops at the first step whose output is missing the line it is about.
- A build of the sources with `javac --release 8`, and the format check of the sources.

## Limitations

- The alcohol content is kept as the text typed, as in the sample `11,5`, and is not checked; nor are the
  CPF, the phone numbers and the hiring date.
- A number too large for an `int` gets the message for a word that is not a whole number.
- Closing the program does not save the store, and does not ask; nor does the program open the last file by
  itself.
- A save writes the whole store again, and nothing locks the file. With two programs on the same file, the last
  one to save wins.
- The step that replaces the file was checked on Linux, where it replaces an existing file at once. The folder
  itself is not forced to the disk, so after a power cut the old file may be the one that is there.
- The file that is being written has the name of the final one with `.tmp` at the end; a file of yours with that
  name would be overwritten.
- The sales of a file stand by themselves: loading does not compare them with the stock or with the products,
  so someone who edits the file can make them disagree.
- A sale has one product and no customer, and cannot be undone. A product cannot be removed, nor its price
  changed.
- A sale charges the deposit of a returnable drink, but the store takes no bottle back.
- An amount of money has at most two decimals, and a price is below a trillion.
- A spreadsheet may take an exported product whose name starts with `=` for a formula.
- The columns of the tables count characters, so a name with an emoji, or with an accent written as a separate
  character, shifts its row.
- A name with spaces works for products and customers, which read whole lines, but the search compares the
  whole name, case included.
- The company has no menu: it comes with the sample store or with a file.
- The option of the customers menu that changes the credit misses the closing `|` of its line.
- The prices of the day are not saved in the store file, and a store that was loaded starts with the regular ones.
  The sales keep the rule they were made with.
- The limit of the low stock is five units for every product, and the log of the stock starts empty each time a
  store is opened and is not saved.
- An observer of the stock that fails with an `Error`, such as running out of memory, does stop the sale, after the
  units left the stock.
- The reports read every sale each time, and none of them takes a period: there is no "this week".
- A day is a day of the calendar, so a sale after midnight goes to the next day even when the store is still open from
  the night before.
- A product sold under two kinds, which only a file edited by hand can have, is one row with the kind of the first
  sale in the totals per product, and counts for both kinds in the totals per kind.
- `ReportTimes` is a stopwatch with a median, and not a benchmark harness: it tells a factor of two, and not 5%.
- The sources compile for Java 8 and were run on Java 25 only.

## Beyond the assignment

- The list of everything in the store, through one call on `Printable`: option 4 of the main menu.
- A price table of every product for a quantity: option 6 of the products menu, as in the example above.
- The rule of each kind next to the total of a sale, for example `Total: 4 (3 for the price of 2)`.
- For each pattern, the code before it, the lines it added and removed, and when it would not have been worth it, in
  [Design patterns](#design-patterns).
- Observers that cannot break a sale, with tests that fail when the protection is taken out.
- A log of the sales and restocks: option 9 of the products menu.
- The time of the loop, the stream and the parallel stream, with the sizes at which the parallel one loses, in
  [When a parallel stream pays](#when-a-parallel-stream-pays).
- A scripted demo in sixteen steps, in which the program is closed and opened again between saving and loading:
  `./run object-oriented-programming/store-system demo`.
- The price table saved to a file: option 7 of the products menu.
- A note on checked and unchecked exceptions, with the choice made for each exception of the store, in
  [Exceptions and input validation](../notes/exceptions-and-input-validation.md#checked-and-unchecked-exceptions).
- Messages that say what to do next, such as `No product is named Corrote. Option 4 lists the products.`
- A check that the sources build for Java 8, in the test command.
- The totals per product, with the number of sales and of units: option 2 of the sales menu.
- The sales exported to CSV: option 3 of the files menu.
- Colours for titles, for what was done and for problems, at a terminal.
- The customers, the employees and the company in the store file, next to the products, the stock and the sales.
- A save that never leaves a half-written file, and a file that says when it was cut short.
- A check that each class keeps to its layer.
- A comparison of interfaces and abstract classes with code from the store, in the
  [concept note](../notes/classes-inheritance-and-polymorphism.md#interfaces-or-an-abstract-class).

## References

The ISBNs and where each entry was checked are in the
[object-oriented programming references](../../docs/references/object-oriented-programming.md).

- DEITEL, P. J.; DEITEL, H. M. Java: como programar. 8. ed. Pearson Prentice Hall, 2010.
- HORSTMANN, C. S.; CORNELL, G. Core Java, volume 1: fundamentos. 8. ed. Pearson Education do Brasil, 2010.
- GAMMA, E.; HELM, R.; JOHNSON, R.; VLISSIDES, J. Design patterns: elements of reusable object-oriented software.
  Addison-Wesley, 1995.
- WEISFELD, M. A. The object-oriented thought process. 3. ed. Addison-Wesley, 2009.
- ORACLE. The Java Language Specification, Java SE 25, chapters 8, 9 and 11, and sections 14.20, 15.7.4, 15.13 and
  15.27.
- ORACLE. Java SE 25 & JDK 25 API Specification: `InputMismatchException`, `Files`, `StandardCopyOption`,
  `FileChannel`, `BigDecimal`, `Thread.UncaughtExceptionHandler`, `ConcurrentModificationException`, `TreeMap`,
  `Comparator`, and the package `java.util.stream` with `Stream`, `Collectors` and `DoubleStream`.
- SHAFRANOVICH, Y. Common Format and MIME Type for Comma-Separated Values (CSV) Files. RFC 4180, 2005.
