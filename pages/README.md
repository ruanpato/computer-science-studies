**English** · [Português](README.pt-BR.md)

# The site of GitHub Pages

The works of the repository that run in a browser, put together as one static site for GitHub Pages: the bus stop
in three.js, the finite automata visualiser, the binomial calculator, the page with sliders of the support vector
machines, the page of the central limit theorem and six sequences of the drawings of graph algorithms, under a front
page in English and in Portuguese. `build.sh` builds the site on this machine with `./run`, `site.js` checks it, and
`publish.sh` commits it to the branch `gh-pages`, which GitHub Pages serves.

| | |
|---|---|
| Area | Repository base and infrastructure |
| Language and tools | JavaScript on Node.js, POSIX shell, Git |
| Runs in | `node`; `build.sh` and `publish.sh` run on the host and call `./run` |

## What it asks

A site that shows the pages of the works without changing them, and that a check can trust without the network.

- Each page is the file that its work builds, copied as it is, at the path that the work has in the repository.
- The bus stop loads three.js 0.187.0, the version of its `package-lock.json`, from jsDelivr, and its import map
  holds the hash of each file, taken from the copy that `copy-three.sh` makes from npm.
- The check finds every file that a page links or loads in the site, and no file from another site apart from
  those of three.js, each with its hash.
- Publishing is a commit to the local branch `gh-pages`; pushing it is a separate step.

## How to run

### In a container

From the root of the repository (see the [running guide](../docs/running.md) for the first-time setup):

```sh
sh pages/build.sh                # build the six works, put the site together in pages/build/site and check it
./run pages test                 # the format, the lint, the markup and the tests of the check
./run pages run check            # check the site again
sh pages/publish.sh              # commit the site to the local branch gh-pages; nothing is pushed
git push origin gh-pages         # publish it
```

To look at the site before publishing it, start the `web` service and open
<http://127.0.0.1:8080/pages/build/site/>:

```sh
docker compose --profile web up --detach --wait
./run --stop-services            # stop it afterwards
```

`publish.sh` needs a clean working tree, so that the site matches a commit: the message of the commit on
`gh-pages` names it. The first time, it starts `gh-pages` as a branch without history. GitHub serves the branch
when the Pages settings of the repository choose "Deploy from a branch", `gh-pages` and `/ (root)`.

### Natively

`build.sh` and `publish.sh` already run on the host, with a POSIX shell and Git; the works themselves always run in
their images. `site.js` uses only the modules of Node.js: `node pages/site.js check pages/build/site`. It ran with
Node.js 26.13, the version of the `node` image; other versions were not tried.

### Example

```text
$ sh pages/build.sh
the bus stop, whose copy of three.js gives the hashes... ok
the finite automata visualiser... ok
the binomial calculator... ok
the page of the support vector machines... ok
the page of the central limit theorem... ok
the six sequences of the drawings of graph algorithms... ok
The site is in pages/build/site.
24 files checked: every link and every file that a page loads is in the site, and only three.js comes from jsDelivr, with a hash.

To look at it: docker compose --profile web up --detach --wait, and then open
http://127.0.0.1:8080/pages/build/site/
```

## Concepts

- **A project site.** GitHub Pages serves the branch of a repository at a path named after the repository, under
  the address of the account. Every link of the site is relative, so it works at that path and under the `web`
  service alike. The file `.nojekyll` tells GitHub Pages not to run Jekyll on the files.
- **An import map with hashes.** The bus stop imports `three` and `three/addons/...` by name; its import map turns
  each name into an address on jsDelivr, and its `integrity` key gives the SHA-384 of each file, in the format of
  Subresource Integrity. A browser that knows that key refuses a file whose hash is different.
- **A check without the network.** `site.js check` reads every page and every script of the site: the `src` and
  `href` of each element, the import map, and the `import` of each script. A relative address has to find its file
  (a folder means its `index.html`), a link may go to another site, and anything else that comes from another site
  has to be a file of three.js on jsDelivr with its hash.

## Tests

`./run pages test` checks the sources with prettier, eslint, html-validate and csstree-validator, and runs
`tests/site.test.js`: the address on jsDelivr of each file of three.js, the import map that the bus stop gets, a
small site that passes the check, one broken site for each kind of problem the check reports (a missing page, a
script from another site, a missing module, an import map to another address, a module without a hash, a page that
nothing links to and a missing `.nojekyll`), and the two front pages, which have to link the same pages in the same
order. A failing check prints what its command printed; `node --test` names the test that failed.

## Limitations

- The bus stop needs jsDelivr: when jsDelivr does not answer, or a file no longer has its hash, the scene does not
  load, and the page says so. On 5 December 2026 the five files of three.js 0.187.0 on jsDelivr were byte for byte
  the copy that `copy-three.sh` makes.
- A browser that does not know the `integrity` key of import maps loads the files of three.js without checking them.
- The check does not run the pages; it looks at addresses only. The pages were looked at in one browser, based on
  Chromium, at the width of a computer.
- The pages of the drawings of graph algorithms have no link back to the front page.
- GitHub does not build the site: each publication is built on this machine, and `gh-pages` keeps one commit for each.
