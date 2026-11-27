**English** · [Português](README.pt-BR.md)

# Classes and objects: a pharmacy

Three Java classes for a pharmacy: a `Medicine` that holds its `Laboratory` and its expiry `Date`, sells
with or without a prescription and has its price adjusted. The work shows composition and private
members, and it does not build as it was written; this README says why.

| | |
|---|---|
| Area | [Object-oriented programming](../README.md) |
| Language and tools | Java 25; google-java-format |
| Runs in | `java` |

## What it asks

- Model a laboratory with a code taken from a sequence, its names, tax numbers, address and phone.
- Model a date of expiry.
- Model a medicine with a code from a sequence, a name, a sale price, a laboratory, an expiry date, whether
  it needs a prescription and its stock, with methods to adjust the price, sell, buy and show its data.

## Contents

| File | What it holds |
|---|---|
| [Medicine.java](Medicine.java) | the medicine, its constructor and the methods `adjustMedicineSalePrice`, `sellMedicine`, `buyMedicine` and `showMedicineData` |
| [Laboratory.java](Laboratory.java) | the laboratory and `showLaboratory` |
| [Date.java](Date.java) | the expiry date and `showDate` |

There is no `main`: no class of the folder creates the objects.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run object-oriented-programming/classes-and-objects build    # try to build; it fails as expected
./run object-oriented-programming/classes-and-objects test     # build, then check the format
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The work has no `run` command.

### Natively

In the folder of the area, `object-oriented-programming`:

| System | Requirements | Build and run |
|---|---|---|
| Linux | a JDK 25, such as Temurin | `sh build.sh classes-and-objects` |
| macOS | a JDK 25, such as Temurin | `sh build.sh classes-and-objects` |
| Windows | WSL, with the Linux requirements | `sh build.sh classes-and-objects` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Example

`build.sh` reports the folder as failing, as [known-build-failures.txt](../known-build-failures.txt)
expects, and so succeeds:

```text
$ ./run object-oriented-programming/classes-and-objects build
ok      classes-and-objects (fails)

Folders that do not build: classes-and-objects
```

## Concepts

- **Composition.** A `Medicine` keeps a `Laboratory` and a `Date` in its fields, and its constructor
  creates both.
- **Private members and static fields.** Every field is private, and the codes come from static counters
  shared by all the objects of a class.

The full explanation is in
[Classes, inheritance and polymorphism](../notes/classes-inheritance-and-polymorphism.md).

## Tests

```sh
./run object-oriented-programming/classes-and-objects test
```

The test builds the folder, which must fail as listed in `known-build-failures.txt`, and checks the format
of `Date.java` and `Laboratory.java`. Without a build there are no recorded cases or unit tests.

## Limitations

What keeps the folder from building, as `javac` reports it and as the code shows:

- `Medicine.java`, line 71, has a stray `;` inside the call of the last `println`, which stops the parser.
- `Date.showDate` prints the fields `day`, `month` and `year`, which do not exist; the fields are
  `dateDay`, `dateMonth` and `dateYear`.
- The constructors and the methods are `private`, so `Medicine` cannot create a `Laboratory` or a `Date`, nor
  call their methods.
- `Medicine` creates the `Date` from three strings, while the constructor takes three numbers.

Behind these errors there are others that would appear once the code builds:

- `showLaboratory` passes the name to `printf` with `+` instead of as an argument, so the `%s` has no value.
- `adjustMedicineSalePrice` prints with `println`, so its `%2.lf` comes out as text, followed by the
  price; `showMedicineData` passes `%lf` to `printf`, which Java does not accept.
- `sellMedicine` reads the answer about the prescription with `nextBoolean`, while the message asks for 1 or
  2.
- `buyMedicine` sets the stock to the quantity bought instead of adding it.

`Medicine.java` does not parse, so the format check leaves it out, and it keeps the layout it was written
with.
