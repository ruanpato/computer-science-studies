# Self-study: references

The works of this area did not follow a course, so the list has textbooks on the ideas they use, the
paper that defines REST, the standard of HTTP and the documentation of the libraries they call. Each
ISBN-13 was found in the records named under "Checked", for the edition given, and its check digit was
computed again; each DOI was resolved at doi.org and its record read at Crossref.

## Books

| Key | Reference | ISBN-13 | Checked | Used for |
|---|---|---|---|---|
| `knuth2011` | KNUTH, Donald E. The Art of Computer Programming, Volume 4A: Combinatorial Algorithms, Part 1. Boston: Addison-Wesley, 2011. | 978-0-201-03804-0 | 2026-11-30, the [InformIT shop](https://www.informit.com/store/art-of-computer-programming-volume-4a-combinatorial-9780201038040) (1st edition, Addison-Wesley Professional, 2011, this ISBN; chapter 7.2, "Generating All Possibilities") and [Google Books](https://books.google.com.br/books?vid=ISBN9780201038040) (Addison-Wesley, 2011, this ISBN, with "3" in the edition field); the records give no city | the subsets of a set as $n$-bit numbers: [subsets, sequences and fair shares](../../self-study/notes/subsets-sequences-and-shares.md) |
| `cormen2012` | CORMEN, Thomas H.; LEISERSON, Charles E.; RIVEST, Ronald L.; STEIN, Clifford. Algoritmos: teoria e prática. 3. ed. Rio de Janeiro: Elsevier, 2012. | 978-85-352-3699-6 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9788535236996) (edição 3, 2012, this ISBN, with GEN LTC as publisher); the publisher Elsevier comes from the check of 2026-11-28 in the [algorithms and data structures references](algorithms-and-data-structures.md) | asymptotic notation and the cost of the algorithms: [subsets, sequences and fair shares](../../self-study/notes/subsets-sequences-and-shares.md) |
| `grinberg2018` | GRINBERG, Miguel. Flask Web Development: Developing Web Applications with Python. 2. ed. Sebastopol: O'Reilly, 2018. | 978-1-4919-9173-2 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9781491991732) (edição 2, O'Reilly, 2018, this ISBN); the record gives no city | Flask, blueprints and the application factory: [HTTP, scraping and a REST API](../../self-study/notes/http-scraping-and-rest.md) and the [Flask REST API](../../self-study/flask-restful-api/README.md) |

## Papers

| Key | Reference | DOI | Checked | Used for |
|---|---|---|---|---|
| `fielding2002` | FIELDING, Roy T.; TAYLOR, Richard N. Principled design of the modern Web architecture. ACM Transactions on Internet Technology, 2(2), 115–150, 2002. | 10.1145/514183.514185 | 2026-11-30, doi.org (resolves to the ACM Digital Library) and the Crossref record (title, authors, volume 2, issue 2, pages 115–150, May 2002) | REST and its constraints: [HTTP, scraping and a REST API](../../self-study/notes/http-scraping-and-rest.md) |

## Standards, manuals and documentation

| Key | Reference | URL and version | Checked | Used for |
|---|---|---|---|---|
| `rfc9110` | FIELDING, R.; NOTTINGHAM, M.; RESCHKE, J. (ed.). RFC 9110: HTTP Semantics. RFC Editor, 2022. STD 97. DOI 10.17487/RFC9110. | <https://www.rfc-editor.org/rfc/rfc9110.html>, June 2022; sections 9.3.1 (GET), 9.3.3 (POST) and 15.5.6 (405 Method Not Allowed) | 2026-11-30, [RFC Editor](https://www.rfc-editor.org/info/rfc9110) and the Crossref record of the DOI | methods and status codes: [HTTP, scraping and a REST API](../../self-study/notes/http-scraping-and-rest.md) |
| `flask` | PALLETS. Flask Documentation: blueprints and testing. | <https://flask.palletsprojects.com/en/stable/blueprints/> and <https://flask.palletsprojects.com/en/stable/testing/>, version 3.1.x; the `python` image runs Flask 3.1.3 | 2026-11-30 | blueprints with `url_prefix` and `app.test_client()`: [HTTP, scraping and a REST API](../../self-study/notes/http-scraping-and-rest.md) and the [Flask REST API](../../self-study/flask-restful-api/README.md) |
| `flask-restful` | FLASK-RESTFUL. Flask-RESTful documentation: Quickstart. | <https://flask-restful.readthedocs.io/en/latest/quickstart.html>, version 0.3.10, which the `python` image runs | 2026-11-30 | resources as classes and `api.add_resource`: [HTTP, scraping and a REST API](../../self-study/notes/http-scraping-and-rest.md) |
| `flask-sqlalchemy` | FLASK-SQLALCHEMY. Flask-SQLAlchemy Documentation. | <https://flask-sqlalchemy.readthedocs.io/en/stable/>, version 3.1.x; the `python` image runs 3.1.1 | 2026-11-30 | the `db` of the API: [Flask REST API](../../self-study/flask-restful-api/README.md) |
| `sqlalchemy` | SQLALCHEMY. SQLAlchemy 2.1 Documentation: Working with Transactions and the DBAPI. | <https://docs.sqlalchemy.org/en/21/tutorial/dbapi_transactions.html>, release 2.1.9, which the `python` image runs | 2026-11-30 | `text()` with `:name` parameters and "commit as you go": [HTTP, scraping and a REST API](../../self-study/notes/http-scraping-and-rest.md) |
| `requests` | REQUESTS. Requests: HTTP for Humans, Quickstart. | <https://requests.readthedocs.io/en/latest/user/quickstart/>, release 2.34.2, which the `python` image runs | 2026-11-30 | `requests.get` and `response.text`: [news scraper](../../self-study/news-scraper/README.md) |
| `beautifulsoup` | BEAUTIFUL SOUP. Beautiful Soup Documentation. | <https://www.crummy.com/software/BeautifulSoup/bs4/doc/>; the page names both 4.14.3 and 4.15.0, and the `python` image runs 4.15.0 | 2026-11-30 | `find_all` with `class_`: [HTTP, scraping and a REST API](../../self-study/notes/http-scraping-and-rest.md) and the [news scraper](../../self-study/news-scraper/README.md) |
| `postgresql17` | POSTGRESQL GLOBAL DEVELOPMENT GROUP. PostgreSQL 17 Documentation: Date/Time Types; Client Connection Defaults; libpq Environment Variables. | <https://www.postgresql.org/docs/17/datatype-datetime.html>, <https://www.postgresql.org/docs/17/runtime-config-client.html> and <https://www.postgresql.org/docs/17/libpq-envars.html>, version 17.12 | 2026-11-30 | `DateStyle` and the `PG` variables: [HTTP, scraping and a REST API](../../self-study/notes/http-scraping-and-rest.md) and the [Flask REST API](../../self-study/flask-restful-api/README.md) |
| `python314` | PYTHON SOFTWARE FOUNDATION. The Python Language Reference, 6. Expressions; The Python Standard Library, Built-in Types. | <https://docs.python.org/3.14/reference/expressions.html#binary-arithmetic-operations> and <https://docs.python.org/3.14/library/stdtypes.html#bitwise-operations-on-integer-types>, version 3.14.10 | 2026-11-30 | floor division, modulo and the bitwise operators: [subsets, sequences and fair shares](../../self-study/notes/subsets-sequences-and-shares.md) |

## Datasets

Datasets are listed in [`docs/datasets.md`](../datasets.md), with licence and checksum.

## Not verified yet

- MITCHELL, Ryan. Web Scraping with Python. O'Reilly. The pages of the publisher refused the request, so no
  edition or ISBN was confirmed.
