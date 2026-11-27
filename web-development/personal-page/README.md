**English** · [Português](README.pt-BR.md)

# Personal page

A personal page in HTML: general information beside a photo, a table of works with the subject and a
description of each, and a list of interests. The text is in Portuguese. The
[landing page](../landing-page/README.md) is the same page with one more list.

| | |
|---|---|
| Area | [Web development](../README.md) |
| Language and tools | HTML and CSS; prettier and html-validate |
| Runs in | `node`, with the `web` service |

## What it asks

- Write a page about yourself: general information, the works done so far in a table, and a list of
  interests.

## Contents

| File | What it shows |
|---|---|
| [personal-page.html](personal-page.html) | "Informações gerais" with a name, a contact number written as zeros and the degree, a photo, the table "Trabalhos" with seven works, and the list "Interesses" |

The page keeps its style in a `style` element in its head: the classes `size-2`, `size-3` and `size-4`
give the blocks the size and weight of headings, and `centered`, `right` and `tenth` place the text and the
photo.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run web-development/personal-page test     # start the web service and check the page
./run web-development/personal-page run      # check that it loads and print its address
./run --stop-services                        # stop the service when done
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

The page needs no server: open `personal-page.html` in a browser, from the file. To run the checks
natively, see [the README of the area](../README.md#natively).

| System | Requirements | Open the page |
|---|---|---|
| Linux | a browser | open `personal-page.html` from the file manager or the browser |
| macOS | a browser | the same |
| Windows | a browser | the same |

### Example

```text
$ ./run web-development/personal-page run
The pages of personal-page are served; open them in a browser:
  http://127.0.0.1:8080/web-development/personal-page/personal-page.html
./run --stop-services stops the web service.
```

## Concepts

- **Structure and presentation.** The page used headings for large and bold text; it now uses blocks with
  classes that keep that look, since a heading cannot hold a figure, a table or a list.
- **Tables.** The table has a head, a body and an empty footer, in that order.

The full explanation is in [HTML, CSS and forms](../notes/html-css-and-forms.md), with this page as a
worked example.

## Tests

```sh
./run web-development/personal-page test
```

The format check with prettier, the validation with html-validate and the page test, which loads the page
and its photo and compares it with its snapshot in
[../tests/expected/personal-page](../tests/expected/personal-page/). The link to another site is listed and
not followed. The [shared tests](../README.md#shared-tests) explain each script.

## Limitations

- The photo is [placeholder.svg](../placeholder.svg) in place of the one the page showed, and the contact
  number is written as zeros.
- The head of the table spans six columns, while its rows have three.
