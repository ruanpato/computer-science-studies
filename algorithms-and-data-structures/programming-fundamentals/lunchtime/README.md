**English** · [Português](README.pt-BR.md)

# LunchTime

A game for the terminal: between the last class and the first plate there are four students with caps and their
boss, and all of them throw things. LunchTime was first made in a block language; here its rules are C functions
that know nothing about the screen, so a reader can see what each group of blocks becomes in a text language.

| | |
|---|---|
| Area | [Programming fundamentals](../README.md) |
| Language and tools | C11 with ncurses; GCC, Make, Valgrind, the sanitizers of GCC, and Python for the test in a pseudoterminal |
| Runs in | `c-cpp` |

The game itself is in Portuguese. What the command line prints is in English.

## What it asks

A game with the rules of the one in blocks, played with the keyboard in a terminal.

### The rules

| | |
|---|---|
| Place | a classroom seen from above, 480 units wide and 360 high; the player is on the right, four students are on the left, and the boss is behind them |
| Sides | in the sciences (*Exatas*) the player walks 8 units per step and shoots the letter π; in the humanities (*Humanas*), 11 units, and the shots are books |
| Player | 10 of life; shoots to the left, one shot per second, and the shot takes a second to reach the wall |
| Students | 5 of life each; each one rests for a second and then throws a paper ball at the place where the player is at that moment, which flies for 1.5, 1.67, 1.7 or 1.33 seconds and takes 1 of life |
| A student with 2 of life or less | goes red; with none, falls and goes grey |
| Boss | 10 of life, none of them lost while a student stands; the ball of the boss flies for 2 seconds and takes 2 |
| Ball of a student who fell | goes on being thrown, in the same rhythm and still worth 1, but by the boss: the fewer students, the more the boss throws |
| End | the player wins when the boss has no life left, and loses without life; if both fall in the same step, the player loses |
| Score | 10 for each shot that takes life; a victory adds 20 for each life left and 2 for each second left of a lunch break of two minutes |

A step is a thirtieth of a second.

### The controls

| Key | In a match | In the other screens |
|---|---|---|
| arrows, W A S D | walk that way until another key, a wall or the row of desks | choose the side |
| space | stop | skip the opening |
| E, H | shoot | skip the opening |
| P | pause; any key continues | |
| Enter, 1, 2 | | start with the chosen side, with the sciences, with the humanities |
| V | | watch the machine play with the chosen side |
| Q | leave the match | leave the game |

**One touch is enough to walk.** A terminal tells a program that a key was pressed, and never that it was
released. If the player stopped when the key stops repeating, the walk would depend on the repetition of each
keyboard, and the first repetition takes a fraction of a second. So the direction holds until something changes
it, and the space bar stops.

### What stayed and what changed

These are the rules of the game in blocks: the two sides and their speeds, the lives, the flight and the rest of
each ball, the balls that aim at where the player is, the damage, the boss who is protected and who throws for the
fallen, the colours of the students, the arrows, WASD, E and H, the opening that any key skips, the choice of the
side, the countdown from 3, and the two endings.

| In blocks | Here | Because |
|---|---|---|
| life was lost in every frame in which a shot touched somebody, so one shot could take more than 1 | a shot hits once and disappears | the damage does not depend on how fast the machine draws |
| each shot started loops that never ended, and the damage grew during the match | every life is lost in one function, `hurt()` | that growth was a defect |
| the time was the one of the blocks that wait and glide | the time is counted in steps, and every number above is a number of steps | the same keys give the same match on any machine |
| the side was chosen with the mouse | it is chosen with the keyboard | a terminal always has one |
| two keys gave diagonals, and in some of them the letters mixed with the arrows | four directions | a terminal does not tell which keys are held together |
| pictures and sounds | characters, and no sound | the projectiles, the bosses and all the texts are new too |
| no points | the score above, the time and the best score of each side | it is an addition |

Four rules are new, because something had to happen: both falling in the same step, the desks that the player does
not cross, a shot that stops at the protected boss, and one second between shots even when the first one hits
early.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run algorithms-and-data-structures/programming-fundamentals/lunchtime run      # play
./run algorithms-and-data-structures/programming-fundamentals/lunchtime demo     # two matches that play by themselves, without input
./run algorithms-and-data-structures/programming-fundamentals/lunchtime test     # build and run the tests
./run algorithms-and-data-structures/programming-fundamentals/lunchtime shell    # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The window needs 80 columns and 24 rows; a smaller
one says so, stops the match, and goes on when it grows.

`--no-color` and the `NO_COLOR` variable turn the colours off. `--ascii` draws only with ASCII characters, and so
does a locale that is not UTF-8. `--help` shows the options and the keys.

### Natively

In `algorithms-and-data-structures/programming-fundamentals/lunchtime`:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc`, `make` and `libncurses-dev` from the package manager; `valgrind` and `python3` for the tests | `make && build/lunchtime` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make && build/lunchtime` |
| Windows | WSL, with the Linux requirements | `make && build/lunchtime` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Example

A screen of the demo, with `make && build/lunchtime --demo`:

```text
== 5. The first student fell. From now on the boss throws in that student's place.

┌── LUNCHTIME ───────────────────────────────────────────────┐  EXATAS
│                   ┆                                        │  a máquina joga
│                   ┆                                        │
│              (o=  ┆                                        │  Sua vida
│              /|\  ┆                                        │  ██████████
│                   ┆                                        │
│                   ┆                                        │  Alunos de boné
│               .   ┆                               ○      O │  █████
│              x_=  ┆                       ○             /|\│  ░░░░░ caiu
│   %%%             ┆      ☼               ○                 │  █████
│  (o_o)            ┆                                        │  █████
│  /[+]\       (o=  ┆                                        │
│              /|\  ┆                                        │  DOUTOR BÓSON
│                   ┆                                        │  ██████████
│                   ┆                                        │  com escolta
│              (o=  ┆                                        │
│              /|\  ┆                                        │  Tempo  0:04
│                   ┆                                        │  Pontos 50
│                   ┆                                        │
└────────────────────────────────────────────────────────────┘
 Menos um na fila. Agora a chefia joga por ele.
```

## Concepts

### From blocks to functions

In blocks, each character has its own scripts, and they all run at the same time. Here there is one record with the
whole match, `struct game`, and one function that takes it one step ahead, `step_game()`, which calls the rules in
an order that never changes: the player walks, the player shoots, the shot moves, each thrower moves, and the end is
decided.

| In a block language | In this program |
|---|---|
| the scripts of all the characters, running together | the calls inside `step_game()`, one after the other |
| the loop that repeats forever | the loop of `play()` in `terminal.c`, with a step every thirtieth of a second |
| a block that glides to a point in some seconds | `launch()` writes the origin, the target and the steps; `fly()` moves one step |
| a block that waits a second | the counter `rest` of each thrower, one less in each step of `move_thrower()` |
| a block that asks whether one character touches another | `touches()`, which compares two rectangles |
| a block that changes a variable, such as the life | `hurt()`, which does not go below zero |
| an event when a key is pressed | `translate()` gives the key a meaning, `press_key()` decides what it does in that screen, and `command_game()` takes it to the player |
| a message that tells everybody that the match is over | `decide()` writes the outcome in the record, and everybody can read it there |
| a change of costume | `draw_student()` looks at the life and chooses the figure and the colour |

### Where each rule is

| Rule | Function |
|---|---|
| the speed of each side, walking and the walls | `player_speed()` and `walk()` in `rules.c` |
| one shot per second, to the left | `pull_trigger()` |
| what a shot reaches, and what it does there | `find_target()` and `move_shot()` |
| the rest and the flight of each ball | `move_thrower()` and `throw_steps()` |
| who throws, and at which point | `throw_ball()` |
| the damage | `throw_damage()` and `hurt()` |
| the protected boss | `is_boss_shielded()` |
| the end and the points | `decide()` and `score()` |
| the opening, the choice, the countdown and the pause | `press_key()` and `step_session()` in `session.c` |
| the steps that fit in the time that passed | `due_steps()` in `frame_clock.c` |

### The modules

```mermaid
flowchart LR
    main["main.c: options"] --> terminal["terminal.c: ncurses, keys, signals"]
    main --> demo["demo.c: screens as text"]
    terminal --> clock["frame_clock.c: steps that are due"]
    terminal --> scene["scene.c: a table of characters"]
    demo --> scene
    scene --> session["session.c: opening, choice, pause, end"]
    session --> rules["rules.c: one step of the match"]
    session --> pilot["pilot.c: the machine plays"]
    pilot --> rules
```

Only `terminal.c` knows ncurses, the clock and the signals. The terminal, the demo and the tests draw from the same
table of characters.

The full explanation is in [Game loops](../../notes/game-loops.md).

## Tests

- `tests/rules_test.c` drives whole matches with keys written as text (`"we5 s10"` holds W and E for 5 steps and then
  S for 10) and checks the end of each one. Going up and down with a finger on the trigger wins with 604 points in
  the sciences and 506 in the humanities, and standing still loses in 160 steps in both. It also looks at each rule
  alone: shots that leave the field, the protected boss, lives that stop at zero, and the two who fall in the same
  step, one step earlier and one step later. In 200 matches with random keys, always the same ones, the rules hold
  at every step.
- `tests/screens_test.c` checks the screens and the keys of each one, the colours, the ASCII form of every character
  and the clock, with times that the test chooses.
- `tests/demo.sh` compares the demo with `tests/demo.expected` and `tests/demo-ascii.expected`.
- `tests/terminal_test.py` opens the real program in a pseudoterminal, types, and reads the screen. It loses a whole
  match in real time, changes the size of the window, ends the program with Ctrl-C and with other signals and checks
  that the terminal is back as it was, and tries terminals that the game cannot use.

The first two run under Valgrind, when it is installed, and again with AddressSanitizer and
UndefinedBehaviorSanitizer, which are also in the program that the pseudoterminal runs. No test waits for a fixed
time. A failure prints the line of the check, the difference between the screens, or the last screen.

```sh
./run algorithms-and-data-structures/programming-fundamentals/lunchtime test
```

## Limitations

- There is no sound, and the player walks in four directions, one at a time.
- Nothing is random: the same keys in the same steps give the same match, and the students never aim ahead of the
  player.
- The field has 480 by 360 units and the screen shows 60 by 18 characters, so a ball may pass by less than a
  character without touching, or touch when it seems to be just beside.
- The best score of each side is forgotten when the program ends.
- A program that is killed without warning (`kill -9`) cannot put the terminal back. The command `reset` does it.
- If the machine stops for a moment, the match goes on from where it was: the time on the screen is the time of the
  match, not the one of the wall clock.
- The test in a pseudoterminal uses only the type `xterm-256color`. In the Windows terminal, through Docker, the
  opening and Ctrl-C were tried by hand.

## Beyond the assignment

- **A pause and a menu**, with the description of each side. The match also stops by itself when the window gets too
  small.
- **A pilot.** V, in the menu, shows the machine playing. It has no secret rule: in each step it copies the match,
  tries every direction on the copies for 24 steps, and keeps the one that loses less life and gets closer to the
  line of a target.
- **The best score of each side**, kept while the program is open.
- **Plain terminals.** Try `--ascii`, `--no-color` or a window that is too small.

## References

- NYSTROM, R. Game Programming Patterns. Genever Benning, 2014. The loop with a fixed step and the states of a game.
- RESNICK, M. et al. Scratch: programming for all. Communications of the ACM, 52(11), 60-67, 2009. What a language of
  blocks is for.
- FORBELLONE, A. L. V.; EBERSPÄCHER, H. F. Lógica de programação: a construção de algoritmos e estruturas de dados.
  3. ed. Pearson Prentice Hall, 2005.

See the [references of the area](../../../docs/references/algorithms-and-data-structures.md).
