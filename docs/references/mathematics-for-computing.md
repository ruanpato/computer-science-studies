# Mathematics for computing: references

The first four books come from the bibliography of the course on linear algebra; the others are the
standard texts on numerical linear algebra. Each ISBN-13 was found in the records named under "Checked",
for the edition given, and its check digit was computed again; where a record shows only the ISBN-10, the
ISBN-13 is that number with the prefix 978 and a new check digit. Where a record differs from the
bibliography, the table says so. Each DOI was resolved at doi.org and its metadata read from Crossref.

## Books

| Key | Reference | ISBN-13 | Checked | Used for |
|---|---|---|---|---|
| `anton2001` | ANTON, H.; RORRES, C. Álgebra linear com aplicações. 8. ed. Porto Alegre: Bookman, 2001. | 978-85-7307-847-3 | 2026-11-30, [Open Library](https://openlibrary.org/isbn/9788573078473) ("Álgebra Linear com Aplicações", 8 edition, Bookman, 2001, ISBN-10 8573078472, this ISBN; no authors and no city) and [Google Books](https://books.google.com.br/books?vid=ISBN9788573078473) (Howard Anton, Chris Rorres, Bookman, this ISBN, dated 2012, with no edition). No record shows Porto Alegre | systems, determinants and eigenvalues: [Linear algebra on a computer](../../mathematics-for-computing/notes/linear-algebra.md) and [computational linear algebra](../../mathematics-for-computing/linear-algebra/README.md) |
| `boldrini1986` | BOLDRINI, J. L. et al. Álgebra linear. 3. ed. São Paulo: HARBRA, 1986. | 978-85-294-0202-4 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9788529402024) ("Álgebra linear", José Luiz Boldrini, edição 3, HARBRA, 1986, ISBN-10 8529402022, this ISBN) and [Open Library](https://openlibrary.org/isbn/8529402022) (3 edition, São Paulo, Harbra, 1986, the same ISBNs). Neither record names the co-authors that "et al." stands for | systems, determinants and eigenvalues: [Linear algebra on a computer](../../mathematics-for-computing/notes/linear-algebra.md) |
| `leon1999` | LEON, S. J. Álgebra linear com aplicações. 4. ed. Rio de Janeiro: LTC, 1999. | 978-85-216-1150-9 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9788521611509) (Steven J. Leon, edição 4, LTC, 1999, ISBN-10 8521611501, this ISBN) and [Open Library](https://openlibrary.org/isbn/8521611501) (4 edition, the same ISBNs, dated 1998). No record shows Rio de Janeiro | linear algebra with applications: [Linear algebra on a computer](../../mathematics-for-computing/notes/linear-algebra.md) |
| `trefethen1997` | TREFETHEN, L. N.; BAU, D. Numerical Linear Algebra. Philadelphia: SIAM, 1997. | 978-0-89871-361-9 | 2026-11-30, [Open Library](https://openlibrary.org/isbn/9780898713619) (Lloyd N. Trefethen and David Bau, Philadelphia, Society for Industrial and Applied Mathematics, 1997, ISBN-10 0898713617) | conditioning, stability, Householder QR, least squares and the power method: [Linear algebra on a computer](../../mathematics-for-computing/notes/linear-algebra.md) and [computational linear algebra](../../mathematics-for-computing/linear-algebra/README.md) |
| `golub2013` | GOLUB, G. H.; VAN LOAN, C. F. Matrix Computations. 4. ed. Baltimore: Johns Hopkins University Press, 2013. | 978-1-4214-0794-4 | 2026-11-30, [Open Library](https://openlibrary.org/isbn/9781421407944) ("Matrix computations", Fourth Edition, The Johns Hopkins University Press, 2013, this ISBN). The record names Gene H. Golub only and gives no city | LU, Cholesky, QR and eigenvalue iterations and their costs: [Linear algebra on a computer](../../mathematics-for-computing/notes/linear-algebra.md) and [computational linear algebra](../../mathematics-for-computing/linear-algebra/README.md) |
| `higham2002` | HIGHAM, N. J. Accuracy and Stability of Numerical Algorithms. 2. ed. Philadelphia: SIAM, 2002. | 978-0-89871-521-7 | 2026-11-30, [Open Library](https://openlibrary.org/isbn/9780898715217) (2nd ed., Nicholas J. Higham, Philadelphia, Society for Industrial and Applied Mathematics, 2002, ISBN-10 0898715210) | backward stability of elimination with partial pivoting: [Linear algebra on a computer](../../mathematics-for-computing/notes/linear-algebra.md) and [computational linear algebra](../../mathematics-for-computing/linear-algebra/README.md) |

## Papers

| Key | Reference | DOI | Checked | Used for |
|---|---|---|---|---|
| `householder1958` | HOUSEHOLDER, A. S. Unitary Triangularization of a Nonsymmetric Matrix. Journal of the ACM, 5(4), 339–342, 1958. | 10.1145/320941.320947 | 2026-11-30, doi.org and Crossref | the reflections of QR: [Linear algebra on a computer](../../mathematics-for-computing/notes/linear-algebra.md) and [computational linear algebra](../../mathematics-for-computing/linear-algebra/README.md) |
| `vonmises1929` | VON MISES, R.; POLLACZEK-GEIRINGER, H. Praktische Verfahren der Gleichungsauflösung. ZAMM – Zeitschrift für Angewandte Mathematik und Mechanik, 9(1), 58–77, 1929. | 10.1002/zamm.19290090105 | 2026-11-30, doi.org and Crossref | the power method: [Linear algebra on a computer](../../mathematics-for-computing/notes/linear-algebra.md) and [computational linear algebra](../../mathematics-for-computing/linear-algebra/README.md) |
| `hilbert1894` | HILBERT, D. Ein Beitrag zur Theorie des Legendre'schen Polynoms. Acta Mathematica, 18, 155–159, 1894. | 10.1007/BF02418278 | 2026-11-30, Crossref | the Hilbert matrix: [Linear algebra on a computer](../../mathematics-for-computing/notes/linear-algebra.md) |
| `lauchli1961` | LÄUCHLI, P. Jordan-Elimination und Ausgleichung nach kleinsten Quadraten. Numerische Mathematik, 3(1), 226–240, 1961. | 10.1007/BF01386022 | 2026-11-30, Crossref | the Läuchli matrix, where the normal equations fail: [Linear algebra on a computer](../../mathematics-for-computing/notes/linear-algebra.md) and [computational linear algebra](../../mathematics-for-computing/linear-algebra/README.md) |

## Standards, manuals and documentation

None yet.

## Datasets

Datasets are listed in [`docs/datasets.md`](../datasets.md), with licence and checksum. The works of this
area use none: their examples are small invented matrices in the `examples/` folder of each work.

## Not verified yet

- POOLE, D. Álgebra Linear. São Paulo: Pioneira Thomson Learning, 2004. [Google Books](https://books.google.com.br/books?vid=ISBN9788522103591)
  shows "Álgebra Linear", Pioneira Thomson Learning, 2004, ISBN 978-85-221-0359-1, with no author and no
  edition; the [USP library catalogue](https://repositorio.usp.br/item/003271312) shows David Poole,
  "Álgebra linear", São Paulo, Pioneira Thomson Learning, 2004, with no ISBN. No record shows both.
