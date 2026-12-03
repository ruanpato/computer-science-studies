**English** · [Português](README.pt-BR.md)

# Fuzzy controller

A controller whose knowledge is a list of sentences such as "if temperature is warm and humidity is sticky then fan is brisk", and
the Mamdani inference that turns two numbers from sensors into one for a motor. It drives the fan of a stall that sells brigadeiros at a
street fair: heat melts them, damp air turns the sprinkles into paste, and too much wind sends the paper cups across the street. Every step
between the readings and the speed is printed, and the last one is also computed exactly, so that the error of the usual method is known.

| | |
|---|---|
| Area | [Artificial intelligence](../README.md) |
| Language and tools | Python 3.12 or newer with NumPy; matplotlib for the charts; SciPy in one test; ruff; unittest |
| Runs in | `python` |

It is written in Python because its fractions make a computation done by hand and one done by the program the same thing, and
NumPy makes a whole control surface one operation.

## What it asks

- membership functions in the shape of triangles and trapezoids;
- linguistic variables, with their sets, for the inputs and the output;
- a base of if-then rules that a person can read;
- Mamdani inference: fuzzify, evaluate the rules with the minimum and the maximum, aggregate, and take the centroid;
- charts of the sets and of the control surface;
- one reading followed by hand through every step.

## Contents

| File | What it holds |
|---|---|
| [fuzzy/model.py](fuzzy/model.py) | sets, variables, conditions and rules |
| [fuzzy/language.py](fuzzy/language.py) | the text format, and the reader that reports every mistake with its line |
| [fuzzy/inference.py](fuzzy/inference.py) | the five steps for one reading and for arrays of them, and five ways to defuzzify |
| [fuzzy/exact.py](fuzzy/exact.py) | the output curve as straight pieces, and its centroid without sampling |
| [fuzzy/analysis.py](fuzzy/analysis.py), [fuzzy/check.py](fuzzy/check.py) | the surface, where it goes against the rules, the error of sampling; readings without a rule |
| [fuzzy/stall.py](fuzzy/stall.py) | the invented air of the stall, a thermostat and a fixed fan |
| [fuzzy/plots.py](fuzzy/plots.py), [fuzzy/render.py](fuzzy/render.py), [fuzzy/cli.py](fuzzy/cli.py) | the charts, the terminal pictures and the command line |
| [controllers/](controllers/) | the stall, the same stall with its rules written in two other ways, and a robot that keeps a cat away from a keyboard |
| [tests/](tests/), [demo.sh](demo.sh) | unit tests and end-to-end runs; the scripted session of `./run ... demo` |

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run artificial-intelligence/fuzzy-controller test                                                                          # every test
./run artificial-intelligence/fuzzy-controller run infer controllers/brigadeiro-stall.fuzzy temperature=28 humidity=55       # the five steps
./run artificial-intelligence/fuzzy-controller run plot controllers/brigadeiro-stall.fuzzy temperature=28 humidity=55        # five charts in build/plots
./run artificial-intelligence/fuzzy-controller demo                                                                          # ten scenes, without input
./run artificial-intelligence/fuzzy-controller shell                                                                         # a shell where python -m fuzzy runs
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `./run <folder> run` starts `python -m fuzzy` in this folder and appends its
own arguments.

### Natively

In this folder, with Python 3.12 or newer, NumPy and, for `plot`, matplotlib.

| System | Requirements | Run |
|---|---|---|
| Linux | `python3`, `python3-venv`; then `python3 -m venv .venv && .venv/bin/pip install numpy matplotlib` | `.venv/bin/python -m fuzzy simulate controllers/brigadeiro-stall.fuzzy` |
| macOS | Python from python.org or Homebrew; then the same `venv` | `.venv/bin/python -m fuzzy simulate controllers/brigadeiro-stall.fuzzy` |
| Windows | Python from python.org; then `py -m venv .venv` and `.venv\Scripts\pip install numpy matplotlib` | `.venv\Scripts\python -m fuzzy simulate controllers/brigadeiro-stall.fuzzy` |

With SciPy too, `python -m unittest discover -s tests` runs the unit tests; `sh tests/run-tests.sh` runs everything and also needs ruff.
Everything was run in the container, with Python 3.14 and NumPy 2.5; nothing was run natively.

### Commands

| Command | What it does |
|---|---|
| `show FILE` | draws the sets of every variable and lists the rules |
| `infer FILE NAME=VALUE...` | follows one reading through the five steps; `--points` sets how many points the curve has, 201 without it |
| `sweep FILE INPUT NAME=VALUE...` | the output as one input grows and the others stay |
| `surface FILE` | a table of the output over both inputs |
| `methods FILE NAME=VALUE...` | one curve read by the five methods of defuzzification |
| `errors FILE NAME=VALUE...` | the error of the centroid against the number of points |
| `monotone FILE...` | the largest fall and rise of the output as one input grows |
| `check FILE` | readings that no rule covers, sets that nobody uses, repeated rules |
| `simulate FILE` | an afternoon at the stall, beside a thermostat and a fixed fan |
| `plot FILE [NAME=VALUE...]` | the charts, in `build/plots`; `--format png` and `--dir` change that |

`infer`, `sweep`, `surface`, `monotone`, `simulate` and `plot` take `--method`. `--no-color` and the `NO_COLOR` variable turn colours off. The
exit status is 0, 1 when `check` finds readings without an answer, or 2 for a mistake in a file or a command.

### Example

```text
$ python -m fuzzy show controllers/brigadeiro-stall.fuzzy
The brigadeiro stall

  input temperature in °C
    cool |████████████▇▆▆▅▄▄▃▂▂▁                                       | trapezoid 15 15 20 26
    warm |           ▁▂▂▃▄▄▅▆▆▇███▇▆▆▅▄▄▃▂▂▁                           | triangle 20 26 32
    hot  |                       ▁▂▂▃▄▄▅▆▆▇████████████████████████████| trapezoid 26 32 45 45
          15                           30                            45

  input humidity in %
    dry      |████████████████████▇▆▆▅▄▄▃▂▂▁                               | trapezoid 0 0 30 50
    pleasant |                   ▁▂▂▃▄▄▅▆▆▇███▇▆▆▅▄▄▃▂▂▁                   | triangle 30 50 70
    sticky   |                               ▁▂▂▃▄▄▅▆▆▇████████████████████| trapezoid 50 70 100 100
              0                            50                           100

  output fan in %
    still |██▇▇▆▆▅▅▄▄▃▃▂▂▁                                              | triangle 0 0 25
    slow  | ▁▂▂▃▃▄▄▅▅▆▆▇▇███▇▇▆▆▅▅▄▄▃▃▂▂▁                               | triangle 0 25 50
    brisk |                ▁▂▂▃▃▄▄▅▅▆▆▇▇███▇▇▆▆▅▅▄▄▃▃▂▂▁                | triangle 25 50 75
    fast  |                               ▁▂▂▃▃▄▄▅▅▆▆▇▇███▇▇▆▆▅▅▄▄▃▃▂▂▁ | triangle 50 75 100
    gale  |                                              ▁▂▂▃▃▄▄▅▅▆▆▇▇██| triangle 75 100 100
           0                            50                           100

  rules
    1. if temperature is cool and humidity is not sticky then fan is still
    2. if temperature is cool and humidity is sticky then fan is slow
    3. if temperature is warm and humidity is not sticky then fan is slow
    4. if temperature is warm and humidity is sticky then fan is brisk
    5. if temperature is hot and humidity is dry then fan is brisk
    6. if temperature is hot and humidity is pleasant then fan is fast
    7. if temperature is hot and humidity is sticky then fan is gale
```

## The format of a controller

One statement per line. `#` starts a comment, and upper case, extra spaces and indentation do not matter.

```text
title The brigadeiro stall

input temperature in °C from 15 to 45
  cool is trapezoid 15 15 20 26
  warm is triangle 20 26 32
  hot is trapezoid 26 32 45 45

output fan in % from 0 to 100
  slow is triangle 0 25 50
  fast is triangle 50 75 100
  otherwise 50

rule if temperature is hot then fan is fast
rule if temperature is cool or temperature is warm then fan is slow
```

| Statement | Meaning |
|---|---|
| `title TEXT` | the name that the commands show |
| `input NAME in UNIT from LOW to HIGH` | an input and its universe, the interval it lives in; `in UNIT` may be missing |
| `output NAME in UNIT from LOW to HIGH` | the output; a controller has one |
| `NAME is triangle A B C` | a set of the variable above it, with degree 0 at A, 1 at B and 0 at C |
| `NAME is trapezoid A B C D` | the same, with degree 1 from B to C |
| `otherwise N` | under the output: what to answer when no rule fires |
| `rule if CONDITION then NAME is SET` | conditions are joined by `and` and `or`, and `and` binds more tightly; `is not` is the complement |

Two equal corners at the start or at the end make a vertical side, which is how a set reaches the end of its universe. A file with mistakes is
refused, and all of them are shown:

```text
$ python -m fuzzy show tests/controllers/broken.fuzzy
fuzzy: tests/controllers/broken.fuzzy:4: a triangle takes 3 numbers, its corners from left to right, and there are 2
fuzzy: tests/controllers/broken.fuzzy:5: the corner 9 is outside the universe of weather, from 0 to 8
fuzzy: tests/controllers/broken.fuzzy:6: 'blob' is not a shape; use triangle or trapezoid
fuzzy: tests/controllers/broken.fuzzy:10: 'maybe' does not start a statement; use title, input, output, otherwise, rule, or a set as in 'warm is triangle 20 26 32'
fuzzy: tests/controllers/broken.fuzzy:12: there is no input 'wether'; there is: weather
fuzzy: tests/controllers/broken.fuzzy:13: umbrella has no set 'ajar'; it has: shut, open
fuzzy: tests/controllers/broken.fuzzy:14: write a rule as 'rule if temperature is hot then fan is fast'
```

## Concepts

In a common set, 28 °C is warm or it is not. In a **fuzzy set** it has a **degree**, from 0 to 1, and may be partly warm and partly hot. A
**linguistic variable** is a quantity with words for its values, each one a fuzzy set. A rule then holds to a degree too, and several rules act at
the same time, each with its strength.

```mermaid
flowchart LR
    S([readings]) --> F["1. fuzzify<br/>degrees of the sets"]
    F --> R["2. evaluate the rules<br/>and = min, or = max"]
    R --> C["3. clip<br/>the output sets"]
    C --> A["4. aggregate<br/>max of the clipped sets"]
    A --> D["5. defuzzify<br/>centroid"]
    D --> O([one number])
```

### One reading by hand

28 °C and 55 % of humidity. `python -m fuzzy infer controllers/brigadeiro-stall.fuzzy temperature=28 humidity=55` prints the same numbers.

**1. Fuzzify.** 28 is on the falling side of warm, from 26 to 32, and on the rising side of hot:

$$
\mu_{\text{warm}}(28) = \frac{32 - 28}{32 - 26} = \frac{2}{3} \qquad
\mu_{\text{hot}}(28) = \frac{28 - 26}{32 - 26} = \frac{1}{3} \qquad
\mu_{\text{cool}}(28) = 0
$$

$$
\mu_{\text{pleasant}}(55) = \frac{70 - 55}{70 - 50} = \frac{3}{4} \qquad
\mu_{\text{sticky}}(55) = \frac{55 - 50}{70 - 50} = \frac{1}{4} \qquad
\mu_{\text{dry}}(55) = 0
$$

**2. Evaluate the rules.** `and` is the smaller degree, and `not` is one minus the degree. The rules with cool or dry have strength 0.

| Rule | Strength | Set |
|---|---|---|
| 3. warm and not sticky | $\min(2/3,\ 1 - 1/4) = 2/3$ | slow |
| 4. warm and sticky | $\min(2/3,\ 1/4) = 1/4$ | brisk |
| 6. hot and pleasant | $\min(1/3,\ 3/4) = 1/3$ | fast |
| 7. hot and sticky | $\min(1/3,\ 1/4) = 1/4$ | gale |

**3. Clip.** Each output set is cut at the strength of its rule: what is above is lost. When two rules conclude the same set, the stronger one
counts.

**4. Aggregate.** The output curve is the highest of the clipped sets at each speed $y$. Its corners are where one line meets the next. Slow
is cut at 2/3, which its rising side $y/25$ reaches at $y = 50/3$ and its falling side $(50 - y)/25$ at $100/3$. That side goes down to the top of
brisk, 1/4, at $43.75$. The rising side of fast, $(y - 50)/25$, leaves 1/4 at $56.25$ and is cut at 1/3 from $175/3$ to $275/3$; its falling
side meets the top of gale, 1/4, at $93.75$.

```text
$ python -m fuzzy infer controllers/brigadeiro-stall.fuzzy temperature=28 humidity=55
...
4. Aggregate: the highest of the clipped sets
        | ▁▂▂▃▃▄▄▅▅▆▆▆▆▆▆▆▆▆▆▆▅▅▄▄▃▃▂▂▂▂▂▂▂▃▃▃▃▃▃▃▃▃▃▃▃▃▃▃▃▃▃▃▃▃▃▃▂▂▂▂|
         0                            50                           100

  as straight pieces, with the height at both ends of each one:

     from        to  height      to     area     moment
   0.0000   16.6667  0.0000  0.6667   5.5556    61.7284
  16.6667   33.3333  0.6667  0.6667  11.1111   277.7778
  33.3333   43.7500  0.6667  0.2500   4.7743   180.2421
  43.7500   56.2500  0.2500  0.2500   3.1250   156.2500
  56.2500   58.3333  0.2500  0.3333   0.6076    34.8428
  58.3333   91.6667  0.3333  0.3333  11.1111   833.3333
  91.6667   93.7500  0.3333  0.2500   0.6076    56.3030
  93.7500  100.0000  0.2500  0.2500   1.5625   151.3672
                              total  38.4549  1751.8446

5. Defuzzify: the centre of gravity of the curve
  fan = 45.56 %
  from 201 points of the curve: 45.557482
  from the pieces, moment / area: 45.555869, exactly 80725/1772
```

**5. Defuzzify.** The output is the centre of gravity of the area under the curve:

$$
y^{\ast} = \frac{\int y \mu(y) dy}{\int \mu(y) dy}
$$

A piece from $(a, p)$ to $(b, q)$ has area $(b - a)(p + q)/2$ and moment $(b - a)(p(2a + b) + q(a + 2b))/6$. For the first piece,
$50/3 \cdot (2/3)/2 = 50/9$ and $50/3 \cdot (2/3) \cdot (100/3)/6 = 5000/81$. The eight areas add up to $11075/288$, and the moments divided by that give

$$
y^{\ast} = \frac{80725}{1772} \approx 45.556
$$

The fan runs at 45.6 %: a little under brisk, because it is more warm than hot.

### The error of sampling

A controller usually adds up the curve at some points of the universe instead of cutting it in pieces, which works for sets of any shape. The
program does that too, at 201 points and with the trapezoidal rule, and knows the exact value to compare with:

```text
$ python -m fuzzy errors controllers/brigadeiro-stall.fuzzy temperature=28 humidity=55
The brigadeiro stall
  the exact centroid is 80725/1772, about 45.555869

  points  trapezoidal rule  plain sums
      11         +0.864955   +2.553375
      21         +0.113337   +0.985887
      51         +0.019216   +0.371040
     101         +0.004580   +0.180996
     201         +0.001613   +0.089955
     501         +0.000184   +0.035556
    1001         +0.000065   +0.017756
   10001         -0.000000   +0.001770

  how far each centroid is from the exact one; the controller uses the trapezoidal rule
```

The plain sums, $\sum y \mu(y) / \sum \mu(y)$, give the two ends of the universe the weight of a whole step, although only half a step lies inside. Here the
curve is above zero at 100, so they pull the answer up, and their error only halves when the points double.

### When no rule fires

The curve is then zero everywhere, and the centroid is 0/0. The program does not answer 0 or the middle by accident: the file says what to do with
`otherwise`, and without it the reading is an error. `check` finds those readings with their exact ends, because whether a rule fires only changes at a corner
of a set:

```text
$ python -m fuzzy check controllers/cat-and-keyboard.fuzzy
The cat and the keyboard
  inputs: 1, rules: 3

  remark   line 10: no rule fires for distance from 90 to 110, and the output is 0
```

### Rules that agree and a fan that does not

Every rule of the stall asks for the same speed or more when the air gets hotter or damper. The output of Mamdani inference does not always obey.
[controllers/brigadeiro-split.fuzzy](controllers/brigadeiro-split.fuzzy) has the same table of rules, with rule 3 written as two: one for dry and one for pleasant.

```text
$ python -m fuzzy sweep controllers/brigadeiro-split.fuzzy humidity temperature=27.25
The brigadeiro stall, one rule split in two
  fan as humidity grows, with temperature = 27.25

...
        30     31.24  ████████████▌
        35     39.58  ███████████████▉
        40     41.92  ████████████████▊
        45     39.58  ███████████████▉  falls
        50     39.03  ███████████████▋  falls
        55     40.99  ████████████████▍
...
```

Between 40 % and 50 % the air gets damper and the fan slows down by 2.9 points. At 40 % the air is half dry and half pleasant, so each of the two rules for slow holds to 1/2, and
slow is cut there. At 50 % one of them holds to 19/24, the area of slow grows, and it pulls the centroid down, while fast is cut at 5/24 at both. "Not sticky" is
1 at both, so with a single rule slow does not change.

```text
$ python -m fuzzy monotone controllers/brigadeiro-even.fuzzy controllers/brigadeiro-split.fuzzy controllers/brigadeiro-stall.fuzzy
The largest fall and rise as one input grows (centroid)
  over 241 readings of each input, from any earlier reading to any later one

  controller        input        output     by  where
  brigadeiro-even   temperature  falls   never
  brigadeiro-even   temperature  rises   50.00  25.00 to 75.00 for temperature 15 to 32, humidity 50
  brigadeiro-even   humidity     falls   never
  brigadeiro-even   humidity     rises   50.00  25.00 to 75.00 for humidity 0 to 70, temperature 26
  brigadeiro-split  temperature  falls   never
  brigadeiro-split  temperature  rises   66.67  8.33 to 75.00 for temperature 15 to 32, humidity 50
  brigadeiro-split  humidity     falls    2.89  41.92 to 39.03 for humidity 40 to 50, temperature 27.25
  brigadeiro-split  humidity     rises   41.67  50.00 to 91.67 for humidity 0 to 70, temperature 32
  brigadeiro-stall  temperature  falls   never
  brigadeiro-stall  temperature  rises   66.67  8.33 to 75.00 for temperature 15 to 32, humidity 50
  brigadeiro-stall  humidity     falls    0.42  43.86 to 43.44 for humidity 36.25 to 50, temperature 27.88
  brigadeiro-stall  humidity     rises   41.67  50.00 to 91.67 for humidity 0 to 70, temperature 32
```

The stall still falls by 0.42 points somewhere. `brigadeiro-even`, where one step up in either input is always one step up in the fan, never falls at the readings that were measured, and runs the fan more on cool days. "Never" is a measurement over
a table of readings, not a proof.

The full explanation is in [Fuzzy control](../notes/fuzzy-control.md), with the methods of defuzzification and what keeps a controller monotone.

## An afternoon at the stall

`simulate` puts the controller in a loop with the air of the stall, from 14:00 to 18:00. The air exchanges heat and damp with the street, more when the fan is faster, and gets both from
the sun and from a pot of brigadeiro that is on the stove three times:

$$
\frac{dT}{dt} = q(t) - k (T - T_{\text{street}}) \qquad k = 0.05 + 0.25 \cdot \frac{\text{fan}}{100} \text{ per minute}
$$

and the same for the humidity. The sensors are read every half minute.

```text
$ python -m fuzzy simulate controllers/brigadeiro-stall.fuzzy
...
                 hottest  melting  dampest  soggy  windy  energy  travel
  fuzzy             32.4        0     63.1      0      0    20.0     139
  thermostat        31.4        0     68.3      0    157    65.4    1600
  fixed at 60 %     33.3     23.5     62.0      0      0    21.6       0
  no fan            47.8      205     92.6  126.5      0     0.0       0

  melting, soggy, windy: minutes at 33 °C, 70 % of humidity or
  80 % of the fan, or more. energy: % of the energy at full speed, which goes
  with the cube of the speed. travel: all the changes of speed, added up.
```

The thermostat turns the fan on at full speed at 30 °C and off at 28 °C. It keeps the stall 1 °C cooler at the worst moment, for three times the energy, and it keeps the cups in the air for 157 minutes. The fixed fan uses about
the energy of the fuzzy one and lets the brigadeiros melt for 23.5 minutes, because it works as much at 18:00 as at 14:30. The model, its constants and the three limits are invented: the table
shows what the simulation is for, not that a fuzzy controller beats a well-tuned thermostat.

## Tests

`./run artificial-intelligence/fuzzy-controller test` runs [tests/run-tests.sh](tests/run-tests.sh), which prints one line per check with what it demonstrates:

- `ruff format --check` and `ruff check`;
- [tests/test_inference.py](tests/test_inference.py): the example above in fractions, with the area cut in rectangles and triangles, and six more readings worked by hand; the five methods on shapes
  whose answer is known; 300 random controllers with gaps, vertical sides, `or` and `not`, where the sampled centroid, the exact one and integrals of SciPy have to agree; readings outside the universe, and readings that no rule covers;
- [tests/test_analysis.py](tests/test_analysis.py): the fan never slows when it gets hotter, checked with exact centroids over 61 x 41 readings; how much it slows when it gets damper, for each way of writing the rules; the order of the error of sampling; the gaps found by `check`; the air of the stall against balances
  worked by hand;
- [tests/test_language.py](tests/test_language.py): every statement, and 27 kinds of mistake, each with its line and its advice;
- [tests/test_documents.py](tests/test_documents.py): the sessions shown in this README and in the concept note, in both languages, are what the program prints;
- end-to-end runs of every command, compared with [tests/expected/](tests/expected/), the charts and the demo.

A failure prints the difference with the expected file, or the output of the command that failed. `sh tests/run-tests.sh --record` rewrites the expected files.

There is no comparison with a library of fuzzy logic: the image has none. The exact centroid, the integrals of SciPy and the computations by hand take its place.

## Limitations

- The sets are triangles and trapezoids only, and `and`, `or` and `not` are the minimum, the maximum and the complement. Other shapes and other operators exist.
- A controller has one output. Rules have no weights.
- The centroid never reaches the ends of the universe: the fan of the stall goes from 8.33 % to 91.67 %, because the centroid of the last triangle is not at its tip. The fan is never off.
- The output may go a little against the rules, as shown above. That is measured, not prevented.
- The sensors of the simulation have no noise and no delay, the motor answers at once, and relative humidity is treated as an amount that mixes in a straight line, which it is not.
- `monotone`, and the table and the chart of the surface, take controllers with at most two inputs.
- The sets and the rules were chosen by taste, not tuned.

## Beyond the assignment

- **An exact centroid**: the curve cut in straight pieces with fractions, beside the sampled one, and `errors` to compare them.
- **Five methods of defuzzification**: `methods` reads one curve with all of them, and `surface --method mean-of-maxima` shows why a motor would not like some.
- **Where the output goes against the rules**: `monotone` and `sweep`, with the same table of rules written in two ways.
- **A check for gaps**: `python -m fuzzy check tests/controllers/suspicious.fuzzy` finds readings without a rule, unused sets and repeated conditions.
- **A simulation over time**: `simulate`, with a thermostat and a fixed fan beside the fuzzy one, in the terminal and as a chart.
- **A chart of the inference**: `plot` with a reading draws each rule that fires, its clipped set and the curve that they make together.

The rules here look like those of the [expert system](../expert-system/README.md), which fire or do not fire and are chained. In this work every rule fires to some degree, none feeds another, and the answer is a number between them all.

## References

- ZADEH, L. A. Fuzzy sets. Information and Control, 8(3), 338-353, 1965. DOI 10.1016/S0019-9958(65)90241-X.
- MAMDANI, E. H.; ASSILIAN, S. An experiment in linguistic synthesis with a fuzzy logic controller. International Journal of Man-Machine Studies, 7(1), 1-13, 1975. DOI 10.1016/S0020-7373(75)80002-2.
- VAN BROEKHOVEN, E.; DE BAETS, B. Only smooth rule bases can generate monotone Mamdani-Assilian models under center-of-gravity defuzzification. IEEE Transactions on Fuzzy Systems, 17(5), 1157-1174, 2009. DOI 10.1109/TFUZZ.2009.2023328.
- RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010.

See [artificial intelligence references](../../docs/references/artificial-intelligence.md).
