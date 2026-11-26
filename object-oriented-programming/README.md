**English** · [Português](README.pt-BR.md)

# Object-oriented programming

Programs in Java on classes and objects, encapsulation, inheritance, polymorphism and interfaces, from
first console exercises to a small store system with menus.

| | |
|---|---|
| Area | Object-oriented programming |
| Language and tools | Java (compiled with the JDK of the image); two small C files |
| Runs in | `java` |

## Contents

| Folder | Entry point | What it shows |
|---|---|---|
| [exercises/input](exercises/input/) | `Scan`, `Teste1` | reading numbers and text from the console with `Scanner` |
| [exercises/bank-account](exercises/bank-account/) | `Programa` | a class with fields and methods, `Conta`, driven by a menu |
| [exercises/arrays](exercises/arrays/) | `JArray` | arrays |
| [exercises/students-and-courses](exercises/students-and-courses/) | `Programa` | objects that hold other objects: students and courses |
| [exercises/quadratic-equation](exercises/quadratic-equation/) | `Programa` | a class that solves a quadratic equation; does not build |
| [exercises/review](exercises/review/) | none | two classes with getters and setters: `Material` and `Tweet` |
| [classes-and-objects](classes-and-objects/) | none | composition: a medicine with a laboratory and an expiry date; does not build |
| [store-system](store-system/) | `Programa` | a store with drinks, clients, companies and employees in lists, with menus |
| [inheritance/zoo](inheritance/zoo/) | `TesteAnimais` | inheritance: `Animal`, with `Mamifero` and `Peixe`, managed through menus |
| [inheritance/publications](inheritance/publications/) | `Teste` | inheritance and overriding: a weekly publication that changes how the annual fee is computed |
| [inheritance/payroll](inheritance/payroll/) | `Principal`, `Ternario` | `Usuario` extends `Pessoa` and overrides `toString`; the ternary operator |
| [inheritance/payroll/Empresa](inheritance/payroll/Empresa/) | `FolhaPagamento` | polymorphism: a payroll over programmers, analysts and managers seen as employees |
| [inheritance/payroll/Interface](inheritance/payroll/Interface/) | none | an interface for shapes with an area; does not build |
| [inheritance/payroll/TrabsonMesmo](inheritance/payroll/TrabsonMesmo/) | `Program`, `TesteAnimais` | another version of the animal hierarchy |
| [inheritance/payroll/testeEclipse](inheritance/payroll/testeEclipse/) | `TesteAnimais`, `HelloWorld` | the same animal hierarchy and a first program, as Eclipse projects |

`inheritance/payroll` also holds `Ternario.c` and `Ternario2.c`, the ternary operator in C; they build with
GCC in the `c-cpp` image.

## How to run

The whole folder is one work. `build.sh` compiles each folder with `javac` into `build/<folder>`, and checks
that the folders that do not build are exactly the ones in `known-build-failures.txt`. `run-each.sh` runs
each entry point once, with a small input that reaches its exit, and checks that it finishes.

In a container, from the root of the repository:

```sh
./run object-oriented-programming test
```

Natively, in this folder, with a JDK installed:

| System | Requirements | Build and run |
|---|---|---|
| Linux | a JDK, for example `openjdk-25-jdk` or Temurin | `sh build.sh && sh run-each.sh` |
| macOS | a JDK, for example Temurin | `sh build.sh && sh run-each.sh` |
| Windows | WSL with a JDK, or Git Bash with a JDK on the `PATH` | `sh build.sh && sh run-each.sh` |

One program by hand: `javac -d build/store-system store-system/*.java && java -cp build/store-system Programa`.

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

## Limitations

Three folders do not build as they were written, and are listed in `known-build-failures.txt`:

- `classes-and-objects`: `Medicamento.java` has a stray `;` inside a call (line 71).
- `exercises/quadratic-equation`: `Programa.main` has no return type and is not `static`.
- `inheritance/payroll/Interface`: the shapes do not implement the method of `AreaCalculavel`.

Also:

- `exercises/bank-account`: taking money out stops the program with an exception, because the message uses
  the format `%2.f`.
- `run-each.sh` checks that each program finishes, not what it prints.
- `inheritance/payroll` mixes several exercises in one folder.
