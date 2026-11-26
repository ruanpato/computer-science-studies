#!/bin/sh
# Runs each solution on recorded inputs and compares what it prints with the recorded output. For a source
# file <path>, each tests/<path>/<case>.in is an input and tests/<path>/<case>.expected the output; a C++
# source runs from build/ (run make first) and a Python one with python3. When Valgrind is installed, each
# case of a C++ solution also runs under it and fails on any memory error or leak, except for the sources
# listed in tests/known-memory-errors.txt.
#
#   sh run-tests.sh            compare
#   sh run-tests.sh --record   write the .expected files from the current solutions
set -u
cd "$(dirname "$0")"
record=no
[ "${1:-}" = --record ] && record=yes
passed=0 failed=0
memcheck=no
command -v valgrind > /dev/null 2>&1 && memcheck=yes
mkdir -p build

for input in $(find tests -name '*.in' | LC_ALL=C sort); do
    case_path=${input#tests/}
    source=${case_path%/*}
    expected=${input%.in}.expected
    case "$source" in
        *.py) set -- python3 "$source" ;;
        *) set -- "build/${source%.*}" ;;
    esac
    status=0
    timeout 10 "$@" < "$input" > build/actual.out 2> /dev/null || status=$?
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
    if [ "$memcheck" = yes ] && [ "$1" != python3 ] && ! grep -qx "$source" tests/known-memory-errors.txt; then
        if ! timeout 120 valgrind --quiet --leak-check=full --error-exitcode=99 "$@" < "$input" \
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
