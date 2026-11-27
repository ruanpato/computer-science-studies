**English** · [Português](README.pt-BR.md)

# Contact form and PHP

A contact form styled with CSS, whose button posts its four fields to a PHP script on the server. The
script answers with "Hello World" drawn in letters of `#`, 123 times. The text of the form is in
Portuguese.

| | |
|---|---|
| Area | [Web development](../README.md) |
| Language and tools | HTML, CSS and PHP; prettier, html-validate, csstree-validator and php-cs-fixer; Apache with PHP in the `web` service |
| Runs in | `node`, with the `web` service |

## What it asks

- Write a contact form with a name, an e-mail, a subject and a message, and style it with CSS.
- Send the form to a PHP script that answers on the server.

## Contents

| File | What it holds |
|---|---|
| [form.html](form.html) | the form `my-form`, posted to `program.php`, with the fields `name`, `email`, `subject` and `message` |
| [form.css](form.css) | the dark box of the form, its labels to the left of the fields and the red button |
| [program.php](program.php) | prints "Hello World" in letters of `#`, 123 times |

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run web-development/forms-and-php test     # start the web service, check the form and submit it
./run web-development/forms-and-php run      # check that it loads and print its address
./run --stop-services                        # stop the service when done
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. With the service running, open the
address that `run` prints, fill the form and press "Enviar".

### Natively

The form needs PHP to answer: from the root of the repository, serve it with the PHP built-in server and
open <http://127.0.0.1:8000/web-development/forms-and-php/form.html>. To run the checks natively, see
[the README of the area](../README.md#natively).

| System | Requirements | Serve the form |
|---|---|---|
| Linux | `php-cli` from the package manager | `php -S 127.0.0.1:8000` |
| macOS | PHP from Homebrew (`brew install php`) | `php -S 127.0.0.1:8000` |
| Windows | PHP from [windows.php.net](https://windows.php.net/download/), on the `PATH` | `php -S 127.0.0.1:8000` |

The built-in server was checked inside the container image, and not on macOS or Windows.

### Example

The round trip of the form, posted by `curl` to the web service, shows the first letters of the answer:

```text
$ ./run web-development/forms-and-php run
The pages of forms-and-php are served; open them in a browser:
  http://127.0.0.1:8080/web-development/forms-and-php/form.html
./run --stop-services stops the web service.
$ curl -s -d 'name=Ada&email=ada&subject=Oi&message=Teste' http://127.0.0.1:8080/web-development/forms-and-php/program.php | head -7
#   #        #  #          #   #   #          #     #  #
#   #        #  #          #  # #  #          #     #  #
#   #   ##   #  #   ##      # # # #   ##   ## #   ###  #
#####  #  #  #  #  #  #     # # # #  #  #  #  #  #  #  #
#   #  ####  #  #  #  #     # # # #  #  #  #  #  #  #  #
#   #  #     #  #  #  #     # # # #  #  #  #  #  #  #
#   #   ###  #  #   ##       #   #    ##   #  #   ###  #
```

## Concepts

- **Forms.** The form names `program.php` in its `action`; with `method="post"`, the browser sends each
  field under its `name` in the body of the request.
- **Server-side scripts.** The web service runs `program.php` and sends back what it prints; it never
  sends the source of the script.
- **CSS selectors and the box model.** `div.box label span` styles the names of the fields, and the
  comments of `form.css` give the order of the four values of `padding`.

The full explanation is in [HTML, CSS and forms](../notes/html-css-and-forms.md).

## Tests

```sh
./run web-development/forms-and-php test
```

The format check of the page, the stylesheet and the script, with prettier and php-cs-fixer; the
validation of `form.html` and `form.css`; and the page test, which loads the form and its stylesheet,
compares the form with its snapshot, fills every field, submits it as a browser would and compares the
answer of `program.php` with [its snapshot](../tests/expected/forms-and-php/program.php.txt). The
[shared tests](../README.md#shared-tests) explain each script.

## Limitations

- `program.php` ignores the fields and always prints the same text. Its newlines only show in the page
  source, since the browser reads the output as HTML and joins the lines.
- The `email` field takes any text: it is a text field, not an e-mail field, and nothing checks it.
