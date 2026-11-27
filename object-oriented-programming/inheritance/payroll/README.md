**English** · [Português](README.pt-BR.md)

# Payroll and other inheritance exercises

A folder of Java exercises on inheritance and polymorphism: a user that is a person, a payroll that pays
programmers, analysts and managers through their abstract superclass, an interface for shapes, two copies
of an animal hierarchy and the conditional operator, in Java and in C.

| | |
|---|---|
| Area | [Object-oriented programming](../../README.md) |
| Language and tools | Java 25; JUnit 6 and google-java-format; two C files |
| Runs in | `java` |

## What it asks

- Extend a person into a user with an e-mail and a password, override `toString`, compare ages and check
  an access.
- Compute a payroll through an abstract `Employee`: each kind of employee defines its own benefits, and the
  payroll calls them without knowing the kind.
- Declare an interface for shapes with an area, implemented by a circle, a square and a rectangle.
- Build an animal hierarchy with protected fields, and print a camel, a shark and a bear.
- Choose between values with the conditional operator `?:`.

## Contents

| Folder | Main classes | What it holds |
|---|---|---|
| [.](./) | `Main`, `Ternary` | `Person` and `User`, which extends it; `Ternary` prints one of three words for a number below 4, at least 7, or in between |
| [company](company/) | `Payroll` | the abstract `Employee`, `Programmer`, `Analyst` and `Manager`, a `Company` that registers them, and the payroll menu |
| [shapes](shapes/) | none | `AreaCalculable` and the shapes that should implement it; does not build |
| [actual-assignment](actual-assignment/) | `TestAnimals`, `Program` | `Animal`, `Mammal` and `Fish` with protected fields; `Program` has an empty `main` |
| [eclipse-test/animals/src](eclipse-test/animals/src/) | `TestAnimals` | the same animal hierarchy, in the layout of an Eclipse project |
| [eclipse-test/hello/src](eclipse-test/hello/src/) | `HelloWorld` | a first program and an empty interface, `HelloScreen` |

[ternary.c](ternary.c) is `Ternary` in C, and [ternary_2.c](ternary_2.c) prints `Male`, `Female` or
`Other` from the first letter of a line.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time
setup):

```sh
./run object-oriented-programming/inheritance/payroll test                  # build and run every test
./run object-oriented-programming/inheritance/payroll run company Payroll   # run one program
./run object-oriented-programming/inheritance/payroll shell                 # open a shell in the same image
```

`run` takes the folder of the program, when it is not this one, and its main class: `Main`, `Ternary`,
`company Payroll`, `actual-assignment TestAnimals`, `actual-assignment Program`,
`eclipse-test/animals/src TestAnimals` or `eclipse-test/hello/src HelloWorld`. On Windows PowerShell, use
`.\run.ps1` with the same arguments.

The C files are not built by this work, whose image has no C compiler. With GCC, in this folder:
`gcc -o /tmp/ternary ternary.c && echo 7 | /tmp/ternary`.

### Natively

In the folder of the area, `object-oriented-programming`, with the tools listed in
[its README](../../README.md#shared-scripts):

| System | Requirements | Build and run |
|---|---|---|
| Linux | a JDK 25, such as Temurin; the JUnit and google-java-format jars | `sh build.sh inheritance/payroll && sh run-main.sh inheritance/payroll company Payroll` |
| macOS | the same, and GNU coreutils for `timeout` | the same |
| Windows | WSL, with the Linux requirements | the same |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Example

A manager with a salary of 1000 and a bonus of 200, then the exit:

```text
$ printf '3\n1000\n200\n4\n' | ./run object-oriented-programming/inheritance/payroll run company Payroll
1 - Programmer
2 - Analyst
3 - Manager
4 - Exit
Choose the option:
Enter the salary
Enter the bonus: 
Total salary: 1200.0
1 - Programmer
2 - Analyst
3 - Manager
4 - Exit
Choose the option:
```

## Concepts

- **Inheritance and `super`.** `User` extends `Person`, and its `toString` adds the e-mail to the one of
  `Person`.
- **Polymorphism.** `Payroll.calculatePayroll(Employee)` calls `defineBenefits` on whatever kind of employee
  it gets; each subclass answers with its own rule.
- **Abstract classes and interfaces.** `Employee` is abstract, and the shapes promise to implement
  `AreaCalculable`, which the compiler checks.
- **Protected fields.** In `actual-assignment`, the fields of `Animal` are `protected`, so the subclasses
  print them directly.

The full explanation is in
[Classes, inheritance and polymorphism](../../notes/classes-inheritance-and-polymorphism.md), with the
payroll as a worked example.

## Tests

```sh
./run object-oriented-programming/inheritance/payroll test
```

- Ten recorded cases, in the `tests/<MainClass>/` folder of each program: `Main`, `Ternary` on one number
  of each range, the payroll with each kind of employee and with invalid options, and the demonstrations of
  both animal hierarchies, of `Program` and of `HelloWorld`. The
  [shared scripts](../../README.md#shared-scripts) explain how they run.
- Unit tests: `UserTest` (how a user and a person print, the age comparison and the access check),
  `PayrollTest` (the polymorphic call, the benefits of each kind and the registration in `Company`) and
  `AnimalHierarchyTest` in each copy of the animals (the legs and environments).
- The format check of the sources.

## Limitations

- `shapes` does not build: `Circle`, `Square` and `Rectangle` do not implement `calculateArea`, and `Test`
  is empty.
- `Company` holds ten employees; the eleventh registration stops the payroll with an
  `ArrayIndexOutOfBoundsException`. The menu has no option to list them.
- Each kind of employee creates its own `Scanner` on the console to read its answer; the `run` command and
  the tests go through `TerminalInput` so that this also works with input from a file.
- `Program` of `actual-assignment` has an empty `main`, and `HelloScreen` is an empty interface.
- `actual-assignment` and `eclipse-test/animals/src` hold two copies of the same hierarchy.
- The C files are not part of the tests of this work.
- The e-mail of the sample user reads `[removed]`.
