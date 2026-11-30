"""Neural networks from scratch with NumPy: a sigmoid neuron, a multilayer perceptron with
backpropagation for one sample and for batches, gradient descent with momentum, and gradient checking
by finite differences.

    from neuralnet import Network, train, one_hot

    net = Network([4, 3, 2], hidden="sigmoid", output="sigmoid", seed=1)
    history = train(net, X, one_hot(labels, 2), epochs=400, learning_rate=0.5, batch_size=20)
    net.predict(X), history.losses[-1]
"""

from neuralnet.activations import ACTIVATIONS, Activation, get_activation, sigmoid, softmax
from neuralnet.gradcheck import check_gradients, numerical_gradient, relative_error
from neuralnet.losses import LOSSES, Loss, get_loss
from neuralnet.network import Gradients, Network, Trace, accuracy, one_hot
from neuralnet.neuron import Neuron
from neuralnet.training import SGD, History, train

__all__ = [
    "ACTIVATIONS",
    "LOSSES",
    "SGD",
    "Activation",
    "Gradients",
    "History",
    "Loss",
    "Network",
    "Neuron",
    "Trace",
    "accuracy",
    "check_gradients",
    "get_activation",
    "get_loss",
    "numerical_gradient",
    "one_hot",
    "relative_error",
    "sigmoid",
    "softmax",
    "train",
]
