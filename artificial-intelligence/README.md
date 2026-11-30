**English** · [Português](README.pt-BR.md)

# Artificial intelligence

Neural networks built from matrix operations, one step at a time: a neuron, gradient descent, a multilayer
perceptron, backpropagation and gradient checking, each step a command that prints its formulas next to
its numbers. Each folder below is a work of its own, with its README and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [neural-networks](neural-networks/README.md) | the `neuralnet` package in Python and NumPy: a sigmoid neuron and gradient descent, the forward computation of a 4-3-2 network, backpropagation for one sample and for a batch, the check of every gradient by central differences, training on invented data, the decision boundary as training goes, learning-rate and momentum experiments, a weight-for-weight comparison with scikit-learn and a network for the 8x8 digits | `python` |

From the root of the repository:

```sh
./run artificial-intelligence/neural-networks test          # ruff, the unit tests and the end-to-end runs
./run artificial-intelligence/neural-networks demo          # every step, without input
./run artificial-intelligence/neural-networks run train     # train the 4-3-2 network and print its loss curve
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of each work gives the native
commands.

## Concepts

| Note | What it explains |
|---|---|
| [Neural networks](notes/neural-networks.md) | the neuron and the sigmoid, the cross-entropy and gradient descent, the multilayer perceptron and its forward computation with matrices, backpropagation for one sample and for a batch, gradient checking by central differences, and momentum, with a worked example of each from the outputs of the work |

The books and papers are in the [artificial intelligence references](../docs/references/artificial-intelligence.md).
