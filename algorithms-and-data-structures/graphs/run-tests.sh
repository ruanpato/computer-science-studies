#!/bin/sh
# Runs each program on recorded inputs and compares what it prints with the recorded output. For a program
# built as build/<program>, each tests/<program>/<case>.in is an input and tests/<program>/<case>.expected
# the output it gives. Run make first.
#
# The programs run with TERM=dumb. They clear the screen with an ANSI sequence, which is part of the
# recorded output.
#
#   sh run-tests.sh            compare
#   sh run-tests.sh --record   write the .expected files from the current programs
set -u
cd "$(dirname "$0")"
record=no
[ "${1:-}" = --record ] && record=yes
passed=0 failed=0
export TERM=dumb

for input in $(find tests -name '*.in' | LC_ALL=C sort); do
    case_path=${input#tests/}
    program=${case_path%/*}
    expected=${input%.in}.expected
    status=0
    timeout 10 "build/$program" < "$input" > build/actual.out 2> /dev/null || status=$?
    if [ "$status" -ne 0 ]; then
        failed=$((failed + 1)); echo "FAILED  ${case_path%.in} (exit $status)"
        continue
    fi
    if [ "$record" = yes ]; then
        cp build/actual.out "$expected"
    elif ! cmp -s "$expected" build/actual.out; then
        failed=$((failed + 1)); echo "FAILED  ${case_path%.in}"
        diff -u "$expected" build/actual.out | head -20 | sed 's/^/        | /'
        continue
    fi
    passed=$((passed + 1)); echo "ok      ${case_path%.in}"
done

echo
echo "$passed cases passed, $failed failed."
[ "$failed" -eq 0 ]
