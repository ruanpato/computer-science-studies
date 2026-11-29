# {{Area}}: references

<!--
Template for `docs/references/<area>.md`. One file per area, in English; titles stay in the language of the
edition that was checked.

Rules:
- Only real references that were checked. Never write an entry from memory.
- A book needs an ISBN-13; a paper needs a DOI; a standard or a manual needs its official URL and version.
- "Checked" says when and where the entry was confirmed (publisher page, library catalogue, doi.org).
- Prefer the bibliography of the course syllabus; add other sources when a work needs them.
- An entry that could not be checked goes under "Not verified yet" and is not cited anywhere else.
- Link the list from the README of the area, in both languages. `tools/check_references.py` checks the list.
Delete these comments.
-->

## Books

| Key | Reference | ISBN-13 | Checked | Used for |
|---|---|---|---|---|
| `{{key}}` | {{SURNAME, Name. Title: subtitle. Edition. City: Publisher, year.}} | {{978-…}} | {{YYYY-MM-DD, where}} | {{topics and links to the works}} |

## Papers

| Key | Reference | DOI | Checked | Used for |
|---|---|---|---|---|
| `{{key}}` | {{SURNAME, Name. Title. Journal or conference, volume(issue), pages, year.}} | {{10.…/…}} | {{YYYY-MM-DD, doi.org}} | {{topics and links}} |

## Standards, manuals and documentation

| Key | Reference | URL and version | Checked | Used for |
|---|---|---|---|---|
| `{{key}}` | {{Organisation. Title.}} | {{URL, version or date}} | {{YYYY-MM-DD}} | {{topics and links}} |

## Datasets

Datasets are listed in [`docs/datasets.md`]({{relative link}}), with licence and checksum.

## Not verified yet

<!-- Entries from the syllabus bibliography that still need an ISBN or DOI. Do not cite them elsewhere. -->

- {{entry as written in the syllabus}}
