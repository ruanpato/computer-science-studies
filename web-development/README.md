**English** · [Português](README.pt-BR.md)

# Web development

First web pages, from 2017: HTML and CSS by hand, a personal page in two versions, the screens of a
front-end project, and a contact form sent to a PHP script. The pages are in Portuguese.

| | |
|---|---|
| Area | Web development |
| Language and tools | HTML, CSS, PHP; Apache with PHP 8.6 in the container |
| Runs in | `python` for the test, plus the `web` service |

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
| `html-basics/index.html` | headings of three levels and paragraphs of Lorem Ipsum |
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

From the root of the repository:

```sh
./run web-development test     # start the web service and check every page and the form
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

With the server running, `python3 web-development/tests/check_pages.py http://127.0.0.1:8000` runs the test
against it. The built-in server was checked inside the container image, with PHP 8.6.0, and not on macOS or
Windows.

## Tests

[tests/check_pages.py](tests/check_pages.py) asks the web server for every page, then for every local file
each page references (stylesheets, images, icons, other pages, and the `url(...)` in the stylesheets), and
fails on any answer other than 200. Links to other sites are listed and not followed, since the services
network has no internet access. Then it fills the contact form, submits it as a browser would, and expects
the output of `program.php`, which shows that PHP ran on the server.

## Limitations

- The form sends its fields, but `program.php` ignores them and always prints the same text. Its newlines
  only show in the page source, since the browser reads the output as HTML.
- The sign-up and log-in screens of the front-end project have no form element and no script, so their
  buttons do nothing.
- `front-end-project/home.css` and `sign-up-log-in.css` are not linked from any page; `home.html` and
  `sign-up-log-in.html` use `style.css`.
- The front-end project is completed in a later work.
