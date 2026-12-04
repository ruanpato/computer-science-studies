**English** · [Português](README.pt-BR.md)

# News scraper

A Python script that asks for a choice, downloads the front pages of two Brazilian news sites and prints the
headlines it finds in their HTML, with Requests and Beautiful Soup. A second file sketches the classes of a
reader of news in the terminal. The work shows how a scraper finds data in a page, and why it breaks when
the page changes.

| | |
|---|---|
| Area | [Self-study](../README.md) |
| Language and tools | Python 3, Requests, Beautiful Soup 4, ruff |
| Runs in | `python`; the tests read recorded pages and need no network |

## What it asks

Show the headlines of news sites in the terminal.

- ask for a choice and repeat the question until it is `br`, in any case; `help` prints the choices;
- for `br`, download the front pages of BBC in Portuguese and of G1;
- find the headlines of each page by their tag and class, and print the first line of each one under the
  name of the site.

[news.py](news.py) holds the start of a fuller reader: a `News` class with headline, text and address, a
`Site` class with the tag and class of the headlines and of the texts of a site, each with an id of its own,
and a function that lists the two sites.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run self-study/news-scraper test     # check the format, the lint and six runs on recorded pages
./run self-study/news-scraper shell    # open a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The containers of `./run` have no network,
so the work declares no `run` command. In the shell, `echo br | python tests/offline.py headlines.py` plays
the script on the pages of `tests/pages/`.

### Natively

In this folder, with the network:

| System | Requirements | Run |
|---|---|---|
| Linux | Python 3 from the package manager, then `python3 -m pip install requests beautifulsoup4` | `python3 headlines.py` |
| macOS | Python 3 from [python.org](https://www.python.org/downloads/) or Homebrew, then the same `pip` command | `python3 headlines.py` |
| Windows | Python 3 from [python.org](https://www.python.org/downloads/), then `py -m pip install requests beautifulsoup4` | `py headlines.py` |

The `python` image has the versions of
[containers/python/packages/requirements.txt](../../containers/python/packages/requirements.txt). The
commands were checked on Linux, inside a container with the network and a virtual environment, and not on
macOS or Windows.

### Example

On the recorded pages, without the escape codes of the colours:

```text
$ echo br | python tests/offline.py headlines.py
Choose
-> ______________________________________________________________________________________________________________

                                          HEADLINES: BBC PORTUGUESE
______________________________________________________________________________________________________________

-> Pato atravessa a avenida e para o trânsito por dez minutos
-> Padaria de Lagoa Torta lança pão de queijo do tamanho de uma melancia
->
-> Prefeitura de Vila Sossego decreta feriado para a soneca
______________________________________________________________________________________________________________

                                             HEADLINES: G1.GLOBO
______________________________________________________________________________________________________________

-> Galinha de Pedra Mole bota ovo em formato de estrela
-> Campeonato de cochilo termina empatado após seis horas
______________________________________________________________________________________________________________
```

The headlines of the recorded pages are made up for the tests.

The [search over news headlines](../../information-retrieval/headline-search/README.md) reads what `headlines.py`
prints, describes its format line by line, and searches the headlines collected over several days.

## Concepts

- **Scraping.** `requests.get` downloads the HTML, `BeautifulSoup` parses it into a tree, and `find_all`
  with a tag and `class_` returns the elements of the headlines.
- **A selector depends on the page.** The tag and the class are a choice of the site and change when it is
  redrawn; a scraper that finds nothing prints nothing.
- **A test double.** `tests/offline.py` replaces `requests.get` with a function that reads `tests/pages/`,
  so the tests depend only on the files of the repository.

The full explanation is in [HTTP, scraping and a REST API](../notes/http-scraping-and-rest.md#scraping-a-page).

## Tests

`tests/run-tests.sh` compares with `tests/expected/`:

- `format` and `lint`: the files follow `ruff format` and pass `ruff check` with the settings of
  [ruff.toml](ruff.toml);
- `br`, `help-then-br`, `unknown-then-br` and `no-input`: the script on the recorded pages, for the choices
  in `tests/cases/`; each line is shown with a `|` at its end and the escape character as `^[`, and an error
  by the last line of its traceback;
- `news`: `news.py` runs and prints nothing;
- `sites`: the fields of the two sites and of two news items built from `news.py`.

```sh
./run self-study/news-scraper test
```

A failed check prints the difference between the expected file and what the script printed.

## Limitations

- **The live pages.** On 2026-11-30, `https://www.bbc.com/portuguese` answered but had no element of class
  `title-link__title-text`, so the script printed no headline under BBC; `https://g1.globo.com/` still had
  `feed-post-link`, and its headlines came out. The selectors are those of the pages when the script was
  written.
- Only `br` downloads anything: `help` prints the choices, and `us`, `tech`, `$` and any other answer ask
  again. Without input the script stops with an `EOFError`.
- `clear` and `cls` print 112345 spaces instead of clearing the screen.
- The colours are written as escape codes and cannot be turned off.
- Only the first line of each headline is kept, so a headline that starts with a line break comes out empty.
- In `news.py`, the second site, "G1 Noticias", has the address and the selectors of BBC, and nothing uses
  the classes yet.

## References

- Requests 2.34 documentation, Quickstart.
- Beautiful Soup 4 documentation, for `find_all` and `class_`.

Where and when each entry was checked is in the [self-study references](../../docs/references/self-study.md).
