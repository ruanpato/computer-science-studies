**English** · [Português](README.pt-BR.md)

# Case study of a project run with Scrum

The story of a web application that a team built in 2019 with Scrum: vision, roles, backlog, sprints, review and
retrospective. It shows, with the numbers of the project, how an estimate goes wrong and why a burndown chart can stand still
and fall at once.

| | |
|---|---|
| Area | [Software engineering and project management](../README.md) |
| Language and tools | Markdown and Mermaid; Python, with the standard library alone, to check the numbers |
| Runs in | `python` |

**The text is in [case-study.md](case-study.md).**

## What it asks

To tell how a team project followed Scrum, in the neutral language of an account:

- the product vision, the roles and the backlog;
- the planning of the sprints, what each one brought, the review and the retrospective;
- the part of the author of this repository;
- a summary of the concepts of Scrum that the project uses.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run software-engineering/scrum-case-study test     # check the texts against the data
./run software-engineering/scrum-case-study run      # show the sums of the estimates and of the burndown
./run software-engineering/scrum-case-study shell    # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

Inside `software-engineering/scrum-case-study`:

| System | Requirements | Build and run |
|---|---|---|
| Linux | Python 3.11 or newer | `python3 figures.py` and `python3 -m unittest discover tests` |
| macOS | Python 3.11 or newer | `python3 figures.py` and `python3 -m unittest discover tests` |
| Windows | Python 3.11 or newer | `py figures.py` and `py -m unittest discover tests` |

The `test` in the container also checks the format of the code with ruff.

### Example

```text
$ ./run software-engineering/scrum-case-study run
Five tasks of sprint 1, in minutes

task                 estimated  total  error  ratio
ER diagram                 100    188    +88   1.88
event model                 90    280   +190   3.11
registration routes        150     79    -71   0.53
login routes               150     69    -81   0.46
login screen                90    190   +100   2.11
sum                        580    806   +226   1.39

Error when tasks make up for one another: 226. When they do not: 530.

Burndown of sprint 1 (unit not written on the chart, probably hours)

reading   ideal  actual  fall
1          47.5    47.5
2            36    46.5     1
3            24    44.5     2
4            12      30  14.5
5             0  not recorded

The last fall is 83% of all the work burned in the readings.
```

## Concepts

- **Scrum.** The work moves in short cycles, the sprints. Each one starts with a planning session and ends with a review of
  the product and a retrospective of the process.
- **Estimates.** The total spent over the estimate says how far off the estimate was. In the sum, a task that took less
  covers one that took more, so the error is read task by task.
- **Burndown.** The chart of the work that remains. It only goes down when a task is finished, so it does not see the queue of
  tasks that wait for review.

The full explanation is in [Scrum, estimates and burndown](../notes/scrum.md).

## Tests

The tests, in `tests/`, read [project.toml](project.toml) and check in both languages:

- the sums, the differences and the ratios of the estimates, in the table, in the text and in the chart;
- the readings of the burndown, in the table, in the text and in the chart;
- the codes, the titles and the priorities of the stories, and that every code cited exists;
- the example of the concept note, with its review queue;
- that the English and the Portuguese versions have the same sections, with the same numbers in each one;
- the output of `run` that this README shows.

A failure names the language and the passage that is missing.

```sh
./run software-engineering/scrum-case-study test
```

## Limitations

- The code of the application is not in this repository.
- The estimates are of five tasks of sprint 1, and not of the whole sprint.
- The readings of the burndown come from photographs. The one of sprint 1 names no unit, and the one of sprint 2 shows only a
  part, with approximate values.
- It is not known who held each role, the goal and the exact length of each sprint, the reason for the change of technology,
  the priority of eight of the ten stories, or what the asterisk on two parts of the product presented means.
- The tests check the texts against the data, and not the data against the project.

## Beyond the assignment

- The charts of the burndown and of the estimates, drawn with the numbers of the project: see
  [sprint 1 in numbers](case-study.md#sprint-1-in-numbers).
- The check of the figures of the texts: `./run software-engineering/scrum-case-study test`.
- The review queue seen as the line at a bank, with Little's law: see
  [the concept note](../notes/scrum.md#the-queue-that-the-burndown-does-not-see).

## Credits

Team project, in alphabetical order:

- Guilherme Ferreira Sabino da Silva
- Henrique Alberto de Andrade
- Othon Paiva Arêas Costa
- Ruan Pato

## References

- SCHWABER, K.; SUTHERLAND, J. The Scrum Guide. November 2017 and November 2020.
- COHN, M. Desenvolvimento de software com Scrum: aplicando métodos ágeis com sucesso. Bookman, 2011.

See the [software engineering references](../../docs/references/software-engineering.md).
