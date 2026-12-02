**English** · [Português](README.pt-BR.md)

# Store system

A small store in Java that sells drinks, returnable drinks and snacks, keeps its customers and employees, adds
up its sales and saves everything to a text file, with a menu for each. Every product extends the abstract
class `Product` and implements the interfaces `Priced` and `Printable`, so the menus handle all of them
through the same calls, and each class answers those calls in its own way. The classes are split into three
layers, what the store is, its files and its menus, and the rules of each one have their tests.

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

## Contents

The domain, which knows no console and no file:

| File | What it holds |
|---|---|
| [Priced.java](Priced.java) | interface: the unit price, and the price of a quantity and its rule as default methods |
| [Printable.java](Printable.java) | interface: kind, name and summary, and a table of items of any class |
| [Product.java](Product.java) | abstract class: name, unit price and stock, selling, restocking and the data card; `kind`, `details` and `ownValues` are abstract |
| [Drink.java](Drink.java) | a drink: alcohol content and volume, at the unit price |
| [ReturnableDrink.java](ReturnableDrink.java) | a drink in a returnable bottle, with a deposit on each bottle |
| [Snack.java](Snack.java) | a snack with a filling, three for the price of two |
| [Catalog.java](Catalog.java) | the products of the store, each under a name of its own: add, find and list |
| [Customer.java](Customer.java), [Employee.java](Employee.java) and [Company.java](Company.java) | who buys, who works, with an id from a static counter, and who runs the store |
| [Sale.java](Sale.java) | a sale that was made: date, product, units, rule and total; it never changes |
| [SalesReport.java](SalesReport.java) and [ProductTotal.java](ProductTotal.java) | the list of sales and the totals per product, added up in loops |
| [Store.java](Store.java) | everything above in one object; `sell` takes the stock and records the sale |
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
| [FileQuestion.java](FileQuestion.java) | asks for the name of a file, writes it and reports what went wrong |
| [Line.java](Line.java) | a title, something done or a problem, with a colour at a terminal |

And the scripts:

| File | What it holds |
|---|---|
| [demo.sh](demo.sh) | a scripted session in twelve steps |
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
| register and list customers, or change who buys on credit | 2) Customers menu |
| hire and list employees | 3) Employees menu |
| see everything in one table | 4) See everything in the store |
| see every sale, or the totals per product | 5) Sales menu, options 1 and 2 |
| save the store, or open one that was saved | 6) Files menu, options 1 and 2 |
| take the sales to a spreadsheet | 6) Files menu, option 3 |

- A product is found by its whole name, with the same capital letters and accents. Prices and volumes have a
  decimal point, as in `8.9`.
- **Nothing is saved by itself.** Save the store before closing the program, with option 1 of the files menu,
  and load the file with option 2 next time. Loading replaces the open store, so save that one first if you
  want to keep it.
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

The sales of a store loaded from [tests/files/festa.txt](tests/files/festa.txt):

```text
$ printf '6\n2\nstore-system/tests/files/festa.txt\n0\n5\n2\n0\n0\n' | ./run object-oriented-programming/store-system run | grep -v '^|   [0-9]*) ' | cat -s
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
        +table(List~Sale~ sales)$ Table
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
- **Interfaces with default methods.** `Priced` declares `unitPrice` and gives `priceFor` and
  `pricingRule` a body: the unit price times the quantity. `Drink` keeps the defaults; `ReturnableDrink`
  and `Snack` override them.
- **Polymorphism.** `Store` only knows a `Catalog` of `Product`. A sale calls `product.sell(quantity)`, which
  calls `priceFor`, and the class of the object picks the body at run time. For three units, with a
  unit price $p$ and a deposit $d$:

  | Class | `priceFor(q)` | Product | `priceFor(3)` |
  |---|---|---|---|
  | `Drink` | $p \cdot q$ | Corote, $p = 1.5$ | 4.5 |
  | `ReturnableDrink` | $(p + d) \cdot q$ | Litrão Estupidamente Gelado, $p = 8.9$, $d = 1.5$ | 31.2 |
  | `Snack` | $p \cdot (q - \lfloor q / 3 \rfloor)$ | Pastel de Vento, $p = 2$ | 4 |

- **One call for every class.** `Printable.table` takes a list of `Printable` and asks each item for its
  kind, name and summary. Option 4 of the main menu puts products, customers, employees and the company
  in one `List<Printable>` and prints it. The store tells the kinds apart in two places only, where a product
  is created: the kind typed in the registration menu, or read from a file, picks the constructor.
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
  | `InvalidPriceException` | unchecked | the constructors of the products, of `Employee` and of `Sale`, and `Money.of` | a price, a deposit, a salary or a total is negative, a price is of a trillion or more, or an amount is not a number with at most two decimals |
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
| how a product is priced | `priceFor` and `pricingRule` of its class; nothing else computes a price |
| what happens when the stock changes | `Product.sell` and `Product.restock`; nothing else changes it |
| the kinds of product | a class, and the two places that create products: `ProductsMenu.readProduct` and `StoreFile.product` |
| what is reported about the sales | `SalesReport`, which gets a `List<Sale>` and returns a list or a `Table` |
| what a store file holds | `StoreFile`, with a new version in its first line |

The full explanation, with a comparison of interfaces and abstract classes in this store, is in
[Classes, inheritance and polymorphism](../notes/classes-inheritance-and-polymorphism.md#abstract-classes-and-interfaces);
the exceptions are in [Exceptions and input validation](../notes/exceptions-and-input-validation.md), and the
layers, the file and the money in [Saving objects to files](../notes/saving-objects-to-files.md).

## Tests

```sh
./run object-oriented-programming/store-system test
```

- Sixteen recorded cases, in [tests/Program](tests/Program/), each a session typed into the menus; the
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
  - [MoneyTest.java](tests/MoneyTest.java) adds ten times 0.1 in binary and in decimal, and writes amounts in
    two ways and reads them back.
  - [SalesTest.java](tests/SalesTest.java), with a clock that stands still, checks what a sale keeps, that a
    refused one is not recorded, the report and its order. After 300 random sales and restocks, the stock is
    what the sales say it should be, and the sales in another order give the same report.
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
- The sources compile for Java 8 and were run on Java 25 only.

## Beyond the assignment

- The list of everything in the store, through one call on `Printable`: option 4 of the main menu.
- A price table of every product for a quantity: option 6 of the products menu, as in the example above.
- The rule of each kind next to the total of a sale, for example `Total: 4 (3 for the price of 2)`.
- A scripted demo in twelve steps, in which the program is closed and opened again between saving and loading:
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
- WEISFELD, M. A. The object-oriented thought process. 3. ed. Addison-Wesley, 2009.
- ORACLE. The Java Language Specification, Java SE 25, chapters 8, 9 and 11, and section 14.20.
- ORACLE. Java SE 25 & JDK 25 API Specification: `InputMismatchException`, `Files`, `StandardCopyOption`,
  `FileChannel` and `BigDecimal`.
- SHAFRANOVICH, Y. Common Format and MIME Type for Comma-Separated Values (CSV) Files. RFC 4180, 2005.
