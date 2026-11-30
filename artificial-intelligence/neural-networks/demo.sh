#!/bin/sh
# A scripted session of the neural networks: the six steps in order, then what goes beyond them.
# It plays by itself, says what each step shows and stops with an error at the first step that fails.
set -eu
cd "$(dirname "$0")"

step=0
show() { # what the step shows, then the arguments of python -m neuralnet
    step=$((step + 1))
    what=$1
    shift
    printf '\n== %d. %s\n$ python -m neuralnet %s\n\n' "$step" "$what" "$*"
    python -m neuralnet "$@"
}

show "One neuron: a weighted sum of the inputs and a sigmoid decide whether Whiskers purrs." \
    neuron
show "Gradient descent: the neuron learns its weights, and the loss falls epoch by epoch." \
    descent --epochs 40
show "A 4-3-2 network computes its layers one after another, for one cat and for a batch." \
    forward --batch 3
show "Backpropagation sends the error back through the layers; a batch gradient is the mean of its samples." \
    backprop --batch 4
show "Every gradient of every layer agrees with central finite differences, for each activation and loss." \
    gradcheck --all
show "Training the 4-3-2 network: the hidden layer learns a rule that one neuron cannot." \
    train --epochs 300
show "On the donut, the decision boundary closes into a ring as training goes." \
    boundary --snapshots 20,100 --epochs 100
show "Momentum and a larger learning rate get the loss down in fewer epochs." \
    experiments --epochs 150 --rates 0.5,2 --momenta 0,0.9
show "The MLPClassifier of scikit-learn, started from the same weights, keeps the same weights." \
    compare --epochs 5
show "The same code reads handwritten digits with a 64-32-10 network." \
    digits --epochs 10

printf '\nThe demo is over; python -m neuralnet --help lists every command.\n'
