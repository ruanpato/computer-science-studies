#!/bin/sh
# Checks the pipeline simulator: format and lint, the unit tests (with the programs worked out by hand, the
# formulas of tests/timing.py and the random programs), then end-to-end runs of the command line whose
# output is compared with tests/expected/, and the demo.
#
#   sh tests/run-tests.sh            check
#   sh tests/run-tests.sh --record   write the expected files from what the program prints now
set -u
cd "$(dirname "$0")/.."
record=no
[ "${1:-}" = --record ] && record=yes
mkdir -p build tests/expected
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

sim() { python -m pipesim "$@"; }

if [ "$record" = no ]; then
    quiet format "the sources follow ruff format" ruff format --check .
    quiet lint "the sources pass ruff check with the settings of ruff.toml" ruff check --quiet .
    quiet unit "unit tests, state against RARS and the plain interpreter, cycles by hand and by formulas" \
        env PYTHONPATH=. python -m unittest discover -s tests
fi

check list "the programs that come with the simulator" sim list
check show "the instructions and the data of a program" sim show load-branch
check diagram-chain "with forwarding, a chain of dependent instructions never waits" \
    sim diagram chain
check diagram-chain-stalls "without forwarding, each of them waits two cycles in decode" \
    sim diagram chain --no-forwarding
check diagram-load-branch "a branch waits one cycle for the load before it, and two instructions are lost" \
    sim diagram load-branch
check diagram-countdown "a loop with the two-bit predictor and a target buffer: two mistakes, at its ends" \
    sim diagram countdown --predictor two-bit --btb 16
check diagram-window "a window in the middle of a run, where a store waits for its block" \
    sim diagram matrix-rows --dcache 64 --from 10 --cycles 16
check step "two cycles in detail: the stages, what happened and the pipeline registers" \
    sim step load-branch --from 6 --cycles 2
check step-to-the-end "the last cycles of a program and the report after them" sim step chain --from 9
check run-sort "the selection sort of the RISC-V exercises: output, cycles and branches" \
    sim run sort --predictor two-bit --check
check run-caches "the same with two small caches, whose misses become stalls" \
    sim run sort --predictor two-bit --icache 512 --dcache 256 --check
check run-matrix-columns "the column walk of the cache simulator misses 513 times here too" \
    sim run matrix-columns --dcache 256 --ways 1 --predictor backward --miss-penalty 20
check run-compiled "a program compiled from Tatu that ends with a runtime error and status 1" \
    sim run tatu-crumbs --check
check predictors "the five predictors on every program: guesses and cycles" sim predictors
check predictors-btb "with a target buffer, a branch guessed taken costs nothing" \
    sim predictors --btb 64
check forwarding "every program with and without forwarding" sim forwarding

printf '3\n30\n10\n20\n' > build/numbers.txt
check run-input "a program of the catalog with another input" \
    sim run minimum --input build/numbers.txt
check run-stdin "and with standard input" \
    sh -c 'python -m pipesim run minimum --input - < build/numbers.txt'
printf 'T 0x00400000 00a00893 00000073\n' > build/tiny.img
check run-file "an image in a file of your own" sim run build/tiny.img

check error-name "a program that does not exist" sim run teapot
printf 'T 0x00400000 00a00893 oops\n' > build/broken.img
check error-image "an image that cannot be read is named with its line" sim run build/broken.img
check error-input "an input that ends too early" sim run minimum --input /dev/null
check error-entries "a predictor table of a size that does not exist" \
    sim run sort --predictor two-bit --entries 12
check error-cache "a cache that cannot be built says what to change" sim run sort --dcache 100
check error-compare "a comparison needs programs of the list" sim predictors build/tiny.img

if [ "$record" = no ]; then
    quiet demo "the demo plays to the end without input" sh demo.sh
fi

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
