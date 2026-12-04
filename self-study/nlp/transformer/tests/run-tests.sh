#!/bin/sh
# Checks the transformer: the format and the lint of ruff, then the tests of tests/ with unittest: attention by hand and
# against PyTorch, the gradients, the causal mask, the cache, the training with a fixed seed, the n-grams of the other work
# and the terminal interface from end to end. The test that reads the novels runs only when they have been fetched. Each
# check passes when its command exits with 0, and shows what the command printed when it fails.
set -u
cd "$(dirname "$0")/.."
mkdir -p build
passed=0 failed=0
# The models are small: more threads would only wait for each other, above all on a busy machine.
export OMP_NUM_THREADS="${OMP_NUM_THREADS:-2}"

check() { # name, description, command...
    name=$1 desc=$2; shift 2
    if "$@" > "build/$name.txt" 2>&1; then
        passed=$((passed + 1)); echo "ok      $name: $desc"
    else
        failed=$((failed + 1)); echo "FAILED  $name: $desc"; sed 's/^/        | /' "build/$name.txt"
    fi
}

check format "the sources follow ruff format" ruff format --check .
check lint "ruff check finds nothing" ruff check .
check unit "the tests of tests/: attention, the model, training, generation, n-grams and the interface" \
    python -m unittest discover --start-directory tests --verbose
grep -q "skipped 'the text was not fetched" build/unit.txt &&
    echo "        the test on the novels was skipped: they have not been fetched (see README.md)"

echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
