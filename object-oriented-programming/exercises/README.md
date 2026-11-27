**English** · [Português](README.pt-BR.md)

# Console exercises

Six short Java exercises: reading values from the console, a bank account driven by a menu, an array,
students enrolled in courses, a quadratic equation and two classes with getters and setters. They are the
first steps of the area: one class, its fields and methods, and objects that hold other objects.

| | |
|---|---|
| Area | [Object-oriented programming](../README.md) |
| Language and tools | Java 25; JUnit 6 and google-java-format |
| Runs in | `java` |

## What it asks

- Read an integer, two decimal numbers and a letter, and print them back; read a count and that many
  numbers.
- Model a bank account with a number, an owner and a balance, and a menu that takes money out.
- Read an array of integers and add up its values.
- Model students and courses, enrol a student in courses and close one of them.
- Compute the roots of a quadratic equation in a class of its own.
- Write classes with private fields, constructors, getters and setters: a material in stock and a tweet.

## Contents

| Folder | Main class | What it does |
|---|---|---|
| [input](input/) | `Scan`, `Test1` | `Scan` reads an integer, two decimals and a letter; `Test1` reads a count and that many numbers |
| [bank-account](bank-account/) | `Program` | an `Account` with a menu to withdraw; the deposit option does nothing |
| [arrays](arrays/) | `JArray` | reads the length of an array and its values, and prints their sum |
| [students-and-courses](students-and-courses/) | `Program` | a `Student` enrolled in three `Course` objects, one of them closed |
| [quadratic-equation](quadratic-equation/) | `Program` | `Bhaskara` computes the roots; does not build |
| [review](review/) | none | `material/Material` and `tweet/Tweet`, without a `main` |

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run object-oriented-programming/exercises test                        # build and run every test
./run object-oriented-programming/exercises run bank-account Program    # run one exercise
./run object-oriented-programming/exercises shell                       # open a shell in the same image
```

`run` takes the folder of the exercise and its main class: `input Scan`, `input Test1`, `arrays JArray`,
`bank-account Program` or `students-and-courses Program`. On Windows PowerShell, use `.\run.ps1` with the
same arguments.

### Natively

In the folder of the area, `object-oriented-programming`, with the tools listed in
[its README](../README.md#shared-scripts):

| System | Requirements | Build and run |
|---|---|---|
| Linux | a JDK 25, such as Temurin; the JUnit and google-java-format jars | `sh build.sh exercises && sh run-main.sh exercises bank-account Program` |
| macOS | the same, and GNU coreutils for `timeout` | the same |
| Windows | WSL, with the Linux requirements | the same |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Example

```text
$ printf '42\nAda Crosby\n100\n1\n30\n6\n' | ./run object-oriented-programming/exercises run bank-account Program
Enter the account number
Enter your name
Enter your balance
Account number: 42
Name: Ada Crosby
Balance: R$ 100.00
To carry out an operation enter its number:
1 - Withdraw
2 - Deposit
6 - Exit
Enter an amount to withdraw
Withdrawal made.
Balance left: R$ 70.00
To carry out an operation enter its number:
1 - Withdraw
2 - Deposit
6 - Exit
Exiting...
Thank you very much for using our services
```

## Concepts

- **Class and object.** `Account` declares a number, an owner and a balance, and `withdraw` changes the
  balance of the account it is called on.
- **Composition.** A `Student` keeps an array of four `Course` references; closing `courses[1]` changes the
  very course object the student holds.
- **Encapsulation.** `Material` keeps its stock private and only takes stock out when there is enough;
  `Tweet` reaches its fields through getters and setters.

The full explanation is in
[Classes, inheritance and polymorphism](../notes/classes-inheritance-and-polymorphism.md).

## Tests

```sh
./run object-oriented-programming/exercises test
```

- Six recorded cases, in the `tests/<MainClass>/` folder of each exercise: `Scan` and `Test1` on one input
  each, `JArray` on three numbers, the bank account through its menu and through a withdrawal, and the
  students and courses program. The [shared scripts](../README.md#shared-scripts) explain how they run.
- Unit tests: `AccountTest` withdraws within and above the balance, and `StudentTest` enrols a student in
  two courses and closes one.
- The format check of the sources.

## Limitations

- `quadratic-equation` does not build: `Program.main` has no return type and is not `static`. In
  `Bhaskara`, `(-b - delta) / 2 * this.a` divides by 2 and then multiplies by `a`, and a negative
  discriminant gives `NaN`. `Program.java` does not parse, so the format check leaves it out.
- `JArray` declares `largest` and `smallest` and has a second loop with an empty body; it prints only the
  sum. It reads the values into the array from the last position to the first.
- The deposit option of the bank account reads nothing and changes nothing.
- A `Student` holds four courses; a fifth enrolment stops the program with an
  `ArrayIndexOutOfBoundsException`.
- `Material` and `Tweet` have no `main` and no tests.
- The programs read numbers with `nextInt` and `nextDouble`; an answer that is not a number stops them with
  an `InputMismatchException`.
