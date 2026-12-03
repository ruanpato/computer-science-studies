# Programming languages: references

The books come from the bibliography of the course on programming languages, except where the table says so. Each ISBN-13 was found in the
records named under "Checked", for the edition given, and its check digit was computed again. Where a
record gives another year or publisher than the bibliography, the table says so. Each DOI was resolved at
doi.org and its metadata read at Crossref.

## Books

| Key | Reference | ISBN-13 | Checked | Used for |
|---|---|---|---|---|
| `louden2011` | LOUDEN, K. C.; LAMBERT, K. A. Programming Languages: Principles and Practices. 3. ed. Cengage Learning, 2011. | 978-1-111-52941-3 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9781111529413) (edição 3, Cengage Learning, 26 January 2011, this ISBN); the record gives no city, and the bibliography gives no publisher | functional programming and data types: [algebraic data types and recursion](../../programming-languages/notes/algebraic-data-types-and-recursion.md); scope and semantics: [evaluation, scope and closures](../../programming-languages/notes/evaluation-scope-and-closures.md) |
| `nilsson1995` | NILSSON, U.; MAŁUSZYŃSKI, J. Logic, Programming and Prolog. 2. ed. Wiley, 1995. | 978-0-471-95996-0 | 2026-12-03, [Google Books](https://books.google.com.br/books?vid=ISBN0471959960) (edição 2, Wiley, 1995, ISBN-10 0-471-95996-0) and [Open Library](https://openlibrary.org/isbn/9780471959960) (2nd edition, John Wiley, 1995, this ISBN); it is not in the bibliography of the course | definite programs, SLD resolution, negation and the cut: [unification and resolution](../../programming-languages/notes/unification-and-resolution.md) and the [mini-Prolog](../../programming-languages/mini-prolog/README.md) |
| `pratt2001` | PRATT, T. W.; ZELKOWITZ, M. V. Programming Languages: Design and Implementation. 4. ed. Prentice Hall, 2001. | 978-0-13-027678-0 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9780130276780) (edição 4, Prentice Hall, 2001, this ISBN) and [InformIT](https://www.informit.com/store/programming-languages-design-and-implementation-9780130276780) (4th edition, published 28 August 2000 by Pearson, dated 2001, this ISBN); the records give no city, and the bibliography gives 2000 | data types and their implementation: [algebraic data types and recursion](../../programming-languages/notes/algebraic-data-types-and-recursion.md) |
| `sebesta2012` | SEBESTA, R. W. Concepts of Programming Languages. 10. ed. Pearson, 2012. | 978-0-13-139531-2 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9780131395312) (edição 10, Pearson, 2012, this ISBN); the record gives no city, and the bibliography gives no publisher | data types and functional programming languages: [algebraic data types and recursion](../../programming-languages/notes/algebraic-data-types-and-recursion.md); scope and the lifetime of variables: [evaluation, scope and closures](../../programming-languages/notes/evaluation-scope-and-closures.md) |

## Papers

| Key | Reference | DOI | Checked | Used for |
|---|---|---|---|---|
| `mccarthy1960` | McCARTHY, J. Recursive functions of symbolic expressions and their computation by machine, Part I. Communications of the ACM, 3(4), 184–195, 1960. | 10.1145/367177.367199 | 2026-12-02, doi.org and Crossref | programs as lists and an evaluator in its own language: [evaluation, scope and closures](../../programming-languages/notes/evaluation-scope-and-closures.md) and the [Scheme interpreter](../../programming-languages/scheme-interpreter/README.md) |
| `clinger1998` | CLINGER, W. D. Proper tail recursion and space efficiency. In: Proceedings of the ACM SIGPLAN 1998 conference on Programming language design and implementation (PLDI), 174–185, 1998. | 10.1145/277650.277719 | 2026-12-02, doi.org and Crossref | what proper tail calls promise: [evaluation, scope and closures](../../programming-languages/notes/evaluation-scope-and-closures.md) and the [Scheme interpreter](../../programming-languages/scheme-interpreter/README.md) |
| `robinson1965` | ROBINSON, J. A. A Machine-Oriented Logic Based on the Resolution Principle. Journal of the ACM, 12(1), 23–41, 1965. | 10.1145/321250.321253 | 2026-12-03, doi.org and Crossref | unification and resolution: [unification and resolution](../../programming-languages/notes/unification-and-resolution.md) and the [mini-Prolog](../../programming-languages/mini-prolog/README.md) |
| `martelli1982` | MARTELLI, A.; MONTANARI, U. An Efficient Unification Algorithm. ACM Transactions on Programming Languages and Systems, 4(2), 258–282, 1982. | 10.1145/357162.357169 | 2026-12-03, doi.org and Crossref | unification as a set of equations: [unification and resolution](../../programming-languages/notes/unification-and-resolution.md) and the [mini-Prolog](../../programming-languages/mini-prolog/README.md) |
| `vanemden1976` | VAN EMDEN, M. H.; KOWALSKI, R. A. The Semantics of Predicate Logic as a Programming Language. Journal of the ACM, 23(4), 733–742, 1976. | 10.1145/321978.321991 | 2026-12-03, doi.org and Crossref | the least model of a program: [unification and resolution](../../programming-languages/notes/unification-and-resolution.md) and the [mini-Prolog](../../programming-languages/mini-prolog/README.md) |
| `clark1978` | CLARK, K. L. Negation as Failure. In: Logic and Data Bases. Springer, 293–322, 1978. | 10.1007/978-1-4684-3384-5_11 | 2026-12-03, doi.org and Crossref | negation as failure: [unification and resolution](../../programming-languages/notes/unification-and-resolution.md) and the [mini-Prolog](../../programming-languages/mini-prolog/README.md) |

## Standards, manuals and documentation

| Key | Reference | URL and version | Checked | Used for |
|---|---|---|---|---|
| `haskell2010` | MARLOW, S. (ed.). Haskell 2010 Language Report. | <https://www.haskell.org/onlinereport/haskell2010/>, Haskell 2010; [chapter 3](https://www.haskell.org/onlinereport/haskell2010/haskellch3.html) (expressions, `case`, pattern matching) and [chapter 4](https://www.haskell.org/onlinereport/haskell2010/haskellch4.html) (declarations, user-defined datatypes) | 2026-11-30 | the syntax of the [Haskell exercises](../../programming-languages/exercises/README.md) and [algebraic data types and recursion](../../programming-languages/notes/algebraic-data-types-and-recursion.md) |
| `r7rs` | SHINN, A.; COWAN, J.; GLECKLER, A. A. (ed.). Revised⁷ Report on the Algorithmic Language Scheme. | <https://standards.scheme.org/corrected-r7rs/r7rs.html>, the small language, ratified in 2013, in the corrected edition of 19 December 2022; [chapter 3](https://standards.scheme.org/corrected-r7rs/r7rs-Z-H-5.html) (proper tail recursion), [chapter 4](https://standards.scheme.org/corrected-r7rs/r7rs-Z-H-6.html) (expressions), [chapter 5](https://standards.scheme.org/corrected-r7rs/r7rs-Z-H-7.html) (definitions) and [chapter 6](https://standards.scheme.org/corrected-r7rs/r7rs-Z-H-8.html) (standard procedures) | 2026-12-02 | the language of the [Scheme interpreter](../../programming-languages/scheme-interpreter/README.md) and [evaluation, scope and closures](../../programming-languages/notes/evaluation-scope-and-closures.md) |
| `ghc-guide` | GHC TEAM. Glasgow Haskell Compiler User's Guide. | <https://downloads.haskell.org/ghc/9.14.1/docs/users_guide/>, version 9.14.1, the version of the `haskell` image; the pages [Using GHCi](https://downloads.haskell.org/ghc/9.14.1/docs/users_guide/ghci.html) and [Warnings and sanity-checking](https://downloads.haskell.org/ghc/9.14.1/docs/users_guide/using-warnings.html) | 2026-11-30 | GHCi and the warnings of `-Wall`: the [Haskell exercises](../../programming-languages/exercises/README.md) and [algebraic data types and recursion](../../programming-languages/notes/algebraic-data-types-and-recursion.md) |
| `swi-prolog` | SWI-PROLOG. Reference manual. | <https://www.swi-prolog.org/pldoc/doc_for?object=manual>, version 11.1.1; the pages [unify_with_occurs_check/2](https://www.swi-prolog.org/pldoc/man?predicate=unify_with_occurs_check/2) and [Environment control (Prolog flags)](https://www.swi-prolog.org/pldoc/man?section=flags), for the flag `occurs_check` | 2026-12-03 | what another system does about the occurs check: the [mini-Prolog](../../programming-languages/mini-prolog/README.md) |

## Datasets

Datasets are listed in [`docs/datasets.md`](../datasets.md), with licence and checksum.

## Not verified yet

- WATT, D. A. Conceitos de linguagens de programação. 5. ed. Porto Alegre: Bookman, 2003. No record of a
  book by D. A. Watt with this title was found. The book by R. W. Sebesta below has the same title,
  publisher and year.
- SEBESTA, R. W. Conceitos de linguagens de programação. Bookman, 2003. ISBN 978-85-363-0171-6. Found on
  2026-11-30 in [Google Books](https://books.google.com.br/books?vid=ISBN9788536301716) (Bookman, 2003,
  this ISBN) and [ISBNsearch](https://isbnsearch.org/isbn/9788536301716) (Artmed, 2003, this ISBN); neither
  record gives the edition.
