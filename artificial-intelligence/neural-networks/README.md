**English** · [Português](README.pt-BR.md)

# Neural networks from scratch

A sequence of steps in Python and NumPy that builds a neural network from the ground up: one neuron with a
sigmoid, gradient descent, the forward computation of a 4-3-2 multilayer perceptron, backpropagation for
one sample and for a batch, and the check of every gradient against finite differences. Each step is a
command that prints its formulas next to the numbers, so a reader can follow a forward pass by hand and
watch the loss fall. The `neuralnet` package is built to be imported by other works.

| | |
|---|---|
| Area | [Artificial intelligence](../README.md) |
| Language and tools | Python 3.10 or newer, NumPy; scikit-learn for the comparison and the digits, matplotlib for the charts; ruff |
| Runs in | `python` |

Python and NumPy were chosen because each formula of backpropagation is one array operation in NumPy, and
because the [keyword spotter](../../self-study/speech/keyword-spotting/README.md) of the speech studies imports the network as
a package.

## What it asks

Build neural networks out of matrix operations, without a deep learning library, in small steps that can
each be run on their own:

- a single neuron with a sigmoid activation and its forward computation;
- gradient descent for that neuron, with the loss shown after each epoch;
- the forward computation of a multilayer perceptron with layers of 4, 3 and 2 units;
- backpropagation for that network, first for one training sample and then for a batch of samples;
- a check of every analytic gradient against a numerical one computed by finite differences;
- training on a small invented problem, with the loss curve;
- the formulas of each step, written out.

## Contents

| File | What it holds |
|---|---|
| [neuralnet/neuron.py](neuralnet/neuron.py) | `Neuron`: one sigmoid neuron, its gradient and gradient descent (logistic regression) |
| [neuralnet/network.py](neuralnet/network.py) | `Network`: the forward computation, `backward_sample` for one sample, `gradients` for a batch, JSON files |
| [neuralnet/activations.py](neuralnet/activations.py), [neuralnet/losses.py](neuralnet/losses.py) | sigmoid, tanh, ReLU, identity and softmax with their derivatives; squared error, binary cross-entropy and cross-entropy |
| [neuralnet/training.py](neuralnet/training.py) | `train` and `SGD`: full batch or mini-batches, with or without momentum |
| [neuralnet/gradcheck.py](neuralnet/gradcheck.py) | central differences and the relative error, layer by layer |
| [neuralnet/data.py](neuralnet/data.py) | the invented problems of Whiskers and of the donut, and the 8x8 digits of scikit-learn |
| [neuralnet/compare.py](neuralnet/compare.py) | the same training in scikit-learn's `MLPClassifier`, weight for weight |
| [neuralnet/view.py](neuralnet/view.py), [neuralnet/plots.py](neuralnet/plots.py), [neuralnet/cli.py](neuralnet/cli.py) | tables, text charts, SVG charts and the command line |
| [tests/](tests/) | unit tests, gradient checks, the comparison with scikit-learn, and the end-to-end runs |
| [demo.sh](demo.sh) | the scripted session of `./run ... demo` |

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run artificial-intelligence/neural-networks test           # format, lint, unit and end-to-end tests
./run artificial-intelligence/neural-networks run train      # step 6: train the 4-3-2 network
./run artificial-intelligence/neural-networks demo           # every step, without input
./run artificial-intelligence/neural-networks shell          # a shell where python -m neuralnet runs
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `./run <folder> run` starts
`python -m neuralnet` and appends its own arguments. Charts go to `build/`, which Git ignores:
`./run artificial-intelligence/neural-networks run train --plot build/loss.svg`.

### Natively

In this folder, with Python 3.10 or newer and NumPy. scikit-learn is needed by `compare`, `digits` and
their tests (which are skipped without it), and matplotlib by `--plot`.

| System | Requirements | Run |
|---|---|---|
| Linux | `python3 -m pip install numpy scikit-learn matplotlib` | `python3 -m neuralnet train` |
| macOS | `python3 -m pip install numpy scikit-learn matplotlib` | `python3 -m neuralnet train` |
| Windows | `py -m pip install numpy scikit-learn matplotlib` | `py -m neuralnet train` |

`python3 -m unittest discover -s tests` runs the unit tests; `sh tests/run-tests.sh` runs everything and
also needs ruff. These native commands were not run for this README: every command was checked in the
container, with Python 3.14, NumPy 2.5.5, scikit-learn 1.9.1 and matplotlib 3.11.2.

### Commands

| Command | Step | What it shows |
|---|---|---|
| `neuron` | 1 | $z = \mathbf{w}\cdot\mathbf{x} + b$ and $\sigma(z)$ for one cat, term by term |
| `descent` | 2 | gradient descent for the neuron: the loss, weights and accuracy per epoch, and a chart |
| `forward` | 3 | each layer of the 4-3-2 network: $W$, $\mathbf{b}$, $\mathbf{z}$ and $\mathbf{a}$, for one sample and for a batch |
| `backprop` | 4 | the deltas and gradients of one sample, those of a batch, and that the second are the mean of the first |
| `gradcheck` | 5 | every gradient array of every layer against central differences; `--all` tries every activation and loss |
| `train` | 6 | training the 4-3-2 network: the loss and accuracy per epoch, a chart and the confusion table |
| `boundary` | beyond | the decision boundary on the donut at several epochs, drawn with characters |
| `experiments` | beyond | learning rates and momenta from the same initial weights |
| `compare` | beyond | the same training in scikit-learn, epoch by epoch, weight for weight |
| `digits` | beyond | a 64-32-10 network on the 8x8 handwritten digits |

| Option | Meaning | Default |
|---|---|---|
| `--seed N` | seed of the initial weights | 1 |
| `--epochs N`, `--learning-rate` (`--eta`) | how long and how large a step | depends on the command |
| `--momentum`, `--batch-size`, `--shuffle` | `train`: the optimiser | 0, 20, off |
| `--loss bce\|mse` | `descent`: cross-entropy or squared error | bce |
| `--sizes`, `--hidden`, `--output`, `--loss`, `--all` | `gradcheck`: the network to check | 4,3,2, sigmoid, sigmoid, bce |
| `--sample N`, `--batch N` | `neuron`, `forward`, `backprop`: which sample, how many in the batch | 4 or 0; 4 or 8 |
| `--plot FILE` | `descent`, `train`, `boundary`, `experiments`: also save a chart as SVG or PNG | none |
| `--save FILE` | `train`: write the trained network as JSON | none |
| `--no-color` | no colours; the `NO_COLOR` variable does the same | colours on a terminal |

### Example

```text
$ python -m neuralnet neuron
Step 1: one neuron with a sigmoid activation
  z = w . x + b        a = sigmoid(z) = 1 / (1 + e^-z)
  The output a is read as the probability of class 1; a >= 0.5 means class 1.

Sample 4 of 'treats' (Whiskers: purrs with treats, hisses at the vacuum cleaner)
  treats 1, vacuum 42 dB -> purrs
  x (standardised) = [ -0.7532  -1.1482 ]
  w = [ 2.5000  -1.2500 ]    b = 1.0000

Forward computation
  z = (2.5000)(-0.7532) + (-1.2500)(-1.1482) + (1.0000) = 0.5522
  a = sigmoid(0.5522) = 1 / (1 + e^-0.5522) = 0.6347
  The neuron says: purrs (right)
```

```text
$ python -m neuralnet train
Step 6: training the 4-3-2 network
  Data: 'mood', 200 samples; Whiskers: rested and in a quiet house, or tired but well fed, then purrs.
  Network(4-3-2, hidden=sigmoid, output=sigmoid, loss=bce), eta = 0.5, momentum = 0, batches of 20.

Loss over the whole set, and accuracy
  epoch    loss  accuracy
      0  1.4500     48.0%
     40  0.7560     81.0%
     80  0.3318     96.5%
    ...
    400  0.1425     98.0%
```

As a package:

```python
from neuralnet import Network, train, one_hot, check_gradients

net = Network([4, 3, 2], hidden="sigmoid", output="sigmoid", seed=1)
history = train(net, X, one_hot(labels, 2), epochs=400, learning_rate=0.5, batch_size=20)
worst = max(check.error for check in check_gradients(net, X[:10], one_hot(labels[:10], 2)))
```

## Concepts

**The data.** Whiskers is an invented cat. In `treats` it purrs when it got treats and the vacuum
cleaner is quiet, which is almost a straight line in the plane of those two features, so one neuron is
enough. In `mood` it purrs when it slept more than six hours and the house is quieter than 60 dB, or when
it slept less but got three treats or more; brushing does not matter to it. No straight line separates
that, so the 4-3-2 network needs its hidden layer. The features are standardised before training.

**Step 1, one neuron.** A weighted sum of the inputs and a bias goes through the sigmoid, which turns any
number into a probability:

```math
z = \mathbf{w} \cdot \mathbf{x} + b, \qquad a = \sigma(z) = \frac{1}{1 + e^{-z}}, \qquad \sigma'(z) = \sigma(z)\,(1 - \sigma(z))
```

**Step 2, gradient descent.** The binary cross-entropy measures how far the outputs are from the labels
$`y \in \{0, 1\}`$ over $n$ samples. Its derivative with respect to $z$ is simply $a - y$, so the gradient
is short, and each epoch moves the weights a step $\eta$ against it:

$$
L = -\frac{1}{n} \sum_{i=1}^{n} \left[ y_i \ln a_i + (1 - y_i) \ln (1 - a_i) \right], \qquad
\frac{\partial L}{\partial \mathbf{w}} = \frac{1}{n} X^{\top} (\mathbf{a} - \mathbf{y}), \qquad
\frac{\partial L}{\partial b} = \frac{1}{n} \sum_{i} (a_i - y_i)
$$

```math
\mathbf{w} \leftarrow \mathbf{w} - \eta \, \frac{\partial L}{\partial \mathbf{w}}, \qquad b \leftarrow b - \eta \, \frac{\partial L}{\partial b}
```

**Step 3, forward computation.** With the samples as the rows of $A^{[0]} = X$, layer $l$ multiplies by
its weight matrix $W^{[l]}$, of shape (units of layer $l-1$) × (units of layer $l$), adds its bias and
applies its activation. For the 4-3-2 network, $W^{[1]}$ is 4×3 and $W^{[2]}$ is 3×2:

```math
Z^{[l]} = A^{[l-1]} W^{[l]} + \mathbf{b}^{[l]}, \qquad A^{[l]} = f\!\left(Z^{[l]}\right), \qquad l = 1, 2
```

**Step 4, backpropagation.** The chain rule, applied from the output back. For one sample with column
vectors, $\boldsymbol{\delta}^{[l]} = \partial L / \partial \mathbf{z}^{[l]}$; with a sigmoid output and the
cross-entropy, $\boldsymbol{\delta}^{[2]} = \mathbf{a}^{[2]} - \mathbf{y}$:

```math
\boldsymbol{\delta}^{[l]} = \left( W^{[l+1]} \boldsymbol{\delta}^{[l+1]} \right) \odot f'\!\left(\mathbf{z}^{[l]}\right), \qquad
\frac{\partial L}{\partial W^{[l]}} = \mathbf{a}^{[l-1]} \left(\boldsymbol{\delta}^{[l]}\right)^{\top}, \qquad
\frac{\partial L}{\partial \mathbf{b}^{[l]}} = \boldsymbol{\delta}^{[l]}
```

For a batch, the rows of $\Delta^{[l]}$ are the deltas of the samples, divided by $n$ at the output, and
the outer products become one matrix product each. The batch gradient is the mean of the gradients of its
samples, which `backprop` checks:

```math
\Delta^{[2]} = \frac{1}{n}\left(A^{[2]} - Y\right), \qquad
\Delta^{[l]} = \left( \Delta^{[l+1]} W^{[l+1]\top} \right) \odot f'\!\left(Z^{[l]}\right), \qquad
\frac{\partial L}{\partial W^{[l]}} = A^{[l-1]\top} \Delta^{[l]}
```

**Step 5, gradient checking.** Each parameter is moved by $\pm h$ and the loss recomputed. The central
difference has an error of order $h^2$, and the relative error between it and the analytic gradient is
about $10^{-8}$ when backpropagation is right and near 1 when it is wrong:

```math
\frac{\partial L}{\partial \theta_j} \approx \frac{L(\theta + h\,\mathbf{e}_j) - L(\theta - h\,\mathbf{e}_j)}{2h}, \qquad
\text{error} = \frac{|g - \tilde g|}{|g| + |\tilde g|}
```

**Step 6, training.** Mini-batches of 20 samples, $\eta = 0.5$, 400 epochs: the loss on `mood` falls from
1.45 to 0.14 and the accuracy rises from 48 % to 98 %. The initial weights are drawn from
$U(-r, r)$ with $`r = \sqrt{2 / (\text{fan}_\text{in} + \text{fan}_\text{out})}`$ for sigmoid networks (Glorot's
rule, with the factor scikit-learn uses), so that no unit starts saturated.

**Momentum.** `--momentum` keeps a velocity that accumulates the past steps, which crosses flat regions
faster: $\mathbf{v} \leftarrow \mu \mathbf{v} - \eta \mathbf{g}$, $\theta \leftarrow \theta + \mathbf{v}$.

The full explanation, with a worked example of every step, is in
[Neural networks](../notes/neural-networks.md).

## Tests

`./run artificial-intelligence/neural-networks test` runs [tests/run-tests.sh](tests/run-tests.sh), which
prints one line per check with what it demonstrates:

- `ruff format --check` and `ruff check`;
- the unit tests of [tests/](tests/) (`python -m unittest`): the neuron and a small network worked by hand,
  the derivative of every activation, the batch gradient as the mean of the sample gradients, the gradient
  check of every layer for 18 networks (4 hidden activations × 4 output layers and losses, and two deeper
  ones), a deliberately wrong gradient that the check must catch, training that lowers the loss on fixed
  seeds, momentum, shuffling, the JSON file;
- the comparison with scikit-learn ([tests/test_sklearn.py](tests/test_sklearn.py)): the same weights give
  the same probabilities, and the same training gives the same weights after every epoch, within
  $10^{-10}$, for the 4-3-2 network and for a softmax network on the digits;
- end-to-end runs of each command, compared with [tests/expected/](tests/expected/), or, where the
  output holds differences of the order of the rounding error, checked for their verdict line;
- the demo, which must play to the end.

A failure prints the difference with the expected file, or the output of the command that failed.
`sh tests/run-tests.sh --record` rewrites the expected files from what the program prints now.

## Limitations

- Only fully connected networks with one activation for all the hidden layers; no convolutions, no
  regularisation, no dropout, no early stopping and no optimiser other than gradient descent with
  momentum.
- The softmax output works only with the cross-entropy, where its Jacobian is not needed.
- The gradient check takes two forward passes per parameter, so it is meant for small networks: the
  4-3-2 network has 23 parameters, the digits network about 2,400.
- The expected files were recorded in the container on an x86-64 machine. The losses printed with four
  decimals should not change elsewhere, but another processor or BLAS library may round differently, and
  a character on the edge of a decision boundary could change.
- The native commands of the table were not run for this README; only the container runs were checked.
- The digits come from scikit-learn, so `digits` and `compare --problem digits` need it installed.

## Beyond the assignment

- **The decision boundary as training goes**: `python -m neuralnet boundary` draws, with characters, the
  class the network gives to each point of the plane at several epochs, next to the real donut;
  `--plot build/boundary.svg` draws the probability and the points with matplotlib.
- **A comparison with a library, weight for weight**: `python -m neuralnet compare` starts scikit-learn's
  `MLPClassifier` from the same weights, trains both with the same mini-batches and momentum, and prints the
  largest difference between the weights after each epoch (about $10^{-15}$); `--problem digits` does the
  same with a softmax network of 64-32-10 units.
- **Learning rate and momentum experiments**: `python -m neuralnet experiments` trains the same network
  from the same weights with $`\eta \in \{0.5, 2, 30\}`$ and $`\mu \in \{0, 0.5, 0.9\}`$, and shows when each
  reaches a loss of 0.5; with $\eta = 30$ the steps overshoot and the loss stays high.
- **Squared error against cross-entropy**: `python -m neuralnet descent --loss mse` keeps the factor
  $\sigma'(z)$ in the gradient, and the same neuron learns more slowly.
- **The 8x8 digits**: `python -m neuralnet digits` trains a 64-32-10 network on the digits that come with
  scikit-learn, prints the confusion table of the test set and draws some of the mistakes.
- **Every activation and loss**: tanh, ReLU and identity hidden layers; sigmoid, softmax and identity
  output layers; `gradcheck --all` checks every combination.
- **A package and a file format**: `Network.save` and `Network.load` keep a trained network as JSON, and
  the package is imported as shown above.

## References

- RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010.
- LUGER, G. F. Artificial intelligence: structures and strategies for complex problem solving. 6. ed. Addison-Wesley, 2008.
- COPPIN, B. Inteligência artificial. LTC, 2010.
- RUMELHART, D. E.; HINTON, G. E.; WILLIAMS, R. J. Learning representations by back-propagating errors. Nature, 323, 533-536, 1986. DOI 10.1038/323533a0.
- scikit-learn 1.9.1 documentation: MLPClassifier.

See [artificial intelligence references](../../docs/references/artificial-intelligence.md).
