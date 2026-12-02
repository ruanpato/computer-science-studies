**English** · [Português](neural-networks.pt-BR.md)

# Neural networks

A neural network is a function built from many small ones: each unit takes a weighted sum of its inputs and
passes it through a non-linear activation. Its weights are learned by gradient descent, and
backpropagation is the way to compute that gradient for every weight at the cost of about two passes
through the network. This note builds the idea from one neuron to a multilayer perceptron, with the
numbers that the commands of the work print.

**Before reading:** derivatives and the chain rule, vectors and matrix products.
**In this repository:** [neural-networks](../neural-networks/README.md), where each section below is one
command of `python -m neuralnet`.

## One neuron

A neuron gives each input $x_j$ a weight $w_j$, adds a bias $b$ and squeezes the result through an
activation. With the sigmoid the output lies between 0 and 1 and is read as the probability of class 1:

$$
z = \sum_{j} w_j x_j + b = \mathbf{w}\cdot\mathbf{x} + b, \qquad
a = \sigma(z) = \frac{1}{1 + e^{-z}}
$$

The sigmoid is $1/2$ at $z = 0$, approaches 1 for large $z$ and 0 for very negative $z$. Its derivative
has a convenient form, $`\sigma'(z) = \sigma(z)\,(1 - \sigma(z))`$, which is at most $1/4$. The set of points
where $a = 1/2$ is the hyperplane $\mathbf{w}\cdot\mathbf{x} + b = 0$, so one neuron separates classes with a
straight line (in two dimensions); trained with the cross-entropy below, it is logistic regression.

### Worked example

Whiskers, an invented cat, ate 1 treat and hears the vacuum cleaner at 42 dB. Standardised, those
are $\mathbf{x} = (-0.7532, -1.1482)$. With $\mathbf{w} = (2.5, -1.25)$ and $b = 1$
(`python -m neuralnet neuron`):

$$
z = 2.5 \cdot (-0.7532) + (-1.25)\cdot(-1.1482) + 1 = 0.5522, \qquad a = \sigma(0.5522) = 0.6347
$$

$a \ge 0.5$, so the neuron says the cat purrs, which is right.

### Cost

$d$ multiplications and additions per sample, $O(nd)$ for $n$ samples with $d$ inputs.

## Gradient descent

Learning means choosing $\mathbf{w}$ and $b$ that make a loss small. For labels $`y \in \{0, 1\}`$ the binary
cross-entropy punishes a confident wrong answer heavily:

$$
L = -\frac{1}{n}\sum_{i=1}^{n}\left[y_i \ln a_i + (1 - y_i)\ln(1 - a_i)\right]
$$

Gradient descent moves every parameter a small step $\eta$ (the learning rate) against its derivative,
because the negative gradient is the direction in which the loss falls fastest:

```math
\theta \leftarrow \theta - \eta\,\frac{\partial L}{\partial \theta}
```

### How it works

By the chain rule, $\partial L/\partial w_j = (\partial L/\partial a)(\partial a/\partial z)(\partial z/\partial w_j)$.
For one sample $\partial L/\partial a = -y/a + (1-y)/(1-a) = (a - y)/(a(1-a))$ and
$\partial a/\partial z = a(1-a)$, so the two factors cancel:

$$
\frac{\partial L}{\partial z_i} = \frac{a_i - y_i}{n}, \qquad
\frac{\partial L}{\partial \mathbf{w}} = \frac{1}{n} X^{\top}(\mathbf{a} - \mathbf{y}), \qquad
\frac{\partial L}{\partial b} = \frac{1}{n}\sum_i (a_i - y_i)
$$

```text
repeat for each epoch:
    a  <- sigmoid(X w + b)              forward computation for all samples
    g  <- (a - y) / n                   dL/dz
    w  <- w - eta X^T g
    b  <- b - eta sum(g)
```

With the squared error $L = \frac{1}{2n}\sum (a - y)^2$ the factor $a(1-a)$ does not cancel:
$`\partial L/\partial z = (a - y)\,a(1-a)/n`$. When the neuron is confidently wrong, $a(1-a)$ is close to 0
and learning almost stops; `python -m neuralnet descent --loss mse` shows the slower start.

### Worked example

The cat of the previous example purrs, $y = 1$, and $a = 0.6347$, so the loss of this one sample is
$-\ln 0.6347 = 0.4547$. The gradient is

```math
a - y = -0.3653, \qquad \frac{\partial L}{\partial \mathbf{w}} = (a - y)\,\mathbf{x} = (0.2752,\ 0.4195), \qquad
\frac{\partial L}{\partial b} = -0.3653
```

One step with $\eta = 0.5$ gives $\mathbf{w} = (2.3624, -1.4597)$ and $b = 1.1827$. Now
$a = 0.7464$ and the loss is $0.2925$: the step moved the output towards the label. On the 60 cats of
`treats`, 60 epochs of this take the mean loss from 0.9338 to 0.1953 (`python -m neuralnet descent`).

### Cost

One epoch of full-batch descent is one forward computation and one product $X^{\top}\mathbf{g}$: $O(nd)$.

## The multilayer perceptron

One neuron draws one straight boundary. Whiskers purrs when it slept well and the house is quiet,
or when it slept badly but got three treats; no single line separates those cats. A hidden layer of units
each drawing its own line, followed by an output layer that combines them, can.

```mermaid
flowchart LR
    x1((nap)) --> h1((h1))
    x1 --> h2((h2))
    x1 --> h3((h3))
    x2((treats)) --> h1
    x2 --> h2
    x2 --> h3
    x3((brushed)) --> h1
    x3 --> h2
    x3 --> h3
    x4((vacuum)) --> h1
    x4 --> h2
    x4 --> h3
    h1 --> o1((hisses))
    h1 --> o2((purrs))
    h2 --> o1
    h2 --> o2
    h3 --> o1
    h3 --> o2
```

### How it works

Put the samples in the rows of $A^{[0]} = X$. Layer $l$ has a weight matrix $W^{[l]}$ with one row per unit
of the previous layer and one column per unit of its own, and a bias vector $\mathbf{b}^{[l]}$, added to
every row:

```math
Z^{[l]} = A^{[l-1]}W^{[l]} + \mathbf{b}^{[l]}, \qquad A^{[l]} = f^{[l]}\!\left(Z^{[l]}\right)
```

For the 4-3-2 network, $W^{[1]}$ is 4×3 (12 weights) and $W^{[2]}$ is 3×2 (6 weights); with the biases,
23 parameters. Without a non-linear $f$ the two layers would collapse into one matrix
$W^{[1]}W^{[2]}$ and draw a single line again.

The two outputs here are two sigmoids, one per class, each with its own cross-entropy. With more classes a
softmax output, $a_k = e^{z_k}/\sum_j e^{z_j}$, makes the outputs sum to 1, and its loss is the
cross-entropy $-\sum_k y_k \ln a_k$; for both pairs $\partial L/\partial Z^{[L]} = (A^{[L]} - Y)/n$.

### Worked example

The first cat of `mood` napped 1.5 h, ate 5 treats, was brushed 68 minutes ago and hears 65 dB; it purrs.
With the initial weights of seed 1 (`python -m neuralnet forward`):

| quantity | value |
|---|---|
| $\mathbf{z}^{[1]} = \mathbf{x}W^{[1]} + \mathbf{b}^{[1]}$ | $(0.4962,\ -0.5289,\ 0.1531)$ |
| $\mathbf{a}^{[1]} = \sigma(\mathbf{z}^{[1]})$ | $(0.6216,\ 0.3708,\ 0.5382)$ |
| $\mathbf{z}^{[2]} = \mathbf{a}^{[1]}W^{[2]} + \mathbf{b}^{[2]}$ | $(-0.5216,\ -0.2751)$ |
| $\mathbf{a}^{[2]} = \sigma(\mathbf{z}^{[2]})$ | $(0.3725,\ 0.4317)$ for (hisses, purrs) |

The untrained network leans to "purrs", but barely; the loss of this sample is
$-\ln(1 - 0.3725) - \ln 0.4317 = 0.4660 + 0.8400 = 1.3061$.

### Cost

A layer with $s_{l-1}$ inputs and $s_l$ units costs $`n\,s_{l-1}s_l`$ multiplications, so the whole forward
computation is $`O\!\left(n \sum_l s_{l-1}s_l\right)`$, linear in the number of weights.

## Backpropagation

To train the network we need $\partial L/\partial W^{[l]}$ for every layer. Computing each derivative on
its own would repeat most of the work; backpropagation computes the error signal of each layer once, from
the output back to the input, and reuses it.

### How it works

Define $\boldsymbol{\delta}^{[l]} = \partial L/\partial \mathbf{z}^{[l]}$, the sensitivity of the loss to
the pre-activations of layer $l$. For one sample, written with column vectors as
$\mathbf{z}^{[l]} = W^{[l]\top}\mathbf{a}^{[l-1]} + \mathbf{b}^{[l]}$:

1. At the output, with a canonical pair (sigmoid and binary cross-entropy, or softmax and cross-entropy),
   $\boldsymbol{\delta}^{[L]} = \mathbf{a}^{[L]} - \mathbf{y}$. With another loss,
   $\boldsymbol{\delta}^{[L]} = \partial L/\partial \mathbf{a}^{[L]} \odot f'(\mathbf{z}^{[L]})$.
2. Going back, $\mathbf{z}^{[l]}$ affects the loss only through $\mathbf{z}^{[l+1]}$, so by the chain rule

   $`\displaystyle \boldsymbol{\delta}^{[l]} = \left(W^{[l+1]}\boldsymbol{\delta}^{[l+1]}\right)\odot f'\!\left(\mathbf{z}^{[l]}\right)`$
3. Each weight $W^{[l]}_{jk}$ multiplies $a^{[l-1]}_j$ into $z^{[l]}_k$, hence

   $`\displaystyle \frac{\partial L}{\partial W^{[l]}} = \mathbf{a}^{[l-1]}\left(\boldsymbol{\delta}^{[l]}\right)^{\top}, \qquad \frac{\partial L}{\partial \mathbf{b}^{[l]}} = \boldsymbol{\delta}^{[l]}`$

```text
forward:  keep z[l] and a[l] for every layer
delta <- a[L] - y
for l = L down to 1:
    dW[l] <- outer(a[l-1], delta)
    db[l] <- delta
    if l > 1: delta <- (W[l] delta) * f'(z[l-1])
```

For a batch the same steps run on matrices, one row per sample. The output delta is divided by $n$
because the loss is a mean, the outer products add up into one product, and the bias gradient sums the rows:

```math
\Delta^{[L]} = \frac{1}{n}\left(A^{[L]} - Y\right), \qquad
\Delta^{[l]} = \left(\Delta^{[l+1]}W^{[l+1]\top}\right)\odot f'\!\left(Z^{[l]}\right), \qquad
\frac{\partial L}{\partial W^{[l]}} = A^{[l-1]\top}\Delta^{[l]}
```

So the gradient of a batch is exactly the mean of the gradients of its samples, a fact the tests use to
check one form against the other.

### Worked example

For the cat above, $\mathbf{y} = (0, 1)$ (`python -m neuralnet backprop`):

$$
\boldsymbol{\delta}^{[2]} = \mathbf{a}^{[2]} - \mathbf{y} = (0.3725,\ -0.5683)
$$

The first row of $\partial L/\partial W^{[2]}$ is $`a^{[1]}_1\,\boldsymbol{\delta}^{[2]} = 0.6216\cdot(0.3725, -0.5683) = (0.2315, -0.3533)`$.
For the first hidden unit, its weights to the outputs are $(-0.0588, -0.4629)$ and
$`\sigma'(z^{[1]}_1) = 0.6216\,(1 - 0.6216) = 0.2352`$:

$$
\delta^{[1]}_1 = \left(0.3725\cdot(-0.0588) + (-0.5683)\cdot(-0.4629)\right)\cdot 0.2352
= 0.2412 \cdot 0.2352 = 0.0567
$$

The same for the other two units gives $\boldsymbol{\delta}^{[1]} = (0.0567, 0.0391, -0.0726)$, and
$\partial L/\partial W^{[1]} = \mathbf{x}^{\top}\boldsymbol{\delta}^{[1]}$, a 4×3 matrix whose first row is
$-1.1929\cdot\boldsymbol{\delta}^{[1]} = (-0.0677, -0.0466, 0.0866)$.

### Cost

The backward pass multiplies by each $W^{[l]}$ once and forms one product per layer for the weight
gradient: about twice the forward computation, $`O\!\left(n\sum_l s_{l-1}s_l\right)`$. Computing each of the
$P$ derivatives separately by finite differences would cost $O(P)$ forward passes instead.

## Gradient checking

A backward pass with a mistake often still trains, just worse, so the mistake goes unnoticed. The check
compares each analytic derivative with a numerical one computed from the loss alone.

### How it works

Move one parameter by $+h$ and by $-h$, recompute the loss, and divide:

```math
\frac{\partial L}{\partial\theta_j} \approx \frac{L(\theta + h\,\mathbf{e}_j) - L(\theta - h\,\mathbf{e}_j)}{2h}
```

By Taylor's theorem the terms of order $h^2$ cancel in the central difference, so its error is
$O(h^2)$, against $O(h)$ for the one-sided difference. Too small an $h$ lets the rounding error of the two
losses, about $10^{-16}/h$, take over; $h = 10^{-5}$ balances the two in double precision. The comparison
uses the relative error, which does not depend on the scale of the gradient:

$$
\text{error} = \frac{|g - \tilde g|}{|g| + |\tilde g|}
$$

A correct backward pass gives $10^{-7}$ or less; a wrong one gives something near $10^{-1}$ to 1.

### Worked example

For $f(\theta) = \theta^3$ at $\theta = 2$ with $h = 0.01$:
$\left(2.01^3 - 1.99^3\right)/0.02 = (8.120601 - 7.880599)/0.02 = 12.0001$, against the exact $f'(2) = 12$.
The error, $10^{-4} = h^2$, is the $O(h^2)$ of the formula. On the 4-3-2 network
(`python -m neuralnet gradcheck`), every array of both layers agrees within about $10^{-8}$. Dropping the
factor $f'(z)$ from the hidden delta, a classic mistake, makes the error of $W^{[1]}$ jump above $0.1$; a
unit test does exactly that.

### Cost

Two forward passes per parameter: $O(P)$ passes for $P$ parameters, so only for small networks and small
batches.

## Momentum and the learning rate

Plain gradient descent zigzags across narrow valleys of the loss and crawls along flat ones. Momentum
keeps a velocity, a running sum of past steps that decays by $\mu$ each time:

```math
\mathbf{v} \leftarrow \mu\,\mathbf{v} - \eta\,\mathbf{g}, \qquad \theta \leftarrow \theta + \mathbf{v}
```

Steps in a consistent direction add up, to about $\eta/(1-\mu)$ times the gradient, while steps that
alternate cancel. From the same initial weights on `mood`, full batch, 300 epochs
(`python -m neuralnet experiments`):

| $\eta$ | $\mu$ | first epoch with loss < 0.5 | final loss |
|---|---|---|---|
| 0.5 | 0 | never | 0.8202 |
| 0.5 | 0.9 | 72 | 0.2655 |
| 2 | 0 | 138 | 0.3219 |
| 2 | 0.9 | 28 | 0.2398 |
| 30 | 0 | never | 1.6325 |
| 30 | 0.9 | never | 6.9417 |

A larger step or more momentum gets there sooner until the steps become larger than the valley, and then
the loss stays high or grows.

## Common mistakes

- **Dropping $f'(z)$** in the hidden deltas. The network may still learn something; the gradient check
  catches it.
- **Forgetting the $1/n$** of a mean loss: the batch gradient becomes $n$ times too large, and a learning
  rate that worked for one batch size diverges for another.
- **Mixing row and column conventions.** Here $W^{[l]}$ is (inputs × units) and samples are rows. With
  column vectors the same weights appear transposed, $\mathbf{z} = W^{\top}\mathbf{a} + \mathbf{b}$.
- **Pairing a softmax with the squared error** and using $A - Y$ as its delta: that shortcut holds only for
  the cross-entropy.
- **Starting all weights at zero.** Every hidden unit then computes the same thing and receives the same
  gradient, forever; a random start breaks the symmetry.
- **Checking gradients at a ReLU kink** ($z = 0$ exactly), where the derivative does not exist and the
  numerical estimate disagrees for a good reason.

## Check yourself

1. Why does $\partial L/\partial z = a - y$ for a sigmoid with the binary cross-entropy, but not for a
   sigmoid with the squared error?
2. How many parameters has a 64-32-10 network? (Answer: $64\cdot32 + 32 + 32\cdot10 + 10 = 2410$.)
3. Why is the gradient of a batch the mean of the gradients of its samples?
4. Change `backward_sample` in [network.py](../neural-networks/neuralnet/network.py) to leave out
   `self.hidden.derivative(...)`, and run `python -m neuralnet gradcheck`: which arrays fail, and which
   still pass?
5. Run `python -m neuralnet train --momentum 0.9` and `python -m neuralnet train --learning-rate 5`. Which
   one reaches a lower loss in 400 epochs?

## References

- RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010. A
  general textbook of the course bibliography: read it for neural networks among the other methods of
  learning from examples.
- LUGER, G. F. Artificial intelligence: structures and strategies for complex problem solving. 6. ed.
  Addison-Wesley, 2008. A general textbook of the course bibliography: read it for connectionist
  learning, the perceptron and backpropagation.
- COPPIN, B. Inteligência artificial. LTC, 2010. A general textbook of the course bibliography, in
  Portuguese: read it for neural networks.
- RUMELHART, D. E.; HINTON, G. E.; WILLIAMS, R. J. Learning representations by back-propagating errors.
  Nature, 323, 533-536, 1986. DOI 10.1038/323533a0. The paper that made backpropagation with hidden
  units widely known.

The list, with the records that were checked, is in the
[artificial intelligence references](../../docs/references/artificial-intelligence.md).
