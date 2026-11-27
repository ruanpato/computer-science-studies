**English** · [Português](README.pt-BR.md)

# HTML basics

Two first pages written by hand: "Um código monstro", with headings and paragraphs of Lorem Ipsum in
large, struck and small print, and "Um site básico", with lists, figures, a navigation list with links to
other sites and a table. The text is in Portuguese, with the jokes it was written with.

| | |
|---|---|
| Area | [Web development](../README.md) |
| Language and tools | HTML and CSS; prettier and html-validate |
| Runs in | `node`, with the `web` service |

## What it asks

- Write a page with headings of three levels and paragraphs, and try the elements that change how text
  looks.
- Write a page with an unordered and an ordered list, images with captions, a navigation list with links
  and a table with a header, a body and a footer.

## Contents

| File | What it shows |
|---|---|
| [index.html](index.html) | "Um código monstro": Lorem Ipsum in headings of three levels, large, in small print and struck, with a subscript and a superscript at the end |
| [basic.html](basic.html) | "Um site básico": two paragraphs, three figures, a list of coffees, an ordered list written as a loop, links to two sites and a "Tabela de coisas" |

Both pages keep their style in a `style` element in their head.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run web-development/html-basics test     # start the web service and check both pages
./run web-development/html-basics run      # check that they load and print their addresses
./run --stop-services                      # stop the service when done
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

The pages need no server: open `index.html` or `basic.html` in a browser, from the file. To run the checks
natively, see [the README of the area](../README.md#natively).

| System | Requirements | Open the pages |
|---|---|---|
| Linux | a browser | open `index.html` from the file manager or the browser |
| macOS | a browser | the same |
| Windows | a browser | the same |

### Example

```text
$ ./run web-development/html-basics run
The pages of html-basics are served; open them in a browser:
  http://127.0.0.1:8080/web-development/html-basics/basic.html
  http://127.0.0.1:8080/web-development/html-basics/index.html
./run --stop-services stops the web service.
```

## Concepts

- **The structure of a page.** A `head` that describes the page and a `body` with what it shows.
- **Valid markup.** The large and struck text uses classes and `s`, not the obsolete `big`, `blink` and
  `strike`; the text inside headings is in `span` elements, which headings allow.
- **Lists and tables.** A list holds list items, and a table has a head, a body and a footer, in that
  order.

The full explanation is in [HTML, CSS and forms](../notes/html-css-and-forms.md).

## Tests

```sh
./run web-development/html-basics test
```

The format check with prettier, the validation with html-validate and the page test, which loads both
pages and the image they show and compares each with its snapshot in
[../tests/expected/html-basics](../tests/expected/html-basics/). The links to the two other sites are
listed and not followed. The [shared tests](../README.md#shared-tests) explain each script.

## Limitations

- The text that was in a `blink` element keeps the class `blink`, with no style; browsers had stopped
  drawing `blink` before the page was written.
- The images are [placeholder.svg](../placeholder.svg) in place of the photos the page showed.
- The ordered list of `basic.html` is a joke loop, `do{ Wake=1; Sleep=0; }while Wake<2;`, not code that
  runs.
