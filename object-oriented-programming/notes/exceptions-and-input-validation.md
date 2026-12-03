**English** · [Português](exceptions-and-input-validation.pt-BR.md)

# Exceptions and input validation

A method that cannot do its job has to tell its caller, and the caller has to decide what to do about it.
Java does this with exceptions: objects that a method throws and that travel up the calls until some code
catches them. This note follows them through the store of this area, where every rule of a product
becomes an exception and the menus turn each one into a message.

**Before reading:** classes, inheritance and interfaces, as in
[Classes, inheritance and polymorphism](classes-inheritance-and-polymorphism.md).
**In this repository:** the [store system](../store-system/README.md).

## Throwing and catching

`throw` stops a method at once and hands an exception object to the code that called it. If that code
runs the call inside a `try` block with a matching `catch`, the `catch` runs; if not, the caller stops
too, and the exception goes one call further up. A program whose `main` does not catch it ends with the
exception and its stack trace.

### Worked example: a sale of 151 bottles

The Corote has 150 bottles in stock, and someone asks for 151 in the products menu.

1. `ProductsMenu.sellProduct` calls `store.sell("Corote", 151)` inside a `try`. `Store.sell` finds the Corote
   and calls `product.checkSale(151)`, without a `try`.
2. `Product.checkSale` checks the amount, which is at least 1, then the stock, which is smaller than the amount,
   and throws:

   ```java
   public void checkSale(int amount) throws InsufficientStockException {
       ...
       Require.atLeast("quantity to sell", 1, amount);
       if (!checkStock(amount)) {
           throw new InsufficientStockException(name, stock, amount);
       }
   }
   ```

3. `Store.sell` stops at that call. The next one, `product.sell`, would take the bottles out, and it does not run, so
   the stock is still 150.
4. `Store.sell` has no `catch`, so the exception goes on, before a sale is recorded.
5. The exception reaches `sellProduct`, whose `catch` prints the message, and the menu shows itself again.

```mermaid
sequenceDiagram
    participant M as ProductsMenu.sellProduct
    participant S as Store.sell
    participant P as Product.checkSale
    M->>S: sell("Corote", 151)
    S->>P: checkSale(151)
    Note over P: amount ≥ 1: passes
    Note over P: 151 > stock 150
    P--)S: throws InsufficientStockException(available 150, requested 151)
    Note over S: no catch: no sale is recorded
    S--)M: the same exception
    Note over M: catch: "Less in stock than requested", "Sale not made."
```

## Checked and unchecked exceptions

Java sorts exceptions by their class. A subclass of `RuntimeException` (or of `Error`) is *unchecked*:
any method may throw it without saying so. Every other subclass of `Exception` is *checked*: a method that
can throw one must declare it with `throws`, and the compiler refuses a call to that method unless the
caller catches the exception or declares it too.

The store uses both kinds, with one rule: a value that breaks a rule of a class is unchecked, and an
operation that cannot be done with valid values is checked.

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

| Exception | Kind | Thrown when |
|---|---|---|
| `InvalidPriceException` | unchecked | a price, a deposit or a salary is negative, or an amount of money has more than two decimals |
| `InvalidQuantityException` | unchecked | a stock is negative, a volume is not above 0, a sale or a restock is of less than one unit, or a price is asked for a negative quantity |
| `InvalidNameException` | unchecked | a name, a trade name, a filling or a file name is blank |
| `UnknownProductException` | checked | no product of the catalog has the name typed |
| `DuplicateProductException` | checked | a product is added under a name the catalog already has |
| `InsufficientStockException` | checked | a sale asks for more units than the stock holds |
| `StoreFileException` | checked | a line of a store file does not follow the format; it wraps the message of the exception above that found the problem, with the number of the line |

The unchecked ones extend `IllegalArgumentException`, the exception the Java library throws for a bad
argument, and they come from the constructors and methods that check their arguments. Code that passes
valid values, like the sample data and the tests, never sees them, so it is not made to catch them; the
menus, which build objects from what someone typed, catch them. The checked ones can happen with every
argument valid: a sale of 151 is a valid quantity, the stock is just smaller. The compiler makes sure
that each caller of `Catalog.find`, `Catalog.add` and `Product.sell` plans for that.

`StoreException` is `abstract`, so a `catch (StoreException e)` would cover the four, but nothing throws
a `StoreException` that is not one of them.

## Validate first, then change

A failed operation should leave the objects as they were, so that the caller can try again. The store
gets this by checking every value before it changes anything:

- `Product.sell` checks the amount and the stock, and computes the total, before it takes units out.
- The `Employee` constructor checks the name and the salary before it takes the next id from the static
  counter. Taking the id first would leave a gap in the ids after a refused employee.
- `Catalog.add` looks for the name before it adds the product.
- `PriceList.save` builds the table, which checks the quantity, before it opens the file, so a negative
  quantity creates no file.

The tests check this after each failure: the stock, the size of the catalog and the next id are the
same as before.

## Input that is not a number

`Scanner.nextInt` throws `InputMismatchException` when the next word typed is not a whole number, and
leaves that word in the scanner. Reading again without dropping it fails again, forever. `Input.nextInt`
drops the whole line and asks once more:

```java
static int nextInt(Scanner in) {
    while (true) {
        try {
            return in.nextInt();
        } catch (InputMismatchException e) {
            System.out.print("|\n|   Type a whole number, not \"" + in.nextLine().trim() + "\": ");
        }
    }
}
```

With the lines `seis`, `2.5` and `6` typed, the first call throws and drops `seis`, the second throws and
drops `2.5` (a number, but not a whole one), and the third returns 6.

## Closing what was opened

A `Writer` on a file holds a handle of the operating system until it is closed. If an exception is thrown
between the opening and the closing, a plain call to `close` at the end never runs. A `try` statement
with a resource, *try-with-resources*, closes it whatever happens:

```java
try (Writer out = Files.newBufferedWriter(file, StandardCharsets.UTF_8)) {
    out.write("|   Price of " + quantity + " of each product|\n");
    out.write(table.toString());
}
```

It does the same as this form with `finally`, which runs after the `try` block whether it ended normally
or with an exception (this code is not in the repository):

```java
Writer out = Files.newBufferedWriter(file, StandardCharsets.UTF_8);
try {
    out.write("|   Price of " + quantity + " of each product|\n");
    out.write(table.toString());
} finally {
    out.close();
}
```

The first form is shorter, closes several resources in the reverse order of their opening, and keeps the
first exception when `close` throws another one. `PriceList.save` declares `IOException`, and
`FileQuestion.write`, which the menus call to write any file, catches it and says which file could not be
written. [Saving objects to files](saving-objects-to-files.md) goes on from here, with the store file.

The store does not close its `Scanner` on the console, which all the menus share: closing it closes
`System.in`, and no menu could read any more.

## Common mistakes

- **An empty `catch`.** `catch (Exception e) {}` hides the error and lets the program go on with wrong
  data. Catch the exceptions you can handle, and say what happened.
- **Catching too much.** `catch (Exception e)` around a whole menu also catches bugs such as a
  `NullPointerException`. The store catches the exact classes it expects.
- **Changing state before checking.** Taking units out of the stock and then finding that the amount was
  negative leaves a wrong stock behind.
- **Reading again without dropping the bad word.** A `catch (InputMismatchException e)` that only prints a
  message, inside a loop around `nextInt`, prints it forever.
- **Exceptions for the normal path.** `Catalog.contains` answers whether a name exists; calling `find`
  and catching `UnknownProductException` to find out would work, but reads as an error where there is none.

## Check yourself

1. Why does `Product.sell` declare `throws InsufficientStockException` but not
   `throws InvalidQuantityException`, although it can throw both?
2. In the worked example, which lines of `sell` run, and what would the stock be if `stock -= amount` came
   before the `if`?
3. Type `-3` when the products menu asks how many units to restock. Which class throws, which method
   catches, and what is printed?
4. Remove `in.nextLine()` from the `catch` of `Input.nextInt` in your head and type a word at the main
   menu. What happens?
5. Rewrite `PriceList.save` with `finally` and without try-with-resources. Where must the opening of the
   file go, so that `close` is never called on a writer that does not exist?

## References

The ISBNs and where each entry was checked are in the
[object-oriented programming references](../../docs/references/object-oriented-programming.md).

- DEITEL, P. J.; DEITEL, H. M. Java: como programar. 8. ed. Pearson Prentice Hall, 2010. Exception
  handling, checked and unchecked exceptions and `finally`, with exercises.
- HORSTMANN, C. S.; CORNELL, G. Core Java, volume 1: fundamentos. 8. ed. Pearson Education do Brasil, 2010.
  The same topics, for readers who already program.
- ORACLE. The Java Language Specification, Java SE 25: chapter 11, on exceptions and which ones are
  checked, and section 14.20, on `try`, `finally` and try-with-resources.
- ORACLE. Java SE 25 & JDK 25 API Specification: `InputMismatchException` and `Files`.
