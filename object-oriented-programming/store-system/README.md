**English** · [Português](README.pt-BR.md)

# Store system

A small store in Java that sells drinks, returnable drinks and snacks and keeps its customers and
employees, with a menu for each. Every product extends the abstract class `Product` and implements the
interfaces `Priced` and `Printable`, so the menus handle all of them through the same calls, and each
class answers those calls in its own way: one call prices three units of every product, another lists
everything the store holds. Each class checks the values it is given and throws an exception of the store
when one breaks a rule or an operation cannot be done; the menus turn each exception into a message and
go on.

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

## Contents

| File | What it holds |
|---|---|
| [Program.java](Program.java) | the sample data, the main menu and the list of everything in the store |
| [Priced.java](Priced.java) | interface: the unit price, and the price of a quantity and its rule as default methods |
| [Printable.java](Printable.java) | interface: kind, name and summary, and a table of items of any class |
| [Product.java](Product.java) | abstract class: name, unit price and stock, selling, restocking and the data card; `kind` and `details` are abstract |
| [Drink.java](Drink.java) | a drink: alcohol content and volume, at the unit price |
| [ReturnableDrink.java](ReturnableDrink.java) | a drink in a returnable bottle, with a deposit on each bottle |
| [Snack.java](Snack.java) | a snack with a filling, three for the price of two |
| [Catalog.java](Catalog.java) | the products of the store, each under a name of its own: add, find and list |
| [ProductsMenu.java](ProductsMenu.java) | the products menu: register a product of any kind, sell, restock, list, show one, price them all and save the prices to a file |
| [PriceList.java](PriceList.java) | writes the price table to a text file, in a try-with-resources block |
| [Table.java](Table.java) | rows laid out in columns as wide as their widest cell, inside the frame of the menus |
| [Input.java](Input.java) | reads numbers from the console and asks again when a line is not one |
| [Require.java](Require.java) | the rules of the values: a name not blank, an amount of money of 0 or more, a quantity of at least a minimum, a measure above 0 |
| [StoreException.java](StoreException.java) and its three subclasses | checked exceptions: [UnknownProductException](UnknownProductException.java), [DuplicateProductException](DuplicateProductException.java) and [InsufficientStockException](InsufficientStockException.java) |
| [InvalidValueException.java](InvalidValueException.java) and its three subclasses | unchecked exceptions: [InvalidPriceException](InvalidPriceException.java), [InvalidQuantityException](InvalidQuantityException.java) and [InvalidNameException](InvalidNameException.java) |
| [Customer.java](Customer.java) | a customer and the customers menu: register, list and change the credit |
| [Employee.java](Employee.java) | an employee, with an id from a static counter, and the employees menu |
| [Company.java](Company.java) | the company of the store and methods to show companies |
| [demo.sh](demo.sh) | a scripted session in seven steps |

The main menu leads to the products, customers and employees menus, and its option 4 lists everything in
the store. Each menu has an option `1938` that closes the program at once.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run object-oriented-programming/store-system test     # build and run every test
./run object-oriented-programming/store-system run      # run the store
./run object-oriented-programming/store-system demo     # play a scripted session, without input
./run object-oriented-programming/store-system shell    # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

In the folder of the area, `object-oriented-programming`, with the tools listed in
[its README](../README.md#shared-scripts):

| System | Requirements | Build and run |
|---|---|---|
| Linux | a JDK 25, such as Temurin; the JUnit and google-java-format jars | `sh build.sh store-system && sh run-main.sh store-system Program` |
| macOS | the same, and GNU coreutils for `timeout` | the same |
| Windows | WSL, with the Linux requirements | the same |

`sh store-system/demo.sh` plays the demo after `sh build.sh store-system`. The native commands were
checked on Linux, inside the container, and not on macOS or Windows.

### Example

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

## Concepts

```mermaid
classDiagram
    class Priced {
        <<interface>>
        +unitPrice() double
        +priceFor(int quantity) double
        +pricingRule() String
        +money(double amount)$ String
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
        -double price
        -int stock
        +checkStock(int amount) boolean
        +sell(int amount) double
        +restock(int amount)
        +kind()* String
        #details()* String
        +toString() String
    }
    class Drink {
        -String alcoholContent
        -double volume
    }
    class ReturnableDrink {
        -double deposit
        +priceFor(int quantity) double
        +pricingRule() String
    }
    class Snack {
        -String filling
        +priceFor(int quantity) double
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
    ProductsMenu --> "*" Product
```

- **An abstract class.** `Product` holds what every product has: a name, a unit price and a stock, the
  stock check, selling and restocking. It cannot be instantiated: `kind` and `details` have no body, and
  each concrete class gives one. Its `toString` is `final` and builds the data card around `details`, so
  every card has the same shared lines and the lines of its own kind in the middle.
- **Interfaces with default methods.** `Priced` declares `unitPrice` and gives `priceFor` and
  `pricingRule` a body: the unit price times the quantity. `Drink` keeps the defaults; `ReturnableDrink`
  and `Snack` override them.
- **Polymorphism.** `ProductsMenu` only knows a `List<Product>`. A sale calls `product.sell(quantity)`,
  which calls `priceFor`, and the class of the object picks the body at run time. For three units, with a
  unit price $p$ and a deposit $d$:

  | Class | `priceFor(q)` | Product | `priceFor(3)` |
  |---|---|---|---|
  | `Drink` | $p \cdot q$ | Corote, $p = 1.5$ | 4.5 |
  | `ReturnableDrink` | $(p + d) \cdot q$ | Litrão Estupidamente Gelado, $p = 8.9$, $d = 1.5$ | 31.2 |
  | `Snack` | $p \cdot (q - \lfloor q / 3 \rfloor)$ | Pastel de Vento, $p = 2$ | 4 |

- **One call for every class.** `Printable.table` takes a list of `Printable` and asks each item for its
  kind, name and summary. Option 4 of the main menu puts products, customers, employees and the company
  in one `List<Printable>` and prints it. The menus tell the kinds apart in one place only: when a product
  is registered, the kind typed picks the constructor.
- **Static members.** `Employee` numbers its objects with a static counter, read through the class name.
- **Exceptions of the store.** A value that breaks a rule of a class throws an unchecked exception, a
  subclass of `InvalidValueException`, which extends `IllegalArgumentException`. An operation that cannot
  be done with valid values throws a checked one, a subclass of `StoreException`, which each caller has to
  catch or declare. Every check comes before any change, so a failed operation leaves the objects as they
  were.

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
      class StoreException {
          <<abstract>>
      }
  ```

  | Exception | Kind | Thrown by | When |
  |---|---|---|---|
  | `InvalidPriceException` | unchecked | the constructors of the products and of `Employee` | a price, a deposit or a salary is negative or not a number |
  | `InvalidQuantityException` | unchecked | the constructors of the products, `sell`, `restock`, `priceFor` | a negative stock, a volume not above 0, a sale or restock of less than one unit, a price for a negative quantity |
  | `InvalidNameException` | unchecked | the constructors of every class, the products menu | a blank name, trade name, filling or file name |
  | `UnknownProductException` | checked | `Catalog.find` | no product has the name typed |
  | `DuplicateProductException` | checked | `Catalog.add` | another product already has the name |
  | `InsufficientStockException` | checked | `Product.sell` | the stock holds fewer units than the sale asks for |

  `IOException` from writing the price table and `InputMismatchException` from a word where a number goes
  come from the Java library; the products menu and `Input` catch them.

The full explanation, with a comparison of interfaces and abstract classes in this store, is in
[Classes, inheritance and polymorphism](../notes/classes-inheritance-and-polymorphism.md#abstract-classes-and-interfaces);
the exceptions are in [Exceptions and input validation](../notes/exceptions-and-input-validation.md).

## Tests

```sh
./run object-oriented-programming/store-system test
```

- Ten recorded cases, in [tests/Program](tests/Program/), each a session typed into the menus; the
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
  - `customers`: registering a customer, listing them and changing the credit of one.
  - `employees`: hiring an employee and listing them.
  - `invalid-option`: an option that does not exist shows the menu again.
  - `exit-from-submenu`: option `1938` closes the program from a menu.
- Unit tests, in [tests](tests/):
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
  - [PriceListTest.java](tests/PriceListTest.java) saves the price table to a temporary folder and reads
    it back, and checks that a missing folder and a negative quantity create no file.
- The demo, which stops at the first step whose output is missing the line it is about.
- A build of the sources with `javac --release 8`, and the format check of the sources.

## Limitations

- The alcohol content is kept as the text typed, as in the sample `11,5`, and is not checked; nor are the
  CPF, the phone numbers and the hiring date.
- A number too large for an `int` gets the message for a word that is not a whole number.
- The end of the input, such as Ctrl-D at a terminal, still stops the program with a
  `NoSuchElementException`.
- A file name without a folder is saved in the folder the program runs in, which for `./run` is
  `object-oriented-programming`; the recorded case and the demo write in `build`, which Git ignores.
- A sale charges the deposit of a returnable drink, but the store takes no bottle back.
- Prices are `double` values, so totals carry the rounding of binary fractions; the menus print at most
  two decimals.
- The customers and employees menus live inside `Customer` and `Employee`, and the company has no menu;
  only the list of everything in the store shows it, and the methods of `Company` that show companies are
  never called.
- Each class with a menu has its own `Scanner` on the console. At a terminal this works; the `run` command,
  the demo and the tests go through `TerminalInput` so that it also works with input from a file.
- A name with spaces works for products and customers, which read whole lines, but the search compares the
  whole name, case included.
- The option of the customers menu that changes the credit misses the closing `|` of its line.

## Beyond the assignment

- The list of everything in the store, through one call on `Printable`: option 4 of the main menu.
- A price table of every product for a quantity: option 6 of the products menu, as in the example above.
- The rule of each kind next to the total of a sale, for example `Total: 4 (3 for the price of 2)`.
- A scripted demo in seven steps, two of them on errors and on the saved file:
  `./run object-oriented-programming/store-system demo`.
- The price table saved to a file: option 7 of the products menu.
- A note on checked and unchecked exceptions, with the choice made for each exception of the store, in
  [Exceptions and input validation](../notes/exceptions-and-input-validation.md#checked-and-unchecked-exceptions).
- Messages that say what to do next, such as `No product is named Corrote. Option 4 lists the products.`
- A check that the sources build for Java 8, in the test command.
- A comparison of interfaces and abstract classes with code from the store, in the
  [concept note](../notes/classes-inheritance-and-polymorphism.md#interfaces-or-an-abstract-class).

## References

The ISBNs and where each entry was checked are in the
[object-oriented programming references](../../docs/references/object-oriented-programming.md).

- DEITEL, P. J.; DEITEL, H. M. Java: como programar. 8. ed. Pearson Prentice Hall, 2010.
- HORSTMANN, C. S.; CORNELL, G. Core Java, volume 1: fundamentos. 8. ed. Pearson Education do Brasil, 2010.
- WEISFELD, M. A. The object-oriented thought process. 3. ed. Addison-Wesley, 2009.
- ORACLE. The Java Language Specification, Java SE 25, chapters 8, 9 and 11, and section 14.20.
- ORACLE. Java SE 25 & JDK 25 API Specification: `InputMismatchException` and `Files`.
