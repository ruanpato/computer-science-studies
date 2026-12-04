**English** · [Português](responsive-and-accessible-pages.pt-BR.md)

# Responsive and accessible pages

A page is read on a phone and on a large screen, by people who see it, hear it, or move through it with a keyboard.
HTML and CSS already serve all of them when the elements say what each part is and the layout does not depend on one
width. This text follows how the screens of one site do it, and how each promise can be checked.

**Before reading:** elements, classes, the box model and forms, in [HTML, CSS and forms](html-css-and-forms.md).
**In this repository:** the [front-end project](../front-end-project/README.md), whose four pages are the examples.

## Elements that say what they are

A `div` is a box and nothing else. `header`, `nav`, `main`, `section` with a name, `search` and `footer` are boxes too,
but a browser also gives them a role, in the *accessibility tree*, the version of the page that a screen reader reads.
With roles, someone can go straight to the content or to the menu, as someone who sees the page does with the eyes.

```mermaid
flowchart TD
    body --> skip["a: Ir para o conteúdo"]
    body --> header["header (banner)"]
    body --> main["main"]
    body --> footer["footer (contentinfo)"]
    header --> brand["a: M8"]
    header --> search["search"]
    header --> nav["nav: Páginas (navigation)"]
    main --> h1
    main --> section["section: Por onde começar (region)"]
    section --> h2
    section --> cards["ul with an h3 in each item"]
```

The headings are the table of contents of the page. They go down one level at a time, `h1`, `h2`, `h3`, and their size
is a matter for the stylesheet. The first link of each page, "Ir para o conteúdo" ("Go to the content"), is hidden
until it has the focus, and saves the keyboard from crossing the header on every page.

Every control has a *name*, which is what is read for it. The name of a field is the text of its `label`, and the name
of a link is its text. The logo has `alt=""`, because the word M8 is next to it in the same link: with `alt="M8"` the
link would be read as "M8 M8".

## The narrow layout first

Without a stylesheet a page already fits every width: the text wraps. The layout breaks when a rule says a width that
some screen does not have, such as `margin-left: 500px`. So the rules that apply to every screen make one column, and a
*media query* adds columns where there is room for them.

```css
.columns {
  display: grid;
  gap: 1.5rem;
}

@media (min-width: 52rem) {
  .columns {
    grid-template-columns: 1fr 1fr;
  }
}
```

`1fr` is one part of the space that is left, so two columns of `1fr` are two halves at any width. `rem` is the size of
the text of the page, and in a media query it is the size that the visitor chose in the browser: who reads with larger
letters gets the single column earlier. *Flexbox* is for a row of things that may wrap, such as the header, where the
logo, the search and the menu go to the next line when they do not fit.

### Worked example: which columns at 360 and at 1280 pixels

With the usual text of 16 pixels, 52 `rem` are $52 \times 16 = 832$ pixels.

| Width | `min-width: 52rem` | Columns | Width of each form |
|---:|---|---|---|
| 360 | no | 1 | $360 - 2 \times 16 = 328$ |
| 768 | no | 1 | 512, the `max-width` of a form, in the centre |
| 1280 | yes | 2 | $(960 - 24) / 2 = 468$ |

At 1280 pixels the content stops at 60 `rem`, which is 960 pixels, because a long line is hard to read, and 24 pixels
are the space between the columns. At 360 pixels the 32 that are missing are the margins of 16; where the scroll bar
takes space, as on most desktops, its 15 pixels or so go away too.

The line `<meta name="viewport" content="width=device-width, initial-scale=1" />` goes with this. Without it, a phone
draws the page as if it were about 980 pixels wide and makes it smaller, and no media query for narrow screens applies.

## Contrast

Two colours that look different on one screen may be the same grey for someone else. The WCAG measures the contrast of
two colours by how much light each one gives, its *relative luminance* $L$, from 0 for black to 1 for white.

First, each of the three parts of the colour, from 0 to 255, becomes a number $c$ from 0 to 1 and loses the curve that
screens apply to it:

```math
C = \begin{cases} \dfrac{c}{12.92} & \text{if } c \le 0.04045 \cr \left(\dfrac{c + 0.055}{1.055}\right)^{2.4} & \text{if not} \end{cases}
```

Then the three are added with the weights of the eye, which sees green as much brighter than blue, and the contrast
compares the lighter colour, $L_1$, with the darker one, $L_2$:

$$L = 0.2126 R + 0.7152 G + 0.0722 B$$

$$\text{contrast} = \frac{L_1 + 0.05}{L_2 + 0.05}$$

It goes from 1, for a colour on itself, to 21, for black on white. Text needs 4.5, or 3 when it is large, and what
shows where a control is, such as the border of a field or the outline of the focus, needs 3.

### Worked example: the text of a panel

The text `#1b1b1b` on the blue `#1ca2f1` of the forms:

| Colour | $R$ | $G$ | $B$ | $L$ |
|---|---:|---:|---:|---:|
| `#1ca2f1` | 0.0116 | 0.3613 | 0.8796 | 0.3244 |
| `#1b1b1b` | 0.0110 | 0.0110 | 0.0110 | 0.0110 |

The contrast is $0.3744 / 0.0610 \approx 6.14$, enough for any text. White on the light blue `#87ceeb` of the header,
which has $L = 0.5529$, would have $1.05 / 0.6029 \approx 1.74$, less than half of what a text needs.

Colour never works alone. A wrong field also has a dashed border and a sentence, and the page where the visitor is has a
thick line under its link in the menu.

## Forms that everyone can fill in

### What the browser can do by itself

| Attribute | What it gives |
|---|---|
| `type="email"`, `inputmode="numeric"` | the right keyboard on a phone |
| `autocomplete="name"`, `"new-password"` | the data that the browser or a password manager keeps |
| `required`, `pattern`, `minlength`, `type` | the check before the form is sent |
| `aria-describedby` | the text that is read after the name of the field |

An `input` that takes only numbers is not always `type="number"`: that type is for amounts, and takes away the zeros at
the start of a postcode. `pattern` gives the shape as a regular expression, which has to match the whole value:
`\d{5}-?\d{3}` takes `00000-000` and `00000000`.

### From help to error

A form should say what a field takes before the mistake, and say what is wrong after it, in words and next to the field.
Here both are the same sentence:

```html
<label for="sign-up-password">Senha</label>
<input id="sign-up-password" type="password" name="password" autocomplete="new-password"
       minlength="8" required aria-describedby="sign-up-password-help" />
<p id="sign-up-password-help">Pelo menos 8 caracteres.</p>
```

`:invalid` is true for a required field from the moment the page opens, and painting an empty form in red accuses someone
who did not do anything yet. `:user-invalid` waits until the visitor changes the field and leaves it, or tries to send
the form.

```mermaid
stateDiagram-v2
    state "Pelo menos 8 caracteres." as Help
    state "Corrija: Pelo menos 8 caracteres." as Wrong
    [*] --> Help
    Help --> Wrong: leaves the field with a wrong value, or presses the button
    Wrong --> Help: the value becomes right
```

The word "Corrija: " comes from the stylesheet, with `content` in `::before`. It is part of the description of the field
too, because the browser includes generated text when it computes it.

### What the button does

When a form is submitted, the browser checks the fields first, and shows its message at the first wrong one and gives it
the focus. Only then does it look at the `method`:

| `method` | What happens | For |
|---|---|---|
| `get` | the fields go in the URL, which stays in the history and in the records of the server | a search, never a password |
| `post` | the fields go in the body of the request | what changes something, or is private |
| `dialog` | the `dialog` element around the form closes; without one, nothing happens | a form that stays in the page |

The screens of the front-end project have no server, so they use `dialog` without a `dialog` element: the check is real,
and nothing is sent.

## The keyboard

Links, fields and buttons already take the focus with Tab, in the order in which they are in the file. Two things spoil
this: a `div` made to look like a button, which takes no focus, and a layout that shows things in another order, as the
`order` property of CSS does.

The focus has to be seen. The outline here is dark with a light halo around the control, so that one of the two stands
out on any background. It also has to stay on the screen: `scroll-margin-block: 4rem` makes the browser scroll a little
further when the focus reaches a field at the edge, and the help of the field comes along.

## One set of colours, three palettes

The rules of the stylesheet name the colours by what they are for, as in `background-color: var(--panel)`. A media query
then changes the values and no rule:

```css
@media (prefers-color-scheme: dark) {
  :root {
    --panel: #17405c;
  }
}
```

`prefers-color-scheme` is what the visitor chose in the system. `color-scheme: light dark` tells the browser that the
page has both, so that the scroll bars and what the browser draws inside a field follow. `@media print` does the same for
paper, where a button is useless and a field is a line to write on.

## How to check

| What | With what |
|---|---|
| markup, `alt`, labels, order of the headings | a validator, such as html-validate |
| contrast, sizes, what is wider than the screen | the values that the browser computed, read by a script |
| names and descriptions | the accessibility tree, in the tools of the browser |
| the order and the visibility of the focus | the Tab key |
| whether the page can be understood | people, with the tools that they use |

A program finds a field without a label. It does not find a label that says the wrong thing. The tests of the
front-end project do the first four rows; the last one takes a person.

## Common mistakes

- **A `placeholder` in place of a `label`.** It disappears when the typing starts, and it is often too pale. Use a
  `label`, and a text under the field for the help.
- **`outline: none`.** It hides where the focus is. Change the look of the outline, do not take it away.
- **A fixed width in pixels.** Use `max-width`, and let the box be smaller.
- **`user-scalable=no` in the `viewport`.** It keeps people from making the page larger.
- **An error only in red.** Write what is wrong.
- **`alt` with the name of the file or with "image".** Say what the image says there, or leave `alt=""` when the text
  next to it already says it.

## Check yourself

1. Compute the contrast between `#767676` and white. Is it enough for a small text? And `#777777`?
2. In `sign-up-log-in.html`, which is the widest window that still shows one form above the other, with the usual size
   of text? And when the visitor chose letters of 20 pixels?
3. Why is the password of the log-in `autocomplete="current-password"`, and the one of the sign-up `new-password`?
4. Open `log-in.html` with the mouse away. How many times do you press Tab until the e-mail field? And after using the
   skip link?
5. Take `minlength` off the password of the sign-up and run the tests. Which one fails, and what does it say?

## References

The editions and where each entry was checked are in the
[web development references](../../docs/references/web-development.md).

- W3C. Web Content Accessibility Guidelines (WCAG) 2.2. The criteria, and the definitions of relative luminance and of
  contrast ratio.
- WHATWG. HTML Living Standard. Sections 4.10.21.2, Constraint validation, and 4.10.22, Form submission.
- W3C. CSS Grid Layout Module Level 1, and CSS Flexible Box Layout Module Level 1.
- W3C. Media Queries Level 5, section 12.5, on `prefers-color-scheme`.
- W3C. Selectors Level 4, section 12.3.4, on `:user-invalid`.
