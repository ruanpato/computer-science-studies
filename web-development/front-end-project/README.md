**English** · [Português](README.pt-BR.md)

# Front-end project

The screens of a site, in HTML and CSS: a home page with a search field and a link to sign up or log in,
a page with both forms, and the log-in and sign-up forms on pages of their own. The screens have no
script: they show the layout, and their buttons do nothing yet.

| | |
|---|---|
| Area | [Web development](../README.md) |
| Language and tools | HTML and CSS; prettier, html-validate and csstree-validator |
| Runs in | `node`, with the `web` service |

## What it asks

- Lay out the home page of a site, with a header, a search field, a logo and a link to sign up or log in.
- Lay out the sign-up and log-in forms, together on one page and each on a page of its own.

## Contents

| File | What it shows | Stylesheet |
|---|---|---|
| [home.html](home.html) | the header with the search field, the logo and the link "Sign Up/Login" | `style.css` |
| [sign-up-log-in.html](sign-up-log-in.html) | the sign-up form ("Inscreva-se") and the log-in form side by side | `style.css` |
| [log-in.html](log-in.html) | the log-in form: e-mail, password and a button | `log-in.css` |
| [sign-up.html](sign-up.html) | the sign-up form: name, e-mail, password and a button | `sign-up.css` |

[home.css](home.css) and [sign-up-log-in.css](sign-up-log-in.css) are earlier versions of `style.css`
that no page links to.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run web-development/front-end-project test     # start the web service and check the four pages
./run web-development/front-end-project run      # check that they load and print their addresses
./run --stop-services                            # stop the service when done
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The logo of the log-in and sign-up pages
links back to `home.html`, and the link of the home page opens `sign-up-log-in.html`.

### Natively

The pages need no server: open `home.html` in a browser, from the file. To run the checks natively, see
[the README of the area](../README.md#natively).

| System | Requirements | Open the pages |
|---|---|---|
| Linux | a browser | open `home.html` from the file manager or the browser |
| macOS | a browser | the same |
| Windows | a browser | the same |

### Example

```text
$ ./run web-development/front-end-project run
The pages of front-end-project are served; open them in a browser:
  http://127.0.0.1:8080/web-development/front-end-project/home.html
  http://127.0.0.1:8080/web-development/front-end-project/log-in.html
  http://127.0.0.1:8080/web-development/front-end-project/sign-up-log-in.html
  http://127.0.0.1:8080/web-development/front-end-project/sign-up.html
./run --stop-services stops the web service.
```

## Concepts

- **Layout with CSS.** `float` and `inline-block` place the search field and the logo side by side, and
  `margin: auto` with a width centres a block.
- **Classes in kebab-case.** The classes, such as `input-search`, `log-sign` and `all-content`, describe the
  part of the screen they style.
- **The language of a page.** `home.html` and `sign-up-log-in.html` declare `lang="pt-BR"`, and the log-in
  and sign-up pages, whose fields are in English, `lang="en"`.

The full explanation is in [HTML, CSS and forms](../notes/html-css-and-forms.md).

## Tests

```sh
./run web-development/front-end-project test
```

The format check with prettier, the validation of the four pages and five stylesheets, and the page test,
which loads each page with its stylesheet, logo and favicon, follows the links between the pages and
compares each page with its snapshot in
[../tests/expected/front-end-project](../tests/expected/front-end-project/). The
[shared tests](../README.md#shared-tests) explain each script.

## Limitations

- The forms have no `form` element and no script, so their buttons do nothing, and the search field
  searches nothing.
- `log-in.html` has the title "M8 - Sign Up", like `sign-up.html`.
- `home.css` and `sign-up-log-in.css` are not linked from any page, and their class `avvs` is used by no
  page.
- The left margins of the log-in and sign-up forms are fixed in pixels, so the forms only look centred on a
  screen of a certain width.
- The project is completed in a later work.
