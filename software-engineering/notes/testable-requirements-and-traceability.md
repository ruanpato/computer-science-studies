**English** · [Português](testable-requirements-and-traceability.pt-BR.md)

# Testable requirements, traceability and test cases

A requirement is useful when someone can show that the system meets it or does not. This note goes from a sentence that
can be tested to the cases that test it: how to write the sentence, how to tie it to the rest, how to choose a few
values among all that could be typed, and how to let a program follow the same steps as a person. The examples are from
the scheduling system of a veterinary clinic.

**Before reading:** what a requirement, a use case and an end-to-end test are, as in
[Requirements, data model and tests of a web system](requirements-data-model-and-tests.md).
**In this repository:** [veterinary-clinic-documentation](../veterinary-clinic-documentation/README.md), which documents
[veterinary-clinic](../veterinary-clinic/README.md).

## A requirement that can be tested

A requirement is **testable** when there is a finite procedure, with a clear result, that says whether the system meets
it. "The system is secure" has none. "Without a login, the list of appointments leads to the login page" has one: open
the page without a login and look.

### How it works

1. Write one thing in each requirement. With "and" in the middle, half of it can be true.
2. Say what is seen from outside: a page, a message, a row of the database. How the code does it is design.
3. Replace each word of opinion (fast, easy, secure) with something to count or to compare.
4. Give it an identifier that never changes and is never used again, even when the requirement is dropped. The other
   documents point to the identifier, and the sentence can then be improved.
5. Ask how it would be tested. When there is no answer, go back to step 2.

### Worked example

| First version | What is wrong | Testable version |
|---|---|---|
| The registration checks the CPF. | checks what, and what happens then? | A CPF without eleven digits, with eleven equal digits or with wrong check digits is refused, with the message "CPF inválido.". |
| The system is secure. | no procedure says yes or no | An employee reads only the reports of their own appointments. The login changes the identifier of the session. (And others, each on its own.) |
| `appointments.php` uses a prepared statement. | it is how, and not what | What is typed never changes a query. |

### When the system already exists

Requirements usually come before the code. For a system without documents they are read from it, and the difficulty is
that the code says what the system *does*, with its defects, and not what it *should do*. The second shows in what the
system promises: an item of the menu, a button, a message, a comment, a column of a table. A link to a page that does
not exist is a requirement that is not met. So each requirement gets two more pieces of data: its **source**, where it
was read, and its **state**, met or not met.

## Traceability

**Traceability** is being able to go from a requirement to what depends on it, and back. Let $R$ be the set of
requirements and $C$ the set of test cases. The ties are a relation $T \subseteq R \times C$, where $(r, c) \in T$ means
that the case $c$ checks the requirement $r$. From it come three questions that a program can answer:

```math
\text{not covered} = \{\, r \in R : \nexists\, c \in C,\ (r, c) \in T \,\}
```

```math
\text{without a reason} = \{\, c \in C : \nexists\, r \in R,\ (r, c) \in T \,\}
```

```math
\text{met}(r) \iff r \text{ is covered} \ \land\ \forall c \in C,\ (r, c) \in T \Rightarrow c \text{ passes}
```

The middle condition of the last one matters. Without it, a requirement that nobody tests would be met, because "all its
cases pass" is true when there are none.

### How it works

Write each tie once, on the side where it is easier to keep, and compute the other direction. Here each test case and
each use case names its requirements, and the table is generated.

```text
read the requirements R, the use cases U and the test cases C
for each x in U and C:
    report x when it names nothing, or names something that is not in R
for each r in R:
    report r when no u in U names it, or no c in C names it
    report r when its written state is not met(r)
write the table from the same data
```

### Worked example

Three requirements of the clinic and their cases:

```mermaid
flowchart LR
    UC3["UC-03 See the appointments"] --> FR11["FR-11 List, the latest first"]
    UC3 --> FR12["FR-12 Only their own"]
    UC5["UC-05 Read a report"] --> NFR5["NFR-05 Only their own reports"]
    FR11 --> TC14["TC-14 passes"]
    FR12 --> TC14
    NFR5 --> TC28["TC-28 fails"]
```

FR-11 and FR-12 are met by the same case. NFR-05 is the same rule as FR-12, on another page, and it is not met: TC-28
logs in as one employee and opens the report of another. Somebody who reads only FR-12 would think that the rule is
kept. When the query of the list changes, going back from TC-14 says which two requirements have to be looked at again.

### Cost

With sets, the check takes $O(|R| + |U| + |C| + |T|)$. The expensive part is to keep the ties true by hand, and this is
why they are written once and the table comes from them.

### In the code

`checkDocuments`, in [documents.js](../veterinary-clinic-documentation/scripts/documents.js), answers the first two
questions, and `checkResults` the third. `renderTraceability` writes the table, and `checkResults` compares it with the
file, so that an old table fails too.

## Few values that stand for many

A field of eleven digits can have $10^{11}$ values, and more when it accepts other things. Nobody tries them all.
**Equivalence partitioning** splits the values into classes that the system has to treat alike, and tries one of each.
When it treats one value of a class well, it probably does the same with the others. **Boundary value analysis** adds
the values at the edges of the classes, because a comparison with the wrong sign (`<` in the place of `<=`) is only
wrong there.

### How it works

1. For each condition that the requirement names, write the class of the values that meet it and the classes of those
   that do not.
2. For the classes that are accepted, try values that cover as many of them as possible at once.
3. For each class that is refused, try one value that breaks *only* this condition. With two wrong things, one of the
   refusals hides the other.
4. Where a condition is about a size or an order, try both sides of the edge.

### Worked example

The requirement: a CPF has eleven digits, not all equal, and the last two are the check digits of the others. The digits
of $\pi$ give a base, 314159265, whose check digits are 9 and 0.

| Condition | Class | Value | Expected |
|---|---|---|---|
| all | valid | `31415926590` | accepted |
| eleven digits | one less, the lower edge | `3141592659` | refused |
| eleven digits | one more, the upper edge | `314159265900` | refused |
| first check digit | wrong, and the second is the one that follows from it | `31415926581` | refused |
| second check digit | wrong, and the first right | `31415926591` | refused |
| not all equal | equal, with the right check digits | `11111111111` | refused |

The fourth line shows step 3. Computed with the wrong 8, the second check digit is 1. With the 0 of the valid CPF, both
digits would be wrong, and a program that forgets to check the first one would still refuse the value.

The last line shows it too. `12345678900` would be refused too, but by the check digits, and the condition of the equal
digits would not be tried. Eleven 1s pass the arithmetic, as [the note on the check
digits](requirements-data-model-and-tests.md#a-check-digit-the-cpf) shows, so only that condition can refuse them.

A value typed at random is a poor way to find the valid class: for each of the $10^9$ bases only one of the 100 endings
is right, so one value of eleven digits in a hundred passes.

### What this does not give

A class is a guess about the code. If the code has a special case that the requirement does not name, no value of the
classes shows it. This is why these values come with a reading of the code, or with a measure of which lines ran.

## Test cases that are also a program

A written test case has a start, steps, and what to expect after them. A person can follow it, and people get tired. An
automatic test does not, but nobody who cannot read the code knows what it checks, and the document next to it gets old.
In an **executable specification** the document is the test: a program reads the same steps.

### How it works

1. Choose a small set of sentences, each with one meaning. `Press the button "{name}".` is a **template**: what is
   between braces changes, and the rest does not.
2. Turn each template into a regular expression. The fixed part matches itself, and each value goes up to the mark that
   closes it.
3. To read a step, try the templates. The one that matches gives the kind of the step and the values.
4. Do what the kind says. Refuse a step that no template reads: to skip it would make a case pass without checking.

```mermaid
flowchart LR
    S["Press the button &quot;13&quot;."] --> M{"which template?"}
    M -- "press, name = 13" --> B["find the button with this name<br/>and click it in the browser"]
    M -- "none" --> E["stop, and show the sentences<br/>that there are"]
```

For two languages there are two templates for each kind. The steps of a case are then the same in English and in
Portuguese when the lists of kinds and values are equal, and no one has to compare the prose.

### Worked example

```text
2. Press the button "13".
   - The page `report.php` opens, with the title "Atendimento".
```

The first line becomes `{ kind: "press", values: { name: "13" } }`, and the second
`{ kind: "isPage", check: true, values: { page: "report.php", title: "Atendimento" } }`. The runner clicks, waits for
the page that comes, if one comes, and compares its address and its title. The page is still `appointments.php`, so the
case fails at this check, and the report has both: what was expected and what was there.

### A failure that is expected

Some cases fail because the system does not meet the requirement, and the system is not to be changed now. To delete
them hides the problem. To leave the whole test failing hides the next one. The way out is to record the result of each
case and to compare the next run with the record:

| Recorded | Now | The test | Why |
|---|---|---|---|
| passes | passes | passes | nothing changed |
| passes | fails | **fails** | something broke |
| fails | fails | passes | the defect is known |
| fails | passes | **fails** | the defect was mended, and the documents still say that it is there |

The record also says which version of the code it is of. A digest of the files does it: when one byte of the code
changes, the digest changes, and the old results stop being accepted.

### How to trust a case that fails

A case can fail by its own mistake: the wrong name of a button, or a page that did not finish loading. To know, mend the
defect in a copy of the system and run the case there. If it passes, the failure was of the system. The opposite also
has to be tried: a check such as "every image loads" is true on a page without images, so run the cases against an empty
page and see whether any of them passes.

### In the code

[phrases.js](../veterinary-clinic-documentation/scripts/phrases.js) has the templates and `readPhrase`.
[visitor.js](../veterinary-clinic-documentation/scripts/visitor.js) has a method for each kind, and `runCase`, which
stops at the first check that is not true. `codeDigest`, in
[documents.js](../veterinary-clinic-documentation/scripts/documents.js), makes the digest.

## Common mistakes

- Writing as a requirement what the code does, with its defects. Then every test passes, and the document says that the
  defects are right.
- Counting covered requirements as if it were quality. A case that names a requirement and checks almost nothing covers
  it.
- Two wrong things in one invalid value: only one of the refusals is tried.
- Checking only that something is *not* on the page. An empty page passes.
- Giving an identifier again to another requirement. The old results and commits then talk about something else.
- Letting a case use what the one before it left. Alone, or in another order, it fails.

## Check yourself

1. Is "the list shows the appointments quickly" testable? Write a version that is.
2. A requirement has no test case, and a tool says that it is met. Which part of the definition was forgotten?
3. The duration of an appointment would be from 15 to 120 minutes. Which values would you try, and why each one?
4. Follow TC-28 by hand, as the [test plan](../veterinary-clinic-documentation/docs/test-plan.md) says. Which line of
   `report.php` would have to change for it to pass? What would
   `./run software-engineering/veterinary-clinic-documentation test` say after the change, and which files would you
   have to update?
5. Change a value in one language of `docs/test-cases.md` and run `node scripts/check.js`. What does it find?

## References

- PRESSMAN, R. S. Engenharia de software: uma abordagem profissional. 7. ed. AMGH, 2011. Requirements engineering, and
  the techniques to design test cases.
- SOMMERVILLE, I. Engenharia de software. 8. ed. Pearson Prentice Hall, 2007. Requirements, their validation and
  management, and software testing.
- WAZLAWICK, R. S. Engenharia de software: conceitos e práticas. Elsevier, 2013. Requirements, use cases and testing, in
  a shorter book.

The entries are in the [software engineering references](../../docs/references/software-engineering.md).
