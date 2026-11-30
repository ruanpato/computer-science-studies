"""Comparison with scikit-learn's MLPClassifier: the same weights give the same outputs, and the same
training gives the same weights after every epoch."""

import unittest
import warnings

import numpy as np

from neuralnet import Network, one_hot
from neuralnet.data import mood

try:
    from sklearn.exceptions import ConvergenceWarning
    from sklearn.neural_network import MLPClassifier

    from neuralnet.compare import compare_with_sklearn
    from neuralnet.data import digits
except ImportError:  # the container has scikit-learn; a bare Python may not
    MLPClassifier = None


@unittest.skipIf(MLPClassifier is None, "scikit-learn is not installed")
class SklearnTest(unittest.TestCase):
    def test_same_weights_give_the_same_probabilities(self):
        data = mood()
        # Three classes, so that scikit-learn uses a softmax output too.
        labels = np.arange(len(data.X)) % 3
        net = Network([4, 3, 3], hidden="tanh", output="softmax", seed=2)
        model = MLPClassifier(hidden_layer_sizes=(3,), activation="tanh", max_iter=1)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", ConvergenceWarning)
            model.fit(data.X, labels)
        model.coefs_ = [w.copy() for w in net.weights]
        model.intercepts_ = [b.copy() for b in net.biases]
        np.testing.assert_allclose(model.predict_proba(data.X), net.forward(data.X), atol=1e-14)

    def test_the_4_3_2_network_trains_weight_for_weight(self):
        data = mood()
        for momentum, batch in ((0.0, None), (0.9, 32)):
            with self.subTest(momentum=momentum, batch=batch):
                result = compare_with_sklearn(
                    Network([4, 3, 2], seed=1), data.X, data.one_hot(), 15, 0.5, momentum, batch
                )
                self.assertEqual(len(result.max_weight_difference), 15)
                self.assertLess(result.worst, 1e-10)
                np.testing.assert_allclose(result.ours_loss, result.library_loss, rtol=1e-10)

    def test_a_softmax_network_on_the_digits_trains_weight_for_weight(self):
        X, labels, _, _ = digits()
        net = Network([64, 16, 10], hidden="relu", output="softmax", seed=0)
        result = compare_with_sklearn(net, X[:300], one_hot(labels[:300], 10), 5, 0.1, 0.9, 50)
        self.assertLess(result.worst, 1e-10)

    def test_one_sigmoid_output_is_refused(self):
        with self.assertRaises(ValueError):
            compare_with_sklearn(Network([4, 3, 1]), mood().X, mood().labels, 1)


if __name__ == "__main__":
    unittest.main()
