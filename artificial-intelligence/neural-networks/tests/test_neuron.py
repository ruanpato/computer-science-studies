"""The single neuron: its forward computation worked by hand, its gradient, and gradient descent."""

import itertools
import unittest

import numpy as np

from neuralnet import Network, Neuron, numerical_gradient, sigmoid
from neuralnet.data import treats


class ActivationTest(unittest.TestCase):
    def test_sigmoid_values(self):
        self.assertAlmostEqual(float(sigmoid(np.array([0.0]))[0]), 0.5)
        self.assertAlmostEqual(float(sigmoid(np.array([2.0]))[0]), 1 / (1 + np.exp(-2.0)))

    def test_sigmoid_does_not_overflow(self):
        values = sigmoid(np.array([-1000.0, 1000.0]))
        np.testing.assert_array_equal(values, [0.0, 1.0])

    def test_sigmoid_is_symmetric(self):
        z = np.linspace(-6, 6, 13)
        np.testing.assert_allclose(sigmoid(z) + sigmoid(-z), np.ones_like(z))


class NeuronForwardTest(unittest.TestCase):
    def test_forward_by_hand(self):
        # z = 1(2) + (-2)(1) + 0.5 = 0.5 and sigmoid(0.5) = 0.622459...
        neuron = Neuron([1.0, -2.0], 0.5)
        self.assertAlmostEqual(float(neuron.pre_activation([2.0, 1.0])), 0.5)
        self.assertAlmostEqual(float(neuron.forward([2.0, 1.0])), 0.6224593312, places=9)

    def test_forward_of_a_batch_is_row_by_row(self):
        neuron = Neuron([0.3, -0.7, 1.1], -0.2)
        X = np.random.default_rng(0).normal(size=(5, 3))
        batch = neuron.forward(X)
        for i, x in enumerate(X):
            self.assertAlmostEqual(float(batch[i]), float(neuron.forward(x)))

    def test_predict_uses_one_half(self):
        neuron = Neuron([1.0], 0.0)
        np.testing.assert_array_equal(neuron.predict([[-0.1], [0.0], [0.1]]), [0, 1, 1])

    def test_unknown_loss_is_refused(self):
        with self.assertRaises(ValueError):
            Neuron([1.0], loss="hinge")


class NeuronGradientTest(unittest.TestCase):
    def setUp(self):
        self.data = treats()

    def check(self, loss):
        neuron = Neuron([0.4, -0.3], 0.1, loss=loss)
        X, y = self.data.X, self.data.labels
        dw, db = neuron.gradients(X, y)
        numeric_w = numerical_gradient(lambda: neuron.loss(X, y), neuron.weights)
        bias = np.array([neuron.bias])

        def loss_of_bias():
            neuron.bias = float(bias[0])
            return neuron.loss(X, y)

        numeric_b = numerical_gradient(loss_of_bias, bias)
        np.testing.assert_allclose(dw, numeric_w, rtol=1e-6, atol=1e-9)
        self.assertAlmostEqual(db, float(numeric_b[0]), places=8)

    def test_cross_entropy_gradient_matches_finite_differences(self):
        self.check("bce")

    def test_squared_error_gradient_matches_finite_differences(self):
        self.check("mse")

    def test_neuron_is_a_network_with_one_unit(self):
        # The same weights in a 2-1 network give the same output and the same gradient.
        neuron = Neuron([0.4, -0.3], 0.1)
        net = Network([2, 1], output="sigmoid", weights=[[[0.4], [-0.3]]], biases=[[0.1]])
        X, y = self.data.X, self.data.labels
        np.testing.assert_allclose(net.forward(X)[:, 0], neuron.forward(X))
        _, grads = net.gradients(X, y)
        dw, db = neuron.gradients(X, y)
        np.testing.assert_allclose(grads.weights[0][:, 0], dw)
        self.assertAlmostEqual(float(grads.biases[0][0]), db)


class GradientDescentTest(unittest.TestCase):
    def test_training_lowers_the_loss_on_a_fixed_seed(self):
        data = treats()
        neuron = Neuron.random(2, seed=1)
        history = neuron.train(data.X, data.labels, epochs=60, learning_rate=0.5)
        self.assertEqual(len(history), 61)
        self.assertLess(history[-1], 0.5 * history[0])
        # With a small step on a convex loss, every epoch lowers it.
        self.assertTrue(all(b <= a for a, b in itertools.pairwise(history)))
        self.assertGreaterEqual(float((neuron.predict(data.X) == data.labels).mean()), 0.9)

    def test_learned_weights_have_the_signs_of_the_rule(self):
        data = treats()
        neuron = Neuron.random(2, seed=1)
        neuron.train(data.X, data.labels, epochs=200, learning_rate=0.5)
        self.assertGreater(neuron.weights[0], 0)  # treats help
        self.assertLess(neuron.weights[1], 0)  # the vacuum does not

    def test_one_step_moves_against_the_gradient(self):
        data = treats()
        neuron = Neuron([0.0, 0.0], 0.0)
        dw, db = neuron.gradients(data.X, data.labels)
        neuron.step(data.X, data.labels, 0.1)
        np.testing.assert_allclose(neuron.weights, -0.1 * dw)
        self.assertAlmostEqual(neuron.bias, -0.1 * db)


if __name__ == "__main__":
    unittest.main()
