**English** · [Português](game-loops.pt-BR.md)

# Game loops

A program that reads a number and prints another runs from top to bottom and ends. A game does not wait for anybody:
things move while the player thinks. What makes that possible is a loop that, many times per second, asks which keys
were pressed, takes the world one step ahead and draws it. This note takes that loop apart, with the
[LunchTime](../programming-fundamentals/lunchtime/README.md) game as the example.

**Before reading:** [functions and records](functions-and-records.md).
**In this repository:** [LunchTime](../programming-fundamentals/lunchtime/README.md), a game for the terminal. The
[software rasteriser](../../computer-graphics/software-rasteriser/README.md) is about the other half of most games:
how to draw.

## A match is a record

In a language of blocks, each character has its own scripts, and the system runs all of them at the same time. In C
there is one line of execution. The way out is to put everything that can change in a record, and to write a function
that receives the record and leaves it as it will be one moment later.

### How it works

```text
step(match):
    move the player
    move what is flying
    for each character: one step of what it does
    if somebody lost all the life: the match is over
```

Whatever a script would remember by being halfway through a block becomes a field. A script that waits for a second
"is" in the waiting block; here the thrower has a counter, `rest`, that loses one in each step.

### Worked example

One student, who rests for 30 steps and whose ball flies for 45:

| Step | `rest` | Ball |
|---|---|---|
| 0 | 30 | none |
| 29 | 1 | none |
| 30 | 0 | leaves the hand, with the place of the player written down as the target |
| 31 | 0 | 1 of 45 of the way |
| 75 | 30 | reaches the target and disappears; the rest begins again |
| 105 | 0 | leaves the hand |

The same student throws every $30 + 45 = 75$ steps.

### What it gives

- **The order is known.** With scripts that run together, who moves first is up to the system. In a function it is
  the order of the lines, and it answers questions such as who wins when both fall in the same step.
- **A copy is cheap.** The record can be copied, saved and compared. A player made of code can try a command on a
  copy and see what happens.
- **There is no screen in it.** A test can play a thousand matches without drawing any.

### In the code

`struct game` and `step_game()`, in `rules.h` and `rules.c`.

## The fixed step

How much does a ball move each time the loop goes round? If it moves 8 units per round, the game runs twice as fast on
a machine that is twice as fast. There are two ways out: to measure how long each round took and move in proportion,
or to let the world advance only in steps of one size, and give as many steps as the time asks for. The second one has
the property that matters most here: the same keys in the same steps always give the same match.

### How it works

Let $r$ be the steps per second, $t$ the time since the start in seconds and $s$ the steps given so far. In each round
the loop gives

$$n = \lfloor r t \rfloor - s$$

steps, draws once, and sleeps until the moment $(s + 1) / r$ of the next step, or until a key arrives.

```text
start = now
s = 0
while the player does not leave:
    read the keys that are waiting
    n = floor(r * (now - start)) - s
    s = s + n
    give min(n, 5) steps
    draw
    sleep until start + (s + 1) / r, or until a key
```

### Worked example

With $r = 30$, a step every 33.3 ms, and a loop that the machine disturbs:

| Time | $\lfloor rt \rfloor$ | $s$ before | Steps in this round |
|---|---|---|---|
| 20 ms | 0 | 0 | 0 |
| 40 ms | 1 | 0 | 1 |
| 100 ms | 3 | 1 | 2 |
| 110 ms | 3 | 3 | 0 |
| 5100 ms | 153 | 3 | 150, of which 5 are given |

In the last line the program was suspended for five seconds. To give the 150 steps would show the player a defeat that
nobody played, so the loop gives a few and forgets the others. The limit also protects from a spiral: if a step takes
longer than its own time, the debt grows in each round, and paying it makes the next one larger.

### In the code

`due_steps()` and `time_to_next_step()`, in `frame_clock.c`, receive the time as a number, so the tests can say that
five seconds went by without waiting for them. The loop is `play()`, in `terminal.c`.

## A keyboard without the release

A window system tells a program when a key goes down and when it goes up. A terminal sends characters: one when the
key is pressed and, if it is held, others after a pause, at a rhythm that belongs to the system of each person. There is
no character for the release, and holding a second key stops the repetition of the first.

Three ways to walk with that:

| Way | What the player feels |
|---|---|
| one step per character | the character starts, stops for the pause of the keyboard, and goes on |
| keep walking for some time after each character | it goes on after the release, and the time that hides the pause on one keyboard does not on another |
| keep walking until another key | one touch is enough; a key is needed to stop |

The third does not depend on the keyboard, and the test can write a match in a few keys.

Reading cannot block either: a `getchar()` would stop the world until a key came. The loop asks the system to wait for a
key *or* for the moment of the next step, whichever comes first, and then takes all the keys that are waiting.

### In the code

`read_keys()` and `wait_for_key()`, in `terminal.c`. `command_game()` keeps the direction in the record.

## The screens are states

The opening, the menu, the countdown, the match, the pause and the end are screens in which the same key means different
things. Instead of six loops, one inside the other, there is one field that says which state the program is in, and each
key or step may change it.

```mermaid
stateDiagram-v2
    [*] --> Opening
    Opening --> Choice: a key, or 12 seconds
    Choice --> Ready: Enter, 1, 2 or V
    Ready --> Playing: 3 seconds
    Playing --> Paused: P, or a window that is too small
    Paused --> Playing: a key
    Playing --> Over: somebody fell
    Over --> Choice: Enter
    Ready --> Choice: Q
    Playing --> Choice: Q
    Paused --> Choice: Q
    Opening --> [*]: Q
    Choice --> [*]: Q
    Over --> [*]: Q
```

The drawing answers questions that are hard to see in nested loops: from which screens the game can be left, and what
happens to the match when the window shrinks in the middle of it.

### In the code

`enum phase`, `press_key()` and `step_session()`, in `session.c`.

## Straight lines with whole numbers

A ball goes from $(x_0, y_0)$ to $(x_1, y_1)$ in $T$ steps. After $k$ of them it is at

$$x_k = x_0 + \frac{(x_1 - x_0) k}{T} \qquad y_k = y_0 + \frac{(y_1 - y_0) k}{T}$$

Computed in this way, from the origin, each division is rounded but the errors do not add up, and at $k = T$ the ball is
exactly on the target. Adding a rounded speed in each step would miss it.

### Worked example

From a student at $(120, 60)$ to a player at $(432, 180)$, in 45 steps, with the division of whole numbers of C:

| $k$ | $x_k$ | $y_k$ |
|---|---|---|
| 0 | 120 | 60 |
| 1 | $120 + 312 / 45 = 126$ | $60 + 120 / 45 = 62$ |
| 15 | $120 + 4680 / 45 = 224$ | $60 + 1800 / 45 = 100$ |
| 45 | 432 | 180 |

With a rounded speed of 6 and 2 units per step, the ball would end at $(390, 150)$.

### In the code

`launch()` and `fly()`, in `rules.c`.

## Did it touch?

Each figure is a rectangle, known by its centre, its width $w$ and its height $h$. Two rectangles touch when, on both
axes, the centres are closer than half of the sum of the sizes:

$$2 \lvert x_a - x_b \rvert < w_a + w_b \quad \text{and} \quad 2 \lvert y_a - y_b \rvert < h_a + h_b$$

### Worked example

The player is 24 units wide and a ball 8, so they touch in $x$ when the centres are less than 16 apart: with the player at
100, a ball at 115 touches and one at 116 does not.

### What goes through

The question is asked once per step, so something fast can be before the target in one step and after it in the next. It
does not go through while what it moves in a step, seen from the target, is at most the width in which they touch. The
fastest pair of LunchTime is a ball with 40 steps of flight that comes from the boss, which crosses at most 432 units
and so moves at most 11 per step, and a player who comes to meet it at 11 more: 22 units, in a band of $24 + 8 = 32$.

### Once each

A shot that stays on the target for some steps would hit in all of them. The hit has to change something that stops the
next one: here the shot disappears.

### In the code

`touches()`, `move_shot()` and `move_thrower()`, in `rules.c`.

## Common mistakes

- **Damage per frame.** The life falls by a different amount on each machine, or on each run. Look for a hit that does
  not end the thing that hit.
- **Time inside the rules.** A rule that reads the clock cannot be tested without waiting, and two runs are never the
  same. Let the rules count steps, and let one place turn time into steps.
- **Drawing inside the rules.** Then a test needs a screen. Draw from the record, after the step.
- **Catching up without a limit.** After the computer sleeps, the game plays minutes in an instant.
- **Leaving the terminal as the game needs it.** A program that ends in the middle leaves a terminal without cursor and
  without echo. The signal handler writes down that the signal came, and the loop leaves in the usual way.

## Check yourself

1. In which step does the third ball of the student of the first example leave the hand?
2. With 30 steps per second, how many steps are given at 250 ms if 5 were given before? When is the next one due?
3. Change the order in `step_game()`, so that the throwers move before the shot. Which test of the same step fails? Why,
   or why not? Run `make test` to check.
4. A ball ends at the place where the player was. Can a very fast one miss a player who stands still? And the shot of the
   player, which ends at the wall, can it go through a student? Change `SHOT_STEPS` and find out with a test.
5. Draw the state diagram again with a screen of instructions that opens from the menu and from the pause. How many
   arrows did you add, and which field has to remember where to go back to?

## References

- NYSTROM, R. Game Programming Patterns. Genever Benning, 2014. The chapters on the game loop and on states.
- RESNICK, M. et al. Scratch: programming for all. Communications of the ACM, 52(11), 60-67, 2009. The ideas behind a
  language of blocks, with scripts that run together.
- FORBELLONE, A. L. V.; EBERSPÄCHER, H. F. Lógica de programação: a construção de algoritmos e estruturas de dados.
  3. ed. Pearson Prentice Hall, 2005. Functions and records, before any language.

The ISBN or the DOI of each one is in the
[references of the area](../../docs/references/algorithms-and-data-structures.md).
