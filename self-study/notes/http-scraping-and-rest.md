**English** · [Português](http-scraping-and-rest.pt-BR.md)

# HTTP, scraping and a REST API

Two works of this area talk over the Web: a scraper that downloads pages and picks the headlines out of
their HTML, and a REST API in Flask that answers requests and keeps people in PostgreSQL. This note explains
the request and the response of HTTP, how a scraper finds things in a page, what makes an interface REST,
and how the API sends its values to the database.

**Before reading:** Python classes and dictionaries, and what HTML and SQL look like.
**In this repository:** [news scraper](../news-scraper/README.md) and [Flask REST API](../flask-restful-api/README.md).

## A request and its response

In HTTP a client sends a **request** and a server sends back a **response**. The request names a
**method**, the resource it is about and, for some methods, a body; the response carries a three-digit
**status code** and, usually, a body.

- `GET` asks for a representation of the resource and changes nothing on the server.
- `POST` sends a body for the resource to process, for example to create something.
- `200 OK` says the request worked; `404 Not Found`, that the server has no such resource; `405 Method
  Not Allowed`, that the resource exists but does not take that method.

### Worked example

The development server of the API, started with `python run.py`, answered these four requests:

| Request | Status | Body |
|---|---|---|
| `GET /api/Hello` | 200 | `{"message": "Hello, World!"}` |
| `POST /api/Hello` | 200 | `{"message": "Hello, World!"}` |
| `PUT /api/Hello` | 405 | `{"message": "The method is not allowed for the requested URL."}` |
| `GET /api/People` | 404 | an HTML page that says "Not Found" |

`Hello` has a `get` and a `post` method and no `put`, so Flask-RESTful answers `PUT` with 405 by itself;
`/api/People` is not routed at all.

## Scraping a page

A **scraper** reads a page made for people and takes data out of it. It downloads the HTML, parses it into
a tree of elements and searches the tree for the elements that hold the data, here by their tag and their
`class` attribute.

### How it works

```text
for each site:
    html = GET the address of the site
    tree = parse html
    for each element of tree with the tag and the class of a headline:
        print the first line of its text
```

### Worked example

The recorded page of G1 in `tests/pages/` has three links:

```html
<a class="feed-post-link" href="/1">Galinha de Pedra Mole bota ovo em formato de estrela</a>
<a class="feed-post-link" href="/2">Campeonato de cochilo termina empatado após seis horas</a>
<a class="menu-link" href="/3">Este link é do menu, não do feed</a>
```

The scraper looks for `a` elements of class `feed-post-link`, so it prints the first two and skips the menu
link. On the recorded BBC page it looks for `span` elements of class `title-link__title-text`; a headline
whose text starts with a line break comes out as an empty line, because only the first line is kept.

### A selector depends on the page

The tag and the class are a choice of the site, not a promise, and they change when the site is redrawn.
On 2026-11-30 the page `https://www.bbc.com/portuguese` still answered, but no element had the class
`title-link__title-text`, so the scraper printed no headline for it; the front page of G1 still had
`feed-post-link`. For that reason the tests never reach the network: `tests/offline.py` replaces
`requests.get` with a function that reads the pages of `tests/pages/`, a **test double**, so the result
depends only on the files of the repository.

### Cost

One request per site, and a parse that is linear in the size of the page. The time is spent waiting for the
network.

### In the code

In [headlines.py](../news-scraper/headlines.py), `requests.get(sites[i])` downloads a page,
`BeautifulSoup(request.text, "html.parser")` parses it, and `soup.find_all(p_type[i], class_=p_class[i])`
finds the headlines. The tag and the class of each site are in the lists `p_type` and `p_class`.

## Resources and REST

**REST** (Representational State Transfer) is the architectural style that Fielding and Taylor describe for
the Web. Its main constraints, in short:

- everything the interface offers is a **resource** with an address of its own;
- every resource is handled through the same small set of methods, the **uniform interface**;
- the client and the server exchange **representations** of a resource, such as a JSON object;
- each request carries everything needed to understand it, and the server keeps no session between two
  requests.

### How it works

Flask-RESTful turns that into code: a resource is a class, and each HTTP method it accepts is a method of
the class with the same name. A blueprint groups the routes under a prefix, and the application registers
it.

```mermaid
sequenceDiagram
    participant C as client
    participant F as Flask application
    participant B as blueprint api (/api)
    participant H as Hello
    C->>F: GET /api/Hello
    F->>B: path under /api
    B->>H: route /Hello, method get
    H-->>B: {"message": "Hello, World!"}
    B-->>C: 200, the dictionary as JSON
```

### Worked example

[app.py](../flask-restful-api/app.py) makes the blueprint and routes the resource:

```python
api_bp = Blueprint("api", __name__)
api = Api(api_bp)
api.add_resource(Hello, "/Hello")
```

and `create_app` in [run.py](../flask-restful-api/run.py) registers it with `url_prefix="/api"`. The full
path is the prefix followed by the route, `/api/Hello`. With the route written `Hello`, without the slash,
Flask-RESTful joins them into `/apiHello`, and `/api/Hello` answers 404.

### In the code

`create_app` is an **application factory**: it builds and configures a new application on each call, so the
tests can build one without starting a server. `tests/client.py` calls it and sends requests with
`app.test_client()`, which goes through the routes as a real request would. [model.py](../flask-restful-api/model.py)
makes the `db` of Flask-SQLAlchemy, which `create_app` binds to the application with `db.init_app(app)`.

## Sending values to the database

The person helper of the API writes SQL with **bound parameters**: the query names a placeholder, `:name`,
and the value travels apart from the text of the query. The database never reads the value as SQL, so an
apostrophe is just a character and a value cannot change the query, which closes the door to **SQL
injection**.

### Worked example

For the person `{"name": "Joana D'Arc Pinguim", "title": "Ms.", "email": ..., "birthday": "1990-01-31"}`,
`createPerson` builds from the keys of the dictionary

```sql
INSERT INTO "Person" ("name", "title", "email", "birthday") VALUES (:name, :title, :email, :birthday);
```

and hands the dictionary over as the values. Written with each value between quotes, the same query would
have read `VALUES ('Joana D'Arc Pinguim', ...)`, and the apostrophe would have ended the string in the middle
of the name.

### Transactions and dates

A connection of SQLAlchemy 2 opens a transaction with its first statement and rolls it back when it closes,
unless the code commits: the documentation calls committing after the statements "commit as you go".
`executeQuery` commits after each query and rolls back after a failed one, so that the next query can run.

The sample data writes birthdays as day-month-year, `25-04-1944`. PostgreSQL reads such a date by its
`DateStyle` setting, and `insert.sql` starts with `SET datestyle = 'ISO, DMY'`.

### In the code

[database.py](../flask-restful-api/resources/helpers/database.py) runs
`self.connection.execute(db.text(query), parameters or {})` and then `self.connection.commit()`. The address
of the engine is `postgresql+psycopg2://` alone: libpq takes the host, the user, the password and the
database from `PGHOST`, `PGUSER`, `PGPASSWORD` and `PGDATABASE`, which `tests/run-tests.sh` sets to the
service of `compose.yaml`.

## Common mistakes

- **Building SQL by joining strings.** A value with an apostrophe breaks the query, and a value written on
  purpose can change it. `createPerson` still joins the `id` it read back into its last two queries; that
  `id` is an integer from the database, not a value from the client.
- **Forgetting the commit.** Without it the inserts look fine on the connection that made them and vanish
  when it closes.
- **Trusting a selector forever.** A scraper that finds nothing prints nothing: check what it finds against
  a recorded page.
- **A prefix and a route without the slash between them.** The route answers at an address nobody asks for.

## Check yourself

1. What does `DELETE /api/Hello` get, and why not 404?
2. Add an `a` element of class `feed-post-link` to `tests/pages/g1.globo.com.html` and run the tests. Which
   expected file changes, and how?
3. What does the query of `createPerson` look like for a person without `title`?
4. Add a resource at `/api/People` whose `get` returns what `getAllPersons` returns. Which status does
   `POST /api/People` get then?

## References

The ISBNs, the DOIs and where each entry was checked are in the
[self-study references](../../docs/references/self-study.md).

- FIELDING, R. T.; TAYLOR, R. N. Principled design of the modern Web architecture. ACM Transactions on
  Internet Technology, 2(2), 115–150, 2002. For REST and its constraints.
- FIELDING, R.; NOTTINGHAM, M.; RESCHKE, J. (ed.). RFC 9110: HTTP Semantics. 2022. Sections 9.3.1 (GET),
  9.3.3 (POST) and 15.5.6 (405 Method Not Allowed).
- GRINBERG, M. Flask Web Development. 2. ed. O'Reilly, 2018. For Flask, blueprints and the application
  factory.
- The documentation of Flask 3.1, Flask-RESTful 0.3.10, Flask-SQLAlchemy 3.1, SQLAlchemy 2.1, Requests 2.34,
  Beautiful Soup 4 and PostgreSQL 17, for each call used here.
