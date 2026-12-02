# Compilers: references

The books come from the bibliography of the course on compiler construction, except the RISC-V edition of
Patterson and Hennessy, which the computer organisation area uses too. Each ISBN-13 was found in the
records named under "Checked", for the edition given, and its check digit was computed again. Where a
record differs from the bibliography, the table says so. Each DOI was resolved at doi.org and its metadata
read from Crossref.

## Books

| Key | Reference | ISBN-13 | Checked | Used for |
|---|---|---|---|---|
| `aho2008` | AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. Compiladores: princípios, técnicas e ferramentas. 2. ed. Pearson Addison Wesley, 2008. | 978-85-88639-24-9 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9788588639249) (Compiladores: princípios, técnicas e ferramentas, edição 2, Pearson Addison Wesley, 2008, 634 páginas, ISBN 8588639246 and this ISBN); the record shows no authors, which come from the bibliography of the course, and the bibliography gives 1. ed., São Paulo, Pearson/Prentice Hall, 2007 | grammars, FIRST and FOLLOW, LR(0) items, SLR, LALR and canonical LR tables, conflicts and the dangling else: [Bottom-up parsing](../../compilers/notes/bottom-up-parsing.md) and the [compiler front end](../../compilers/front-end/README.md); synthesized and inherited attributes, syntax-directed definitions and translation schemes, dependency graphs, symbol tables and type checking: [Semantic analysis](../../compilers/notes/semantic-analysis.md) and the [semantic analysis](../../compilers/semantic-analysis/README.md); three-address code and the translation of control flow, run-time environments and frames, basic blocks and flow graphs, the optimisation of basic blocks, register allocation and live variables: [Code generation](../../compilers/notes/code-generation.md) and the [back end](../../compilers/back-end/README.md); tokens, precedence, scopes and the passing of parameters, calling sequences and the cost of generated code: [Defining a language](../../compilers/notes/language-definition.md), [Compiled and hand-written code](../../compilers/notes/compiled-and-hand-written-code.md) and the [reference of Tatu](../../compilers/tatu-language/README.md) |
| `patterson2021` | PATTERSON, D. A.; HENNESSY, J. L. Computer organization and design RISC-V edition: the hardware software interface. 2nd ed. Morgan Kaufmann/Elsevier, 2021. | 978-0-12-820331-6 | 2026-12-01, [Open Library](https://openlibrary.org/isbn/9780128203316) (Computer Organization and Design RISC-V Edition, RISC-V Edition, 2. Edition, 2021, Elsevier Science & Technology and Morgan Kaufmann, this ISBN) | procedure calls, the registers that a call saves and the stack of RISC-V: [Code generation](../../compilers/notes/code-generation.md) and the [back end](../../compilers/back-end/README.md); instruction counts, time and cache misses: [Compiled and hand-written code](../../compilers/notes/compiled-and-hand-written-code.md) and the [reference of Tatu](../../compilers/tatu-language/README.md) |

## Papers

| Key | Reference | DOI | Checked | Used for |
|---|---|---|---|---|
| `knuth1965` | KNUTH, D. E. On the translation of languages from left to right. Information and Control, 8(6), 607–639, 1965. | 10.1016/S0019-9958(65)90426-2 | 2026-11-30, doi.org and Crossref | LR(k) parsing and the canonical LR(1) collection: [Bottom-up parsing](../../compilers/notes/bottom-up-parsing.md) and the [compiler front end](../../compilers/front-end/README.md) |
| `deremer1971` | DEREMER, F. L. Simple LR(k) grammars. Communications of the ACM, 14(7), 453–460, 1971. | 10.1145/362619.362625 | 2026-11-30, doi.org and Crossref | SLR tables, the LR(0) automaton with FOLLOW as lookahead: [Bottom-up parsing](../../compilers/notes/bottom-up-parsing.md) and the [compiler front end](../../compilers/front-end/README.md) |
| `deremer1982` | DEREMER, F.; PENNELLO, T. Efficient Computation of LALR(1) Look-Ahead Sets. ACM Transactions on Programming Languages and Systems, 4(4), 615–649, 1982. | 10.1145/69622.357187 | 2026-11-30, doi.org and Crossref | the faster way to LALR(1) lookaheads that the front end names as a limitation: [Bottom-up parsing](../../compilers/notes/bottom-up-parsing.md) and the [compiler front end](../../compilers/front-end/README.md) |
| `knuth1968` | KNUTH, D. E. Semantics of context-free languages. Mathematical Systems Theory, 2(2), 127–145, 1968. | 10.1007/BF01692511 | 2026-12-01, doi.org and Crossref | synthesized and inherited attributes: [Semantic analysis](../../compilers/notes/semantic-analysis.md) and the [semantic analysis](../../compilers/semantic-analysis/README.md) |
| `poletto1999` | POLETTO, M.; SARKAR, V. Linear scan register allocation. ACM Transactions on Programming Languages and Systems, 21(5), 895–913, 1999. | 10.1145/330249.330250 | 2026-12-01, doi.org and Crossref | register allocation by linear scan, and spilling the interval that ends last: [Code generation](../../compilers/notes/code-generation.md) and the [back end](../../compilers/back-end/README.md) |

## Standards, manuals and documentation

None yet.

## Datasets

Datasets are listed in [`docs/datasets.md`](../datasets.md), with licence and checksum.

## Not verified yet

- HOPCROFT, J. E.; MOTWANI, R.; ULLMAN, J. D. Introdução à Teoria dos Autômatos, Linguagens e Computação.
  1. ed. Campus, 2002. [Google Books](https://books.google.com.br/books?vid=ISBN9788535210729) shows
  ISBN 978-85-352-1072-9 for "Introdução à Teoria De Autômatos, Linguagens E Com", by John E Hopcroft,
  Jeffrey D. Ullman and Rajeev Motwani, Elsevier Editora, 2002, 584 páginas, but no edition.
- LOUDEN, K. C. Compiladores: Princípios e Práticas. 1. ed. Thomson Pioneira, 2004.
  [Google Books](https://books.google.com.br/books?vid=ISBN9788522104222) shows ISBN 978-85-221-0422-2 for
  "Compiladores - Princípios e Práticas", by Kenneth C. Louden, Pioneira Thomson Learning, 2004,
  569 páginas, but no edition.
