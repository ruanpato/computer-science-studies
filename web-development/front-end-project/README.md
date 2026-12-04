**English** · [Português](README.pt-BR.md)

# Front-end project

The screens of a site called M8, in HTML and CSS: a home page with a search field, the log-in and the sign-up
pages, and a page with both forms. They follow the width of the screen, from a phone to a desktop, work with the
keyboard alone, have a dark scheme and print as a form to fill in with a pen. There is no script and no server: the
browser checks the fields, and nothing that is typed leaves the page.

| | |
|---|---|
| Area | [Web development](../README.md) |
| Language and tools | HTML and CSS; prettier, html-validate and csstree-validator; Node.js and Chromium for the tests |
| Runs in | `node`, with the `web` service |

## What it asks

- Show the whole path of a site in pages: where a visitor arrives, searches, creates an account and logs in.
- Style the pages with CSS written by hand, without a framework.
- Give each page its semantic elements, a layout for each width and forms that everyone can fill in.

## Contents

| File | What it shows |
|---|---|
| [home.html](home.html) | the header with the search by postcode (CEP), and the ways to create an account and to log in |
| [log-in.html](log-in.html) | the log-in form: e-mail and password |
| [sign-up.html](sign-up.html) | the sign-up form: name, CPF (the Brazilian taxpayer number), e-mail and password |
| [sign-up-log-in.html](sign-up-log-in.html) | the two forms, side by side on a wide screen |
| [style.css](style.css) | the stylesheet of the four pages, with the dark scheme and the print sheet at the end |
| [tests/](tests/) | the tests in Chromium, and [site.js](tests/site.js), with the questions that they ask about a page |
| [scripts/demo.js](scripts/demo.js) | the demonstration |

The text of the pages is in Portuguese, like the other pages of the area.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run web-development/front-end-project test     # start the web service and check the four pages
./run web-development/front-end-project run      # check that they load and print their addresses
./run web-development/front-end-project demo     # play a visit with the keyboard alone
./run --stop-services                            # stop the service when done
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. Start at `home.html`: the menu and the links lead to
the other three pages.

### Natively

The pages need no server: open `home.html` in a browser, from the file.

| System | Requirements | Open the pages |
|---|---|---|
| Linux | a browser | open `home.html` from the file manager or the browser |
| macOS | a browser | the same |
| Windows | a browser | the same |

The tests and the demonstration need Node.js 26 and Chromium, and no package. In this folder, with the
`CHROMIUM` variable naming the program when it is not `chromium-headless-shell`:
`CHROMIUM=chromium node --test tests/pages.test.js` and `CHROMIUM=chromium node scripts/demo.js`. These two commands
were checked inside the container image only. For the checks that the area shares, see
[its README](../README.md#natively).

To see the dark scheme, choose dark colours in the system or in the browser. To see the print sheet, open the print
preview of the browser. To see the layouts, change the width of the window.

### Example

```text
$ ./run web-development/front-end-project demo
...
== Step 4. A wrong form: the browser stops it, and each error is tied to its field.
   Tab    Ir para o conteúdo
   Tab    M8
   Tab    Início
   Tab    Entrar
   Tab    Criar conta
   Tab    E-mail
   types  capivara
   Enter  E-mail: Corrija: O endereço da sua conta, com o sinal @.
   Enter  Senha: Corrija: A senha da sua conta.
...
== Step 6. The four pages at four widths: how many columns, and nothing wider than the screen.
   home.html            320 px: 1   360 px: 1   768 px: 3   1280 px: 3
   log-in.html          320 px: 1   360 px: 1   768 px: 1   1280 px: 1
   sign-up.html         320 px: 1   360 px: 1   768 px: 1   1280 px: 1
   sign-up-log-in.html  320 px: 1   360 px: 1   768 px: 1   1280 px: 2
```

## Concepts

- **Elements that say what they are.** `header`, `nav`, `main`, `section`, `search` and `footer` are places that a
  screen reader can go to, and the headings go down one level at a time.
- **The narrow layout first.** The rules outside every media query make one column. Flexbox wraps the header, and a
  CSS grid adds columns from 40 and 52 `rem` on, which is 640 and 832 pixels with the usual size of text.
- **A form without a server.** `method="dialog"` outside a `dialog` element makes the browser check the fields and
  then do nothing, so a password is never in a URL or in a request.
- **One sentence that is the help and the error.** The text under a field says what it takes and is tied to it by
  `aria-describedby`. When the field is wrong, `:user-invalid` changes its look and puts "Corrija: " ("Correct
  this: ") before it, and a screen reader gets the sentence with that beginning.
- **Colours as variables.** The rules use names such as `--panel`; the dark scheme and the print sheet change their
  values.

The full explanation is in [Responsive and accessible pages](../notes/responsive-and-accessible-pages.md), and the
basics are in [HTML, CSS and forms](../notes/html-css-and-forms.md).

## Tests

```sh
./run web-development/front-end-project test
```

[tests/run-tests.sh](tests/run-tests.sh) runs first the [checks that the area shares](../README.md#shared-tests): the
format, the validation of the pages and of the stylesheet, and the pages loaded from the `web` service and compared
with the snapshots in [../tests/expected/front-end-project](../tests/expected/front-end-project/). Then
[tests/pages.test.js](tests/pages.test.js) opens the pages from the disk in Chromium, without a window. A failure
names the page, the width, the colour scheme and the element.

### What was checked about accessibility

The criteria are those of WCAG 2.2, levels A and AA.

| Check | Criterion | How |
|---|---|---|
| headings in order, one `main`, a title for each page, the language | 1.3.1, 2.4.2, 2.4.6, 3.1.1 | html-validate with its `standard` and `a11y` rules, and a test |
| the image of the logo is decorative, with an empty `alt`, and the name of the site is next to it as text | 1.1.1 | html-validate, and a test of the name of each link |
| each field has a label, a purpose and a help text | 1.3.5, 3.3.2, 4.1.2 | the accessibility tree of Chromium, and a table of the attributes |
| each error is in words, at its field, and the first one gets the focus | 3.3.1, 3.3.3 | the form is submitted empty and wrong |
| text with a contrast of at least 4.5, borders of fields and outlines of at least 3 | 1.4.3, 1.4.11 | computed from the colours that the browser uses, in both schemes, with the fields empty, wrong and right; the lowest of a text is 6.14 in light and 9.88 in dark |
| no scroll to the side at 320, 360, 768 and 1280 pixels, and nothing cut | 1.4.10 | the box of each element |
| everything with the keyboard, in the order of the page, with a visible focus that stays on the screen | 2.1.1, 2.4.1, 2.4.3, 2.4.7, 2.4.11 | Tab, Enter and typing, on a phone and on a desktop |
| fields and buttons at least 44 pixels high, links of the menu at least 24 | 2.5.8 | the box of each one |

**What was not used:** the validators of the W3C, a tool such as axe-core, a screen reader with a person listening,
and a phone. The checks above are rules of html-validate and tests of this work, and no automatic check finds every
barrier.

## Limitations

- There is no server and no script: no account is created, and the search looks for nothing. The pages say so.
- A browser that does not know `method="dialog"` would send the form by GET to its own address. `:user-invalid`,
  `:has()` and the `search` element also ask for a recent browser. Only Chromium 156 was used in the tests.
- Without a script, the state `aria-invalid` of a field does not change. A screen reader gets the error in the
  description of the field and in the message of the browser.
- The CPF and the postcode are checked by their shape: neither the check digits nor the existence of the number.
- The message that a form is right appears as soon as it is, before the button is pressed.
- The header and the footer are repeated in the four files; a test checks that their texts are the same.
- The logo is [the grey placeholder](../placeholder.svg) of the area.

## Beyond the assignment

- A dark scheme through `prefers-color-scheme`: choose dark colours in the system.
- A print sheet: the sign-up page becomes a form on paper.
- A demonstration that visits the site with the keyboard alone: `./run web-development/front-end-project demo`.

## References

The editions and where each entry was checked are in the
[web development references](../../docs/references/web-development.md).

- W3C. Web Content Accessibility Guidelines (WCAG) 2.2. 12 December 2024.
- WHATWG. HTML Living Standard. Sections 4.10.21.2, Constraint validation, and 4.10.22, Form submission.
- SILVA, M. S. Criando sites com HTML: sites de alta qualidade com HTML e CSS. 1. ed. Novatec, 2008.
