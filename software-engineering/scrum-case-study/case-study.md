**English** · [Português](case-study.pt-BR.md)

# Case study: a web application built with Scrum

In 2019, a team planned and built a web application in two Scrum sprints. This text follows the project from the product
vision to the presentation in December, shows the numbers it recorded, and what they teach. The terms of Scrum are in the
[concept note](../notes/scrum.md), and the numbers are in [project.toml](project.toml).

When the records of the project do not say something, the text says so. It also says what is an interpretation made here,
and not a record of the project.

## The product vision

The product was called **Vim**: a web application to create events and to confirm who came, by the QR Code of each
participant. It is not the text editor of the same name.

| For whom | What the application offers |
|---|---|
| Organisers | create an event, manage it and know who came |
| Participants | sign up, show the QR Code at the door and see the events they attended |

The first idea had four parts: registration with login, events, attendance by link or by QR Code, and certificates.

## The roles

The Scrum of 2019 had three roles. The records do not say who held each one.

| Role | What it does in Scrum | What the project shows |
|---|---|---|
| Product Owner | orders the backlog so that the product is worth more | a backlog with stories and priorities |
| Scrum Master | helps everyone understand and use Scrum | a planning session, a review and a retrospective in sprint 1 |
| Development Team | builds the increment and makes the estimates | tasks estimated together, and members testing the tasks of others |

## The product backlog

The backlog had ten user stories. The codes from S01 to S10 belong to this text, so that each story can be cited. Stories
S03 and S08 had high priority; the priority of the others is not in the data of this study.

| Code | Story | Has BDD scenarios |
|---|---|---|
| S01 | Register an account | yes |
| S02 | Log in | yes |
| S03 | Create an event | yes |
| S04 | See one's own events | no |
| S05 | Sign up for an event | no |
| S06 | Close an event | no |
| S07 | Change the date and time of an event | no |
| S08 | Confirm attendance by QR Code | no |
| S09 | See the events one attended | no |
| S10 | Follow the state of those events | no |

The first three stories had BDD scenarios: examples of use written as a context, an action and a result, which say when the
story is done. The scenario below shows the form. It was invented for this text, with story S08, and is not the team's:

```gherkin
Feature: confirm attendance by QR Code

  Scenario: a participant who signed up arrives at the event
    Given the "1st Meeting of Fern Owners" is open
    And Jacira Folhagem signed up for it
    When the organisers read the QR Code of Jacira
    Then the attendance of Jacira at the meeting is confirmed
```

## The change of technology

The list of technologies changed during the project:

| Part | First list | List that stayed |
|---|---|---|
| Database | MongoDB | MariaDB |
| Server | Node.js and Express | Node.js and Express |
| Pages | Pug | Vue.js |
| Style | Bootstrap | Bootstrap |

The tasks of the sprints speak of SQL and Vue, so the change reached the work. The records give neither the day nor the
reason for it.

The interpretation made here is that the change also altered the plan. With a relational database, the tables and the keys
are decided early, and the ER diagram became a task of sprint 1. With Pug, the server builds the finished page; with Vue.js,
the screen runs in the browser and asks the routes of the server for the data. A screen now depends on a route, and that
dependency has to show in the planning. It comes back below, in the list of what the team would change.

## The calendar

| Stage | When, in 2019 | What the records show |
|---|---|---|
| Vision and sprint 0 | August | the product vision and sprint 0 |
| Sprint 1 | September | data model, registration and login, among other tasks |
| Review and retrospective of sprint 1 | early October | the review of the product and the retrospective of the process |
| Sprint 2 | November | events, profile and attendance, among other tasks |
| Presentation of the product | December | the application in use, on a computer and on a phone |

The written goal of each sprint and its exact length are not in the data of this study.

## The planning of the sprints

1. The chosen stories were split into tasks.
2. The team estimated each task in minutes, with planning poker: everyone shows an estimate at the same time, and those who
   are far from the others explain theirs.
3. The time for tests was part of the estimate, and not only the time for development.
4. The tasks went to a board on GitHub, and the code of each one to a branch or a fork, with a review before it was accepted.
5. The time spent was written down in three parts: development, tests and rework.

## Sprint 1 in numbers

### Estimate against actual time

Five tasks of sprint 1, in minutes. They are examples, and not the whole sprint.

| Task | Estimated | Total spent | Difference | Total over estimated |
|---|---|---|---|---|
| ER diagram | 100 | 188 | +88 | 188% |
| event model | 90 | 280 | +190 | 311% |
| registration routes | 150 | 79 | −71 | 53% |
| login routes | 150 | 69 | −81 | 46% |
| login screen | 90 | 190 | +100 | 211% |
| **Sum** | **580** | **806** | **+226** | **139%** |

The bars are the total spent over the estimate, and the line is an exact estimate, at 100%:

```mermaid
xychart-beta
    title "Total spent over the estimate, in %"
    x-axis ["ER diagram", "event model", "registration routes", "login routes", "login screen"]
    y-axis "%" 0 --> 350
    bar [188, 311, 53, 46, 211]
    line [100, 100, 100, 100, 100]
```

- **None came close.** Three tasks took about twice the estimate or more, and two took about half of it.
- **The sum hides errors.** The five together went 226 minutes over the estimate. When the time left by some does not cover
  the others, the error is 530 minutes: more than twice as much.
- **The error depends on the kind of task.** The data model and the screen were underestimated; the routes, which are two
  similar tasks, were overestimated. One correction factor for everything would make the routes worse.
- **Five tasks are few.** If the chart of the next section is in hours, the 580 minutes are about 20% of the sprint. The
  table shows the kind of error, and not its size over the whole sprint.

### The chart that stood still

A burndown shows how much work remains at each reading. The values were read from a photograph. The chart names no unit; the
size of the numbers suggests hours.

| Reading | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Ideal | 47.5 | 36 | 24 | 12 | 0 |
| Actual | 47.5 | 46.5 | 44.5 | 30 | not recorded |

The lower line is the ideal one, and the upper line is the actual one, in the four readings that both have:

```mermaid
xychart-beta
    title "Burndown of sprint 1: work that remains"
    x-axis "reading" ["1", "2", "3", "4"]
    y-axis "probably hours" 0 --> 50
    line [47.5, 36, 24, 12]
    line [47.5, 46.5, 44.5, 30]
```

Between the first and the third reading, the work that remains falls by 3, from 47.5 to 44.5. From the third to the fourth it
falls by 14.5 at once: 83% of the whole recorded fall. At the fourth reading 30 still remain, and the ideal line is at 12.

The team concluded that the fall at the end was not a gain in speed. The tasks were waiting in code review and were tested
all together. The chart only goes down when a task is finished, and a task that waits for review is not finished yet. So the
same drawing misleads twice: in the middle of the sprint it looks as if nobody works, and at the end it looks as if everyone
sped up.

## Sprint 2

The known tasks of sprint 2 are about events, profile and attendance. The photograph of its burndown shows only a part, and
the values are approximate: it starts at 36, and the second point has two values, about 32 and about 15. The records do not
say which of them is the ideal one, and the last point does not appear. With so little, this text neither draws the chart
nor concludes anything from it.

In sprint 2, the generation of certificates appears crossed out of the story it belonged to. It was part of the first idea of
the product, and it is not in what was presented.

### The part of the author of this repository

The board of sprint 2 has these tasks with the author of this repository. The story beside each one is the closest, in the
interpretation made here.

| Task | Story |
|---|---|
| Prototype of the profile screen | |
| Routes and controllers of events | S03 |
| Query of the events of a user | S04 |
| Routes to edit an event | S07 |
| Route that receives an event and a user and confirms the attendance | S08 |
| Login record | |
| Testing the tasks of other members | |

The data of this study do not have the division of the tasks of sprint 1.

## The product presented

In the records, five parts of the product appear without an asterisk:

- registration and login;
- QR Code of the user;
- creation and management of events;
- page of the event;
- use on a computer and on a phone.

Two appear with an asterisk:

- confirmation of attendance by QR Code;
- sign-up for events.

The asterisk has no legend, and this text does not guess what it means.

## The retrospective

| It worked | The team would change |
|---|---|
| estimating with planning poker | smaller stories and tasks |
| working with branches and forks on GitHub | dependencies between the screens and the server visible in the plan |
| counting the time for tests in the estimate | metrics with the estimation errors of the previous sprints |
| following the tasks on a board on GitHub | an automated board |
| | everyone at the same level of knowledge before the sprint |

## What the process teaches

This part is an interpretation made here of the numbers above.

1. **In smaller tasks, the error shows earlier.** The event model was estimated at 90 minutes and took 280. Split into parts,
   the delay would already show in the first of them, and not at the end.
2. **The previous error is data for the next estimate.** With the table of sprint 1 at hand, whoever plans sprint 2 sees that
   the model and the screen went over the estimate, and that the routes took less. It is the metric that the retrospective
   asks for.
3. **Written code is not a finished task.** The review queue does not appear in the burndown. Limiting how many tasks wait,
   and reviewing one before starting another, makes the chart go down little by little and tell the truth.
4. **A change of technology changes the dependencies.** If the screen needs the route, the order of the two is part of the
   plan.
5. **The asterisk needs a legend.** A definition of done, agreed before the sprint, says in what state each story is, also to
   someone who reads it years later.
