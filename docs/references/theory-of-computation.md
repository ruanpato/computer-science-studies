# Theory of computation: references

The books come from the bibliography of the courses on formal languages and automata and on compiler
construction. Each ISBN-13 was found in the records named under "Checked", for the edition given,
and its check digit was computed again. Where a record differs from the bibliography, the table says so.
Each DOI was resolved at doi.org and its metadata read from Crossref.

## Books

| Key | Reference | ISBN-13 | Checked | Used for |
|---|---|---|---|---|
| `menezes2008` | MENEZES, P. B. Linguagens formais e autômatos. 5. ed. Bookman, 2008. (Série livros didáticos, v. 3). | 978-85-7780-266-1 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9788577802661) (Paulo Blauth Menezes, edição 5, reimpressão, Bookman, 2008, volume 3 de Série livros didáticos, this ISBN); the record gives no city, and the bibliography gives Porto Alegre | finite automata and regular expressions: [Finite automata](../../theory-of-computation/notes/finite-automata.md), [Lexical analysis with finite automata](../../theory-of-computation/notes/lexical-analysis.md), the [finite automata toolkit](../../theory-of-computation/automata/README.md) and the [lexical analyser generator](../../theory-of-computation/lexer-generator/README.md); context-free grammars, normal forms and pushdown automata: [Context-free grammars and pushdown automata](../../theory-of-computation/notes/context-free-grammars.md) and the [context-free grammar toolkit](../../theory-of-computation/context-free-grammars/README.md) |
| `davis1994` | DAVIS, M. D.; SIGAL, R.; WEYUKER, E. J. Computability, Complexity, and Languages: Fundamentals of Theoretical Computer Science. 2. ed. Boston: Academic Press, 1994. | 978-0-12-206382-4 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9780122063824) (Martin Davis, Ron Sigal, Elaine J. Weyuker, Academic Press, 1994, this ISBN) and [Open Library](https://openlibrary.org/isbn/9780122063824) (2nd ed., Boston, Academic Press, 1994, this ISBN). The bibliography names Davis and Weyuker only and gives Morgan Kaufmann; the records give three authors and Academic Press | regular languages and finite automata: [Finite automata](../../theory-of-computation/notes/finite-automata.md) and the [finite automata toolkit](../../theory-of-computation/automata/README.md); context-free languages and pushdown automata: [Context-free grammars and pushdown automata](../../theory-of-computation/notes/context-free-grammars.md) and the [context-free grammar toolkit](../../theory-of-computation/context-free-grammars/README.md) |
| `aho2008` | AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. Compiladores: princípios, técnicas e ferramentas. 2. ed. Pearson Addison Wesley, 2008. | 978-85-88639-24-9 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9788588639249) (Compiladores: princípios, técnicas e ferramentas, edição 2, Pearson Addison Wesley, 2008, 634 páginas, ISBN 8588639246 and this ISBN); the record shows no authors, which come from the bibliography of the course on compiler construction, and the bibliography gives 1. ed., São Paulo, Pearson/Prentice Hall, 2007 | lexical analysis, tokens and the longest match: [Lexical analysis with finite automata](../../theory-of-computation/notes/lexical-analysis.md) and the [lexical analyser generator](../../theory-of-computation/lexer-generator/README.md); left recursion and ambiguity: [Context-free grammars and pushdown automata](../../theory-of-computation/notes/context-free-grammars.md) and the [context-free grammar toolkit](../../theory-of-computation/context-free-grammars/README.md) |

## Papers

| Key | Reference | DOI | Checked | Used for |
|---|---|---|---|---|
| `thompson1968` | THOMPSON, K. Programming Techniques: Regular expression search algorithm. Communications of the ACM, 11(6), 419–422, 1968. | 10.1145/363347.363387 | 2026-11-30, doi.org and Crossref | Thompson's construction, from a regular expression to an ε-NFA: [Finite automata](../../theory-of-computation/notes/finite-automata.md), [Lexical analysis with finite automata](../../theory-of-computation/notes/lexical-analysis.md), the [finite automata toolkit](../../theory-of-computation/automata/README.md) and the [lexical analyser generator](../../theory-of-computation/lexer-generator/README.md) |
| `hopcroft1971` | HOPCROFT, J. E. An n log n algorithm for minimizing states in a finite automaton. In: Theory of Machines and Computations, 189–196. Academic Press, 1971. | 10.1016/B978-0-12-417750-5.50022-1 | 2026-11-30, Crossref (chapter of the book with ISBN 978-0-12-417750-5) | the minimisation in $O(n \log n)$ that the toolkit names as a limitation: [Finite automata](../../theory-of-computation/notes/finite-automata.md) and the [finite automata toolkit](../../theory-of-computation/automata/README.md) |
| `reps1998` | REPS, T. "Maximal-munch" tokenization in linear time. ACM Transactions on Programming Languages and Systems, 20(2), 259–273, 1998. | 10.1145/276393.276394 | 2026-11-30, doi.org and Crossref | the longest match in linear time, which the generator names as a limitation: [Lexical analysis with finite automata](../../theory-of-computation/notes/lexical-analysis.md) and the [lexical analyser generator](../../theory-of-computation/lexer-generator/README.md) |
| `chomsky1959` | CHOMSKY, N. On certain formal properties of grammars. Information and Control, 2(2), 137–167, 1959. | 10.1016/S0019-9958(59)90362-6 | 2026-12-02, doi.org and Crossref | the hierarchy of grammars and the normal form: [Context-free grammars and pushdown automata](../../theory-of-computation/notes/context-free-grammars.md) and the [context-free grammar toolkit](../../theory-of-computation/context-free-grammars/README.md) |
| `younger1967` | YOUNGER, D. H. Recognition and parsing of context-free languages in time n³. Information and Control, 10(2), 189–208, 1967. | 10.1016/S0019-9958(67)80007-X | 2026-12-02, doi.org and Crossref | the CYK algorithm: [Context-free grammars and pushdown automata](../../theory-of-computation/notes/context-free-grammars.md) and the [context-free grammar toolkit](../../theory-of-computation/context-free-grammars/README.md) |
| `cantor1962` | CANTOR, D. G. On the ambiguity problem of Backus systems. Journal of the ACM, 9(4), 477–479, 1962. | 10.1145/321138.321145 | 2026-12-02, doi.org and Crossref | no algorithm decides whether a grammar is ambiguous: [Context-free grammars and pushdown automata](../../theory-of-computation/notes/context-free-grammars.md) and the [context-free grammar toolkit](../../theory-of-computation/context-free-grammars/README.md) |

## Standards, manuals and documentation

None yet.

## Datasets

Datasets are listed in [`docs/datasets.md`](../datasets.md), with licence and checksum.

## Not verified yet

- HOPCROFT, J. E.; MOTWANI, R.; ULLMAN, J. D. Introdução à Teoria dos Autômatos, Linguagens e Computação.
  1. ed. Rio de Janeiro: Campus, 2002. [Google Books](https://books.google.com.br/books?vid=ISBN9788535210729)
  shows ISBN 978-85-352-1072-9 for "Introdução à Teoria de Autômatos, Linguagens e Computação", Elsevier,
  2002, but no edition and no city.
