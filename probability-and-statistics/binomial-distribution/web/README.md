**English** · [Português](README.pt-BR.md)

# Binomial calculator for the web

The start of the [binomial calculator](../cli/README.md) as a page in the browser, written in TypeScript
with React and the form library mobx-easy-form. Today the page shows only its title: the form that reads
$n$, $x$ and $p$ is not finished, and it is finished in
[#68](https://github.com/ruanpato/computer-science-studies/issues/68).

| | |
|---|---|
| Area | [Probability and statistics](../../README.md) |
| Language and tools | TypeScript, React 18, mobx-easy-form, react-scripts 5; prettier, eslint and typescript-eslint for the checks |
| Runs in | `node` |

## What it asks

The same calculator as the program in C, in a form on a web page.

- fields for the number of trials $n$, for the number of successes, as a minimum $x_1$ and a maximum
  $x_2$, and for the probability of success $p$, with $q = 1 - p$ worked out from it;
- a message for each field that is empty;
- the binomial probability of the values in the form.

What exists today, in `src/App.tsx`: the fields $n$, $x_1$ and $x_2$ are declared with mobx-easy-form, each
with a check that it is not empty, but the page does not show them, the field $p$ is named and never
declared, and nothing computes a probability yet.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run probability-and-statistics/binomial-distribution/web test     # check the format, the lint and the imports
./run probability-and-statistics/binomial-distribution/web shell    # open a shell in the node image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The container has no network, so `test`
checks the sources without installing the dependencies, and the work declares no `run` command.

### Natively

The dependencies are pinned in `yarn.lock`, for Yarn 1. With Node.js and npm installed:

| System | Requirements | Commands |
|---|---|---|
| Linux | Node.js and npm, and the network to fetch the dependencies | `npx yarn@1.22.22 install --frozen-lockfile`, then `CI=true npx yarn@1.22.22 test --watchAll=false` and `npx yarn@1.22.22 build` |
| macOS | the same | the same |
| Windows | the same, in PowerShell or WSL | the same; in PowerShell, `$env:CI = "true"` before the test |

These commands were run on Linux, in a copy of the folder inside the `node` image with the network on
(Node.js 26.13): the install ends with "Done", but the test and the build fail today, as the limitations
below say. `npx yarn@1.22.22 start`, which serves the page at <http://localhost:3000>, was not run. They were
not checked on macOS or Windows.

### Example

```text
$ ./run probability-and-statistics/binomial-distribution/web test
== probability-and-statistics/binomial-distribution/web: test
ok      format: the sources follow prettier, with the indentation of the .editorconfig of the repository
ok      lint: what eslint finds with the rules of eslint.config.mjs
ok      imports: the imports of src/ that are found without installing the dependencies

3 checks passed, 0 failed.
```

## Concepts

- **Binomial distribution.** The page is meant to compute
  $P(X = x) = \binom{n}{x} p^x (1-p)^{n-x}$, as the program in C does, and to add it over the successes
  from $x_1$ to $x_2$.
- **A form with a check per field.** In mobx-easy-form, each field has an initial value and a `validate`
  function that turns the text typed into a value, or into an error message when the text is empty.

The full explanation of the distribution is in [binomial distribution](../../notes/binomial-distribution.md).

## Tests

`tests/run-tests.sh` runs three checks and compares what each prints with the file of the same name in
`tests/expected/`:

- `format`: `package.json`, `tsconfig.json`, `eslint.config.mjs`, `public/index.html` and `src/` follow
  prettier, with the indentation of the `.editorconfig` of the repository;
- `lint`: what eslint finds with `eslint.config.mjs`, the recommended rules of typescript-eslint plus
  `no-undef` and `eqeqeq`. The expected file holds the five errors of the unfinished form today: four names
  that are never used and the field $p$, which is not declared;
- `imports`: each import of `src/`, and whether it is found: the relative ones in `src/`, the packages in
  `node_modules/`, which the container does not install.

```sh
./run probability-and-statistics/binomial-distribution/web test
```

A failed check prints the difference between the expected file and what the check printed.
`sh tests/run-tests.sh --record` writes the expected files again. The test of the page itself,
`src/App.test.tsx`, which looks for the heading "Binomial distribution", runs only natively, with the
dependencies installed, and fails today.

## Limitations

- The page shows only its title; the form and the computation are finished in
  [#68](https://github.com/ruanpato/computer-science-studies/issues/68).
- `src/App.tsx` names a field `probabilityOfGettingSuccessInOneTrial` that it never declares, so
  `npx yarn@1.22.22 test` fails with "ReferenceError: probabilityOfGettingSuccessInOneTrial is not defined".
- `npx yarn@1.22.22 build` stops with the TypeScript error TS2322: the `validate` function of the field $x_2$
  takes two arguments and does not match the type that mobx-easy-form expects.
- eslint finds five errors in `src/App.tsx`, which the test `lint` records as they are.
- The checks in the container do not install the dependencies, so they do not compile or render the page.

## References

- MAGALHÃES, M. N.; LIMA, A. C. P. Noções de probabilidade e estatística. 7. ed. Edusp, 2011.
- BUSSAB, W. O.; MORETTIN, P. A. Estatística básica. 5. ed. Saraiva, 2002.

Where and when each entry was checked is in the
[probability and statistics references](../../../docs/references/probability-and-statistics.md).
