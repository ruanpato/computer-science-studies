**English** · [Português](README.pt-BR.md)

# Object-oriented programming

Programs in Java on classes and objects, encapsulation, composition, inheritance, polymorphism and
interfaces, from first console exercises to a zoo, a payroll and a small store with menus. Each program is
small enough to read in one sitting, and together they show the same ideas several times over.

| | |
|---|---|
| Area | Object-oriented programming |
| Language and tools | Java 25; google-java-format and JUnit 6; two small C files |
| Runs in | `java` |

## What it asks

A set of exercises, each a folder with its own classes and, in most of them, a `main` method that tries
them out:

- read values from the console and print them back;
- model a thing as a class with fields and methods: a bank account, a material in stock, a tweet;
- build objects out of other objects: a student enrolled in courses, a medicine with its laboratory;
- build class hierarchies and override methods: animals of a zoo, monthly and weekly publications, a user
  that is a person;
- call methods through a superclass or an interface: a payroll over kinds of employees, shapes with an area;
- keep lists of objects behind menus: the zoo, the publications and a store of drinks, customers and
  employees.

## Contents

| Folder | Main class | What it shows |
|---|---|---|
| [exercises/input](exercises/input/) | `Scan`, `Test1` | reading numbers and text from the console with `Scanner` |
| [exercises/bank-account](exercises/bank-account/) | `Program` | a class with fields and a method, `Account`, driven by a menu |
| [exercises/arrays](exercises/arrays/) | `JArray` | reading an array and adding up its values |
| [exercises/students-and-courses](exercises/students-and-courses/) | `Program` | composition: a `Student` holds the `Course` objects it is enrolled in |
| [exercises/quadratic-equation](exercises/quadratic-equation/) | `Program` | a class that computes the roots of a quadratic equation; does not build |
| [exercises/review](exercises/review/) | none | encapsulation: `Material` and `Tweet`, with private fields, getters and setters |
| [classes-and-objects](classes-and-objects/) | none | composition: a `Medicine` with a `Laboratory` and an expiry `Date`; does not build |
| [store-system](store-system/) | `Program` | a store of drinks, customers and employees in lists, with a menu for each |
| [inheritance/zoo](inheritance/zoo/) | `TestAnimals` | inheritance: `Mammal` and `Fish` extend `Animal`, managed through menus |
| [inheritance/publications](inheritance/publications/) | `Test` | overriding: a `WeeklyPublication` computes its annual fee in its own way |
| [inheritance/payroll](inheritance/payroll/) | `Main`, `Ternary` | `User` extends `Person` and overrides `toString`; the conditional operator |
| [inheritance/payroll/company](inheritance/payroll/company/) | `Payroll` | polymorphism: a payroll over an abstract `Employee` and its three kinds |
| [inheritance/payroll/shapes](inheritance/payroll/shapes/) | none | an interface for shapes with an area; does not build |
| [inheritance/payroll/actual-assignment](inheritance/payroll/actual-assignment/) | `TestAnimals`, `Program` | another version of the animal hierarchy, with protected fields |
| [inheritance/payroll/eclipse-test](inheritance/payroll/eclipse-test/) | `TestAnimals`, `HelloWorld` | the same animal hierarchy and a first program, in the layout of Eclipse projects |

`inheritance/payroll` also holds `ternary.c` and `ternary_2.c`, the conditional operator in C. They are not
part of the tests of this work; they build with GCC in the `c-cpp` image.

## How to run

### In a container

The whole folder is one work. From the root of the repository (see the
[running guide](../docs/running.md) for the first-time setup):

```sh
./run object-oriented-programming test     # build and run every test
./run object-oriented-programming shell    # open a shell in the java image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

`build.sh` compiles each folder with `javac -Xlint:all -Werror` into `build/<folder>` and checks that the
folders that do not build are exactly the ones in `known-build-failures.txt`. One program by hand, in the
shell of the image:

```sh
sh build.sh && java -cp build/store-system Program
```

### Natively

In this folder, with a JDK 25, the JUnit Platform Console Standalone jar and google-java-format, in the
versions of the [java image](../containers/README.md):

| System | Requirements | Build and run |
|---|---|---|
| Linux | a JDK, for example Temurin 25; the two jars | `sh build.sh && sh run-tests.sh && JUNIT_JAR=<jar> sh run-unit-tests.sh` |
| macOS | a JDK, for example Temurin 25; the two jars; GNU coreutils, for `timeout` | the same |
| Windows | WSL with the Linux requirements | the same |

`check-format.sh` calls the command `google-java-format`; the java image provides it as a small script that
runs the jar. The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Example

```text
$ sh build.sh > /dev/null && java -cp build/inheritance/payroll Main
Age: 15 Name: Priscila
Age: 18 Name: Pedro Email: [removed]
Pedro is older!
Access granted!
```

## Concepts

- **Class and object.** A class declares fields and methods; each object made with `new` has its own
  fields. `Account` has a balance, and `withdraw` changes the balance of the account it is called on.
- **Encapsulation.** Private fields reached through getters and setters let a class decide how its data
  changes: `Material` only takes stock out when there is enough of it.
- **Composition.** An object can hold other objects: a `Student` keeps an array of `Course`, and closing a
  course changes the object the student holds.
- **Inheritance and overriding.** A subclass reuses the fields and methods of its superclass and can
  replace a method: `WeeklyPublication` overrides `calculateAnnualFee`, and `User` overrides `toString`
  and calls the one of `Person` with `super`.
- **Polymorphism.** A variable of a superclass type can hold an object of any subclass, and a call runs
  the method of the object's own class: `Payroll.calculatePayroll(Employee)` gets the benefits of a
  programmer, an analyst or a manager without knowing which one it has.
- **Abstract classes and interfaces.** `Employee` is abstract and leaves `defineBenefits` to its
  subclasses; `AreaCalculable` is an interface that each shape should implement.
- **Static members.** A static field belongs to the class: `Employee` of the store numbers its objects
  with a static counter.

The full explanation is in
[Classes, inheritance and polymorphism](notes/classes-inheritance-and-polymorphism.md).

## Tests

```sh
./run object-oriented-programming test
```

The test of the work runs three scripts after the build:

- [run-tests.sh](run-tests.sh) runs each program on the recorded inputs next to it and compares what it
  prints with the recorded output: `store-system/tests/Program/drinks.in` is an input of the main class
  `Program` of `store-system`, and `drinks.expected` what it prints. There are 27 cases, which go through
  the menus of every program that builds. A failure shows the case and the first lines of the difference.
  - The programs run through [test-support/TerminalInput.java](test-support/TerminalInput.java), which
    hands the input over one line at a time, as a terminal does. Several programs read the console through
    more than one `Scanner`; from a file, the first one would read every line.
  - They run with an English locale, so numbers are read and printed with a decimal point.
  - The output is compared without the escape sequence that clears the screen. A program that stops with an
    exception leaves `[exit status N]` as the last line.
  - `sh run-tests.sh --record`, after `sh build.sh`, writes the `.expected` files from the programs.
- [run-unit-tests.sh](run-unit-tests.sh) compiles the JUnit tests in the `tests` folder of each program
  folder and runs them with the JUnit console launcher: 25 tests in nine folders, on the behaviour that
  each `main` demonstrates (withdrawals, enrolments, access checks, the payroll, the annual fees, the legs
  and environments of animals, the stock, ids and customers of the store).
- [check-format.sh](check-format.sh) checks that every Java source is formatted by
  `google-java-format --aosp`, and `sh check-format.sh --fix` formats them.

## Limitations

- Three folders do not build as they were written, and are listed in `known-build-failures.txt`:
  - `classes-and-objects`: `Medicine.java` has a stray `;` inside a call (line 71); the constructors and
    methods are private, and `Date` is built from strings while its constructor takes numbers.
  - `exercises/quadratic-equation`: `Program.main` has no return type and is not `static`. In
    `Bhaskara`, `(-b - delta) / 2 * this.a` divides by 2 and then multiplies by `a`, and a negative
    discriminant gives `NaN`.
  - `inheritance/payroll/shapes`: the shapes do not implement the method of `AreaCalculable`, and `Test`
    is empty.

  `Medicine.java` and `quadratic-equation/Program.java` do not parse, so the format check leaves them out.
- The programs that read through several `Scanner` objects work at a terminal, but not with their input
  redirected from a file (`java Program < input`): the first scanner reads ahead and the others find
  nothing. The tests go through `TerminalInput` for this reason.
- The menus read numbers with `nextInt`; an answer that is not a number stops the program with an
  `InputMismatchException`.
- `Company` of the payroll holds ten employees; the eleventh registration stops the program with an
  `ArrayIndexOutOfBoundsException`. A `Student` holds four courses in the same way.
- `JArray` declares `largest` and `smallest` and has a second loop with an empty body; it prints only the
  sum.
- In the store, the company `bodega` is created but no menu uses it, and the option that changes how
  reliable a customer is misses the closing `|` of its line.
- The zoo and the publications clear the screen with an ANSI sequence, which a terminal without ANSI
  support prints as text.
- The messages are in English; the sample data, such as the names of animals, colours and environments
  (`Amarelo`, `Terra`, `Mar`), stays in Portuguese.
- `inheritance/payroll` mixes several exercises in one folder, and `actual-assignment` and
  `eclipse-test/animals` hold two copies of the same hierarchy.
