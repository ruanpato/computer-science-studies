**English** · [Português](README.pt-BR.md)

# Landing page

The [personal page](../personal-page/README.md) with one more list at the end, "Dons e talentos", in
circles instead of squares. The text is in Portuguese.

| | |
|---|---|
| Area | [Web development](../README.md) |
| Language and tools | HTML and CSS; prettier and html-validate |
| Runs in | `node`, with the `web` service |

## What it asks

- Extend the personal page into a page that presents its author, with a list of strengths after the
  interests.

## Contents

| File | What it shows |
|---|---|
| [assignment-1.html](assignment-1.html) | everything the personal page shows, and the list "Dons e talentos" with five items |

The page keeps its style in a `style` element in its head, with the same classes as the personal page.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run web-development/landing-page test     # start the web service and check the page
./run web-development/landing-page run      # check that it loads and print its address
./run --stop-services                       # stop the service when done
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

The page needs no server: open `assignment-1.html` in a browser, from the file. To run the checks
natively, see [the README of the area](../README.md#natively).

| System | Requirements | Open the page |
|---|---|---|
| Linux | a browser | open `assignment-1.html` from the file manager or the browser |
| macOS | a browser | the same |
| Windows | a browser | the same |

### Example

```text
$ ./run web-development/landing-page run
The pages of landing-page are served; open them in a browser:
  http://127.0.0.1:8080/web-development/landing-page/assignment-1.html
./run --stop-services stops the web service.
```

## Concepts

- **Lists.** The two lists set their marker with `list-style-type`: squares for the interests, circles for
  the strengths.
- **Structure and presentation**, as in the personal page: blocks with classes in place of headings that
  held figures, tables and lists.

The full explanation is in [HTML, CSS and forms](../notes/html-css-and-forms.md).

## Tests

```sh
./run web-development/landing-page test
```

The format check with prettier, the validation with html-validate and the page test, which loads the page
and its photo and compares it with its snapshot in
[../tests/expected/landing-page](../tests/expected/landing-page/). The
[shared tests](../README.md#shared-tests) explain each script.

## Limitations

- The page repeats the personal page instead of reusing it, so a change to one has to be made in both.
- The photo is [placeholder.svg](../placeholder.svg), and the contact number is written as zeros.
