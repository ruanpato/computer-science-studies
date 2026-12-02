**English** · [Português](README.pt-BR.md)

# Publications

Monthly and weekly publications and their publishers, in Java, with a menu to register and show them. A
`WeeklyPublication` extends `Publication` and overrides how its annual fee is computed: 52 issues and their
deliveries instead of 12 issues.

| | |
|---|---|
| Area | [Object-oriented programming](../../README.md) |
| Language and tools | Java 25; JUnit 6 and google-java-format |
| Runs in | `java` |

## What it asks

- Model a publication with a name, an issue price, a publisher code and an annual fee of twelve issues.
- Extend it into a weekly publication with a delivery fee of 5% of each issue and an annual fee of 52 issues
  with their deliveries.
- Model a publisher with a code, a name and a CNPJ.
- Offer a menu to register monthly and weekly publications and publishers, and to show them, each
  publication with the name of its publisher.

## Contents

| File | What it holds |
|---|---|
| [Publication.java](Publication.java) | the monthly publication, `calculateAnnualFee` and `printData` |
| [WeeklyPublication.java](WeeklyPublication.java) | the weekly publication, its delivery fee and its own `calculateAnnualFee` and `printData` |
| [Publisher.java](Publisher.java) | the publisher |
| [Test.java](Test.java) | the lists, starting with two publishers and four publications, and the menu |

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time
setup):

```sh
./run object-oriented-programming/inheritance/publications test     # build and run every test
./run object-oriented-programming/inheritance/publications run      # run the menu
./run object-oriented-programming/inheritance/publications shell    # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

In the folder of the area, `object-oriented-programming`, with the tools listed in
[its README](../../README.md#shared-scripts):

| System | Requirements | Build and run |
|---|---|---|
| Linux | a JDK 25, such as Temurin; the JUnit and google-java-format jars | `sh build.sh inheritance/publications && sh run-main.sh inheritance/publications Test` |
| macOS | the same, and GNU coreutils for `timeout` | the same |
| Windows | WSL, with the Linux requirements | the same |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Example

Showing the publishers, with the sequence that clears the screen removed by `sed`:

```text
$ printf '7\n0\n' | ./run object-oriented-programming/inheritance/publications run | sed 's/\x1b\[[0-9;]*[A-Za-z]//g'
|OPTIONS MENU|
|   (1) Register a monthly publication.|
|   (2) Register a weekly publication.|
|   (3) Register a publisher.|
|   (4) Show every monthly publication.|
|   (5) Show every weekly publication.|
|   (6) Show every publication.|
|   (7) Show every publisher.|
|   (0) Close.|


|   PUBLISHERS: |
------------------------------
|   Code: 1|
|   Name: Borzz|
|   CNPJ: 11.111.111/1111-11|
------------------------------
|   Code: 2|
|   Name: Brazziliense|
|   CNPJ: 22.222.222/2222-22|
------------------------------
...
|   Closing program...|
```

## Concepts

- **Overriding.** `WeeklyPublication` overrides `calculateAnnualFee` and `printData`; the menu calls them
  on each object, and the class of the object decides which version runs. With an issue price $p$, the
  monthly fee is $`12\,p`$ and the weekly one $`52\,(p + 0.05\,p)`$.
- **Encapsulation.** The fields are private, with getters and setters; the weekly publication reaches the
  price of its superclass through `getIssuePrice`.

The full explanation is in
[Classes, inheritance and polymorphism](../../notes/classes-inheritance-and-polymorphism.md), with the
annual fee as a worked example.

## Tests

```sh
./run object-oriented-programming/inheritance/publications test
```

- Two recorded cases, in [tests/Test](tests/Test/): showing each list, and registering publications and
  publishers, with an unknown publisher, a cancelled registration and a repeated publisher code. The
  [shared scripts](../../README.md#shared-scripts) explain how they run.
- Unit tests in [tests/PublicationTest.java](tests/PublicationTest.java): the publisher code of a
  publication and the annual fees of a monthly and a weekly publication.
- The format check of the sources.

## Limitations

- A publication keeps the code of its publisher, not the publisher: the menu finds the name by searching
  the list of publishers each time.
- The constructor of `WeeklyPublication` sets the delivery fee to the issue price, and the fee is right
  only after `calculateDeliveryFees`, which the menu always calls.
- Registering a publisher asks for the name and the CNPJ before it checks the code, and then drops them if
  the code is taken.
- The menu reads numbers with `nextInt` and `nextDouble`; an answer that is not a number stops the program
  with an `InputMismatchException`.
- The screen is cleared with an ANSI sequence, which a terminal without ANSI support prints as text.
