**English** · [Português](README.pt-BR.md)

<!--
Template for the README of one work. Replace every {{placeholder}} and delete these comments.
Keep the sections in this order. Leave out "Beyond the assignment" and "Credits" when they do not apply.
Rules: describe what the work asks in your own words (never copy an assignment text); say nothing about
grading, exams, terms or classes; name people only in "Credits", neutrally.
-->

# {{Title of the work}}

{{Two or three sentences: what this is, what it does and what a reader can learn from it.}}

| | |
|---|---|
| Area | [{{Area name}}]({{relative link to the area README}}) |
| Language and tools | {{for example: C99, Make}} |
| Runs in | `{{toolchain image, for example: c-cpp}}`{{, plus the services it needs, if any}} |

## What it asks

<!-- For coursework: what the assignment asks, in this README's own words. For a study: the question it answers. -->

{{A short description of the problem, followed by the requirements as a list.}}

- {{requirement}}
- {{requirement}}

## How to run

### In a container

From the root of the repository (see the [running guide]({{relative link to docs/running.md}}) for the first-time setup):

```sh
./run {{path/to/work}} test     # build and run the tests
./run {{path/to/work}} run      # run the program
./run {{path/to/work}} demo     # play a scripted session, without input
./run {{path/to/work}} shell    # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

| System | Requirements | Build and run |
|---|---|---|
| Linux | {{packages}} | `{{command}}` |
| macOS | {{packages}} | `{{command}}` |
| Windows | {{packages}} | `{{command}}` |

### Example

```text
{{A short, real session: the command and what it prints.}}
```

## Concepts

{{A summary of the ideas this work uses: each algorithm or structure in two or three sentences, with its
complexity where that matters. Use LaTeX for formulas and Mermaid for diagrams.}}

The full explanation is in [{{title of the concept note}}]({{relative link to the note}}).

## Tests

{{What the tests cover, how they are organised and how to read a failure.}}

```sh
./run {{path/to/work}} test
```

## Limitations

- {{What it does not do, known bugs, inputs it does not handle.}}

## Beyond the assignment

<!-- Only when the work goes past what was asked. One item per addition: what it is and how to try it. -->

- {{addition}}: {{how to try it}}

## Credits

<!-- Only for group work. A neutral list of the people who took part; no comment on who did what. -->

- {{Name}}

## References

<!-- Only entries that were verified (ISBN or DOI) and are listed in the references of the area. -->

- {{Author. Title. Edition, publisher, year.}} See [{{area}} references]({{relative link to docs/references/<area>.md}}).
