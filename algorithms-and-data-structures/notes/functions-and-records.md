**English** · [Português](functions-and-records.pt-BR.md)

# Functions and records

A function gives a name to a piece of work, and a record gives a name to a group of values. Together they let a
program be written in the words of its problem: `fine(loan)` says more than twenty lines of arithmetic on six
loose variables.

**Before reading:** variables, conditionals, loops and arrays in C, from the first lists of
[programming fundamentals](../programming-fundamentals/README.md).
**In this repository:** the [functions](../programming-fundamentals/c-exercises/functions/README.md) and
[structs](../programming-fundamentals/c-exercises/structs/README.md) lists, and the
[inventory](../programming-fundamentals/inventory/README.md) that puts them together. The
[linear structures](linear-structures.md) come next: their nodes are records that point to each other.

## Splitting a program into functions

A function receives values, does one thing and gives back an answer. The place that calls it needs to know only
what it receives and what it answers, and not how it finds the answer. That makes it possible to read, test and
change one part at a time.

### How it works

Start from the question of the program and write it with the functions you wish existed. Then write each of
them in the same way, until what is left is simple enough to write directly.

```text
classification(number):           compare sum_of_proper_divisors(number) with number
sum_of_proper_divisors(number):   add each d from 1 to number / 2 for which divides(d, number)
divides(d, number):               the remainder of number by d is 0
```

### Worked example

`number_classification.c` gets 12:

```mermaid
flowchart TD
    main["main()<br/>reads 12"] --> print["print_classification(12)<br/>prints the line"]
    print --> classification["classification(12)<br/>16 > 12: abundant"]
    classification --> sum["sum_of_proper_divisors(12)<br/>1 + 2 + 3 + 4 + 6 = 16"]
    sum --> divides["divides(1, 12) ... divides(6, 12)<br/>yes yes yes yes no yes"]
```

### In the code

The prototypes at the top of each program are its table of contents: `split_the_bill.c` has `tip()`, `share()`
and `print_shares()`. In the inventory the same idea splits files: `inventory.h` lists the operations on the
records, and `main.c` uses them without knowing how the items are kept.

## Parameters by value and by pointer

In C, an argument is always copied into the parameter. The function works on its copy, which disappears when it
returns, so assigning to a parameter changes nothing outside. To change a variable of the caller, the function
has to receive its address. The address is copied too, but the copy leads to the same variable.

| | By value | By pointer |
|---|---|---|
| Parameter | `long a` | `long *a` |
| Call | `f(left)` | `f(&left)` |
| Inside, the value is | `a` | `*a` |
| A change is seen by the caller | no | yes |

### Worked example

`swap_two_values.c` starts with 3 and 14 and calls both functions. These are the variables at the end of each
call, just before it returns:

```mermaid
flowchart LR
    subgraph value ["swap_copies(left, right)"]
        direction LR
        subgraph m1 ["main"]
            l1["left = 3"]
            r1["right = 14"]
        end
        subgraph f1 ["swap_copies"]
            a1["a = 14"]
            b1["b = 3"]
        end
    end
    subgraph pointer ["swap_values(&left, &right)"]
        direction LR
        subgraph f2 ["swap_values"]
            a2["a"]
            b2["b"]
        end
        subgraph m2 ["main"]
            l2["left = 14"]
            r2["right = 3"]
        end
        a2 --> l2
        b2 --> r2
    end
```

In the first call there are four numbers, and the two that were swapped disappear. In the second there are only
two numbers, and the function reaches them.

### Arrays

An array is not copied. In a call, its name becomes the address of its first element, so the function works on
the elements of the caller and does not know how many there are. That is why `statistics()` also receives the
length:

```c
void statistics(const long values[], int length, long *smallest, long *largest, double *mean);
```

`const` promises that the function only reads the elements, and the compiler refuses an assignment to one of
them. The three pointers without `const` are answers: the function writes them.

## Returning values

`return` ends the function and gives back one value. When there is more to say, there are three ways:

| Way | Example | Good when |
|---|---|---|
| Return one and write the others through pointers | `long share(long total, long people, long *missing)` | one answer is the main one |
| Return whether it worked, and write the answer through a pointer | `bool read_number(..., long *value)` | the answer may not exist |
| Return a record | `struct point midpoint(struct point a, struct point b)` | the values are one thing |

### Worked example

`share(105, 6, &missing)` divides 105 coins among 6 pirates. It returns $\lfloor 105 / 6 \rfloor = 17$ and
writes $105 \bmod 6 = 3$ in `missing`. So 3 pirates pay 18 and 3 pay 17, and the total is right:
$3 \cdot 18 + 3 \cdot 17 = 105$. For any total $t$ and $n$ people, with $q = \lfloor t/n \rfloor$ and
$r = t \bmod n$,

```math
r\,(q + 1) + (n - r)\,q = nq + r = t .
```

The unit tests check this equality for every total below 200 and every table below 30 people.

## Recursion

A function can call itself. Each call has its own parameters and variables, kept on a stack until it returns. A
recursive function needs a **base case**, which answers without a call, and a **step**, which calls with
something closer to the base case.

### How it works

Euclid's algorithm finds the greatest common divisor of two numbers. Whatever divides $a$ and $b$ also divides
$a - qb$ for every integer $q$, and so the remainder of $a$ by $b$. Going the other way, whatever divides $b$ and
that remainder divides $a$. So

```math
\gcd(a, b) =
\begin{cases}
a & \text{if } b = 0 \cr
\gcd(b,\; a \bmod b) & \text{otherwise.}
\end{cases}
```

The remainder is always smaller than $b$, so the second number goes down until it is 0.

### Worked example

`reduce_fraction.c` reduces 18/48. Each line is a call, inside the one above it:

```text
gcd(18, 48)            18 mod 48 = 18, so the first call only exchanges them
  gcd(48, 18)          48 mod 18 = 12
    gcd(18, 12)        18 mod 12 = 6
      gcd(12, 6)       12 mod 6 = 0
        gcd(6, 0) = 6  the base case
```

The answer 6 goes back through the five calls, and $18/48 = 3/8$.

### Two calls

`pancake_tower.c` solves the tower of Hanoi. To move $n$ pancakes from A to C: move the $n - 1$ smaller ones to
B, move the largest one to C, and move the $n - 1$ smaller ones from B to C, on top of it. With 2 pancakes:

```mermaid
flowchart TD
    p2["move_pile(2, A, C)"] --> left["move_pile(1, A, B)<br/>pancake 1: A to B"]
    p2 --> middle["pancake 2: A to C"]
    p2 --> right["move_pile(1, B, C)<br/>pancake 1: B to C"]
```

### Cost

When $a \ge b$, every two steps of Euclid's algorithm at least halve $a$, so it makes $O(\log \min(a, b))$ calls.
The pile of $n$ pancakes moves the one of $n - 1$ twice:

```math
T(n) = 2\,T(n-1) + 1, \quad T(0) = 0 \quad\Rightarrow\quad T(n) = 2^n - 1 .
```

Each pancake more doubles the work: 10 pancakes take 1023 moves, and 30 would take more than a billion. The
calls that are open at the same time are at most $n + 1$, so the stack stays small.

### In the code

`greatest_common_divisor()` is the formula above in three lines. `print_calls()` has the same recursion and one
more parameter, `depth`, which says how far to the right to print.

## Records

A record joins values that describe one thing, and each value has a name and a type of its own. In C, `struct`
declares the type, and then variables of that type can be created:

```c
struct date {
    long day, month, year;
};

struct date opened = {28, 2, 2024};
opened.day = 29;
```

Records can be assigned, passed and returned as a whole, but not compared with `==`: compare their fields.

### Copies and addresses

A record obeys the same rule as a number: an argument is a copy of it, with all its fields and the arrays inside
it.

| Function of `recipe_scaling.c` | Receives | Effect on the recipe of the caller |
|---|---|---|
| `struct recipe scaled(struct recipe recipe, long servings)` | a copy | none; the changed copy is returned |
| `void scale(struct recipe *recipe, long servings)` | the address | it changes |
| `void print_recipe(const char *title, const struct recipe *recipe)` | the address | none, and the compiler checks it |

With a pointer, `recipe->servings` is short for `(*recipe).servings`. A pointer also avoids the copy, which
matters when the record is large.

### In memory

The fields are kept in the order of the declaration, and the compiler may leave holes so that each one starts
at an address that suits its type. A `struct item` of the inventory takes 64 bytes with GCC on a 64-bit Linux:

| Field | Type | Starts at | Bytes |
|---|---|---|---|
| `code` | `int` | 0 | 4 |
| `name` | `char[31]` | 4 | 31, and a hole of 1 |
| `quantity` | `int` | 36 | 4 |
| `minimum` | `int` | 40 | 4, and a hole of 4 |
| `price` | `long` | 48 | 8 |
| `place.shelf` | `char` | 56 | 1, and a hole of 3 |
| `place.slot` | `int` | 60 | 4 |

The sizes can be different on another system, so a program uses `sizeof` and never a number.

## Arrays of records and nested records

An array of records is a table: each element is a row, and each field a column. `bands[2].genre` is the genre of
the third band. A field can be a record too, and then the names follow each other from the outside in.

### Worked example

`library_fines.c` keeps the loans in an array of records that have records inside:

```mermaid
flowchart LR
    loan["struct loan<br/>reader<br/>book<br/>due<br/>returned"]
    book["struct book<br/>title<br/>price"]
    due["struct date<br/>day, month, year"]
    returned["struct date<br/>day, month, year"]
    loan -->|"loan.book"| book
    loan -->|"loan.due"| due
    loan -->|"loan.returned"| returned
```

For the loan of Barnacle Bob, `loans[0].due` is 27 February 2024 and `loans[0].returned` is 1 March 2024. To
subtract them, `day_number()` turns each date into the number of days since the start of year 1. After $p$ whole
years that is

$$
365p + \lfloor p/4 \rfloor - \lfloor p/100 \rfloor + \lfloor p/400 \rfloor ,
$$

since every fourth year has one more day, except for the hundreds that are not multiples of 400. Here $p = 2023$
for both dates, so only the days of 2024 differ. 27 February is day $31 + 27 = 58$, and 1 March is day
$31 + 29 + 1 = 61$, so the book is 3 days late and the fine is $3 \cdot 2 = 6$ coins.

### Cost

Finding a record by one of its fields means going through the array: $\Theta(n)$ when it is not there. Removing
the record at position $i$ of an array that keeps its order moves the $n - i - 1$ after it. The
[sorting and searching](sorting-and-searching.md) note shows how an order, or a hash table, makes the search
faster.

### In the code

`remove_item()` in `inventory.c` closes the gap by copying whole records one position back. `sort_items()` moves
whole records too, and the function that compares two of them, `goes_before()`, decides the order.

## Common mistakes

- **Forgetting the `&`.** `scanf("%ld", value)` uses the value as if it were an address. GCC warns about it with
  `-Wall`.
- **Expecting a copy to change the original.** A function that receives `struct recipe recipe` and returns
  nothing changes nothing. `recipe_scaling.c` prints the recipe after each call to show it.
- **Returning the address of a local variable.** The variable disappears when the function returns. Return the
  value, or write through a pointer that the caller gave.
- **A recursion that does not get closer to its base case.** `gcd(a, b)` calling `gcd(a, b)` fills the stack and
  the program stops with a segmentation fault.
- **Comparing texts with `==`.** That compares two addresses. Compare the characters, as `same_text()` and
  `strcmp()` do.
- **Keeping a pointer to an element that moves.** After `remove_item()` or `sort_items()`, the same address holds
  another item. Find it again by its code.

## Check yourself

1. What does `swap_two_values.c` print if `swap_values()` is called with `&left` twice? Why is nothing lost?
2. How many calls does `greatest_common_divisor(21, 13)` make? And `(1000, 10)`? Check with `reduce_fraction.c`.
3. In `library_fines.c`, why does `fine()` receive `const struct loan *` and not `struct loan`? What would change
   in its result?
4. Reorder the fields of `struct item` so that it has fewer holes, and print `sizeof(struct item)` before and
   after. How small can it get?
5. Add a genre of your own to `tests/c-exercises/structs/favourite_bands.c.in`, predict the output, and run
   `make test` to compare.

## References

- FORBELLONE, A. L. V.; EBERSPÄCHER, H. F. Lógica de programação: a construção de algoritmos e estruturas de
  dados. 3. ed. Pearson Prentice Hall, 2005. Building algorithms and data structures, before any language.
- MANZANO, J. A. N. G.; OLIVEIRA, J. F. de. Algoritmos: lógica para desenvolvimento de programação de
  computadores. 22. ed. Érica, 2009. Structured programming with subroutines.
- LOPES, A.; GARCIA, G. Introdução à programação: 500 algoritmos resolvidos. Campus, 2002. Solved exercises to
  practise with.

The ISBN of each book is in the [references of the area](../../docs/references/algorithms-and-data-structures.md).
