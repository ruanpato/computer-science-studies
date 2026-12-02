**English** · [Português](saving-objects-to-files.pt-BR.md)

# Saving objects to files

The objects of a program live in memory and are gone when it ends. To find them again, the program has to
turn them into bytes of a file and, another day, turn those bytes back into equal objects. This note
follows the store of this area through that trip: where the code that does it belongs, what the file looks
like, what can go wrong when it is read, and how to replace it without ever losing the old one.

**Before reading:** classes and interfaces, as in
[Classes, inheritance and polymorphism](classes-inheritance-and-polymorphism.md), and exceptions and
try-with-resources, as in [Exceptions and input validation](exceptions-and-input-validation.md).
**In this repository:** the [store system](../store-system/README.md).

## Three layers

A class that sells a product, asks for its name at the console and writes it to a file has three reasons
to change. The store keeps them apart in three layers, and each layer may use only the ones below it:

```mermaid
flowchart TD
    M["menus: ProductsMenu, SalesMenu, FilesMenu...<br>ask, print, catch the exceptions"]
    F["files: StoreFile, SalesCsv, TextFile...<br>objects to lines and lines to objects"]
    D["domain: Product, Catalog, Sale, Store...<br>what the store is and its rules"]
    M --> F
    M --> D
    F --> D
```

`Product` does not know that there is a file, and `StoreFile` does not know that there is a menu. So the
rules of a sale are tested without typing anything, and the same `Store` could be shown by a window
instead of a menu. The rule is easy to break without noticing, with one `System.out.println` in the wrong
class, so the store checks it: `check-layers.sh` compiles the domain alone, then the files with the domain
only, then the menus. A class of the domain that mentioned a menu would not compile.

### Worked example: a sale

1. `ProductsMenu` asks for a name and a quantity and calls `store.sell("Corote", 10)`.
2. `Store.sell` finds the product, which checks the stock and takes out 10 units, and keeps a `Sale` with
   the date, the rule and the total. It prints nothing.
3. The menu prints the total of the `Sale` it got back, or the message of the exception.
4. Later, `FilesMenu` passes the whole `Store` to `StoreFile.save`, which reads it through its public
   methods.

## A text format

The store writes one line per object, and the first word says which kind of record it is:

```text
store-system 1
company;Bodega do Joãozin;none;none
product;Snack;Pé de Moleque Adulto;91;1.25;peanuts\; or so they say
sale;2026-06-23T19:40:10;Snack;Pé de Moleque Adulto;9;3 for the price of 2;7.5
end;3
```

Three decisions in these lines are worth copying:

- **A name and a version first.** A program that finds `store-system 2` knows that it cannot read the rest,
  and says so, instead of misreading it.
- **The end is marked and counted.** A text file cut in the middle is still a text file. Without the last
  line, a copy that stopped after the product would load as a store that never sold anything.
- **Numbers and dates have one form.** `1.25` and `2026-06-23T19:40:10` are written the same way in Brazil
  and in the United States, whatever the language of the system.

### A separator inside a field

The filling of that snack has a semicolon, which is also what separates the fields. The writer puts a
backslash before it, and since the backslash now means something, a backslash is written twice:

| In the object | In the file |
|---|---|
| `;` | `\;` |
| `\` | `\\` |
| the end of a line | `\n` or `\r` |
| any other character | itself |

The reader goes through the line once, character by character. After `peanuts` it finds a backslash, looks
at the next character, `;`, and adds it to the field instead of closing the field. Splitting the line with
`line.split(";")` would have cut the filling in two.

The test of a format is the round trip: for every object $x$,

$$
\mathrm{load}(\mathrm{save}(x)) = x
$$

`StoreFileTest` checks it for two hundred stores whose names are made of semicolons, backslashes, ends of
line, accents and emoji.

### Characters and bytes

A file holds bytes, and an *encoding* says which bytes stand for each character. In UTF-8, `ã` is the two
bytes `C3 A3`; in ISO 8859-1 it is the single byte `E3`. A file written in one and read in the other shows
the wrong letters or fails. `new FileReader(name)` uses the default encoding of Java, which before Java 18
depended on the system, so the store always names the one it wants:
`Files.newBufferedReader(file, StandardCharsets.UTF_8)`. That reader also throws a
`MalformedInputException` when the bytes are not UTF-8, instead of putting another character in their place.

## Reading what someone else wrote

Whoever can open a text file can edit it. The reader therefore treats each line as it treats what is typed
in a menu:

1. The first line must have the name of the format and a version it knows.
2. Each line is split into fields, and the kind of record says how many there must be.
3. Each field is converted, to a whole number, to an amount or to a date.
4. The constructor of the class checks its own rules. `new Snack(...)` refuses a negative stock here for the
   same reason, and with the same exception, as in the registration menu.
5. The last line must count the records that were read, and be the last one.

Each failure becomes a `StoreFileException` with the number of the line:

```text
Line 4: The stock must be a whole number, not "a few".
```

The reader builds a new `Store` as it goes, and the menu changes to it only if the last line was reached. A
file with a mistake on its last line leaves the open store as it was, and not half replaced: validate
first, then change.

## Replacing a file in one step

The obvious way to save is to open the file and write. But opening a file for writing empties it at once.
If the program stops before the end, because the disk is full or the battery is empty, the old store is
gone and the new one is incomplete.

`TextFile.replace` never opens the old file for writing:

```mermaid
sequenceDiagram
    participant P as TextFile.replace
    participant T as store.txt.tmp
    participant F as store.txt
    Note over F: the old store
    P->>T: write every line
    P->>T: force: wait until the bytes are on the disk
    Note over F: still the old store
    P->>F: move store.txt.tmp over store.txt, atomically
    Note over F: the new store
```

*Atomic* means that nobody can see the move half done: whoever opens `store.txt` finds the old file or the
new one. If any step before the move fails, the temporary file is removed and the old one was never
touched.

```java
Files.move(copy, target, StandardCopyOption.ATOMIC_MOVE);
```

Both files have to be in the same folder, because a move between two disks is a copy followed by a
deletion, and cannot be atomic. Java then throws an `AtomicMoveNotSupportedException`. Whether an atomic
move replaces a file that exists is left by Java to the system; on Linux it does.

### Worked example: the encoder fails

`TextFileTest` saves a hundred thousand good lines followed by one that has half of an emoji, which no
bytes in UTF-8 can stand for. Most of the lines are already in `menu.txt.tmp` when the encoder throws. The
test then finds in the folder a single file, `menu.txt`, with the old menu.

## Money in decimal

A `double` keeps a number as a sum of powers of 2, and most amounts of money are not one. The `double`
closest to 0.1 is

$$
0.1000000000000000055511151231257827021181583404541015625
$$

and the differences add up: ten times `0.1` gives `0.9999999999999999`, and three bottles at 8.9 with a
deposit of 1.5 give `31.200000000000003`. On a screen with two decimals nobody notices. In a file, the next
program reads exactly what was written, and a total no longer matches the sum of its sales.

`Money` keeps the amount in a `BigDecimal`, an integer and a number of decimal places: 8.90 is
$890 \cdot 10^{-2}$. Sums and products by a whole number are exact:

$$
3 \cdot 890 + 3 \cdot 150 = 3120 \quad\Rightarrow\quad 3120 \cdot 10^{-2} = 31.20
$$

Two details matter. `new BigDecimal("8.9")` reads the text, and `new BigDecimal(8.9)` would bring along the
error of the `double`. And `equals` of `BigDecimal` says that 2.0 and 2.00 are different, because they have
different numbers of decimal places; `Money` always keeps two, so that equal amounts are equal.

## Common mistakes

- **Splitting without escaping.** `line.split(";")` works until the first name with a semicolon, and then
  every field after it is one place to the right.
- **Writing with the encoding of the system.** The file is fine on the machine that wrote it.
- **Formatting numbers for people in a file for programs.** `String.format("%.2f", 1.5)` writes `1,50` on a
  computer in Portuguese, and the program cannot read its own file.
- **Loading into the open objects.** Adding each record to the store on the screen while reading leaves a
  mixture behind when line 40 is wrong.
- **Testing only that saving works.** A file that nobody loaded is not known to hold anything.

## Check yourself

1. Write by hand the line of a snack named `Pão; queijo`, with the filling `C:\queijo`, 3 in stock, at 2.5.
   Save a store with it and compare.
2. `festa.txt` is cut after the line of the last sale. Which exception is thrown, with which line number,
   and what would happen if the format had no `end` record?
3. The program is killed between `force` and `move`. Which two files are in the folder, what does each one
   hold, and what happens to the second at the next save?
4. Why does `check-layers.sh` compile the domain in a folder of its own instead of with everything else?
5. Which of these prices does a `double` keep exactly: 0.5, 1.25, 8.9? Write each one as a sum of powers
   of 2.
6. A new kind of product is sold by weight. Which method of `StoreFile` changes, and why can no method of the
   product itself choose the class to build?

## References

Where each entry was checked is in the
[object-oriented programming references](../../docs/references/object-oriented-programming.md).

- DEITEL, P. J.; DEITEL, H. M. Java: como programar. 8. ed. Pearson Prentice Hall, 2010. For the
  classes, the interfaces and the exceptions that this note starts from.
- WEISFELD, M. A. The object-oriented thought process. 3. ed. Addison-Wesley, 2009. For deciding which class
  has which responsibility.
- ORACLE. Java SE 25 & JDK 25 API Specification: `Files`, `StandardCopyOption` and `FileChannel`, on
  reading, forcing to the disk and moving; `BigDecimal`, on decimal arithmetic.
- SHAFRANOVICH, Y. Common Format and MIME Type for Comma-Separated Values (CSV) Files. RFC 4180, 2005. The
  other usual answer to a separator inside a field: quotation marks.
