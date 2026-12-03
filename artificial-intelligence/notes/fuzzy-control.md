**English** · [Português](fuzzy-control.pt-BR.md)

# Fuzzy control

A person can run a fan well without a formula: if it is warm and sticky, faster; if it is cool, almost nothing. Fuzzy logic turns such sentences
into a function from measurements to an action, by letting a sentence be true to a degree. This note goes from sets with degrees to Mamdani inference, and then to what
the method does not promise.

**Before reading:** sets, the area under a curve, and [rule-based systems](rule-based-systems.md) for rules that are true or false.
**In this repository:** [fuzzy-controller](../fuzzy-controller/README.md), whose commands print every number below.

## Sets with degrees

A common set answers yes or no: 25.9 °C is warm and 26.1 °C is hot, if the line is at 26. A **fuzzy set** $A$ over a **universe** $X$ is a function

$$
\mu_A : X \to [0, 1]
$$

called its **membership function**. $\mu_A(x)$ is the degree to which $x$ belongs to $A$.

A degree is not a probability. A room at 28 °C that is warm to 2/3 is not a room that is warm two times in three. Its temperature is known, and what is vague is the word. The probability that tomorrow
is hot becomes 0 or 1 tomorrow; the degree stays 2/3 as long as it is 28 °C.

### Triangles and trapezoids

With corners $a \le b \le c \le d$, the **trapezoid** is

$$
\mu(x) = \max\left(0,\ \min\left(\frac{x - a}{b - a},\ 1,\ \frac{d - x}{d - c}\right)\right)
$$

and the **triangle** is the one with $b = c$. When $a = b$ or $c = d$ the division has no meaning and that side is vertical: the degree is 1 from the corner on. They are
popular because they take four numbers, cost a few operations, and can be drawn by the person who knows the subject.

### Linguistic variables

A **linguistic variable** is a quantity, its universe and the words for its values: temperature, from 15 to 45 °C, with cool, warm and hot. It is common to choose sets that cross at 1/2 and
whose degrees add up to 1 everywhere, as here, so that one word gives way to the next. Nothing in the method requires it.

### Operations

| In words | Degree | In a common set |
|---|---|---|
| $A$ and $B$ | $\min(\mu_A, \mu_B)$ | intersection |
| $A$ or $B$ | $\max(\mu_A, \mu_B)$ | union |
| not $A$ | $1 - \mu_A$ | complement |

With degrees 0 and 1 they are the operations of common sets. Between them, some laws of common logic are lost. At 23 °C the degree of cool is 1/2, so "cool or not cool" is $\max(1/2, 1/2) = 1/2$ and not 1. Other functions fit the same
corners, such as the product for "and"; which one is used changes the controller.

This has a practical side. In the stall, "not sticky" and "dry or pleasant" name the same air for a person. At 40 % of humidity, dry and pleasant are both 1/2, so the second is 1/2, and the first is 1.

## Mamdani inference

A rule "if temperature is warm and humidity is sticky then fan is brisk" has a **condition** over the inputs and a fuzzy set of the output as its **conclusion**. Mamdani and Assilian used such rules to run a small
steam engine, in 1975. The inference has five steps.

### How it works

```text
infer(readings):
    for each input and each of its sets: degree <- mu(reading)                   # 1. fuzzify
    for each rule: strength <- min / max / 1 - x over the degrees of its condition   # 2. evaluate
    for each output set A: height(A) <- the largest strength of the rules that conclude A
    for each y of the output universe:
        curve(y) <- max over A of min(height(A), mu_A(y))                        # 3. clip, 4. aggregate
    if the curve is zero everywhere: no rule fired, and there is no answer
    return the centroid of the curve                                             # 5. defuzzify
```

All rules act at once and none waits for another, so their order does not matter.

### Worked example

23 °C and 0 % of humidity at the stall. The README of the work has a longer example, where four rules fire.

1. 23 is halfway down cool, from 20 to 26, and halfway up warm: both 1/2. The air is dry to 1 and sticky to 0.
2. Rule 1, "cool and not sticky then still", has strength $\min(1/2, 1 - 0) = 1/2$. Rule 3, "warm and not sticky then slow", has 1/2 too. The others have 0.
3. Still is the triangle that goes down from 1 at 0 to 0 at 25, and slow goes up from 0 at 0 to 1 at 25 and down to 0 at 50. Both are cut at 1/2.
4. Still is at 1/2 or more up to 12.5, which is where slow reaches 1/2. So the curve is flat at 1/2 from 0 to 37.5, and goes down to 0 at 50.
5. The area is a rectangle, $37.5 \cdot 1/2 = 18.75$, with its centre at 18.75, and a triangle, $12.5 \cdot 1/2 / 2 = 3.125$, with its centre at a third of its base, $37.5 + 12.5/3 \approx 41.667$:

$$
y^{\ast} = \frac{18.75 \cdot 18.75 + 3.125 \cdot 41.667}{18.75 + 3.125} = \frac{925}{42} \approx 22.02
$$

### Reading the curve

The centroid is one of several ways to turn the curve into a number:

```text
$ python -m fuzzy methods controllers/brigadeiro-stall.fuzzy temperature=23 humidity=0
The brigadeiro stall
  temperature = 23 °C, humidity = 0 %

  ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▃▃▂▂▁
  0                            50                           100

  method                fan  what it is
  centroid            22.02  the centre of gravity of the curve
  bisector            21.88  the line that splits the area in two halves
  mean-of-maxima      18.75  the middle of the places where the curve is the highest
  smallest-of-maxima   0.00  the first of those places
  largest-of-maxima   37.50  the last of those places
```

The methods of the maxima look only at the strongest rule, so their answer jumps when another rule takes the lead:

```text
$ python -m fuzzy sweep controllers/brigadeiro-stall.fuzzy temperature humidity=0 --method mean-of-maxima --steps 31
The brigadeiro stall
  fan as temperature grows, with humidity = 0

...
        21      2.00  ▊
        22      4.00  █▋
        23     18.75  ███████▌
        24     25.00  ██████████
        25     25.00  ██████████
...
```

Between 22 °C and 24 °C the fan goes from 4 % to 25 %. With the centroid it goes from 19.44 % to 23.69 %. A motor, a valve or a person holding paper cups prefers the second; a program that has to choose one of several
options may prefer the first.

The centroid pays for it at the ends. The curve of one whole triangle that ends at 100 has its centroid at two thirds of its base, so the stall never asks for more than 91.67 %.

### Cost

With $n$ inputs of $s$ sets each, a complete table has $s^n$ rules: two inputs of three sets give 9, and six inputs of five sets give 15,625. That is the real limit of writing rules by hand. One inference takes time proportional to the rules,
plus the output sets times the points at which the curve is sampled.

### In the code

`fuzzy/inference.py` has `infer`, which follows the steps in this order and keeps each result, and `defuzzify`, with the five methods. `fuzzy/model.py` has the sets and `evaluate`, the three operations.

## The integral

The sets are made of straight lines, so the curve is too, and its area and its moment are sums over pieces. For a piece from $(a, p)$ to $(b, q)$:

$$
\int_a^b \mu(y) dy = (b - a) \frac{p + q}{2} \qquad
\int_a^b y \mu(y) dy = (b - a) \frac{p (2a + b) + q (a + 2b)}{6}
$$

The second is the integral of a line times $y$, a polynomial of degree 2. The corners of the curve are the corners of the sets, the points where a side meets its cut, and the crossings of two sides.

Most controllers sample the curve instead, at $N$ points $y_i$ a distance $h$ apart:

$$
y^{\ast} \approx \frac{\sum_i w_i y_i \mu(y_i)}{\sum_i w_i \mu(y_i)}
$$

With $w_i = 1$ this is the formula of many texts. The **trapezoidal rule** has $w = 1/2$ at both ends. On a straight line between two points it makes no error in the area. What is left comes from the steps that contain a corner of the curve and
from the moment, and both fall with $h^2$. With $w_i = 1$, each end where the curve is not zero counts half a step too much, and that error only falls with $h$:

```text
$ python -m fuzzy errors controllers/brigadeiro-stall.fuzzy temperature=15 humidity=0
The brigadeiro stall
  the exact centroid is 25/3, about 8.333333

  points  trapezoidal rule  plain sums
      11         -0.641026   -2.777778
      21         -0.333333   -1.666667
      51         -0.026624   -0.641026
     101         -0.013333   -0.333333
     201         -0.003333   -0.166667
     501         -0.000533   -0.066667
    1001         -0.000133   -0.033333
   10001         -0.000001   -0.003333

  how far each centroid is from the exact one; the controller uses the trapezoidal rule
```

`fuzzy/exact.py` has the pieces. 201 points are enough for a fan: the error is far below what a motor can follow.

## Rules that point one way

In the stall, every rule says "the same or faster" when the air gets damper. It is tempting to conclude that the fan never slows. With the minimum and the centroid that is false.

Take 27.25 °C, which is 19/24 warm and 5/24 hot, and the two rules "warm and dry then slow" and "warm and pleasant then slow".

| Humidity | dry | pleasant | slow is cut at | fast is cut at | centroid |
|---|---|---|---|---|---|
| 40 % | 1/2 | 1/2 | $\max(1/2, 1/2) = 1/2$ | 5/24 | 41.93 |
| 50 % | 0 | 1 | $\max(0, 19/24) = 19/24$ | 5/24 | 39.03 |

The air got damper, and the only thing that grew is the area of slow. Halfway between two sets every rule is weaker, and the shape of the curve depends on how weak each one is, not only on which ones fire. The table of rules does not show this.

What helps:

- **One rule where one is enough.** "warm and not sticky then slow" keeps slow at 19/24 the whole way. The largest fall goes from 2.89 to 0.42 points.
- **An even table.** When one step up in any input is always one step up in the output, as in `brigadeiro-even`, no fall was found.
- **Small steps alone are not enough.** With the sets of the stall, a table whose rows are still still slow, still slow brisk and slow brisk fast never jumps over a set, and its output still falls by 2.26 points.
- **The product in the place of the minimum,** both for "and" and to scale the output set instead of cutting it. Van Broekhoven and De Baets study when a monotone table gives a monotone controller, and the function matters as
  much as the steps. Here the product takes away the falls of the stall and of the table of small steps, and leaves 3.74 points in the split one, which jumps from slow to fast.

In any case, measure: `python -m fuzzy monotone` follows every row and every column of the surface.

## Closing the loop

A controller is used in a **loop**: it reads, acts, and the next reading depends on the action. The simulation of the work has air that gets heat from the sun and loses it to the street, faster with the fan on.

```mermaid
flowchart LR
    S[sensors] -->|temperature, humidity| C[fuzzy controller]
    C -->|speed| V[fan]
    V --> A[air of the stall]
    W([sun and pot]) --> A
    A --> S
```

With a fan that stays at a speed, the temperature settles where what comes in equals what goes out: $T = T_{\text{street}} + q / k$. A thermostat never settles. It goes up and down between its two temperatures, with the motor at 0 or at 100 %. The
fuzzy controller is a smooth function, so it finds a speed at which the two balance. It does not aim at a temperature: nobody wrote one. Where it settles depends on the sun and on the sets, and a designer who wants exactly 30 °C
needs a controller that remembers its error, such as one with an integral term.

## Common mistakes

- **Reading degrees as probabilities.** They need not add up to 1, and "and" is not a product of chances.
- **Leaving a gap.** If no rule covers a reading, the centroid is 0/0. Code that adds a tiny number to the denominator answers 0, which may be the worst action. Decide it in the open, and look for the gaps.
- **Wanting the ends and using the centroid.** If the fan has to stop, the sets have to go beyond the universe, or another rule has to stop it.
- **Sampling with too few points,** or giving the ends a whole step.
- **Trusting the table** to say how the output moves between its cells.
- **Comparing with a bad rival.** A fuzzy controller looks good beside a badly tuned thermostat.

## Check yourself

1. What are the degrees of 30 °C in cool, warm and hot? And of "warm or hot"?
2. Compute the centroid for 32 °C and 60 % by hand. Which example of this note is its mirror image? Check with `infer`.
3. Remove the rule "cool and sticky then slow" from a copy of the stall and run `check`. What are the ends of the gap, and why does it include them?
4. Why does `mean-of-maxima` give about 2 % at 21 °C, and not 0 %? Draw still cut at 5/6.
5. Put the product in the place of the minimum in `evaluate` only, and run `monotone` again. Then scale the output sets with it too, in `Grid.curves`. Which of the two changes helps?

## References

- ZADEH, L. A. Fuzzy sets. Information and Control, 8(3), 338-353, 1965. DOI 10.1016/S0019-9958(65)90241-X. The paper that defines the sets and their operations.
- MAMDANI, E. H.; ASSILIAN, S. An experiment in linguistic synthesis with a fuzzy logic controller. International Journal of Man-Machine Studies, 7(1), 1-13, 1975. DOI 10.1016/S0020-7373(75)80002-2. The inference of this note, on a steam engine.
- VAN BROEKHOVEN, E.; DE BAETS, B. Only smooth rule bases can generate monotone Mamdani-Assilian models under center-of-gravity defuzzification. IEEE Transactions on Fuzzy Systems, 17(5), 1157-1174, 2009. DOI 10.1109/TFUZZ.2009.2023328. When monotone rules give a monotone output.
- RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010. Where fuzzy logic stands among the ways to reason with uncertainty and vagueness.

See the [artificial intelligence references](../../docs/references/artificial-intelligence.md).
