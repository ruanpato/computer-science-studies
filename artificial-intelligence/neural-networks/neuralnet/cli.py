"""The command line: one command per step of the sequence, and the experiments beyond it."""

from __future__ import annotations

import argparse
import sys

import numpy as np

from neuralnet import data as datasets
from neuralnet.activations import ACTIVATIONS, sigmoid
from neuralnet.gradcheck import STEP, TOLERANCE, check_gradients
from neuralnet.losses import LOSSES
from neuralnet.network import Network, accuracy, one_hot
from neuralnet.neuron import Neuron
from neuralnet.training import train
from neuralnet.view import (
    Palette,
    class_map,
    digit_image,
    line_chart,
    matrix,
    number,
    side_by_side,
    table,
    wants_color,
)

DESCRIPTION = """\
Neural networks from scratch with NumPy, one step at a time: a single sigmoid neuron, gradient
descent, the forward computation of a 4-3-2 network, backpropagation for one sample and for a batch,
gradient checking by finite differences, and training on an invented problem."""

EXAMPLES = """\
steps, in order:
  python -m neuralnet neuron        1. one neuron with a sigmoid
  python -m neuralnet descent       2. gradient descent for that neuron, and its loss per epoch
  python -m neuralnet forward       3. the forward computation of a 4-3-2 network
  python -m neuralnet backprop      4. backpropagation, for one sample and then for a batch
  python -m neuralnet gradcheck     5. every gradient against finite differences
  python -m neuralnet train         6. training the 4-3-2 network, and its loss curve

beyond the steps:
  python -m neuralnet boundary      the decision boundary on the donut, as training goes
  python -m neuralnet experiments   learning rates and momentum
  python -m neuralnet compare       the same training in scikit-learn, weight for weight
  python -m neuralnet digits        a 64-32-10 network on the 8x8 digits of scikit-learn

Most commands take --plot FILE.svg to save a chart; --no-color or NO_COLOR turns colours off."""


class Printer:
    """Prints lines, with headings and colours chosen by the palette."""

    def __init__(self, palette: Palette) -> None:
        self.p = palette

    def __call__(self, *lines: str) -> None:
        for line in lines:
            print(line)

    def heading(self, text: str) -> None:
        print(self.p.paint("bold", text))

    def section(self, text: str) -> None:
        print()
        print(self.p.paint("head", text))

    def lines(self, lines: list[str]) -> None:
        for line in lines:
            print(line)


def _floats(text: str) -> list[float]:
    try:
        return [float(part) for part in text.split(",")]
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"{text!r} is not a comma-separated list of numbers"
        ) from None


def _ints(text: str) -> list[int]:
    try:
        values = [int(part) for part in text.split(",")]
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"{text!r} is not a comma-separated list of integers"
        ) from None
    if any(v < 0 for v in values):
        raise argparse.ArgumentTypeError("the values must not be negative")
    return values


def _positive(kind):
    def parse(text: str):
        try:
            value = kind(text)
        except ValueError:
            raise argparse.ArgumentTypeError(f"{text!r} is not a number") from None
        if value <= 0:
            raise argparse.ArgumentTypeError("the value must be positive")
        return value

    return parse


def _vector(values) -> str:
    return "[ " + "  ".join(number(v) for v in np.ravel(values)) + " ]"


def _checkpoints(epochs: int, count: int = 10) -> list[int]:
    step = max(1, epochs // count)
    marks = list(range(0, epochs + 1, step))
    if marks[-1] != epochs:
        marks.append(epochs)
    return marks


def _save_plot(out: Printer, path: str | None, make) -> None:
    if not path:
        return
    saved = make(path)
    out("", f"Chart saved to {saved}")


# Step 1


def cmd_neuron(args, out: Printer) -> int:
    data = datasets.treats()
    if not 0 <= args.sample < len(data.X):
        raise ValueError(f"the sample must be between 0 and {len(data.X) - 1}")
    x = data.X[args.sample]
    w = np.array(args.weights)
    if w.size != 2:
        raise ValueError("give two weights, one for treats and one for vacuum: --weights 2.5,-1.25")
    neuron = Neuron(w, args.bias)
    z = float(neuron.pre_activation(x))
    a = float(neuron.forward(x))
    guess = data.class_names[int(a >= 0.5)]

    out.heading("Step 1: one neuron with a sigmoid activation")
    out("  z = w . x + b        a = sigmoid(z) = 1 / (1 + e^-z)")
    out("  The output a is read as the probability of class 1; a >= 0.5 means class 1.")
    out.section(f"Sample {args.sample} of '{data.name}' ({data.description})")
    out(f"  {data.describe(args.sample)}")
    out(f"  x (standardised) = {_vector(x)}")
    out(f"  w = {_vector(w)}    b = {number(args.bias)}")
    out.section("Forward computation")
    terms = " + ".join(f"({number(wi)})({number(xi)})" for wi, xi in zip(w, x, strict=True))
    out(f"  z = {terms} + ({number(args.bias)}) = {number(z)}")
    out(f"  a = sigmoid({number(z)}) = 1 / (1 + e^{number(-z)}) = {number(a)}")
    verdict = "right" if guess == data.class_names[data.labels[args.sample]] else "wrong"
    out(f"  The neuron says: {out.p.paint('accent', guess)} ({verdict})")
    out.section("The sigmoid at a few points")
    rows = [[number(v, 1), number(float(sigmoid(np.array([v]))[0]))] for v in (-4, -2, 0, 2, 4)]
    out.lines(table(["z", "sigmoid(z)"], rows, ">>", out.p))
    return 0


# Step 2


def cmd_descent(args, out: Printer) -> int:
    data = datasets.treats()
    neuron = Neuron.random(2, seed=args.seed, loss=args.loss)
    marks = set(_checkpoints(args.epochs))
    rows = []

    def row(epoch: int, n: Neuron, loss: float) -> list[str]:
        acc = float((n.predict(data.X) == data.labels).mean())
        return [epoch, number(loss), *(number(v) for v in n.weights), number(n.bias), f"{acc:.1%}"]

    rows.append(row(0, neuron, neuron.loss(data.X, data.labels)))
    history: list[float] = []

    def callback(epoch: int, n: Neuron) -> None:
        if epoch in marks:
            rows.append(row(epoch, n, n.loss(data.X, data.labels)))

    history = neuron.train(data.X, data.labels, args.epochs, args.learning_rate, callback)

    out.heading("Step 2: gradient descent for one neuron")
    if args.loss == "bce":
        out("  L = -1/n sum [y log a + (1 - y) log(1 - a)]        (binary cross-entropy)")
        out("  dL/dz = (a - y) / n,  dL/dw = X^T dL/dz,  dL/db = sum of dL/dz")
    else:
        out("  L = 1/(2n) sum (a - y)^2                            (squared error)")
        out("  dL/dz = (a - y) a (1 - a) / n,  dL/dw = X^T dL/dz,  dL/db = sum of dL/dz")
    out(f"  w <- w - eta dL/dw,  b <- b - eta dL/db,  with eta = {args.learning_rate:g}")
    out(f"  Data: '{data.name}', {len(data.X)} samples; {data.description}.")
    out.section("Loss per epoch")
    out.lines(
        table(["epoch", "loss", "w_treats", "w_vacuum", "b", "accuracy"], rows, ">>>>>>", out.p)
    )
    out("")
    out.lines(line_chart({"loss": history}, out.p))
    out("")
    out(
        f"  The loss fell from {number(history[0])} to {number(history[-1])} in {args.epochs} epochs."
    )
    out(
        "  The weight of treats is positive and the weight of the vacuum negative: more treats, "
        "more purring."
    )

    def plot(path):
        from neuralnet.plots import save_loss_plot

        return save_loss_plot({"one neuron": history}, path, "Gradient descent for one neuron")

    _save_plot(out, args.plot, plot)
    return 0


# Step 3


def _mood_network(seed: int) -> Network:
    return Network([4, 3, 2], hidden="sigmoid", output="sigmoid", seed=seed)


def _show_layers(out: Printer, net: Network, x: np.ndarray) -> None:
    trace = net.forward_trace(x)
    out.lines(matrix("a[0] = x", trace.a[0]))
    for layer in range(1, net.depth + 1):
        f = net.activation(layer)
        out.section(
            f"Layer {layer}: {net.sizes[layer - 1]} -> {net.sizes[layer]} units, {f.name} {f.formula}"
        )
        out.lines(matrix(f"W[{layer}]", net.weights[layer - 1]))
        out.lines(matrix(f"b[{layer}]", net.biases[layer - 1]))
        out.lines(
            matrix(f"z[{layer}] = a[{layer - 1}] W[{layer}] + b[{layer}]", trace.z[layer - 1])
        )
        out.lines(matrix(f"a[{layer}] = {f.name}(z[{layer}])", trace.a[layer]))


def cmd_forward(args, out: Printer) -> int:
    data = datasets.mood()
    if not 0 <= args.sample < len(data.X):
        raise ValueError(f"the sample must be between 0 and {len(data.X) - 1}")
    net = _mood_network(args.seed)
    x = data.X[args.sample]
    out.heading("Step 3: forward computation of a 4-3-2 multilayer perceptron")
    out("  Z[l] = A[l-1] W[l] + b[l]      A[l] = f(Z[l])      A[0] = X")
    out(
        "  Each row of A is a sample; W[l] has one row per unit of layer l-1 and one column per unit"
    )
    out(f"  of layer l. The weights are Glorot's uniform initialisation with seed {args.seed}.")
    out.section(f"Sample {args.sample} of '{data.name}' ({data.description})")
    out(f"  {data.describe(args.sample)}")
    _show_layers(out, net, x)
    probabilities = net.forward(x)[0]
    guess = data.class_names[int(probabilities.argmax())]
    out.section("Output")
    for name, value in zip(data.class_names, probabilities, strict=True):
        out(f"  {name:<8} {number(value)}")
    out(
        f"  The untrained network says {guess}; the cat {data.class_names[data.labels[args.sample]]}."
    )
    batch = data.X[: args.batch]
    out.section(f"The same computation for a batch: the first {len(batch)} samples as rows")
    out.lines(matrix("A[2], one row per sample", net.forward(batch)))
    out(f"  Row {args.sample} matches the output above." if args.sample < len(batch) else "")
    return 0


# Step 4


def cmd_backprop(args, out: Printer) -> int:
    data = datasets.mood()
    net = _mood_network(args.seed)
    x, y = data.X[args.sample], data.one_hot()[args.sample]
    trace = net.forward_trace(x)
    grads = net.backward_sample(x, y)

    out.heading("Step 4: backpropagation")
    out(
        "  With a sigmoid output and the binary cross-entropy, dL/dz of the output is a - y. Going back:"
    )
    out("  delta[l] = (delta[l+1] W[l+1]^T) * f'(z[l])      dL/dW[l] = a[l-1]^T delta[l]")
    out("  dL/db[l] = delta[l]                              f'(z) = sigmoid(z) (1 - sigmoid(z))")
    out.section(f"One sample: sample {args.sample}, {data.describe(args.sample)}")
    out(f"  loss = {number(net.loss(x, y))}")
    out.lines(matrix("y", y))
    out.lines(matrix("a[2]", trace.a[2]))
    delta2 = trace.a[2][0] - y
    out.lines(matrix("delta[2] = a[2] - y", delta2))
    out.lines(matrix("dL/dW[2] = a[1]^T delta[2]", grads.weights[1]))
    out.lines(matrix("dL/db[2] = delta[2]", grads.biases[1]))
    derivative = net.hidden.derivative(trace.z[0])
    out.lines(matrix("f'(z[1])", derivative))
    out.lines(matrix("delta[1] = (delta[2] W[2]^T) * f'(z[1])", grads.biases[0]))
    out.lines(matrix("dL/dW[1] = a[0]^T delta[1]", grads.weights[0]))

    batch_x, batch_y = data.X[: args.batch], data.one_hot()[: args.batch]
    loss, batch = net.gradients(batch_x, batch_y)
    out.section(f"A batch: the first {len(batch_x)} samples, as the rows of X")
    out("  Delta[2] = (A[2] - Y) / n, and the same formulas with matrices; dL/db sums the rows.")
    out(f"  loss = {number(loss)} (the mean over the batch)")
    out.lines(matrix("dL/dW[2]", batch.weights[1]))
    out.lines(matrix("dL/db[2]", batch.biases[1]))
    out.lines(matrix("dL/dW[1]", batch.weights[0]))
    out.lines(matrix("dL/db[1]", batch.biases[0]))
    per_sample = [
        net.backward_sample(xi, yi).flat() for xi, yi in zip(batch_x, batch_y, strict=True)
    ]
    difference = float(np.abs(np.mean(per_sample, axis=0) - batch.flat()).max())
    agrees = difference < 1e-12
    verdict = out.p.paint("good", "yes") if agrees else out.p.paint("bad", f"no ({difference:.1e})")
    out("")
    out(
        f"  Is the batch gradient the mean of the {len(batch_x)} one-sample gradients, within 1e-12? {verdict}"
    )
    return 0 if agrees else 1


# Step 5


def _gradcheck_table(out: Printer, checks, tolerance: float) -> bool:
    rows, styles = [], []
    for c in checks:
        ok = c.passed(tolerance)
        rows.append(
            [
                c.layer,
                c.name,
                "x".join(map(str, c.shape)),
                f"{np.abs(c.analytic).max():.3e}",
                f"{c.max_abs_difference:.1e}",
                f"{c.error:.1e}",
                "ok" if ok else "WRONG",
            ]
        )
        styles.append("good" if ok else "bad")
    headers = ["layer", "param", "shape", "largest |grad|", "largest |diff|", "rel. error", ""]
    out.lines(table(headers, rows, "><<>>><", out.p, styles))
    return all(c.passed(tolerance) for c in checks)


COMBINATIONS = [
    (hidden, output, loss)
    for hidden in ("sigmoid", "tanh", "relu")
    for output, loss in (
        ("sigmoid", "bce"),
        ("softmax", "ce"),
        ("sigmoid", "mse"),
        ("identity", "mse"),
    )
]


def cmd_gradcheck(args, out: Printer) -> int:
    data = datasets.mood()
    sizes = args.sizes
    rng = np.random.default_rng(args.seed)
    out.heading("Step 5: every gradient against central finite differences")
    out("  dL/dtheta_j ~ (L(theta + h e_j) - L(theta - h e_j)) / 2h")
    out("  relative error = |analytic - numerical| / (|analytic| + |numerical|)")
    out(f"  h = {args.step:g}; an error up to {args.tolerance:g} passes.")

    def inputs(net: Network, n: int):
        if sizes[0] == 4:
            X = data.X[:n]
        else:
            X = rng.normal(size=(n, sizes[0]))
        labels = rng.integers(0, sizes[-1], n) if sizes[-1] > 1 else rng.integers(0, 2, n)
        Y = one_hot(labels, sizes[-1]) if sizes[-1] > 1 else labels.reshape(-1, 1).astype(float)
        return X, Y

    if args.all:
        out.section(
            f"Every activation and loss, network {'-'.join(map(str, sizes))}, a batch of {args.batch}"
        )
        rows, styles, passed = [], [], True
        for hidden, output, loss in COMBINATIONS:
            net = Network(sizes, hidden, output, loss, seed=args.seed)
            X, Y = inputs(net, args.batch)
            checks = check_gradients(net, X, Y, args.step)
            worst = max(c.error for c in checks)
            ok = all(c.passed(args.tolerance) for c in checks)
            passed &= ok
            rows.append(
                [hidden, output, loss, len(checks), f"{worst:.1e}", "ok" if ok else "WRONG"]
            )
            styles.append("good" if ok else "bad")
        out.lines(
            table(
                ["hidden", "output", "loss", "arrays", "worst error", ""],
                rows,
                "<<<>><",
                out.p,
                styles,
            )
        )
    else:
        net = Network(sizes, args.hidden, args.output, args.loss, seed=args.seed)
        out(f"  Network {net}.")
        X, Y = inputs(net, args.batch)
        out.section("One sample, through backward_sample (vectors and outer products)")
        passed = _gradcheck_table(
            out, check_gradients(net, X[0], Y[0], args.step, per_sample=True), args.tolerance
        )
        out.section(f"A batch of {len(X)} samples, through gradients (matrices)")
        passed &= _gradcheck_table(out, check_gradients(net, X, Y, args.step), args.tolerance)
    out("")
    if passed:
        out("  " + out.p.paint("good", "Every analytic gradient agrees with the numerical one."))
        return 0
    out("  " + out.p.paint("bad", "Some gradients disagree: the backward pass has a mistake."))
    return 1


# Step 6


def _confusion(out: Printer, truth, guess, names: list[str]) -> None:
    k = len(names)
    counts = np.zeros((k, k), dtype=int)
    for t, g in zip(truth, guess, strict=True):
        counts[t, g] += 1
    rows = [[names[t], *counts[t]] for t in range(k)]
    out.lines(table(["truth \\ guess", *names], rows, "<" + ">" * k, out.p))


def cmd_train(args, out: Printer) -> int:
    data = datasets.mood()
    net = _mood_network(args.seed)
    marks = set(_checkpoints(args.epochs))
    rows = [
        [0, number(net.loss(data.X, data.one_hot())), f"{accuracy(net, data.X, data.labels):.1%}"]
    ]

    def callback(epoch: int, n: Network, history) -> None:
        if epoch in marks:
            rows.append([epoch, number(history.last), f"{accuracy(n, data.X, data.labels):.1%}"])

    history = train(
        net,
        data.X,
        data.one_hot(),
        args.epochs,
        args.learning_rate,
        args.momentum,
        args.batch_size,
        shuffle=args.shuffle,
        seed=args.seed,
        callback=callback,
    )
    out.heading("Step 6: training the 4-3-2 network")
    out(f"  Data: '{data.name}', {len(data.X)} samples; {data.description}.")
    batch = f"batches of {args.batch_size}" if args.batch_size else "the whole set in each step"
    out(
        f"  {net}, eta = {args.learning_rate:g}, momentum = {args.momentum:g}, {batch}"
        + (", shuffled" if args.shuffle else "")
        + "."
    )
    out.section("Loss over the whole set, and accuracy")
    out.lines(table(["epoch", "loss", "accuracy"], rows, ">>>", out.p))
    out("")
    out.lines(line_chart({"loss": history.losses}, out.p))
    out.section("What the trained network says")
    _confusion(out, data.labels, net.predict(data.X), data.class_names)
    out("")
    probabilities = net.forward(data.X[:4])
    for i in range(4):
        out(f"  {data.describe(i)}: P(purrs) = {number(probabilities[i, 1])}")
    out("")
    out(f"  The loss fell from {number(history.first)} to {number(history.last)}.")
    if args.save:
        net.save(args.save)
        out(f"  Network saved to {args.save}; Network.load reads it back.")

    def plot(path):
        from neuralnet.plots import save_loss_plot

        return save_loss_plot({"4-3-2 network": history.losses}, path, "Training the 4-3-2 network")

    _save_plot(out, args.plot, plot)
    return 0


# Beyond the steps


def cmd_boundary(args, out: Printer) -> int:
    data = datasets.donut()
    net = Network([2, args.hidden_units, 2], hidden="tanh", output="softmax", seed=args.seed)
    wanted = sorted(set(args.snapshots + [0]))
    if max(wanted) > args.epochs:
        raise ValueError(f"the snapshots must not go past --epochs {args.epochs}")
    snapshots = [(0, net.copy())]

    def callback(epoch: int, n: Network, history) -> None:
        if epoch in wanted:
            snapshots.append((epoch, n.copy()))

    history = train(
        net,
        data.X,
        data.one_hot(),
        args.epochs,
        0.3,
        0.9,
        30,
        shuffle=True,
        seed=args.seed,
        callback=callback,
    )
    out.heading("The decision boundary on the donut, as training goes")
    out(f"  Data: '{data.name}', {len(data.X)} points; {data.description}")
    out(f"  {net}, eta = 0.3, momentum = 0.9, shuffled batches of 30.")
    out("  # is dough and . is the hole or the crumbs, over the square [-1.5, 1.5]^2.")
    truth = (
        "the real donut",
        class_map(
            lambda p: (np.hypot(p[:, 0], p[:, 1]) >= 0.5) & (np.hypot(p[:, 0], p[:, 1]) <= 1.1),
            1.5,
            out.p,
        ),
    )
    panels = [truth] + [
        (
            f"epoch {epoch}: {accuracy(n, data.X, data.labels):.0%}",
            class_map(n.predict, 1.5, out.p),
        )
        for epoch, n in snapshots
    ]
    for start in range(0, len(panels), 2):
        out("")
        out.lines(side_by_side(panels[start : start + 2]))
    out("")
    out(f"  The loss fell from {number(history.first)} to {number(history.last)}.")

    def plot(path):
        from neuralnet.plots import save_boundary_plot

        return save_boundary_plot(snapshots, data, path)

    _save_plot(out, args.plot, plot)
    return 0


def cmd_experiments(args, out: Printer) -> int:
    data = datasets.mood()
    Y = data.one_hot()
    out.heading("Learning rate and momentum")
    out("  The 4-3-2 network on 'mood', full batch, from the same initial weights each time.")
    out("  v <- mu v - eta g,  theta <- theta + v;  mu = 0 is plain gradient descent.")
    rows, curves = [], {}
    for rate in args.rates:
        for momentum in args.momenta:
            net = _mood_network(args.seed)
            history = train(net, data.X, Y, args.epochs, rate, momentum)
            reached = next((e for e, v in enumerate(history.losses) if v < args.target), None)
            rows.append(
                [
                    f"{rate:g}",
                    f"{momentum:g}",
                    number(history.losses[min(50, args.epochs)]),
                    number(history.last),
                    reached if reached is not None else "-",
                    f"{accuracy(net, data.X, data.labels):.1%}",
                ]
            )
            curves[f"eta {rate:g}, mu {momentum:g}"] = history.losses
    out.section(f"{args.epochs} epochs")
    headers = [
        "eta",
        "mu",
        f"loss at {min(50, args.epochs)}",
        "final loss",
        f"first epoch < {args.target:g}",
        "accuracy",
    ]
    out.lines(table(headers, rows, ">>>>>>", out.p))
    middle = args.rates[len(args.rates) // 2]
    chosen = {k: v for k, v in curves.items() if k.startswith(f"eta {middle:g},")}
    out.section(f"The loss with eta = {middle:g} and each momentum")
    out.lines(line_chart(chosen, out.p))
    out("")
    out(
        "  A larger step or more momentum reaches the target in fewer epochs, up to a point: steps",
        "  that are too large overshoot the valleys of the loss, which then stays high or rises.",
    )

    def plot(path):
        from neuralnet.plots import save_loss_plot

        return save_loss_plot(curves, path, "Learning rate and momentum", log=True)

    _save_plot(out, args.plot, plot)
    return 0


def cmd_compare(args, out: Printer) -> int:
    from neuralnet.compare import compare_with_sklearn

    if args.problem == "mood":
        data = datasets.mood()
        net = _mood_network(args.seed)
        X, Y = data.X, data.one_hot()
        settings = {"learning_rate": 0.5, "momentum": 0.9, "batch_size": 32}
        X_test, y_test = None, None
    else:
        X, labels, X_test, y_test = datasets.digits()
        net = Network([64, 32, 10], hidden="tanh", output="softmax", seed=args.seed)
        Y = one_hot(labels, 10)
        settings = {"learning_rate": 0.1, "momentum": 0.9, "batch_size": 64}
    result = compare_with_sklearn(net, X, Y, epochs=args.epochs, **settings)
    out.heading("The same training here and in scikit-learn, weight for weight")
    out(f"  {net} on '{args.problem}', {len(X)} training samples.")
    out(
        f"  Both start from the same weights: eta = {settings['learning_rate']}, momentum = "
        f"{settings['momentum']}, batches of {settings['batch_size']}, no shuffling, no regularisation."
    )
    out.section("After each epoch")
    rows = [
        [e + 1, number(a, 6), number(b, 6), f"{d:.1e}"]
        for e, (a, b, d) in enumerate(
            zip(result.ours_loss, result.library_loss, result.max_weight_difference, strict=True)
        )
    ]
    out.lines(
        table(["epoch", "loss here", "loss sklearn", "largest |weight diff|"], rows, ">>>>", out.p)
    )
    same = result.worst < 1e-9
    out("")
    if X_test is not None:
        ours = accuracy(result.ours, X_test, y_test)
        theirs = float(result.library.score(X_test, y_test))
        out(f"  Test accuracy: {ours:.1%} here, {theirs:.1%} in scikit-learn.")
    verdict = out.p.paint("good", "yes") if same else out.p.paint("bad", f"no ({result.worst:.1e})")
    out(f"  Do the weights agree within 1e-9 after every epoch? {verdict}")
    return 0 if same else 1


def cmd_digits(args, out: Printer) -> int:
    X, labels, X_test, y_test = datasets.digits()
    net = Network([64, args.hidden_units, 10], hidden="tanh", output="softmax", seed=args.seed)
    history = train(
        net, X, one_hot(labels, 10), args.epochs, 0.1, 0.9, 64, shuffle=True, seed=args.seed
    )
    guess = net.predict(X_test)
    out.heading("A 64-32-10 network on the 8x8 handwritten digits of scikit-learn")
    out(f"  {len(X)} training and {len(X_test)} test images, pixels scaled to [0, 1].")
    out(f"  {net}, eta = 0.1, momentum = 0.9, shuffled batches of 64, {args.epochs} epochs.")
    out.section("Loss over the training set")
    out.lines(line_chart({"loss": history.losses}, out.p, height=8, log=True))
    out("")
    out(
        f"  Accuracy: {accuracy(net, X, labels):.1%} on the training set, {float((guess == y_test).mean()):.1%} on the test set."
    )
    out.section("Test set: truth in rows, guesses in columns")
    _confusion(out, y_test, guess, [str(d) for d in range(10)])
    wrong = np.flatnonzero(guess != y_test)[:3]
    if len(wrong):
        out.section("Some of the mistakes")
        out.lines(
            side_by_side(
                [(f"a {y_test[i]}, read as {guess[i]}", digit_image(X_test[i])) for i in wrong]
            )
        )
    return 0


# The parser


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument(
        "--no-color", action="store_true", help="no colours (NO_COLOR does the same)"
    )
    common.add_argument(
        "--seed", type=int, default=1, help="seed of the initial weights (default 1)"
    )

    plot = argparse.ArgumentParser(add_help=False)
    plot.add_argument("--plot", metavar="FILE", help="also save a chart, as .svg or .png")

    parser = argparse.ArgumentParser(
        prog="python -m neuralnet",
        description=DESCRIPTION,
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        parents=[common],
    )
    sub = parser.add_subparsers(dest="command", metavar="command")

    p = sub.add_parser("neuron", parents=[common], help="1. one neuron with a sigmoid")
    p.add_argument("--sample", type=int, default=4, help="which sample of 'treats' (default 4)")
    p.add_argument(
        "--weights",
        type=_floats,
        default=[2.5, -1.25],
        help="w_treats,w_vacuum (default 2.5,-1.25)",
    )
    p.add_argument("--bias", type=float, default=1.0, help="b (default 1)")
    p.set_defaults(handler=cmd_neuron)

    p = sub.add_parser("descent", parents=[common, plot], help="2. gradient descent for one neuron")
    p.add_argument("--epochs", type=_positive(int), default=60, help="default 60")
    p.add_argument(
        "--learning-rate", "--eta", type=_positive(float), default=0.5, help="default 0.5"
    )
    p.add_argument("--loss", choices=["bce", "mse"], default="bce", help="default bce")
    p.set_defaults(handler=cmd_descent)

    p = sub.add_parser(
        "forward", parents=[common], help="3. forward computation of a 4-3-2 network"
    )
    p.add_argument("--sample", type=int, default=0, help="which sample of 'mood' (default 0)")
    p.add_argument(
        "--batch", type=_positive(int), default=4, help="samples in the batch (default 4)"
    )
    p.set_defaults(handler=cmd_forward)

    p = sub.add_parser(
        "backprop", parents=[common], help="4. backpropagation, one sample and a batch"
    )
    p.add_argument("--sample", type=int, default=0, help="which sample of 'mood' (default 0)")
    p.add_argument(
        "--batch", type=_positive(int), default=8, help="samples in the batch (default 8)"
    )
    p.set_defaults(handler=cmd_backprop)

    p = sub.add_parser(
        "gradcheck", parents=[common], help="5. gradients against finite differences"
    )
    p.add_argument("--sizes", type=_ints, default=[4, 3, 2], help="units per layer (default 4,3,2)")
    p.add_argument(
        "--hidden", choices=[n for n, a in ACTIVATIONS.items() if a.hidden], default="sigmoid"
    )
    p.add_argument("--output", choices=list(ACTIVATIONS), default="sigmoid")
    p.add_argument(
        "--loss", choices=list(LOSSES), default=None, help="default: the one that suits --output"
    )
    p.add_argument(
        "--batch", type=_positive(int), default=10, help="samples in the batch (default 10)"
    )
    p.add_argument("--step", type=_positive(float), default=STEP, help=f"h (default {STEP:g})")
    p.add_argument(
        "--tolerance", type=_positive(float), default=TOLERANCE, help=f"default {TOLERANCE:g}"
    )
    p.add_argument("--all", action="store_true", help="every hidden activation, output and loss")
    p.set_defaults(handler=cmd_gradcheck)

    p = sub.add_parser("train", parents=[common, plot], help="6. train the 4-3-2 network")
    p.add_argument("--epochs", type=_positive(int), default=400, help="default 400")
    p.add_argument(
        "--learning-rate", "--eta", type=_positive(float), default=0.5, help="default 0.5"
    )
    p.add_argument("--momentum", type=float, default=0.0, help="default 0")
    p.add_argument("--batch-size", type=_positive(int), default=20, help="default 20")
    p.add_argument("--shuffle", action="store_true", help="shuffle the samples in each epoch")
    p.add_argument("--save", metavar="FILE", help="write the trained network as JSON")
    p.set_defaults(handler=cmd_train)

    p = sub.add_parser(
        "boundary", parents=[common, plot], help="the decision boundary on the donut"
    )
    p.add_argument("--epochs", type=_positive(int), default=400, help="default 400")
    p.add_argument(
        "--snapshots",
        type=_ints,
        default=[20, 100, 400],
        help="epochs to draw (default 20,100,400)",
    )
    p.add_argument("--hidden-units", type=_positive(int), default=8, help="default 8")
    p.set_defaults(handler=cmd_boundary)

    p = sub.add_parser("experiments", parents=[common, plot], help="learning rate and momentum")
    p.add_argument("--epochs", type=_positive(int), default=300, help="default 300")
    p.add_argument("--rates", type=_floats, default=[0.5, 2.0, 30.0], help="default 0.5,2,30")
    p.add_argument("--momenta", type=_floats, default=[0.0, 0.5, 0.9], help="default 0,0.5,0.9")
    p.add_argument("--target", type=float, default=0.5, help="the loss to reach (default 0.5)")
    p.set_defaults(handler=cmd_experiments)

    p = sub.add_parser("compare", parents=[common], help="the same training in scikit-learn")
    p.add_argument("--problem", choices=["mood", "digits"], default="mood")
    p.add_argument("--epochs", type=_positive(int), default=10, help="default 10")
    p.set_defaults(handler=cmd_compare)

    p = sub.add_parser("digits", parents=[common], help="a 64-32-10 network on the 8x8 digits")
    p.add_argument("--epochs", type=_positive(int), default=30, help="default 30")
    p.add_argument("--hidden-units", type=_positive(int), default=32, help="default 32")
    p.set_defaults(handler=cmd_digits)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "handler", None):
        parser.print_help()
        return 0
    out = Printer(Palette(wants_color(args.no_color, sys.stdout)))
    try:
        return args.handler(args, out)
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        print(f"Try: python -m neuralnet {args.command} --help", file=sys.stderr)
        return 2
    except ImportError as error:
        print(
            f"error: {error.name} is needed for this command and is not installed.", file=sys.stderr
        )
        print(
            "Try it in the container: ./run artificial-intelligence/neural-networks shell",
            file=sys.stderr,
        )
        return 2
