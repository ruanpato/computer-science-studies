**English** · [Português](README.pt-BR.md)

# Object-oriented programming

Programs in Java on classes and objects, encapsulation, composition, inheritance, polymorphism and
interfaces, from first console exercises to a zoo, a payroll and a small store with menus. Each folder below
is a work of its own, with its README, its tests and its commands.

| Work | What it shows | Main classes | Runs in |
|---|---|---|---|
| [exercises](exercises/README.md) | console input, a bank account, arrays, students and courses, getters and setters | several, one per exercise | `java` |
| [classes-and-objects](classes-and-objects/README.md) | composition: a medicine with a laboratory and an expiry date; does not build | none | `java` |
| [store-system](store-system/README.md) | a store of drinks, snacks, customers and employees, with a menu for each: an abstract product, the interfaces `Priced` and `Printable`, a price that each kind of product computes its own way, exceptions of its own for invalid values and failed operations, sales with six reports made of collections and streams, a text file that keeps it all, and the patterns Strategy, Observer and Factory Method | `Program`, `Product`, `Store` | `java` |
| [inheritance/zoo](inheritance/zoo/README.md) | `Mammal` and `Fish` extend `Animal`, managed through menus | `TestAnimals` | `java` |
| [inheritance/publications](inheritance/publications/README.md) | a weekly publication overrides how the annual fee is computed | `Test` | `java` |
| [inheritance/payroll](inheritance/payroll/README.md) | a user that is a person, a polymorphic payroll, an interface for shapes, two animal hierarchies | several | `java` |

From the root of the repository:

```sh
./run object-oriented-programming/store-system test    # build and run every test of one work
./run object-oriented-programming/store-system run     # run its program
```

The full explanation is in
[Classes, inheritance and polymorphism](notes/classes-inheritance-and-polymorphism.md): classes and
objects, encapsulation, composition, inheritance and overriding, polymorphism, abstract classes and
interfaces and static members, each with an example from these works.
[Exceptions and input validation](notes/exceptions-and-input-validation.md) follows the exceptions of the
store: throwing and catching, checked and unchecked exceptions, validating before changing, input that is
not a number and try-with-resources.
[Saving objects to files](notes/saving-objects-to-files.md) follows the same store to a text file and back:
layers, a text format, reading what someone else edited, replacing a file in one step and money in decimal.
[Design patterns](notes/design-patterns.md) explains Strategy, Observer and Factory Method with the prices of the
day, the warnings about the stock and the creation of products in that store.
[Collections, streams and lambdas](notes/collections-streams-and-lambdas.md) is about its reports: lists, sets and maps,
conditions and orders as values, grouping and adding up, and when a parallel stream loses.

The books and manuals are in the
[object-oriented programming references](../docs/references/object-oriented-programming.md).

## Shared scripts

The works share the scripts in this folder. Each one takes the folder of a work, such as `store-system`
or `inheritance/zoo`, and without it acts on every work; the `work.toml` of each work calls them.

| Script | What it does |
|---|---|
| [build.sh](build.sh) | compiles each folder with `javac -Xlint:all -Werror` into `build/<folder>`, and checks that the folders that do not build are exactly the ones in [known-build-failures.txt](known-build-failures.txt) |
| [run-tests.sh](run-tests.sh) | runs each program on the recorded inputs in the `tests/<MainClass>/` folders and compares what it prints with the recorded output; `--record` writes the outputs |
| [run-unit-tests.sh](run-unit-tests.sh) | compiles and runs the JUnit tests in the `tests` folder of each program folder |
| [check-format.sh](check-format.sh) | checks that the Java sources are formatted by `google-java-format --aosp`; `--fix` formats them |
| [test-work.sh](test-work.sh) | runs the three scripts above for one work |
| [run-main.sh](run-main.sh) | runs a main class with standard input attached |

The programs run through [test-support/TerminalInput.java](test-support/TerminalInput.java), which hands
the input over one line per read, as a terminal does. Several programs read the console through more than
one `Scanner`; with input from a file or a pipe, the first one would otherwise read every line.

Natively, in this folder, with a JDK 25, the JUnit Platform Console Standalone jar and google-java-format,
in the versions of the [java image](../containers/README.md):

```sh
sh build.sh && JUNIT_JAR=<path to the jar> sh test-work.sh store-system
```

On Windows, run it in WSL. The native commands were checked on Linux, inside the container, and not on
macOS or Windows.
