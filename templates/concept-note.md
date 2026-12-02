**English** · [Português]({{same file name}}.pt-BR.md)

<!--
Template for a concept note. One note per topic of an area, in `<area>/notes/<topic>.md`, with a
`<topic>.pt-BR.md` twin that says the same thing.

A note has to teach: someone who reads it and the work it points to should be able to learn the topic,
or to remember it. Explain before you name things, show one worked example per idea, and write every
formula and diagram in text (LaTeX and Mermaid), so that they render on GitHub and can be reviewed in a diff.
Delete these comments.
-->

# {{Topic}}

{{Two or three sentences: what this topic is and why it matters.}}

**Before reading:** {{what the reader should already know, with links to other notes}}.
**In this repository:** {{links to the works that use it}}.

## {{First idea}}

{{The idea in plain words, then the precise definition.}}

### How it works

{{The algorithm, step by step. Numbered steps or pseudocode.}}

```text
{{pseudocode}}
```

### Worked example

{{A small input followed through every step, with the intermediate states.}}

```mermaid
flowchart LR
    A[{{state}}] --> B[{{state}}]
```

### Cost

{{Time and space, and where they come from.}}

```math
{{T(n) = 2\,T(n/2) + \Theta(n)}}
```

### In the code

{{Where this appears in the work: file, function and the lines that matter, quoted briefly.}}

## {{Second idea}}

{{Same structure.}}

## Common mistakes

- {{A mistake people make, and how to notice it.}}

## Check yourself

1. {{A question whose answer the note gives.}}
2. {{A small exercise that can be tried against the code in this repository.}}

## References

<!-- Only verified entries (ISBN or DOI) from the references of the area. Say what each one is good for. -->

- {{Author. Title. Edition, publisher, year. Chapter or section.}} {{What to read it for.}}
