# Software engineering: references

The books come from the bibliography of the course on software engineering. Each ISBN-13 was found in the
records named under "Checked", for the edition given, and its check digit was computed again. Where a
record gives another year, publisher or subtitle than the bibliography, the table says so.

## Books

| Key | Reference | ISBN-13 | Checked | Used for |
|---|---|---|---|---|
| `pressman2011` | PRESSMAN, R. S. Engenharia de software: uma abordagem profissional. 7. ed. AMGH, 2011. | 978-85-63308-33-7 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9788563308337) (edição 7, AMGH, 2011, this ISBN, no subtitle) and [Open Library](https://openlibrary.org/isbn/9788563308337.json) (with the subtitle, McGraw-Hill, 2011); the records give no city, and the bibliography gives São Paulo: Bookman | requirements, use cases and levels of testing: [requirements, data model and tests](../../software-engineering/notes/requirements-data-model-and-tests.md); testable requirements and the design of test cases: [testable requirements](../../software-engineering/notes/testable-requirements-and-traceability.md) |
| `sommerville2007` | SOMMERVILLE, I. Engenharia de software. 8. ed. Pearson Prentice Hall, 2007. | 978-85-88639-28-7 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9788588639287) (edição 8, Pearson Prentice Hall, 2007, this ISBN) and [Skoob](https://www.skoob.com.br/pt/book/65936?title=book/engenharia-de-software) (Addison Wesley, 2007, this ISBN); the records give no city, and the bibliography gives São Paulo: Addison-Wesley, 2008 | requirements, system models and testing: [requirements, data model and tests](../../software-engineering/notes/requirements-data-model-and-tests.md); testable requirements and the design of test cases: [testable requirements](../../software-engineering/notes/testable-requirements-and-traceability.md) |
| `wazlawick2013` | WAZLAWICK, R. S. Engenharia de software: conceitos e práticas. Rio de Janeiro: Elsevier, 2013. | 978-85-352-6084-7 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9788535260847) (Elsevier, 2013, this ISBN) and [Travessa](https://www.travessa.com.br/engenharia-de-software-conceitos-e-praticas/artigo/a7f67406-0100-489a-8412-b661c8822647) (1st edition, Elsevier, 2013, this ISBN); the records give no city | requirements, use cases and testing: [requirements, data model and tests](../../software-engineering/notes/requirements-data-model-and-tests.md); testable requirements and the design of test cases: [testable requirements](../../software-engineering/notes/testable-requirements-and-traceability.md) |
| `pfleeger2004` | PFLEEGER, S. L. Engenharia de software: teoria e prática. 2. ed. São Paulo: Prentice Hall, 2004. | 978-85-87918-31-4 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9788587918314) (edição 2, Prentice Hall, 2004, this ISBN) and [Skoob](https://www.skoob.com.br/engenharia-de-software-62763ed69242.html) (Prentice-Hall, 2004, the ISBN-10 of the same book); the records give no city | not cited in a note yet |
| `cohn2011` | COHN, M. Desenvolvimento de software com Scrum: aplicando métodos ágeis com sucesso. Bookman, 2011. | 978-85-7780-807-6 | 2026-12-04, [Google Books](https://books.google.com.br/books?vid=ISBN9788577808076) (title, subtitle, Bookman, 2011, 496 pages, this ISBN); the record gives no city | how a team starts to use Scrum: [Scrum, estimates and burndown](../../software-engineering/notes/scrum.md) |
| `cohn2006` | COHN, M. Agile Estimating and Planning. Prentice Hall, 2006. | 978-0-13-147941-8 | 2026-12-04, [Google Books](https://books.google.com.br/books?vid=ISBN9780131479418) (Prentice Hall Professional Technical Reference, 2006, this ISBN) and [Open Library](https://openlibrary.org/books/OL3407465M/Agile_estimating_and_planning) (Mike Cohn, this ISBN); not in the bibliography of the course | group estimates and planning: [Scrum, estimates and burndown](../../software-engineering/notes/scrum.md) |

## Papers

None yet.

## Standards, manuals and documentation

| Key | Reference | URL and version | Checked | Used for |
|---|---|---|---|---|
| `php-manual` | THE PHP DOCUMENTATION GROUP. PHP Manual: password_hash, password_verify, mysqli prepared statements and sessions. | <https://www.php.net/manual/en/function.password-hash.php>, <https://www.php.net/manual/en/function.password-verify.php>, <https://www.php.net/manual/en/mysqli.quickstart.prepared-statements.php> and <https://www.php.net/manual/en/book.session.php>, which show no version; the `web` image runs PHP 8.6 | 2026-11-30 | password hashes, bound queries and sessions: [requirements, data model and tests](../../software-engineering/notes/requirements-data-model-and-tests.md) and [veterinary-clinic](../../software-engineering/veterinary-clinic/README.md) |
| `mariadb-foreign-keys` | MARIADB. MariaDB Server documentation: Foreign Keys. | <https://mariadb.com/docs/server/ha-and-performance/optimization-and-tuning/optimization-and-indexes/foreign-keys>, which shows no version; the `web-db` service runs MariaDB 12.3 | 2026-11-30 | the foreign keys of `database.sql` and the indexes they need: [requirements, data model and tests](../../software-engineering/notes/requirements-data-model-and-tests.md) |
| `scrum-guide-2020` | SCHWABER, K.; SUTHERLAND, J. The Scrum Guide. November 2020. | <https://scrumguides.org/scrum-guide.html>, version of November 2020, the current one on the site; the changes since 2017 are in <https://scrumguides.org/revisions.html> | 2026-12-04 | the definition of Scrum: [Scrum, estimates and burndown](../../software-engineering/notes/scrum.md) |
| `scrum-guide-2017` | SCHWABER, K.; SUTHERLAND, J. The Scrum Guide. November 2017. | <https://scrumguides.org/scrum-guide-2017.html>, version of November 2017 | 2026-12-04 | the Scrum that was in force in 2019: [Scrum, estimates and burndown](../../software-engineering/notes/scrum.md) and [scrum-case-study](../../software-engineering/scrum-case-study/README.md) |

## Datasets

Datasets are listed in [`docs/datasets.md`](../datasets.md), with licence and checksum.

## Not verified yet

None.
