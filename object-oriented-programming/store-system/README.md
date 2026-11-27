**English** · [Português](README.pt-BR.md)

# Store system

A small store in Java, with drinks, customers and employees kept in lists and a menu for each: register,
sell and restock drinks, register customers and change whether they can buy on credit, and hire employees.
It brings together classes, lists of objects and menus that call methods on them.

| | |
|---|---|
| Area | [Object-oriented programming](../README.md) |
| Language and tools | Java 25; JUnit 6 and google-java-format |
| Runs in | `java` |

## What it asks

- Model drinks, customers, employees and the company of a store, each in a class with its fields and a
  `toString`.
- Keep the drinks, the customers and the employees in lists, starting with sample data.
- Offer a main menu and a menu for each list: register, list and search drinks, sell and restock them;
  register and list customers and change their credit; hire and list employees.

## Contents

| File | What it holds |
|---|---|
| [Program.java](Program.java) | the sample data and the main menu |
| [Drink.java](Drink.java) | a drink and the drinks menu: register, sell, restock, list and show one |
| [Customer.java](Customer.java) | a customer and the customers menu: register, list and change the credit |
| [Employee.java](Employee.java) | an employee, with an id from a static counter, and the employees menu |
| [Company.java](Company.java) | the company of the store and methods to show companies |

Each menu has an option `1938` that closes the program at once.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run object-oriented-programming/store-system test     # build and run every test
./run object-oriented-programming/store-system run      # run the store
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

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Example

Showing one drink, with the empty lines of the menus squeezed by `cat -s`:

```text
$ printf '1\n5\nCorote\n0\n0\n' | ./run object-oriented-programming/store-system run | cat -s
|   Main menu|
|   1) Drinks menu.|
|   2) Customers menu.|
|   3) Employees menu.|
|   0) Exit|

|   Drinks menu|
|   1) Register a new drink.|
|   2) Sell a drink.|
|   3) Restock a drink.|
|   4) See the data of every registered drink.|
|   5) See the data of one drink.|
|   0) Back to the main menu.|
|   1938) Close Program|

|   Enter the name of the drink whose data you want to see: |

|   Data of drink |
|   Name: Corote|
|   Alcohol content: 100%|
|   Quantity: 500.0ml|
|   Price: 1.5|
|   Quantity in stock: 150|
...
|   Exiting...|
```

## Concepts

- **Classes and lists of objects.** `Program` keeps an `ArrayList` of each class, and the menus search them
  by name with `equals`.
- **`toString`.** Each class turns its object into the text the menus print.
- **Static members.** `Employee` numbers its objects with a static counter, read through the class name.

The full explanation is in
[Classes, inheritance and polymorphism](../notes/classes-inheritance-and-polymorphism.md).

## Tests

```sh
./run object-oriented-programming/store-system test
```

- Five recorded cases, in [tests/Program](tests/Program/): the drinks menu (list, show, sell, restock and
  register, with drinks that exist and one that does not), the customers menu (register, list and change
  the credit), the employees menu (hire and list), an invalid option and the exit from a menu with `1938`.
  The [shared scripts](../README.md#shared-scripts) explain how they run.
- Unit tests in [tests/StoreTest.java](tests/StoreTest.java): the stock check of a drink, consecutive
  employee ids, the credit shown for a customer and a new customer that leaves the others as they were.
- The format check of the sources.

## Limitations

- The company `bodega` is created with the sample data, but no menu uses it, and the methods of `Company`
  that show companies are never called.
- Each class has a `Scanner` of its own on the console. At a terminal this works; the `run` command and the
  tests go through `TerminalInput` so that it also works with input from a file.
- The menus read numbers with `nextInt` and `nextDouble`; an answer that is not a number stops the program
  with an `InputMismatchException`.
- A name with spaces works for drinks and customers, which read whole lines, but the search compares the
  whole name, case included.
- The option of the customers menu that changes the credit misses the closing `|` of its line.
