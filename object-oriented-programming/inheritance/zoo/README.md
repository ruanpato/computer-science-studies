**English** · [Português](README.pt-BR.md)

# Zoo

A zoo in Java: animals, mammals and fish kept in three lists, with menus to add, remove and show them.
`Mammal` and `Fish` extend `Animal`, set the fields their kind fixes and override how the data is printed.

| | |
|---|---|
| Area | [Object-oriented programming](../../README.md) |
| Language and tools | Java 25; JUnit 6 and google-java-format |
| Runs in | `java` |

## What it asks

- Model an animal with a name, a length, a colour, an environment, a speed and a number of legs, with
  private fields, getters and setters.
- Extend it into a mammal, which lives on land and has a food, and a fish, which is grey, lives in the sea,
  has no legs and has a feature.
- Offer menus to register each kind, remove one by name and show each list or all of them.

## Contents

| File | What it holds |
|---|---|
| [Animal.java](Animal.java) | the animal, its getters and setters and `printData` |
| [Mammal.java](Mammal.java) | the mammal: environment `"Terra"` and a food |
| [Fish.java](Fish.java) | the fish: colour `"Cinzenta"`, environment `"Mar"`, no legs and a feature |
| [TestAnimals.java](TestAnimals.java) | the three lists, starting with a camel, a bear and a shark, and the menus |

The menus of registration and removal have an option `1945` that closes the program at once.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time
setup):

```sh
./run object-oriented-programming/inheritance/zoo test     # build and run every test
./run object-oriented-programming/inheritance/zoo run      # run the zoo
./run object-oriented-programming/inheritance/zoo shell    # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

In the folder of the area, `object-oriented-programming`, with the tools listed in
[its README](../../README.md#shared-scripts):

| System | Requirements | Build and run |
|---|---|---|
| Linux | a JDK 25, such as Temurin; the JUnit and google-java-format jars | `sh build.sh inheritance/zoo && sh run-main.sh inheritance/zoo TestAnimals` |
| macOS | the same, and GNU coreutils for `timeout` | the same |
| Windows | WSL, with the Linux requirements | the same |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Example

Showing the fish, with the sequence that clears the screen removed by `sed` and the empty lines squeezed by
`cat -s`:

```text
$ printf '5\n0\n' | ./run object-oriented-programming/inheritance/zoo run | sed 's/\x1b\[[0-9;]*[A-Za-z]//g' | cat -s
|   OPTIONS MENU|
|   (1) Add an animal to the zoo.|
|   (2) Remove an animal from the Zoo.|
|   (3) Show every registered animal.|
|   (4) Show every registered mammal.|
|   (5) Show every registered fish.|
|   (6) Show every creature registered in the Zoo.|
|   (0) Exit.
->

|   Zoo: 
------------------------------
Animal: Tubarão
Length: 300 cm
Legs: 0
Colour: Cinzenta
Environment: Mar
Speed: 1.5 m/s
Feature: Barbatanas e cauda.
------------------------------
...
|   Exiting...|
```

## Concepts

- **Inheritance.** `Mammal` and `Fish` extend `Animal` and call its constructor with `super(...)`, passing
  the values their kind fixes.
- **Overriding.** Each subclass overrides `printData` to add its own field.
- **Encapsulation.** The fields of `Animal` are private, and the subclasses reach them through getters.

The full explanation is in
[Classes, inheritance and polymorphism](../../notes/classes-inheritance-and-polymorphism.md).

## Tests

```sh
./run object-oriented-programming/inheritance/zoo test
```

- Four recorded cases, in [tests/TestAnimals](tests/TestAnimals/): showing each list, registering one
  animal of each kind, removing animals that exist and one that does not, and leaving from a menu with
  `1945`. The [shared scripts](../../README.md#shared-scripts) explain how they run.
- Unit tests in [tests/AnimalHierarchyTest.java](tests/AnimalHierarchyTest.java): what a mammal and a fish
  set when they are created.
- The format check of the sources.

## Limitations

- The three lists are separate: an `Animal` registered with the first option stays in the list of animals
  even if it is a mammal, and the program never uses one list of `Animal` for all of them.
- The sample data and the values the classes set, such as `"Terra"`, `"Cinzenta"` and `"Mar"`, are in
  Portuguese.
- The menus read numbers with `nextInt` and `nextDouble`; an answer that is not a number stops the program
  with an `InputMismatchException`.
- The screen is cleared with an ANSI sequence, which a terminal without ANSI support prints as text.
