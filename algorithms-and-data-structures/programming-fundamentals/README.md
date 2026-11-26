**English** · [Português](README.pt-BR.md)

# Programming fundamentals

First programs in C: sequential code, conditionals, loops and arrays, in five exercise lists, and a later
list (`list-00`) that redoes some of them with functions and formatted tables.

| | |
|---|---|
| Area | Algorithms and data structures |
| Language and tools | C (GNU C11), one C++ program, one Python script; GCC and Make |
| Runs in | `c-cpp` |

## Contents

| Folder | Topic | Programs |
|---|---|---|
| [c-exercises/intro-to-c](c-exercises/intro-to-c/) | sequential programs: read, compute, print | 12 |
| [c-exercises/selection](c-exercises/selection/) | conditionals | 3 |
| [c-exercises/repetition](c-exercises/repetition/) | counted and conditional loops | 5 |
| [c-exercises/repetition-while](c-exercises/repetition-while/) | `while` loops and text patterns | 8 |
| [c-exercises/arrays](c-exercises/arrays/) | arrays | 4 |
| [list-00](list-00/) | functions, structs and formatted tables | 5 in C, 1 in Python |

### intro-to-c

| File | What it does |
|---|---|
| `CExercicio1.c` | prints the product of 28 and 43 |
| `CExercicio2.c` | reads three numbers and prints their arithmetic mean |
| `CExercicio3.c` | reads a number and prints it with its predecessor and successor |
| `CExercicio4.c` | reads two numbers and prints their sum |
| `CExercicio5.c` | reads a number and prints a third of it |
| `CExercicio6___.c` | reads two integers and prints them, their quotient and their remainder |
| `CExercicio7___.c` | reads four numbers and prints their mean weighted by 1, 2, 3 and 4 |
| `CExercicio8.c` | reads a price and prints it with a 10% increase |
| `CExercicio9.c` | reads the sides of a rectangle and prints its perimeter and area |
| `CExercicio10.c` | reads a radius and prints the perimeter and area of the circle |
| `CExercicio11.c` | reads the base and height of a triangle and prints its area |
| `CExercicio12.c` | reads a time as hours.minutes and prints the minutes since midnight |

### selection

| File | What it does |
|---|---|
| `ExerciciosDeSelecaoLista2Exer1.c` | reads two integers and prints the larger minus the smaller |
| `ExerciciosDeSelecaoLista2Exer2.c` | reads an integer and says whether it is even or odd, positive or negative |
| `ExerciciosDeSelecaoLista2Exer3.c` | reads two integers and prints the larger, or says that they are equal |

### repetition

| File | What it does |
|---|---|
| `Lista-Exercicio1.c` | reads how many numbers follow, then prints the factorial of each in a table |
| `Lista-Exercicio2.c` | prints the primes from 92 to 1477 |
| `Lista-Exercicio3.c` | reads a code and three marks for 75 students and prints a letter for each mean |
| `Lista-Exercicio4.c` | counts the years until a person growing 3 cm a year passes one growing 2 cm a year |
| `Lista-Exercicio5.c` | reads numbers until a negative one and prints their mean |

### repetition-while

| File | What it does |
|---|---|
| `ESER1.c` | adds the series 1/1 + 3/2 + 5/3 + ... + 97/49 |
| `ESER2.c` | reads the code, hours and dependants of 10 employees and prints deductions and net pay |
| `ESER3.c` | reads the age, id and score of 200 people in an audience and prints statistics about them |
| `ESER4.c` | reads school year, books read and whether each pupil likes writing, until 0, and prints statistics |
| `ESER5.c` | draws a framed pattern of slashes in text |
| `ESER8.c` | reads a size and draws a diamond of asterisks |
| `ESER9ComEntrada.c` | reads a size and draws a pyramid of numbers |
| `ESER9SemEntrada.c` | the same pyramid, with the size fixed at 9 |

### arrays

| File | What it does |
|---|---|
| `ListaVetoresExer1.c` | reads an array and prints it in reverse |
| `ListaVetoresExer2.c` | reads 10 integers and prints them in ascending order |
| `ListaVetoresExer3.c` | reads two numbers as arrays of digits and prints their sum digit by digit |
| `ListaVetoresExer4.cpp` | reads a sequence and prints the largest sum of a contiguous segment |

### list-00

| File | What it does |
|---|---|
| `00lista_1.c` | reads numbers and prints a table with the factorial of each, up to 20 |
| `00lista_2.c` | prints the primes from 92 to 1478 joined by `*`, as the expression of their product |
| `00lista_2.py` | computes that product in Python, with arbitrary-precision integers |
| `00lista_3.c` | reads the code and final mark of 75 students and prints a table with a letter for each |
| `00lista_4.c` | an empty program |
| `00lista_5.c` | reads numbers until a negative one and prints their mean |

## How to run

The five lists in `c-exercises` are one work: `make` builds every program into `c-exercises/build/`, with
warnings on, and `make test` also runs each program once with a small input and checks that it finishes.

In a container, from the root of the repository:

```sh
./run algorithms-and-data-structures/programming-fundamentals/c-exercises test
```

Natively, in `c-exercises`, with GCC (or Clang) and Make installed:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` and `make` from the package manager | `make test` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make test` |
| Windows | WSL, with the Linux requirements | `make test` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

## Limitations

- `repetition/Lista-Exercicio1.c` prints its table with a broken format (`%ll2d`): the row of a factorial
  shows `|%2d|` and the number instead of the factorial. The compiler warns about it.
- `repetition/Lista-Exercicio5.c` and `repetition-while/ESER1.c` add to a variable that is never set to
  zero; the results are right with the compiler of the container, by chance.
- `make test` checks that each program finishes, not what it prints.
- `list-00` is not part of the `c-exercises` work, and `make` does not build it.
