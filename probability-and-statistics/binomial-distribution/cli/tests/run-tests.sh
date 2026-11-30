#!/bin/sh
# Builds the binomial calculator in C, gives it each input of the cases below and compares what it prints
# with tests/expected/. An input holds n, x, p and the condition, one per line, as the program asks for
# them. The Fortran version is compiled with gfortran, and its diagnostics are compared too.
#
#   sh tests/run-tests.sh            check
#   sh tests/run-tests.sh --record   write the expected files from what the programs print now
set -u
cd "$(dirname "$0")/.."
record=no
[ "${1:-}" = --record ] && record=yes
mkdir -p build
passed=0 failed=0

check() { # name, description, command...
    name=$1 desc=$2; shift 2
    "$@" > "build/$name.txt" 2>&1
    if [ "$record" = yes ]; then
        cp "build/$name.txt" "tests/expected/$name.txt"
        echo "recorded $name"
    elif diff -u "tests/expected/$name.txt" "build/$name.txt" > build/diff.txt; then
        passed=$((passed + 1)); echo "ok      $name: $desc"
    else
        failed=$((failed + 1)); echo "FAILED  $name: $desc"; sed 's/^/        | /' build/diff.txt
    fi
}

# The warnings and errors of gcc, without their line numbers, so that a change of layout does not show.
build() {
    make -s -B build/binomial-distribution > /dev/null 2> build/gcc.log
    status=$?
    sed -n 's/^\([^:]*\):[0-9]*:[0-9]*: \(warning\|error\): /\1: \2: /p' build/gcc.log
    echo "exit $status"
}

# The warnings and errors of gfortran; it writes the position on a line of its own, which is left out.
fortran() {
    gfortran -Wall -o build/binomial-distribution-fortran binomial_distribution.f90 > build/gfortran.log 2>&1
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

# What the program prints for one input, and its exit status.
calculate() { # input
    build/binomial-distribution < "$1"
    echo "exit $?"
}

check build "builds with gcc -Wall -Wextra -Wpedantic" build
check format "binomial_distribution.c follows the .clang-format of the repository" \
    clang-format --dry-run --Werror binomial_distribution.c
check format-fortran "binomial_distribution.f90 follows fprettify, with the indentation of the .editorconfig" \
    fprettify --indent 4 --diff binomial_distribution.f90
check fortran "what gfortran -Wall says of binomial_distribution.f90" fortran
check memcheck-all "the five probabilities of x = 13 for n = 20 use only memory the program set, under Memcheck" \
    memcheck tests/cases/every-condition-13-of-20.in
check memcheck-n-not-a-number "an n that is not a number, under Memcheck" memcheck tests/cases/n-not-a-number.in

while read -r name desc; do
    check "$name" "$desc" calculate "tests/cases/$name.in"
done << 'EOF'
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
p-not-a-number a p of "nan", which scanf reads as a number that is not one
n-not-whole an n that is not a whole number
x-not-whole an x that is not a whole number
EOF

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
