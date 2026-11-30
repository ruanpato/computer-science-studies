#!/bin/sh
# Builds the binomial calculator in C and in Fortran, gives both programs each input of the cases below and
# compares what they print with tests/expected/: the two versions print the same lines, byte for byte, so
# one expected file serves both. An input holds n, x, p and the condition, one per line, as the programs ask
# for them. Then ../tests/compare.py checks both against the shared cases of the three versions.
#
#   sh tests/run-tests.sh            check
#   sh tests/run-tests.sh --record   write the expected files from what the C program prints now
set -u
cd "$(dirname "$0")/.."
record=no
[ "${1:-}" = --record ] && record=yes
mkdir -p build
passed=0 failed=0

pass() { passed=$((passed + 1)); echo "ok      $1: $2"; }
fail() { failed=$((failed + 1)); echo "FAILED  $1: $2"; sed 's/^/        | /' "$3"; }

check() { # name, expected file, description, command...
    name=$1 expected=$2 desc=$3; shift 3
    "$@" > "build/$name.txt" 2>&1
    if [ "$record" = yes ]; then
        case $name in *-fortran) return ;; esac
        cp "build/$name.txt" "tests/expected/$expected.txt"
        echo "recorded $expected"
    elif diff -u "tests/expected/$expected.txt" "build/$name.txt" > build/diff.txt; then
        pass "$name" "$desc"
    else
        fail "$name" "$desc" build/diff.txt
    fi
}

# A check that passes when the command exits with 0; its output is shown only when it fails.
succeeds() { # name, description, command...
    name=$1 desc=$2; shift 2
    [ "$record" = yes ] && return
    if "$@" > "build/$name.txt" 2>&1; then pass "$name" "$desc"; else fail "$name" "$desc" "build/$name.txt"; fi
}

# The warnings and errors of gcc, without their line numbers, so that a change of layout does not show.
build() {
    make -s -B build/binomial-distribution > /dev/null 2> build/gcc.log
    status=$?
    sed -n 's/^\([^:]*\):[0-9]*:[0-9]*: \(warning\|error\): /\1: \2: /p' build/gcc.log
    echo "exit $status"
}

# The warnings and errors of gfortran; it writes the position on a line of its own, which is left out.
build_fortran() {
    make -s -B build/binomial-distribution-fortran > /dev/null 2> build/gfortran.log
    status=$?
    sed -n 's/^\(Warning\|Error\): /&/p' build/gfortran.log
    echo "exit $status"
}

# The error summary of Memcheck for one input; the output of the program is left out, because Valgrind
# computes long double with less precision.
memcheck() { # input
    valgrind --leak-check=full build/binomial-distribution < "$1" > /dev/null 2> build/memcheck.log
    sed -n 's/^==[0-9]*== \(ERROR SUMMARY: .*\)/\1/p' build/memcheck.log
}

# What a program prints for one input, and its exit status.
calculate() { # program, input
    "$1" < "$2"
    echo "exit $?"
}

check build build "builds with gcc -Wall -Wextra -Wpedantic" build
check build-fortran build-fortran "builds with gfortran -std=f2018 -Wall -Wextra -pedantic" build_fortran
check format format "binomial_distribution.c follows the .clang-format of the repository" \
    clang-format --dry-run --Werror binomial_distribution.c
check format-fortran format-fortran \
    "binomial_distribution.f90 follows fprettify, with the indentation of the .editorconfig" \
    fprettify --indent 4 --diff binomial_distribution.f90
check memcheck-all memcheck-all \
    "the five probabilities of x = 13 for n = 20 use only memory the program set, under Memcheck" \
    memcheck tests/cases/every-condition-13-of-20.in
check memcheck-n-not-a-number memcheck-n-not-a-number "an n that is not a number, under Memcheck" \
    memcheck tests/cases/n-not-a-number.in

while read -r name desc; do
    check "$name" "$name" "$desc" calculate build/binomial-distribution "tests/cases/$name.in"
    check "$name-fortran" "$name" "in Fortran, $desc" \
        calculate build/binomial-distribution-fortran "tests/cases/$name.in"
done << 'CASES'
at-least-3-of-5 P(x >= 3) for n = 5 and p = 0.55
exactly-2-of-5 P(x = 2) for n = 5 and p = 0.1
at-most-2-of-5-without-final-newline P(x <= 2) for n = 5 and p = 0.1, from a file without a final newline
at-least-2-of-5 P(x >= 2) for n = 5 and p = 0.1
every-condition-13-of-20 the five probabilities of x = 13 for n = 20 and p = 0.42
all-successes the five probabilities of x = 20 for n = 20, the largest n, and p = 1
n-above-20 an n above 20 is rejected
x-above-n an x above n is rejected
x-below-zero an x below zero is rejected
p-above-one a p above 1 is rejected
unknown-condition a condition that is not 0, 1, 2 or -1
n-not-a-number an n that is not a number
x-not-a-number an x that is not a number
p-not-a-number a p of "nan", which is read as a number that is not one
n-not-whole an n that is not a whole number
x-not-whole an x that is not a whole number
CASES

succeeds shared-cases "the C and Fortran versions give the exact values of ../tests/cases.tsv and of a sweep" \
    python3 ../tests/compare.py --versions c,fortran

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
