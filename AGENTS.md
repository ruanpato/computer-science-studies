# Guide for agents

This repository holds coursework and study projects in computer science. Work is tracked in GitHub issues,
grouped in milestones called waves. You implement one issue at a time, locally, and stop for the
maintainer's review. The maintainer decides what is pushed.

If a file named `AGENTS.local.md` exists at the root, read it next: it holds machine-specific paths and
private rules. It is ignored by Git and must stay that way.

## Rules that have no exception

1. **Nothing remote without a yes.** Never push commits or tags. Never create, close, edit or comment on
   issues, labels, milestones, pull requests or repository settings. Reading with `gh` is fine. Each remote
   step needs the maintainer's explicit yes for that step; an earlier yes does not carry over.
2. **Real dates.** Commit with the current date. Never set `GIT_AUTHOR_DATE` or `GIT_COMMITTER_DATE`, never
   use `--date`, never rewrite published history. Coursework from 2016 to 2022 keeps its dates and is not
   edited in place: improvements arrive in new commits.
3. **What never goes in:**
   - anything about grading: grades, exams, exam answers, feedback, attendance, passing, or the term or
     class in which something was taken;
   - personal data: e-mail addresses, phone numbers, document or enrolment numbers, home-folder paths;
   - secrets: `.env` files, keys, tokens, cloud state;
   - images and scans (photos, screenshots, scanned PDFs) and other binaries: draw diagrams in Mermaid,
     write formulas in LaTeX and let scripts generate charts at run time;
   - third-party material: code or files handed out in a course, notebooks from other courses, code from
     other people's repositories, vendored libraries;
   - assignment texts: say what a work asks in your own words;
   - data from companies or from people who were interviewed: use fictitious data.
4. **Say what, not why.** Files, commit messages and anything written for an issue describe what the
   work is and does. They do not explain why something was added, redone or reorganised, and they do not
   describe where a file came from.
5. **People.** Name people only in the "Credits" section of a README, as a neutral list, and only the
   names the maintainer gave. Never comment on anyone's contribution.
6. **Honest references.** Cite only references you verified (ISBN or DOI). Do not invent a reference, a
   dataset, a version number or a result. If you do not know, say so in the hand-off note.
7. **When in doubt about what can be published, stop and ask.**

## Picking the next issue

1. The current wave is the open milestone with the lowest number that still has open issues.
2. Take the open issue of that milestone with the lowest `priority:` label; break ties by issue number.
3. Skip an issue when any issue under its "Depends on" heading is still open, or when it carries
   `status: blocked`. An issue with `status: needs maintainer` may be started, but read the task that asks
   for the maintainer and stop at that point.
4. If nothing in the current wave can be started, say so and stop. Do not start the next wave.

```sh
tools/next_issue.py            # prints the issue to work on, or why there is none
gh issue view <number>         # read it in full before starting
```

Work on one issue at a time. Do not bundle two issues in one branch.

## Branch and commits

- Branch from an up-to-date local `main`: `issue/<number>-<short-slug>`, for example `issue/42-cache-simulator`.
- History stays linear: no merge commits. Rebase on `main` when needed.
- [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/), in English:
  `type(scope): subject`, with the subject in the imperative, lower case, no final period, up to 72 characters.
  - `type`: `feat`, `fix`, `docs`, `test`, `refactor`, `perf`, `build`, `style` or `chore`.
  - `scope`: the folder of the area or of the work, for example `feat(compilers): add the SLR table builder`.
- Split a large issue into commits by step; each commit builds and passes its tests.
- End every commit body with `Refs: #<number>`; the last commit of the issue ends with `Closes #<number>`.
- No attribution lines (`Co-authored-by`, `Generated with`, `Signed-off-by`).
- Author and committer are the identity configured in this repository. Do not change `user.name` or
  `user.email`.

## Running and testing

Everything runs in containers, with Docker or Podman, through one command at the root:

```sh
./run <folder> build      # build the work
./run <folder> test       # build and run its tests
./run <folder> run        # run the program
./run <folder> demo       # play a scripted session, without input
./run <folder> shell      # open a shell in the image of the work
./run --list              # every work and its toolchain
./run --all test          # test everything
./run --changed test      # test only the works that the changes affect
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `docs/running.md` covers the setup.

- A work declares its toolchain and commands in `work.toml`. A new work needs one. `uses` lists what its build or
  tests read outside its folder.
- One minimal image per toolchain lives in `containers/`. Reuse an image; add a package to an image only
  when a work needs it, and say so in the commit.
- Services (PostgreSQL with TimescaleDB, Neo4j, an MQTT broker, a web server) come from `compose.yaml`
  profiles. Credentials in the compose file are local and throwaway; never put real ones anywhere.
- Datasets are never committed: add an entry to `datasets.toml` and fetch with `tools/fetch_dataset.py`,
  which checks the checksum. Check and record the licence first.
- If no container engine is available on the machine, say so and stop before the test step. A native run
  does not replace the container run; report it as what it is.

## Choosing the language

Keep what was good in existing work and improve it in new commits; do not rewrite existing code in another
language. For new work, use the language that fits the problem (C, C++, Go, Rust, Python, TypeScript,
Haskell and others are all available). When an issue leaves the choice open, pick one, give the reason in
one sentence in the README, and keep neighbouring works consistent with each other.

## Standardising existing code

Some issues bring the coursework to the conventions of `docs/conventions.md`: English file names,
identifiers, comments and messages, the formatter and warning settings of each language, and tests. This
work preserves behaviour, and the order of the steps is part of the task:

1. **Build and run first.** Make every program of the issue build and run in the container as it is.
   List what does not.
2. **Characterisation tests before any change.** For each program, save inputs and the output it produces
   today as expected files, and commit them alone.
3. **Renames alone.** Rename files with `git mv` in a commit that changes nothing else.
4. **Translation.** Translate identifiers, comments and the messages a program prints. Update the expected
   files that contain those messages in the same commit.
5. **Style.** Apply the formatter and the compiler or linter settings in a commit of its own.
6. **Defects.** Fix what you find one commit at a time, each with a test that fails before the fix.

After the last commit the characterisation tests must pass: apart from translated messages, every program
prints what it printed before.

What stays as it is:

- the logic and the structure of each solution: do not replace an algorithm or rewrite a program from scratch;
- sample data, names and jokes in the data (translate the code around them, not them);
- problem numbers in the file names of judge solutions, and the copy of web pages;
- a routine that came with an assignment, which stays marked as such.

What does not belong in these issues: new features, faster algorithms, new interfaces. They have their own
issues. And never touch the commits before the tag `coursework-complete`: that tag keeps the coursework as
it was written.

## Quality bar

- Go past the minimum where it makes the work better: a careful terminal or graphical interface, extra
  features, benchmarks, visualisations. These go under "Beyond the assignment" in the README.
- Make the areas talk to each other. When an issue names a connection (for example lexer, compiler, RISC-V,
  cache simulator), build the piece so that the next one can use it, and link both READMEs.
- Tests are part of the work: unit tests for the core, a property or comparison test where a reference
  implementation exists, and one end-to-end run.

## House style

How a work of this repository feels when someone runs it:

- **Terminal programs are pleasant to use.** A clear menu or help text, aligned tables, colours that
  help reading and can be turned off (`--no-color` and the `NO_COLOR` variable), and errors that say what
  to do next. A full-screen terminal interface is welcome where it makes the work easier to follow.
- **A demonstration that runs by itself.** A work with an interface has `./run <folder> demo`: a scripted
  session that plays from start to finish without input and says what each step shows. Because it needs no
  input and fails when a step fails, it also works as a test.
- **Sample data with humour, never real.** Invented names, places and products in the spirit of the data
  already in the repository. No data of real people or companies.
- **Tests that explain themselves.** Each end-to-end test states in one sentence what it demonstrates.
- **Limits said plainly.** The "Limitations" section of a README is always filled in.

These apply to new work and to the issues that improve existing work. The issues that standardise
existing code do not add interfaces or demonstrations.

## Documentation

For every work:

1. `README.md` (English) and `README.pt-BR.md` (Portuguese) from `templates/work/`, with the same content.
2. A row in the README of its area, in both languages.
3. The concept note of the area (`<area>/notes/`), from `templates/concept-note.md`: add or extend the
   topics the work uses. A note has to teach: explain the algorithm, show a worked example, write formulas
   in LaTeX and diagrams in Mermaid.
4. References in `docs/references/<area>.md`, in the format of `templates/references.md`. Prefer the
   bibliography of the course syllabus. Each entry needs an ISBN or a DOI that you checked.
5. Run every command you document.

## Checks before every commit

```sh
tools/install-hooks                      # once per clone: Git then runs both checks on every commit
tools/check_content.py --staged          # content that must not be published
git commit ...
tools/check_commits.py --since-originals # identity, dates, message format, linear history
```

- The scripts run with `uv run tools/<script>.py`, or with Python 3.11 or newer.
- The built-in rules cover personal data, secrets and binaries. `tools/check_content.toml` lists the
  findings already reviewed for this repository. Rules specific to a machine or a person go in
  `checks.local.toml` at the root, which Git ignores; the check reads it, and its `include = [...]` may name
  other rules files. When `AGENTS.local.md` names a rules file, make sure `checks.local.toml` includes it.
- A finding marked BLOCK must be fixed before the commit. A finding marked REVIEW is yours to judge:
  fix it, or list it in the hand-off note with the reason it is fine.
- Never silence a check by editing its rules. If a rule is wrong, say so in the hand-off note.
- Before handing off, also run `tools/check_content.py --history` once.

## Stopping for review

When the issue is done and committed locally, stop and write a hand-off note in the conversation:

1. the issue number and title, the branch and the commits (hash and subject);
2. how to check it: the exact commands, and what the maintainer should see;
3. what was not done or not verified, and why;
4. REVIEW findings from the checks, references that could not be verified, decisions you took;
5. questions for the maintainer.

Then wait. Do not start another issue until the maintainer answers. If the maintainer approves and asks
for it explicitly, fast-forward `main` to the branch; pushing is a separate step that needs its own yes.
