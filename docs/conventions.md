# Conventions

How things are named, laid out and written in this repository. `AGENTS.md` says how work is done; this
file says what the result looks like.

## Languages

- Code, identifiers, comments, file names and the messages a program prints are in English.
- Every `README.md` has a `README.pt-BR.md` next to it with the same content in Portuguese. Concept notes
  follow the same rule.
- Commit messages, issues and `AGENTS.md` are in English only.
- Sample data stays as written: names, products, places and the jokes in them are part of the work.

## Folders and files

- Areas and works use `kebab-case` English names that say what the thing is (`cache-simulator`), never a
  course code, a term, a year or an assignment number.
- No folder says whether its content is coursework or newer work: the dates of the commits show it.
- An area holds its index and its concept notes:

  ```text
  <area>/README.md  README.pt-BR.md            index of the area
  <area>/notes/<topic>.md  <topic>.pt-BR.md    concept notes
  <area>/<work>/                               one folder per work
  ```

- A work lives in `<area>/<work>/` with `README.md`, `README.pt-BR.md`, `work.toml`, its sources and its tests,
  laid out as its language expects (`src/`, `tests/`, a `Makefile`, a `pom.xml` and so on).
- Source file names follow the language: `snake_case.c`, `snake_case.py`, `PascalCase.java`, `kebab-case.html`.
- Judge solutions keep the problem number in the file name.
- File names work on Linux, macOS and Windows: no two names that differ only in case, and none of the
  characters `<>:"/\|?*`.

## The work manifest

Every work has a `work.toml` at its root. `./run` (and `.\run.ps1` on Windows PowerShell) reads it to build,
test and run the work in the image of its toolchain.

```toml
# A comment.
toolchain = "c-cpp"                      # an image of containers/, or "host"
build = "mkdir -p build && make"         # optional
test = "make test"                       # required
run = "build/cache-sim --policy lru"     # optional; ./run <folder> run appends its own arguments
demo = "sh demo.sh"                      # required when the work has an interface
clean = "rm -rf build"                   # optional
network = true                           # optional; containers have no network by default
services = ["postgres"]                  # optional; profiles of compose.yaml
uses = ["compilers/front-end"]           # optional; paths outside the folder that the build or the tests read
```

- The file uses a small part of TOML: one `key = value` per line; strings in double quotes, with the escapes
  `\"`, `\\`, `\n` and `\t`; arrays of strings on one line; `true` and `false`; comments after `#`.
- Each command runs with `sh` in the folder of the work, in a new container of the toolchain image, with the
  repository mounted at `/work`. What the build writes goes in `build/` inside the work, which Git ignores,
  so that the next command finds it.
- `test` runs `build` first. `run` and `demo` also run `build` first, without showing its output.
- A container receives no variable from the host other than the command, `NO_COLOR` when colours are off and
  `TERM` for interactive sessions.
- `toolchain = "host"` runs the commands on the host with `sh`. Only the image tests in `containers/` use it.
- `services` names profiles of `compose.yaml` (`postgres`, `neo4j`, `mqtt`, `web`). `./run` starts them
  before the command and runs the work in their network, which has no internet access; a work cannot ask
  for both `services` and `network = true`. The profiles, host names and credentials are in
  [containers/README.md](../containers/README.md#services).
- `uses` lists the folders and files outside the work, from the root of the repository, that its build or its tests
  read: the code of another work, a script of the area, a concept note whose numbers a test checks. What the works
  named there use comes along. `./run --changed test` relies on it: a change in a path that nobody declares does not
  test the work that reads it.

## Text files

- UTF-8, with LF line endings (`.gitattributes`). A few coursework files are stored with CRLF and listed in
  `.gitattributes` until their area is standardised.
- Indentation and whitespace follow `.editorconfig`.

## Code, by language

| Language | Standard and settings | Formatter | Checks | Names | Tests |
|---|---|---|---|---|---|
| C | C11, `-Wall -Wextra -Wpedantic`, no warnings | `clang-format` | Valgrind or AddressSanitizer clean | `snake_case` functions and variables, `UPPER_CASE` macros | expected input and output files, run by `make test` |
| C++ | C++17, `-Wall -Wextra`, no warnings | `clang-format` | AddressSanitizer clean | `snake_case` functions, `PascalCase` types | expected files or a test binary, run by `make test` |
| Java | the JDK of the `java` image | `google-java-format --aosp` (four spaces, as in `.editorconfig`) | compiles without warnings | Java conventions, one public class per file | JUnit |
| Python | the Python of the `python` image, type hints | `ruff format` | `ruff check` | PEP 8 | `pytest` |
| Go | modules | `gofmt` | `go vet` | Go conventions | `go test` |
| Rust | stable | `rustfmt` | `clippy` without warnings | Rust conventions | `cargo test` |
| Haskell | GHC with `-Wall` | `ormolu` | `hlint` | `camelCase` functions, `PascalCase` types | examples and properties, run by `cabal test` |
| JavaScript and TypeScript | ES modules; TypeScript in strict mode | `prettier` | `eslint` | `camelCase` | the test runner of the work |
| PHP | PSR-12 | `php-cs-fixer` | prepared statements for every query | PSR naming | an end-to-end script against the local database |
| SQL | PostgreSQL dialect unless the work says otherwise | upper-case keywords, one clause per line | loads from scratch in the container | `snake_case` tables and columns | a script that loads the schema and checks the result |
| VHDL | VHDL-2008, analysed by GHDL without warnings | consistent lower-case keywords | one entity per file, named after it | `snake_case` entities, ports and signals | self-checking testbenches |
| Assembly (MIPS, RISC-V) | the calling convention of the architecture | one instruction per line, aligned comments | runs in the headless simulator | `snake_case` labels; register use stated in each routine header | recorded input and expected output |
| Pascal | Free Pascal | `ptop` | compiles without warnings | Pascal conventions | expected input and output files |
| Fortran | free form, `implicit none` | `fprettify` | compiles without warnings | lower case | expected input and output files |
| HTML and CSS | HTML5, valid markup | `prettier` | validated | `kebab-case` classes and ids | pages load without failed requests |

The tool versions are pinned in the container images, not here.

## Terminal interfaces

- A clear menu or help text, aligned tables and readable errors.
- Colours are optional: `--no-color` and the `NO_COLOR` variable turn them off, and output that is not a
  terminal gets none.
- A work with an interface declares a `demo` command in `work.toml`: a scripted session that runs without
  input, says what each step shows and exits with an error when a step fails.

## Tests

- Every work has a `test` command in `work.toml`, and `./run <folder> test` runs it in the container.
- `./run --changed test` tests the works that a change affects: those with a changed file in their folder or in what
  they use, those of a changed image, those with services when `compose.yaml` or the folder of the service changes, and
  all of them when `run`, `run.ps1`, `.clang-format` or `.editorconfig` changes. `./run --all test` tests everything.
- A program that reads input has at least one input file with its expected output.
- A work that implements an algorithm that exists in a library is also compared with that library.

## Checks

Two checks keep the repository publishable. Both only read, and both are tested by `./run tools test`.

| Check | What it looks at |
|---|---|
| `tools/check_content.py` | personal data, secrets, images and other binaries, vendored folders and copyright notices of others, in the staged files (`--staged`), in `HEAD` (the default) or in the whole history (`--history`) |
| `tools/check_commits.py` | identity, dates, message format, a linear history, tags and file names that work on every system; `--message-file` checks one message |

- `tools/install-hooks` makes Git run them before every commit, in one clone: `pre-commit` runs the content
  check on the staged files and `commit-msg` checks the message. `tools/install-hooks --remove` turns them off.
- `tools/check_content.toml` accepts findings that were reviewed and are fine to publish.
- `checks.local.toml`, at the root and ignored by Git, holds rules for one machine; `include = [...]` names
  more rules files.

`tools/check_references.py` checks the reference lists of `docs/references/`: the sections of the template,
one key per row, the check digit of each ISBN-13, the syntax of each DOI, a URL for each standard or manual,
a date no later than today in "Checked", and a link to the list from the README of its area, in English
and in Portuguese. It also checks the check digit of every ISBN-13 written in a Markdown file. It needs no
network, so it does not tell whether a DOI resolves. `./run tools test` runs it with its tests.

## Commits

- [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/), in English: `type(scope): subject`.
- `type` is one of `feat`, `fix`, `docs`, `test`, `refactor`, `perf`, `build`, `style` and `chore`.
- `scope` is the folder of the area or of the work, for example `feat(compilers): add the SLR table builder`.
- The subject is in the imperative, in lower case, without a final period, and at most 72 characters long.
- The body ends with `Refs: #<issue>`; the last commit of an issue ends with `Closes #<issue>`.
- A commit that renames files changes nothing else. A commit that applies a formatter changes nothing else.
- History is linear: no merge commits.

## Documentation

Every document starts from a template:

| Document | Template |
|---|---|
| README of a work, in English and in Portuguese | [templates/work/README.md](../templates/work/README.md) and [templates/work/README.pt-BR.md](../templates/work/README.pt-BR.md) |
| Concept note, one per topic, in `<area>/notes/` | [templates/concept-note.md](../templates/concept-note.md) |
| References of an area, in `docs/references/<area>.md` | [templates/references.md](../templates/references.md) |

Formulas are in LaTeX, and GitHub changes some of them before it draws them:

| In a formula | Write it as | Because |
|---|---|---|
| a backslash before punctuation (`\,`, `\{`, `\%`) or an asterisk | `` $`\{1,\, 2\}`$ `` in a line, and a `math` block on its own | between dollar signs, Markdown takes the backslash away and reads the asterisks as emphasis |
| a line break at the end of a line of a `math` block | `\cr` | a `\\` there gets one backslash more; between `$$` it stays as it is |
| a formula on its own in a list item that has other formulas | `` $`\displaystyle ...`$ `` in a paragraph of its own | neither `$$` nor a `math` block is drawn there |
| the name of a function | `\mathrm{sinc}` | GitHub refuses `\operatorname` |
| a vertical bar in a table | `\lvert x \rvert` | a bar ends the cell |

## Licences

Code is under the MIT License (`LICENSE`) and text under CC BY 4.0 (`LICENSE-docs`). A folder that carries
its own `LICENSE` keeps it.
