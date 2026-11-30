#!/bin/sh
# Checks the neural networks: format and lint, the unit tests (hand-worked values, gradient checks of
# every layer, training on fixed seeds and the weight-for-weight comparison with scikit-learn), then
# end-to-end runs of the command line, compared with tests/expected/ or checked for a verdict, and the
# demo.
#
#   sh tests/run-tests.sh            check
#   sh tests/run-tests.sh --record   write the expected files from what the program prints now
set -u
cd "$(dirname "$0")/.."
record=no
[ "${1:-}" = --record ] && record=yes
mkdir -p build
passed=0 failed=0
export NO_COLOR=1

pass() { passed=$((passed + 1)); echo "ok      $1: $2"; }
fail() { failed=$((failed + 1)); echo "FAILED  $1: $2"; }

# A command that must succeed; its output is shown only when it fails.
quiet() { # name, description, command...
    name=$1 desc=$2
    shift 2
    if "$@" > "build/$name.txt" 2>&1; then
        pass "$name" "$desc"
    else
        fail "$name" "$desc"
        sed 's/^/        | /' "build/$name.txt"
    fi
}

# A command whose standard output, standard error and exit status are compared with
# tests/expected/<name>.txt.
check() { # name, description, command...
    name=$1 desc=$2
    shift 2
    "$@" > build/stdout.txt 2> build/stderr.txt
    status=$?
    {
        cat build/stdout.txt
        sed 's/^/stderr: /' build/stderr.txt
        echo "exit $status"
    } > "build/$name.txt"
    if [ "$record" = yes ]; then
        cp "build/$name.txt" "tests/expected/$name.txt"
        echo "recorded $name"
    elif diff -u "tests/expected/$name.txt" "build/$name.txt" > build/diff.txt; then
        pass "$name" "$desc"
    else
        fail "$name" "$desc"
        sed 's/^/        | /' build/diff.txt
    fi
}

# A command that must succeed and print a given line. Used where the output holds differences near
# the rounding error of the machine, whose last digits change from one processor to another.
verdict() { # name, description, line, command...
    name=$1 desc=$2 line=$3
    shift 3
    if "$@" > "build/$name.txt" 2>&1 && grep -qF "$line" "build/$name.txt"; then
        pass "$name" "$desc"
    else
        fail "$name" "$desc"
        sed 's/^/        | /' "build/$name.txt"
    fi
}

nn() { python -m neuralnet "$@"; }
agree="Every analytic gradient agrees with the numerical one."
same="Do the weights agree within 1e-9 after every epoch? yes"

if [ "$record" = no ]; then
    quiet format "the sources follow ruff format" ruff format --check .
    quiet lint "the sources pass ruff check with the settings of ruff.toml" ruff check --quiet .
    quiet unit "unit tests: values by hand, gradient checks, training and scikit-learn" \
        python -m unittest discover -s tests
fi

check neuron "step 1: one neuron computes z = w . x + b and sigmoid(z) for one cat" nn neuron
check descent "step 2: gradient descent takes the loss of the neuron from 0.93 to 0.20" nn descent
check descent-mse "step 2 with the squared error instead of the cross-entropy" nn descent --loss mse
check forward "step 3: the 4-3-2 network computes each layer for one sample and for a batch" nn forward
check backprop "step 4: the deltas and gradients of one sample, then of a batch, which is their mean" \
    nn backprop
verdict gradcheck "step 5: every array of both layers agrees with finite differences" \
    "$agree" nn gradcheck
verdict gradcheck-all "step 5 for every hidden activation, output layer and loss" \
    "$agree" nn gradcheck --all
verdict gradcheck-deep "step 5 on a deeper tanh network with a softmax output" \
    "$agree" nn gradcheck --sizes 3,5,4,3 --hidden tanh --output softmax
check train "step 6: training the 4-3-2 network lowers the loss from 1.45 to 0.14" nn train
check boundary "the decision boundary takes the shape of the donut as training goes" nn boundary
check experiments "learning rates and momentum from the same initial weights" nn experiments
verdict compare "the 4-3-2 network and scikit-learn keep the same weights after every epoch" \
    "$same" nn compare
verdict compare-digits "the same on the digits, with a softmax output and mini-batches" \
    "$same" nn compare --problem digits
verdict digits "a 64-32-10 network reads the 8x8 digits" "on the test set" nn digits --epochs 10

rm -f build/loss.svg build/boundary.svg build/whiskers.json
quiet plot-loss "--plot writes the loss curve as SVG" \
    sh -c 'python -m neuralnet train --epochs 20 --plot build/loss.svg && grep -q "<svg" build/loss.svg'
quiet plot-boundary "--plot writes the boundary snapshots as SVG" \
    sh -c 'python -m neuralnet boundary --epochs 20 --snapshots 10 --plot build/boundary.svg &&
           grep -q "<svg" build/boundary.svg'
quiet save "train --save writes a network that Network.load reads back" \
    sh -c 'python -m neuralnet train --epochs 5 --save build/whiskers.json &&
           python -c "from neuralnet import Network; print(Network.load(\"build/whiskers.json\"))"'
check error-sample "a sample that does not exist says which ones do" nn forward --sample 999
check error-weights "a wrong number of weights says how to give them" nn neuron --weights 1,2,3
check error-number "a value that is not a number is refused by the parser" nn train --epochs lots

if [ "$record" = no ]; then
    quiet demo "the demo plays to the end without input" sh demo.sh
fi

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
