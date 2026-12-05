**English** · [Português](scrum.pt-BR.md)

# Scrum, estimates and burndown

Scrum organises the work of a team in short cycles, so that it sees early what went wrong and changes the plan. This note
explains its pieces, two practices that usually come along, group estimates and the burndown chart, and what that chart does
not show.

**Before reading:** nothing beyond arithmetic. The last part uses Little's law, which the note on
[queues](../../probability-and-statistics/notes/queueing.md) explains at length.
**In this repository:** the [case study of a project run with Scrum](../scrum-case-study/README.md), where the numbers of the
estimates come from.

## Which Scrum

Scrum is defined by a short document, the Scrum Guide, which has editions. This note follows the one of **November 2020**, the
current one on the official site in December 2026. The project of the case study is from 2019, when the one of **November
2017** was in force, so its account uses the names of that edition.

| Subject | Guide of 2017 | Guide of 2020 |
|---|---|---|
| Who builds | the Development Team, a team inside the team | Developers, inside one single team |
| Product Owner, Scrum Master and those who build | roles | accountabilities |
| The team is | self-organizing: it chooses who does the work and how | self-managing: it also chooses what to work on |
| Product Goal | does not exist | the commitment of the Product Backlog |
| Sprint Goal and Definition of Done | exist, without a place of their own | the commitments of the Sprint Backlog and of the Increment |
| The planning answers | what and how | why, what and how |

User stories, planning poker, task boards, code review and "sprint 0" are in neither edition. They are practices that teams add
to Scrum. Both mention the burndown as one of the ways to forecast progress, without requiring it.

## The pieces of Scrum

### How it works

Scrum starts from one idea: in complex work, only what has already happened is a base for decisions. So the team shows the
work, looks at it from time to time and changes what is needed. These are the three pillars: transparency, inspection and
adaptation.

```mermaid
flowchart LR
    PB[Product Backlog] --> SP[Planning]
    SP --> SB[Sprint Backlog]
    SB --> W[Work, with the Daily Scrum]
    W --> I[Increment that is done]
    I --> R[Review: the product]
    R --> RT[Retrospective: the process]
    R -->|new ideas and a new order| PB
    RT -->|improvements| SP
```

- **Three accountabilities.** The **Product Owner** answers for the value of the product and for the order of the backlog. The
  **Scrum Master** takes care that Scrum is understood and works. The **Developers** build the increment and make the estimates.
- **Five events.** The **Sprint** lasts a month or less and contains the others. The **Planning** chooses the goal, the items
  and the plan. The **Daily Scrum**, of 15 minutes, adjusts the plan of the day. The **Review** looks at the product with those
  who care about it. The **Retrospective** looks at the way of working.
- **Three artifacts, each with a commitment.** The **Product Backlog** has the Product Goal; the **Sprint Backlog**, the Sprint
  Goal; the **Increment**, the Definition of Done.

The review and the retrospective are easy to mix up. The first asks "what does this product still need?", and the second, "what
do we change in our way of working?".

### The Definition of Done

It is an agreed list of what every item has to meet, for example: code reviewed, tests passing, screen checked on a phone. What
does not meet the whole list is not part of the increment and goes back to the backlog. Without it, "almost there" becomes a
state of the task, and each person understands something different.

### Stories and scenarios

A user story says, in one sentence, what someone wants to do with the product. The scenarios in the BDD style say when it is
done, with examples of three parts: the context (**given**), the action (**when**) and the result (**then**). The
[backlog of the case study](../scrum-case-study/case-study.md#the-product-backlog) has a written example.

## Estimating in a group

### How it works

In planning poker, each person who will build has cards with values.

1. Someone reads the task, and the group clears up the doubts.
2. Each one chooses a card without showing it.
3. Everyone shows at the same time, so that nobody copies the first number said.
4. Those who gave the lowest and the highest value explain why.
5. The group repeats until the values are close.

Step 4 is the one that helps most. A very high card often comes from someone who saw a problem that the others did not.

### Measuring the error

For task $i$, with estimate $e_i$ and time spent $t_i$, there are two sums. The signed error lets one task make up for another,
and the absolute error does not:

```math
E = \sum_i (t_i - e_i), \qquad A = \sum_i \lvert t_i - e_i \rvert .
```

### Worked example

The five tasks of the case study, in minutes:

| Task | $e_i$ | $t_i$ | $t_i - e_i$ | $t_i / e_i$ |
|---|---|---|---|---|
| ER diagram | 100 | 188 | +88 | 1.88 |
| event model | 90 | 280 | +190 | 3.11 |
| registration routes | 150 | 79 | −71 | 0.53 |
| login routes | 150 | 69 | −81 | 0.46 |
| login screen | 90 | 190 | +100 | 2.11 |
| **Sum** | **580** | **806** | **+226** | **1.39** |

The signed error is $E = 226$, and the absolute one is $A = 530$. Multiplying every new estimate by 1.39 would get a sum like
this one right, and would give the routes 208.5 minutes instead of 150, when they took 79 and 69. One factor per kind of task
errs less, and needs more than five tasks before it deserves trust.

## The burndown

### How it works

The chart shows the work that remains on the vertical axis and the time on the horizontal one. The ideal line goes straight
down to zero. The actual one goes down when a task is **done**, by the Definition of Done. Above the ideal line, more remains
than the plan expected.

### The queue that the burndown does not see

A task whose code is written, waiting for review, still counts in full. The example below is invented: six tasks of 4 hours,
and one has its code finished at the end of each day. In the first team, the review happens on the same day. In the second, the
six are reviewed together at the end of day 6.

| End of day | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| Remains, with a review every day | 24 | 20 | 16 | 12 | 8 | 4 | 0 |
| Remains, with the review at the end | 24 | 24 | 24 | 24 | 24 | 24 | 0 |
| Wait for review, in the second team | 0 | 1 | 2 | 3 | 4 | 5 | 0 |

```mermaid
xychart-beta
    title "The same work, with the review at two paces"
    x-axis "end of day" ["0", "1", "2", "3", "4", "5", "6"]
    y-axis "hours that remain" 0 --> 24
    line [24, 20, 16, 12, 8, 4, 0]
    line [24, 24, 24, 24, 24, 24, 0]
```

Both teams wrote the same code at the same pace. The line of the second stands still for five days and falls at once, and the
fall is not speed: it is the queue emptying. The case study has the same drawing, with the
[numbers of a project](../scrum-case-study/case-study.md#the-chart-that-stood-still).

The tasks that wait for review are a line like the one at a bank, and Little's law holds for it: the mean length of the queue is
the arrival rate times the mean wait, $L = \lambda W$. Here $\lambda = 1$ task arrives per day. The waits are of 5, 4, 3, 2, 1
and 0 days, with mean $W = 15 / 6 = 2.5$ days. Averaged over the six days, the queue has $L = 2.5$ tasks.

That is where the advice to limit the work in progress comes from. At a fixed pace, a shorter queue is a shorter wait, and a
defect found in the review reaches someone who still remembers the code.

### In the code

[figures.py](../scrum-case-study/figures.py) computes the estimates and the burndown from the data of the project, and its tests
check the numbers of this note.

## Common mistakes

- **Counting as done the task that only lacks the review.** The burndown goes down nicely, and the work comes back at the end.
- **Reading the burndown without looking at the board.** A line that stands still can be a blocked team or a review queue. The
  number of tasks in each column tells the two apart.
- **Looking only at the sum of the estimates.** It can be right with every task wrong.
- **Using the estimate to put pressure on people.** The cards become promises, grow, and stop informing.
- **Letting the review become only a presentation.** What is useful in it is the change in the backlog.

## Check yourself

1. What does the review look at, and what does the retrospective look at?
2. Which of the two guides has the Product Goal, and which one was in force in 2019?
3. In the example of the six tasks, the review now happens at the end of days 3 and 6. Draw the burndown and compute the mean
   wait. (It falls from 2.5 days to 1.)
4. With `./run software-engineering/scrum-case-study run`, find the task with the largest absolute error and the one with the
   largest ratio. Are they the same?

## References

- SCHWABER, K.; SUTHERLAND, J. The Scrum Guide. November 2020. The definition of Scrum. The official site also keeps the edition
  of November 2017 and a page with what changed between the two.
- COHN, M. Desenvolvimento de software com Scrum: aplicando métodos ágeis com sucesso. Bookman, 2011. How a team starts to use
  Scrum.
- COHN, M. Agile Estimating and Planning. Prentice Hall, 2006. Group estimates and planning.
- LITTLE, J. D. C. A proof for the queuing formula: $L = \lambda W$. Operations Research, 9(3), 383–387, 1961. The law used on
  the review queue.

The records that were checked are in the [software engineering references](../../docs/references/software-engineering.md), and
the one of Little's article is in the [operating systems ones](../../docs/references/operating-systems.md).
