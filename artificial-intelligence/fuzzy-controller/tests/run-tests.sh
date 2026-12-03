#!/bin/sh
# Checks the fuzzy controller: format and lint, the unit tests (the inference worked by hand with fractions and
# against integrals of SciPy on random controllers, the falls of the surface, every mistake of the format, the
# sessions and the numbers of the documents), then end-to-end runs of the command line, compared with
# tests/expected/, and the demo.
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

fz() { python -m fuzzy "$@"; }
stall=controllers/brigadeiro-stall.fuzzy
split=controllers/brigadeiro-split.fuzzy
cat=controllers/cat-and-keyboard.fuzzy

if [ "$record" = no ]; then
    quiet format "the sources follow ruff format" ruff format --check .
    quiet lint "the sources pass ruff check with the settings of ruff.toml" ruff check --quiet .
    quiet unit "unit tests: the sampled, the exact and the hand-computed centroids agree" \
        python -m unittest discover -s tests
fi

check show "the sets drawn over their universes, and the rules" fz show $stall
check infer "one reading through the five steps, with the curve as straight pieces" \
    fz infer $stall temperature=28 humidity=55
check infer-outside "a sensor beyond the end of its scale is read at the end" \
    fz infer $stall temperature=52 humidity=80 --method bisector
check infer-nothing "a cat in the middle of the room: no rule fires, and the default answers" \
    fz infer $cat distance=100
check sweep "with one rule split in two, the fan slows when the air gets damper" \
    fz sweep $split humidity temperature=27.25
check sweep-cat "the robot crinkles less as the cat walks away, and jumps at the gap" fz sweep $cat distance
check surface "the fan for every temperature and humidity" fz surface $stall
check surface-maxima "the mean of the maxima moves in jumps" fz surface $stall --method mean-of-maxima
check methods "five ways to read one curve" fz methods $stall temperature=28 humidity=55
check errors "the error of sampling falls with more points, and faster with the trapezoidal rule" \
    fz errors $stall temperature=28 humidity=55
check monotone "where the output goes against the rules, and by how much" fz monotone controllers/*.fuzzy
check check "every reading of the stall has a rule" fz check $stall
check check-gap "the gap of the cat is found, with its ends" fz check $cat
check check-problems "a gap without a default is a problem, and the exit status says so" \
    fz check tests/controllers/suspicious.fuzzy
check simulate "an afternoon with the fuzzy fan, a thermostat and a fixed fan" fz simulate $stall
check error-file "every mistake of a file, with its line and what to write" \
    fz show tests/controllers/broken.fuzzy
check error-missing "a missing file is named" fz show controllers/nothing.fuzzy
check error-reading "a missing reading, with its range" fz infer $stall temperature=28
check error-no-rule "no rule and no default: the message says where to look" \
    fz infer tests/controllers/suspicious.fuzzy mood=5 coffee=0
check error-stall "the cat has no place in the simulation of the stall" fz simulate $cat

if [ "$record" = no ]; then
    quiet plots "the five charts are written" \
        fz plot $stall temperature=28 humidity=55 --dir build/plots
    quiet demo "the demo plays to the end without input" sh demo.sh
fi

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
