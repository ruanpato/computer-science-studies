#!/bin/sh
# Runs each program on recorded inputs and compares what it prints with the recorded output. For a program
# built as build/<program>, each tests/<program>/<case>.in is an input and tests/<program>/<case>.expected
# the output it gives. Run make first.
#
# The programs run with TERM=dumb, so that clearing the screen prints nothing, and with time() fixed by
# build/tests/fixed-time.so, so that the ones that seed rand() with the clock deal the same numbers every
# time. Memory addresses, which change from run to run, are printed as 0xADDRESS. When Valgrind is
# installed, each case also runs under it and fails on any memory error or leak, except for the programs
# listed in tests/known-memory-errors.txt.
#
#   sh run-tests.sh            compare
#   sh run-tests.sh --record   write the .expected files from the current programs
set -u
cd "$(dirname "$0")"
record=no
[ "${1:-}" = --record ] && record=yes
passed=0 failed=0
memcheck=no
command -v valgrind > /dev/null 2>&1 && memcheck=yes
export TERM=dumb
export LD_PRELOAD="$PWD/build/tests/fixed-time.so"

normalise() {
    sed -E 's/0x[0-9a-f]+/0xADDRESS/g'
}

for input in $(find tests -name '*.in' | LC_ALL=C sort); do
    case_path=${input#tests/}
    program=${case_path%/*}
    expected=${input%.in}.expected
    status=0
    timeout 5 "build/$program" < "$input" > build/actual.raw 2> /dev/null || status=$?
    normalise < build/actual.raw > build/actual.out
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
    if [ "$memcheck" = yes ] && ! grep -qx "$program" tests/known-memory-errors.txt; then
        if ! timeout 60 valgrind --quiet --leak-check=full --error-exitcode=99 "build/$program" < "$input" \
                > /dev/null 2> build/valgrind.log; then
            failed=$((failed + 1)); echo "FAILED  ${case_path%.in} (memory errors under Valgrind)"
            head -20 build/valgrind.log | sed 's/^/        | /'
            continue
        fi
    fi
    passed=$((passed + 1)); echo "ok      ${case_path%.in}"
done

echo
echo "$passed cases passed, $failed failed."
[ "$failed" -eq 0 ]
