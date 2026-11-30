# Web development: references

The books come from the bibliography of the course on web programming. Each ISBN-13 was found in the
records named under "Checked", for the edition given, and its check digit was computed again. Where a
record differs from the bibliography, the table says so.

## Books

| Key | Reference | ISBN-13 | Checked | Used for |
|---|---|---|---|---|
| `deitel2003` | DEITEL, H. M.; DEITEL, P. J.; NIETO, T. R. Internet & World Wide Web: como programar. 2. ed. Porto Alegre: Bookman, 2003. | 978-85-363-0121-1 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9788536301211) (edição 2, Bookman, 2003, this ISBN, the three authors) and [Skoob](https://www.skoob.com.br/pt/book/15671) (Bookman, 2003, ISBN-10 853630121X, only the two Deitels); the records give no city, and the bibliography gives Porto Alegre | HTML, CSS, forms and server-side scripts: [HTML, CSS and forms](../../web-development/notes/html-css-and-forms.md) and the works of [web development](../../web-development/README.md) |
| `silva2008` | SILVA, M. S. Criando sites com HTML: sites de alta qualidade com HTML e CSS. 1. ed. São Paulo: Novatec, 2008. | 978-85-7522-166-2 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9788575221662) (Novatec, 2008, this ISBN) and [Martins Fontes Paulista](https://www.martinsfontespaulista.com.br/criando-sites-com-html-523023/p) (1ª edição, 2008, Novatec, this ISBN); the records give no city, and the bibliography gives São Paulo | the structure of a page, valid markup, CSS selectors and the box model: [HTML, CSS and forms](../../web-development/notes/html-css-and-forms.md) and the works [html-basics](../../web-development/html-basics/README.md), [personal-page](../../web-development/personal-page/README.md), [landing-page](../../web-development/landing-page/README.md) and [front-end-project](../../web-development/front-end-project/README.md) |
| `niederauer2004` | NIEDERAUER, J. Desenvolvendo websites com PHP. 1. ed. São Paulo: Novatec, 2004. | 978-85-7522-050-4 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9788575220504) (Novatec, 2004, this ISBN) and [Skoob](https://www.skoob.com.br/book/12987) (1ª edição, Novatec Editora, 2004, ISBN-10 8575220500); the records give no city, and the bibliography gives São Paulo and no edition | PHP behind a form: how a script receives the fields a page posts, in [HTML, CSS and forms](../../web-development/notes/html-css-and-forms.md) and the work [forms-and-php](../../web-development/forms-and-php/README.md) |
| `nixon2009` | NIXON, R. Learning PHP, MySQL & JavaScript: A Step by Step Guide to Creating Dynamic Websites. 1. ed. O'Reilly, 2009. | 978-0-596-15713-5 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9780596157135) (O'Reilly Media, 2009, this ISBN, titled "Learning PHP, MySQL, and JavaScript") and [Open Library](https://openlibrary.org/isbn/9780596157135) (1st Edition, O'Reilly, 2009, this ISBN, with this subtitle) | PHP behind a form, in the work [forms-and-php](../../web-development/forms-and-php/README.md); MySQL and JavaScript, which no work of this area uses yet |
| `mcarthur2008` | MCARTHUR, K. Pro PHP: Patterns, Frameworks, Testing and More. Berkeley, CA: Apress, 2008. DOI 10.1007/978-1-4302-0279-0. | 978-1-59059-819-1 | 2026-11-30, [Springer Nature Link](https://link.springer.com/book/10.1007/978-1-4302-0279-0) (Apress Berkeley, CA, softcover 2008, this ISBN, eBook ISBN 978-1-4302-0279-0 and this DOI) and [Google Books](https://books.google.com.br/books?vid=ISBN9781590598191) (Apress, 2008, this ISBN); the records give no edition number, and the bibliography gives the 1st edition | patterns, frameworks and tests in PHP; no work of this area uses it yet |

## Papers

None yet.

## Standards, manuals and documentation

| Key | Reference | URL and version | Checked | Used for |
|---|---|---|---|---|
| `html-living-standard` | WHATWG. HTML Living Standard: 3.2.5 Content models; 4.10.4 The label element; 4.10.22 Form submission. | <https://html.spec.whatwg.org/multipage/>, the Living Standard last updated 27 November 2026; the sections [Content models](https://html.spec.whatwg.org/multipage/dom.html#content-models), [The label element](https://html.spec.whatwg.org/multipage/forms.html#the-label-element) and [Form submission](https://html.spec.whatwg.org/multipage/form-control-infrastructure.html#form-submission-2) | 2026-11-30 | what each element may hold, labels and how a form sends its fields: [HTML, CSS and forms](../../web-development/notes/html-css-and-forms.md) and the validation of every page of [web development](../../web-development/README.md) |
| `css-box-3` | W3C. CSS Box Model Module Level 3. | <https://www.w3.org/TR/css-box-3/>, W3C Recommendation, 11 April 2024 | 2026-11-30 | margin, border and padding, and the order of the four values of `padding`: [HTML, CSS and forms](../../web-development/notes/html-css-and-forms.md) and the work [forms-and-php](../../web-development/forms-and-php/README.md) |
| `css-values-3` | W3C. CSS Values and Units Module Level 3: 5 Distance Units: the `<length>` type. | <https://www.w3.org/TR/css-values-3/#lengths>, W3C Candidate Recommendation Draft, 22 March 2024 | 2026-11-30 | why a length needs a unit: [HTML, CSS and forms](../../web-development/notes/html-css-and-forms.md) and the work [front-end-project](../../web-development/front-end-project/README.md) |
| `php-manual` | THE PHP DOCUMENTATION GROUP. PHP Manual: `$_POST`; Built-in web server. | <https://www.php.net/manual/en/reserved.variables.post.php> and <https://www.php.net/manual/en/features.commandline.webserver.php>, the manual of the current PHP releases, which shows no single version; the `web` service runs PHP 8.6.0 with Apache 2.4.71 | 2026-11-30 | the fields a form posts and `php -S` in the native commands: [HTML, CSS and forms](../../web-development/notes/html-css-and-forms.md), the README of [web development](../../web-development/README.md) and the work [forms-and-php](../../web-development/forms-and-php/README.md) |

## Datasets

Datasets are listed in [`docs/datasets.md`](../datasets.md), with licence and checksum.

## Not verified yet

None.
