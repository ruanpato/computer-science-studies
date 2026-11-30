**English** · [Português](html-css-and-forms.pt-BR.md)

# HTML, CSS and forms

A web page is a text file in HTML, which says what each part of the page is, styled by CSS, which says how
each part looks, and it can send what a person types to a program on a server through a form. This note
follows the three through the pages of this area.

**Before reading:** what a file, a folder and a URL are, and how a browser opens a page.
**In this repository:** the works of [web development](../README.md): the first pages, the personal page, the
contact form and the screens of the front-end project.

## The structure of a page

A page starts by declaring that it is HTML, then holds one `html` element with two children: `head`, with
what describes the page, and `body`, with what the page shows.

```html
<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="utf-8" />
    <title>Meu Form</title>
    <link rel="stylesheet" type="text/css" href="form.css" />
  </head>
  <body>
    ...
  </body>
</html>
```

`lang` names the language of the text, which screen readers and translators use; `meta charset` says how
the bytes of the file become characters; `title` is the name of the tab; and `link` loads a stylesheet,
here [forms-and-php/form.html](../forms-and-php/form.html) loading `form.css`. Only what is inside `body`
is drawn: text written in `head`, as `html-basics/index.html` once had, is moved into the body by the
browser.

```mermaid
flowchart TD
    html --> head
    html --> body
    head --> meta[meta charset]
    head --> title
    head --> link[link: form.css]
    body --> form
    form --> div[div.box]
    div --> h1
    div --> label1[label: Nome]
    div --> label2[label: Mensagem]
    div --> button[input: submit]
```

## Valid markup

Each element allows some content and some attributes, and the HTML standard lists them. A browser draws
almost anything, so a page can look right and still break those rules; a validator checks them.

### What each element may hold

Headings, paragraphs and `strong` hold text and inline elements, such as `span`, `b` and `a`. Lists hold
list items. `div`, `figure` and `table` are blocks, and a heading cannot hold them.

### Worked example: the personal page

The personal page used headings to make text large and bold:

```html
<h2>
  <div align="right">
    <figure>...</figure>
  </div>
</h2>
```

This breaks two rules: a heading cannot hold a `div`, and `align` is an obsolete attribute. Its look
comes from the heading, so the fix keeps the look and drops the heading:

```html
<div class="size-2 right">
  <figure>...</figure>
</div>
```

with `.size-2 { font-size: 1.5em; font-weight: bold; }` and `.right { text-align: right; }` in the
stylesheet of the page, the size and weight a browser gives an `h2`. The text does not change, which the
snapshot test of the page checks.

### Other rules these pages broke

| Markup | Rule | Fix |
|---|---|---|
| `<big>`, `<center>`, `<strike>`, `<blink>` | obsolete elements | a class styled in CSS, or `<s>` for struck text |
| `<img width="50%">` | `width` and `height` are numbers of pixels | `width: 50%` in CSS |
| `Wake<2` | `<` starts a tag | `Wake&lt;2` |
| text straight inside `<ul>` | a list holds list items | the text in an `li` |
| `<tfoot>` before `<tbody>` | the footer comes after the body | move the footer |
| a `<form>` never closed | each element ends | `</form>` after its content |

## Presentation in CSS

A stylesheet is a list of rules: a selector says which elements a rule applies to, and its declarations
say how they look.

```css
div.box label span {
  display: block;
  float: left;
  width: 100px;
  padding: 5px 20px 0px 5px;
  text-align: right;
}
```

`div.box label span` picks every `span` inside a `label` inside a `div` of class `box`: the names of the
fields of the contact form. A class, written `.box`, applies to every element with `class="box"`; a
selector with more parts is more specific and wins over a simpler one when both set the same property.

### The box model

Every element is a box: its content, the padding around it, the border, and the margin that keeps other
boxes away. The four values of `padding: 5px 20px 0px 5px` go clockwise from the top: top, right, bottom
and left, as the comments of `form.css` say.

```mermaid
flowchart TB
    subgraph margin [margin]
        subgraph border [border]
            subgraph padding [padding: 5px 20px 0px 5px]
                content[content: Nome :]
            end
        end
    end
```

### Values need units

A length needs a unit: `font-size: 12` is not valid CSS, and a browser ignores the whole declaration, so
the element keeps the size it inherits. `12px` is the length the front-end stylesheets meant. In the same
way, `border-bottom: : 1px double #333333`, with two colons, was ignored, and the message box of the form
had no bottom border.

## Forms

A form gathers fields and sends them to the script named in its `action`, with the method of its
`method`. Each field goes under its `name`; a field without a name is not sent.

```html
<form name="my-form" method="post" action="program.php">
  <input type="text" class="input-text" name="name" />
  ...
  <input type="submit" class="button" value="Enviar" />
</form>
```

With `method="post"`, the browser puts the fields in the body of the request, encoded as
`name=...&email=...&subject=...&message=...`; with `get`, they would go in the URL. The server runs
`program.php` and sends back what it prints.

```mermaid
sequenceDiagram
    participant B as Browser
    participant S as Apache with PHP
    B->>S: GET /web-development/forms-and-php/form.html
    S-->>B: the page and form.css
    B->>S: POST program.php (name, email, subject, message)
    S->>S: runs program.php
    S-->>B: Hello World in # letters, 123 times
```

`program.php` never reads `$_POST`, so it answers the same whatever is typed. A `label` names one control:
the contact form once had the message box and the submit button in the same label, which leaves the label
naming two controls.

## Common mistakes

- **Choosing an element for its look.** A heading makes text large, but it also says the text is a
  title; use a class and CSS for the look.
- **Writing `<` in text.** Write `&lt;`, or the browser may read the start of a tag.
- **A number without a unit in CSS.** The declaration is dropped without a warning in the browser; a
  validator reports it.
- **Forgetting to close an element.** Browsers close it at some point, not always where it was meant.
- **A field without a `name`.** The form sends nothing for it.

## Check yourself

1. Why does `html-basics/index.html` show "Lorem Ipsum" at the top of the page, although the text was
   written in its `head`?
2. Which elements of `html-basics/basic.html` may hold the heading of its navigation list, and why is a
   list item without a marker the choice?
3. Write the `padding` of `div.box h1` in `form.css` with four separate declarations.
4. Submit the contact form with a field renamed in the page: which name does the request carry? Check it in
   the network panel of a browser, with the `web` service running.

## References

The ISBNs and where each entry was checked are in the
[web development references](../../docs/references/web-development.md).

- SILVA, M. S. Criando sites com HTML: sites de alta qualidade com HTML e CSS. 1. ed. Novatec, 2008. For the
  structure of a page, valid markup and CSS, in a book written in Portuguese.
- DEITEL, H. M.; DEITEL, P. J.; NIETO, T. R. Internet & World Wide Web: como programar. 2. ed. Bookman,
  2003. HTML, CSS, forms and the scripts that receive them.
- NIEDERAUER, J. Desenvolvendo websites com PHP. 1. ed. Novatec, 2004. For PHP behind a form.
- WHATWG. HTML Living Standard. The sections on content models, the `label` element and form submission.
- W3C. CSS Box Model Module Level 3, and CSS Values and Units Module Level 3, section 5, on lengths.
- THE PHP DOCUMENTATION GROUP. PHP Manual. The pages on `$_POST` and on the built-in web server.
