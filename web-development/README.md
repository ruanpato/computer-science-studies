**English** · [Português](README.pt-BR.md)

# Web development

First web pages, from 2017: HTML and CSS by hand, a personal page in two versions, the screens of a
front-end project, and a contact form sent to a PHP script. The text of the pages is in Portuguese; the
file names, classes, field names and comments are in English, and every page and stylesheet validates.

| | |
|---|---|
| Area | Web development |
| Language and tools | HTML, CSS, PHP; prettier, html-validate, csstree-validator and php-cs-fixer; Apache with PHP in the `web` service |
| Runs in | `node`, plus the `web` service |

## What it asks

- Write first pages by hand: headings, paragraphs, lists, a table, images and links.
- Write a personal page with general information, a table of works and a list of interests.
- Style a contact form with CSS and send it to a PHP script on the server.
- Draw the screens of a site: a home page with a search field, and sign-up and log-in forms.

## Contents

| Folder | Topic | Files |
|---|---|---|
| [html-basics](html-basics/) | first pages: headings, paragraphs, lists, a table, images and links | 2 pages |
| [personal-page](personal-page/) | a personal page with a table of works and a list of interests | 1 page |
| [landing-page](landing-page/) | the same personal page with one more list | 1 page |
| [forms-and-php](forms-and-php/) | a contact form styled with CSS and sent to a PHP script | 1 page, 1 stylesheet, 1 script |
| [front-end-project](front-end-project/) | the screens of a site: a home page with a search field, and sign-up and log-in forms | 4 pages, 5 stylesheets |

| File | What it is |
|---|---|
| `html-basics/index.html` | "Um código monstro": headings of three levels and paragraphs of Lorem Ipsum, large, struck and in small print |
| `html-basics/basic.html` | a page with a navigation list, ordered and unordered lists, a table, images and links to other sites |
| `personal-page/personal-page.html` | general information, a table of works with the subject and a description of each, and a list of interests |
| `landing-page/assignment-1.html` | the personal page with a list of strengths added at the end |
| `forms-and-php/form.html` | a contact form (name, e-mail, subject, message) whose button posts to `program.php` |
| `forms-and-php/program.php` | prints "Hello World" in letters made of `#`, 123 times; it does not read the fields of the form |
| `front-end-project/home.html` | the home page: a header with a search field and a link to sign up or log in |
| `front-end-project/sign-up-log-in.html` | a sign-up form and a log-in form on one page |
| `front-end-project/log-in.html`, `sign-up.html` | the log-in and the sign-up forms on pages of their own |

The photographs and other images the pages showed are not in the repository. Each page shows
[placeholder.svg](placeholder.svg), a grey rectangle, in their place, and the favicons point to it too.

## How to run

### In a container

From the root of the repository (see the [running guide](../docs/running.md) for the first-time setup):

```sh
./run web-development test     # start the web service, check the format, validate and load every page
./run --stop-services          # stop the service when done
```

While the `web` service runs, the pages are at <http://127.0.0.1:8080/web-development/>, for example
<http://127.0.0.1:8080/web-development/forms-and-php/form.html>. It serves the whole repository read-only,
and only on this machine. On Windows PowerShell, use `.\run.ps1` with the same arguments.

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

### Example

```text
$ ./run web-development test
Checking formatting...
All matched files use Prettier code style!
forms-and-php/program.php follows PSR-12
ok      forms-and-php/form.css (valid)
ok      forms-and-php/form.html (valid)
...
ok      personal-page/personal-page.html (valid)

Files that do not validate: none
forms-and-php/form.html: submitted name, email, subject, message to program.php, which ran on the server
9 pages and 5 referenced files checked
not followed (another site): https://www.google.com.br
not followed (another site): https://www.lingscars.com
not followed (another site): https://www.nubank.com.br
every page and every file it references loaded
```

## Concepts

- **Structure and presentation.** HTML says what each part of a page is, and CSS how it looks: a heading
  marks a title, and a class with a font size makes text large. The pages that used headings, `big` and
  `center` for their look now use classes styled in CSS.
- **Valid markup.** Each element allows some content and some attributes: a heading takes text and
  inline elements, a list takes list items, and the width of an image is a number of pixels.
- **Forms.** A form names the script that receives it in its `action` and sends each field under its
  `name`; `method="post"` puts the fields in the body of the request.

The full explanation is in [HTML, CSS and forms](notes/html-css-and-forms.md).

## Tests

```sh
./run web-development test
```

The test of the work runs three scripts:

- [tests/check_style.sh](tests/check_style.sh) checks that the pages and stylesheets are formatted by
  prettier and that `program.php` follows PSR-12, as php-cs-fixer checks it; `--fix` formats them.
- [tests/validate.sh](tests/validate.sh) validates each page with html-validate, in the standard rules of
  [.htmlvalidate.json](.htmlvalidate.json), and each stylesheet with csstree-validator. A file listed in
  `tests/known-invalid.txt`, which is empty, would be allowed to fail.
- [tests/check_pages.py](tests/check_pages.py) asks the web server for every page, then for every local
  file each page references (stylesheets, images, icons, other pages, and the `url(...)` in the
  stylesheets), and fails on any answer other than 200. Links to other sites are listed and not followed,
  since the services network has no internet access. It compares each page with its snapshot in
  `tests/expected/`: the title, each piece of text, the `alt`, `title`, `placeholder` and `value`
  attributes and the local references. Then it fills the contact form, submits it as a browser would, and
  compares the answer of `program.php` with its snapshot, which also shows that PHP ran on the server.
  `--record` writes the snapshots.

## Limitations

- The form sends its fields, but `program.php` ignores them and always prints the same text. Its newlines
  only show in the page source, since the browser reads the output as HTML.
- The sign-up and log-in screens of the front-end project have no form element and no script, so their
  buttons do nothing. `log-in.html` has the title "M8 - Sign Up", like `sign-up.html`.
- `front-end-project/home.css` and `sign-up-log-in.css` are not linked from any page; `home.html` and
  `sign-up-log-in.html` use `style.css`.
- In `html-basics/index.html`, the text that was in a `blink` element keeps the class `blink`, with no
  style; browsers had stopped drawing `blink` before the page was written.
- The class `avvs` of the front-end stylesheets is used by no page.
- The front-end project is completed in a later work.
