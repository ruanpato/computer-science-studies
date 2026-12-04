**English** · [Português](README.pt-BR.md)

# Web development

First web pages, from 2017: HTML and CSS by hand, a personal page in two versions, a contact form sent to
a PHP script, and the screens of a front-end project. The text of the pages is in Portuguese; the file
names, classes, field names and comments are in English, and every page and stylesheet validates. Each
folder below is a work of its own, with its README, its tests and a command that opens it.

| Work | What it shows | Runs in |
|---|---|---|
| [html-basics](html-basics/README.md) | first pages: headings, paragraphs, lists, a table, images and links | `node`, with the `web` service |
| [personal-page](personal-page/README.md) | a personal page with a table of works and a list of interests | `node`, with the `web` service |
| [landing-page](landing-page/README.md) | the same personal page with one more list | `node`, with the `web` service |
| [forms-and-php](forms-and-php/README.md) | a contact form styled with CSS and posted to a PHP script | `node`, with the `web` service |
| [front-end-project](front-end-project/README.md) | the screens of a site, responsive and accessible: a home page with a search field, and sign-up and log-in forms, with a dark scheme and a print sheet | `node`, with the `web` service |

From the root of the repository:

```sh
./run web-development/forms-and-php test    # start the web service and check the pages of one work
./run web-development/forms-and-php run     # check that they load and print their addresses
./run --stop-services                       # stop the service when done
```

While the `web` service runs, the pages are at <http://127.0.0.1:8080/web-development/>. It serves the
whole repository read-only, and only on this machine. On Windows PowerShell, use `.\run.ps1` with the same
arguments.

The full explanation is in two texts: [HTML, CSS and forms](notes/html-css-and-forms.md), on the structure of
a page, valid markup, CSS and how a form posts its fields, and
[Responsive and accessible pages](notes/responsive-and-accessible-pages.md), on semantic elements, layouts for
each width, contrast, the keyboard and the errors of a form.

The books, standards and manuals are in the
[web development references](../docs/references/web-development.md).

The photographs and other images the pages showed are not in the repository. Each page shows
[placeholder.svg](placeholder.svg), a grey rectangle, in their place, and the favicons point to it too.

## Shared tests

The works share the scripts in [tests](tests/). Each one takes the folder of a work and, without it, acts
on every work; the `work.toml` of each work calls them through [tests/test-work.sh](tests/test-work.sh)
and [tests/open.sh](tests/open.sh).

| Script | What it does |
|---|---|
| [tests/check_style.sh](tests/check_style.sh) | checks that the pages and stylesheets are formatted by prettier and the PHP scripts follow PSR-12, as php-cs-fixer checks it; `--fix` formats them |
| [tests/validate.sh](tests/validate.sh) | validates each page with html-validate, in the standard rules of [.htmlvalidate.json](.htmlvalidate.json), and each stylesheet with csstree-validator; a file listed in `tests/known-invalid.txt`, which is empty, would be allowed to fail |
| [tests/check_pages.py](tests/check_pages.py) | loads each page from the web service, with every local file it references, compares it with its snapshot in `tests/expected/`, and submits the contact form; `--work` limits it to one work and `--record` writes the snapshots |
| [tests/test-work.sh](tests/test-work.sh) | runs the three scripts above for one work |
| [tests/open.sh](tests/open.sh) | checks that the pages of one work load and prints their addresses |

The front-end project also has tests of its own, which open its pages in Chromium, and a `demo`.

A snapshot holds the title of a page, each piece of its text, its `alt`, `title`, `placeholder` and `value`
attributes and the local files it references, so a change to what a page shows makes the test fail. Links
to other sites are listed and not followed, since the services network has no internet access.

### Natively

The HTML pages open directly in a browser, from the file. The form needs PHP to answer: from the root of
the repository, serve it with the PHP built-in server and open the same addresses on port 8000.

| System | Requirements | Serve the pages |
|---|---|---|
| Linux | `php-cli` from the package manager | `php -S 127.0.0.1:8000` |
| macOS | PHP from Homebrew (`brew install php`) | `php -S 127.0.0.1:8000` |
| Windows | PHP from [windows.php.net](https://windows.php.net/download/), on the `PATH` | `php -S 127.0.0.1:8000` |

With the server running, `python3 web-development/tests/check_pages.py http://127.0.0.1:8000` runs the page
test against it. The format and validation checks need Node.js, with the tools of the
[node image](../containers/node/web-tools/package.json), and php-cs-fixer: in this folder,
`npm ci --prefix ../containers/node/web-tools`, then, with
`../containers/node/web-tools/node_modules/.bin` on the `PATH`, `sh tests/check_style.sh` and
`sh tests/validate.sh`. These commands were checked inside the container images, and not on macOS or
Windows.
