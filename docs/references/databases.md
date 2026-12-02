# Databases: references

The books come from the bibliography of the course on databases. Each ISBN-13 was found in the records
named under "Checked", for the edition given, and its check digit was computed again. Where a record gives
another year, publisher or edition than the bibliography, the table says so.

## Books

| Key | Reference | ISBN-13 | Checked | Used for |
|---|---|---|---|---|
| `elmasri2005` | ELMASRI, R.; NAVATHE, S. B. Sistemas de banco de dados. 4. ed. São Paulo: Pearson Addison Wesley, 2005. | 978-85-88639-17-1 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9788588639171) (edição 4, reimpressão, Pearson Addison Wesley, 2006, this ISBN) and [Open Library](https://openlibrary.org/isbn/9788588639171) (4th edition, Addison Wesley, 2005, this ISBN); the records give no city, and the bibliography gives São Paulo | the relational model, keys and SQL, and triggers in active databases: [DDL, triggers and PL/pgSQL](../../databases/notes/ddl-triggers-and-plpgsql.md) and the works [store-schema](../../databases/store-schema/README.md) and [triggers](../../databases/triggers/README.md); records in files, and B-trees and B+ trees as indexes: [pages and indexes](../../databases/notes/pages-and-indexes.md) and the work [dbms-simulator](../../databases/dbms-simulator/README.md) |
| `garciamolina2009` | GARCIA-MOLINA, H.; ULLMAN, J. D.; WIDOM, J. Database systems: the complete book. 2nd ed. Upper Saddle River: Pearson Prentice Hall, 2009. | 978-0-13-187325-4 | 2026-12-02, [Open Library](https://openlibrary.org/isbn/9780131873254) (2nd ed., Pearson Prentice Hall, Upper Saddle River, 2009, this ISBN) | the cost of a query in pages read: [pages and indexes](../../databases/notes/pages-and-indexes.md) and the work [dbms-simulator](../../databases/dbms-simulator/README.md) |
| `heuser2009` | HEUSER, C. A. Projeto de banco de dados. 6. ed. Porto Alegre: Bookman, 2009. (Série Livros Didáticos Informática UFRGS, v. 4). | 978-85-7780-382-8 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9788577803828) (edição 6, Bookman, 2009, volume 4 of the series, this ISBN); [Open Library](https://openlibrary.org/isbn/9788577803828) gives the same ISBN, Bookman, June 2008; the records give no city, and the bibliography gives Porto Alegre | designing a relational schema, with its tables and keys: [DDL, triggers and PL/pgSQL](../../databases/notes/ddl-triggers-and-plpgsql.md) and the work [store-schema](../../databases/store-schema/README.md) |
| `ramakrishnan2008` | RAMAKRISHNAN, R.; GEHRKE, J. Sistemas de gerenciamento de banco de dados. 3. ed. McGraw-Hill, 2008. | 978-85-7726-027-0 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9788577260270) (edição 3, McGraw-Hill Medical, 2008, this ISBN) and [Minha Biblioteca](https://minhabiblioteca.com.br/catalogo/livro/76858/sistemas-de-gerenciamento-de-banco-de-dados) (3. ed., AMGH, Porto Alegre, 2008, which gives this ISBN as the digital one and 978-85-63308-77-1 as the printed one); the bibliography gives São Paulo | pages of records with slots, the buffer pool and the organisation of files: [pages and indexes](../../databases/notes/pages-and-indexes.md) and the work [dbms-simulator](../../databases/dbms-simulator/README.md); transactions and locks: the two bookings at the same time in [DDL, triggers and PL/pgSQL](../../databases/notes/ddl-triggers-and-plpgsql.md) |
| `silberschatz2006` | SILBERSCHATZ, A.; KORTH, H. F.; SUDARSHAN, S. Sistema de banco de dados. 5. ed. Rio de Janeiro: Elsevier, 2006. | 978-85-352-1107-8 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9788535211078) (Elsevier, 2006, this ISBN, no edition) and the record of the [Unifei Itabira university library](https://www.flickr.com/photos/bunifeitabira/5609276323) (5 ed., 3rd reprint, Rio de Janeiro: Elsevier, 2006, ISBN 85-352-1107-1, a translation of Database System Concepts, 5th ed.); the bibliography gives no edition | SQL, integrity constraints, triggers, and concurrency control: [DDL, triggers and PL/pgSQL](../../databases/notes/ddl-triggers-and-plpgsql.md) and the works [store-schema](../../databases/store-schema/README.md) and [triggers](../../databases/triggers/README.md) |

## Papers

| Key | Reference | DOI | Checked | Used for |
|---|---|---|---|---|
| `bayer1972` | BAYER, R.; MCCREIGHT, E. M. Organization and maintenance of large ordered indexes. Acta Informatica, 1(3), 173-189, 1972. | 10.1007/BF00288683 | 2026-12-02, Crossref record of the DOI | the first B-trees: [pages and indexes](../../databases/notes/pages-and-indexes.md) and the work [dbms-simulator](../../databases/dbms-simulator/README.md) |
| `comer1979` | COMER, D. The ubiquitous B-tree. ACM Computing Surveys, 11(2), 121-137, 1979. | 10.1145/356770.356776 | 2026-12-02, Crossref record of the DOI | the B+ tree and the other variants of the B-tree: [pages and indexes](../../databases/notes/pages-and-indexes.md) and the work [dbms-simulator](../../databases/dbms-simulator/README.md) |

## Standards, manuals and documentation

| Key | Reference | URL and version | Checked | Used for |
|---|---|---|---|---|
| `postgresql17` | THE POSTGRESQL GLOBAL DEVELOPMENT GROUP. PostgreSQL 17 Documentation: Constraints; Numeric Types (Serial Types); PL/pgSQL, SQL Procedural Language; Trigger Functions; CREATE TRIGGER; SELECT (The Locking Clause); TOAST. | <https://www.postgresql.org/docs/17/>, the documentation of PostgreSQL 17.12, which the `postgres` service runs; the pages [Constraints](https://www.postgresql.org/docs/17/ddl-constraints.html), [Numeric Types](https://www.postgresql.org/docs/17/datatype-numeric.html), [PL/pgSQL](https://www.postgresql.org/docs/17/plpgsql.html), [Trigger Functions](https://www.postgresql.org/docs/17/plpgsql-trigger.html), [CREATE TRIGGER](https://www.postgresql.org/docs/17/sql-createtrigger.html), [The Locking Clause](https://www.postgresql.org/docs/17/sql-select.html#SQL-FOR-UPDATE-SHARE) and [TOAST](https://www.postgresql.org/docs/17/storage-toast.html) | 2026-11-30; TOAST, 2026-12-02 | primary and foreign keys, `SERIAL`, functions and trigger functions, `NEW`, `OLD` and `TG_OP`, and `FOR UPDATE`: [DDL, triggers and PL/pgSQL](../../databases/notes/ddl-triggers-and-plpgsql.md) and the works [store-schema](../../databases/store-schema/README.md) and [triggers](../../databases/triggers/README.md); values kept out of the row: [pages and indexes](../../databases/notes/pages-and-indexes.md) |

## Datasets

Datasets are listed in [`docs/datasets.md`](../datasets.md), with licence and checksum.

## Not verified yet

None.
