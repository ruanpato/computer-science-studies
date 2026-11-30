"""The multilayer perceptron: forward computation, backpropagation for one sample and for batches,
gradient checking of every layer, training and the JSON file."""

import itertools
import tempfile
import unittest
from pathlib import Path

import numpy as np

from neuralnet import (
    ACTIVATIONS,
    Network,
    accuracy,
    check_gradients,
    get_activation,
    numerical_gradient,
    one_hot,
    relative_error,
    sigmoid,
    softmax,
    train,
)
from neuralnet.data import donut, mood


class ActivationDerivativeTest(unittest.TestCase):
    def test_each_derivative_matches_finite_differences(self):
        z = np.array([-2.3, -0.7, 0.4, 1.9])  # away from the kink of the ReLU
        for name, activation in ACTIVATIONS.items():
            if not activation.hidden:
                continue
            with self.subTest(activation=name):
                numeric = (activation.value(z + 1e-6) - activation.value(z - 1e-6)) / 2e-6
                np.testing.assert_allclose(activation.derivative(z), numeric, atol=1e-8)

    def test_softmax_rows_sum_to_one_and_ignore_a_shift(self):
        z = np.array([[1.0, 2.0, 3.0], [1000.0, 1000.0, 1000.0]])
        s = softmax(z)
        np.testing.assert_allclose(s.sum(axis=1), [1.0, 1.0])
        np.testing.assert_allclose(s[0], softmax(z[0] + 50))
        np.testing.assert_allclose(s[1], [1 / 3] * 3)

    def test_unknown_names_are_refused(self):
        with self.assertRaises(ValueError):
            get_activation("swish")
        with self.assertRaises(ValueError):
            Network([2, 2], hidden="softmax")
        with self.assertRaises(ValueError):
            Network([2, 2], output="softmax", loss="mse")


class ForwardTest(unittest.TestCase):
    def test_shapes_of_a_4_3_2_network(self):
        net = Network([4, 3, 2], seed=1)
        self.assertEqual([w.shape for w in net.weights], [(4, 3), (3, 2)])
        self.assertEqual([b.shape for b in net.biases], [(3,), (2,)])
        self.assertEqual(net.parameter_count, 4 * 3 + 3 + 3 * 2 + 2)
        trace = net.forward_trace(np.zeros((5, 4)))
        self.assertEqual([a.shape for a in trace.a], [(5, 4), (5, 3), (5, 2)])

    def test_forward_by_hand(self):
        # Two inputs, two hidden units, one output, with weights small enough to follow on paper.
        net = Network(
            [2, 2, 1],
            weights=[[[0.5, -1.0], [0.25, 2.0]], [[1.0], [-1.0]]],
            biases=[[0.0, 0.5], [0.25]],
        )
        x = np.array([2.0, -1.0])
        z1 = np.array([0.5 * 2 + 0.25 * -1, -1.0 * 2 + 2.0 * -1 + 0.5])  # [0.75, -3.5]
        a1 = sigmoid(z1)
        z2 = a1[0] - a1[1] + 0.25
        trace = net.forward_trace(x)
        np.testing.assert_allclose(trace.z[0][0], z1)
        np.testing.assert_allclose(trace.a[1][0], a1)
        np.testing.assert_allclose(trace.output[0, 0], sigmoid(np.array([z2]))[0])

    def test_a_batch_is_computed_row_by_row(self):
        net = Network([4, 3, 2], seed=2)
        X = mood().X[:6]
        batch = net.forward(X)
        for i in range(6):
            np.testing.assert_allclose(batch[i], net.forward(X[i])[0])

    def test_initial_weights_follow_the_seed_and_the_glorot_bound(self):
        a, b, c = Network([4, 3, 2], seed=7), Network([4, 3, 2], seed=7), Network([4, 3, 2], seed=8)
        np.testing.assert_array_equal(a.weights[0], b.weights[0])
        self.assertFalse(np.array_equal(a.weights[0], c.weights[0]))
        self.assertLessEqual(np.abs(a.weights[0]).max(), np.sqrt(2 / (4 + 3)))
        tanh = Network([4, 3, 2], hidden="tanh", seed=7)
        self.assertLessEqual(np.abs(tanh.weights[0]).max(), np.sqrt(6 / (4 + 3)))

    def test_wrong_inputs_are_refused(self):
        net = Network([4, 3, 2])
        with self.assertRaises(ValueError):
            net.forward(np.zeros((1, 5)))
        with self.assertRaises(ValueError):
            Network([4])
        with self.assertRaises(ValueError):
            Network([2, 1], weights=[np.zeros((1, 2))], biases=[np.zeros(1)])
        with self.assertRaises(ValueError):
            net.gradients(np.zeros((3, 4)), np.zeros((3, 3)))


class BackpropagationTest(unittest.TestCase):
    def setUp(self):
        self.data = mood()
        self.net = Network([4, 3, 2], seed=1)

    def test_one_sample_by_hand_at_the_output(self):
        # With a sigmoid output and the cross-entropy, dL/db of the output layer is a - y.
        x, y = self.data.X[0], self.data.one_hot()[0]
        grads = self.net.backward_sample(x, y)
        a = self.net.forward(x)[0]
        np.testing.assert_allclose(grads.biases[1], a - y)
        hidden = self.net.forward_trace(x).a[1][0]
        np.testing.assert_allclose(grads.weights[1], np.outer(hidden, a - y))

    def test_loss_of_one_sample_by_hand(self):
        # A vector of targets with a vector input is one sample, not one label per sample.
        x, y = self.data.X[0], self.data.one_hot()[0]
        a = self.net.forward(x)[0]
        expected = -float((y * np.log(a) + (1 - y) * np.log(1 - a)).sum())
        self.assertAlmostEqual(self.net.loss(x, y), expected)
        self.assertAlmostEqual(self.net.loss(x[None, :], y[None, :]), expected)
        with self.assertRaises(ValueError):
            self.net.loss(self.data.X[:3], self.data.one_hot()[:2])

    def test_batch_gradient_is_the_mean_of_sample_gradients(self):
        X, Y = self.data.X[:12], self.data.one_hot()[:12]
        _, batch = self.net.gradients(X, Y)
        samples = [self.net.backward_sample(x, y).flat() for x, y in zip(X, Y, strict=True)]
        np.testing.assert_allclose(batch.flat(), np.mean(samples, axis=0), atol=1e-14)

    def test_batch_of_one_equals_backward_sample(self):
        x, y = self.data.X[3], self.data.one_hot()[3]
        _, batch = self.net.gradients(x[None, :], y[None, :])
        np.testing.assert_allclose(batch.flat(), self.net.backward_sample(x, y).flat())


class GradientCheckTest(unittest.TestCase):
    """Every analytic gradient, of every layer, against central differences."""

    CASES = [
        ([4, 3, 2], hidden, output, loss)
        for hidden in ("sigmoid", "tanh", "relu", "identity")
        for output, loss in (
            ("sigmoid", "bce"),
            ("softmax", "ce"),
            ("sigmoid", "mse"),
            ("identity", "mse"),
        )
    ] + [
        ([3, 5, 4, 3], "tanh", "softmax", "ce"),
        ([2, 6, 6, 1], "sigmoid", "sigmoid", "bce"),
    ]

    def test_every_layer_agrees_with_finite_differences(self):
        rng = np.random.default_rng(4)
        for sizes, hidden, output, loss in self.CASES:
            net = Network(sizes, hidden, output, loss, seed=3)
            X = rng.normal(size=(7, sizes[0]))
            labels = rng.integers(0, max(sizes[-1], 2), 7)
            Y = one_hot(labels, sizes[-1]) if sizes[-1] > 1 else labels.reshape(-1, 1).astype(float)
            for per_sample in (True, False):
                inputs = (X[0], Y[0]) if per_sample else (X, Y)
                checks = check_gradients(net, *inputs, per_sample=per_sample)
                self.assertEqual(len(checks), 2 * net.depth)
                for c in checks:
                    with self.subTest(
                        sizes=sizes,
                        hidden=hidden,
                        output=output,
                        sample=per_sample,
                        layer=c.layer,
                        p=c.name,
                    ):
                        self.assertLess(c.error, 1e-6)

    def test_a_wrong_gradient_is_caught(self):
        # Dropping f'(z) from the hidden layer is a classic mistake; the check must see it.
        net = Network([4, 3, 2], seed=1)
        X, Y = mood().X[:10], mood().one_hot()[:10]
        _, grads = net.gradients(X, Y)
        trace = net.forward_trace(X)
        delta2 = (trace.output - Y) / len(X)
        wrong = trace.a[0].T @ (delta2 @ net.weights[1].T)  # without * f'(z[1])
        numeric = numerical_gradient(lambda: net.loss(X, Y), net.weights[0])
        self.assertLess(relative_error(grads.weights[0], numeric), 1e-6)
        self.assertGreater(relative_error(wrong, numeric), 0.1)

    def test_numerical_gradient_of_a_known_function(self):
        p = np.array([1.0, -2.0, 0.5])
        numeric = numerical_gradient(lambda: float((p**3).sum()), p)
        np.testing.assert_allclose(numeric, 3 * p**2, rtol=1e-8)
        np.testing.assert_array_equal(p, [1.0, -2.0, 0.5])  # restored


class TrainingTest(unittest.TestCase):
    def test_training_lowers_the_loss_on_a_fixed_seed(self):
        data = mood()
        net = Network([4, 3, 2], seed=1)
        history = train(net, data.X, data.one_hot(), epochs=400, learning_rate=0.5, batch_size=20)
        self.assertEqual(len(history.losses), 401)
        self.assertLess(history.last, 0.2 * history.first)
        self.assertGreaterEqual(accuracy(net, data.X, data.labels), 0.95)

    def test_full_batch_descent_lowers_the_loss_every_epoch(self):
        data = mood()
        net = Network([4, 3, 2], seed=1)
        history = train(net, data.X, data.one_hot(), epochs=100, learning_rate=0.5)
        self.assertTrue(all(b < a for a, b in itertools.pairwise(history.losses)))

    def test_momentum_zero_is_plain_gradient_descent(self):
        data = mood()
        net = Network([4, 3, 2], seed=1)
        expected = net.copy()
        train(net, data.X, data.one_hot(), epochs=1, learning_rate=0.3)
        _, grads = expected.gradients(data.X, data.one_hot())
        for param, grad, after in zip(
            expected.parameters(),
            np.split(grads.flat(), np.cumsum([p.size for p in expected.parameters()])[:-1]),
            net.parameters(),
            strict=True,
        ):
            np.testing.assert_allclose(after.ravel(), param.ravel() - 0.3 * grad)

    def test_momentum_reaches_a_lower_loss_in_the_same_epochs(self):
        data = mood()
        plain, heavy = Network([4, 3, 2], seed=1), Network([4, 3, 2], seed=1)
        a = train(plain, data.X, data.one_hot(), epochs=150, learning_rate=0.5)
        b = train(heavy, data.X, data.one_hot(), epochs=150, learning_rate=0.5, momentum=0.9)
        self.assertLess(b.last, a.last)

    def test_shuffling_follows_the_seed(self):
        data = mood()
        runs = []
        for seed in (3, 3, 4):
            net = Network([4, 3, 2], seed=1)
            runs.append(
                train(net, data.X, data.one_hot(), 5, batch_size=16, shuffle=True, seed=seed).last
            )
        self.assertEqual(runs[0], runs[1])
        self.assertNotEqual(runs[0], runs[2])

    def test_a_hidden_layer_learns_the_donut(self):
        data = donut()
        net = Network([2, 8, 2], hidden="tanh", output="softmax", seed=1)
        train(net, data.X, data.one_hot(), 400, 0.3, 0.9, 30, shuffle=True, seed=1)
        self.assertGreaterEqual(accuracy(net, data.X, data.labels), 0.95)


class FileTest(unittest.TestCase):
    def test_save_and_load_give_the_same_network(self):
        net = Network([4, 3, 2], hidden="tanh", output="softmax", seed=5)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "whiskers.json"
            net.save(path)
            again = Network.load(path)
        self.assertEqual(repr(again), repr(net))
        X = mood().X[:5]
        np.testing.assert_array_equal(again.forward(X), net.forward(X))

    def test_copy_is_independent(self):
        net = Network([4, 3, 2], seed=1)
        twin = net.copy()
        twin.weights[0][0, 0] += 1
        self.assertNotEqual(twin.weights[0][0, 0], net.weights[0][0, 0])


class DataTest(unittest.TestCase):
    def test_problems_are_reproducible_and_standardised(self):
        a, b = mood(), mood()
        np.testing.assert_array_equal(a.X, b.X)
        np.testing.assert_allclose(a.X.mean(axis=0), 0, atol=1e-12)
        np.testing.assert_allclose(a.X.std(axis=0), 1)
        self.assertTrue(0.3 < a.labels.mean() < 0.7)

    def test_mood_follows_its_rule(self):
        data = mood()
        nap, count, _, noise = data.raw.T
        purrs = ((nap > 6) & (noise < 60)) | ((nap <= 6) & (count >= 3))
        np.testing.assert_array_equal(data.labels, purrs.astype(int))
        self.assertIn("->", data.describe(0))


if __name__ == "__main__":
    unittest.main()
