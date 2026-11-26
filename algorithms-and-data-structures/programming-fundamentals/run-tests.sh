#!/bin/sh
# Runs each program on its input and compares what it prints with the recorded output. For a source file
# <path>, tests/<path>.in is the input (absent when the program reads nothing) and tests/<path>.expected the
# output. C and C++ programs run from build/ (run make first); Python scripts run with python3, and are
# skipped when it is not installed. When Valgrind is installed, each C and C++ program also runs under it and
# fails on any memory error, except the programs listed in tests/known-memory-errors.txt.
set -u
cd "$(dirname "$0")"
passed=0 failed=0 skipped=0
memcheck=no
command -v valgrind > /dev/null 2>&1 && memcheck=yes

for expected in $(find tests -name '*.expected' | LC_ALL=C sort); do
    source=${expected#tests/}
    source=${source%.expected}
    input=tests/$source.in
    [ -e "$input" ] || input=/dev/null
    case "$source" in
        *.py)
            if ! command -v python3 > /dev/null 2>&1; then
                skipped=$((skipped + 1)); echo "skipped $source (no python3)"; continue
            fi
            set -- python3 "$source" ;;
        *) set -- "build/${source%.*}" ;;
    esac
    if ! timeout 10 "$@" < "$input" > build/actual.out 2>&1 || ! cmp -s "$expected" build/actual.out; then
        failed=$((failed + 1)); echo "FAILED  $source"
        diff -u "$expected" build/actual.out | head -20 | sed 's/^/        | /'
        continue
    fi
    case "$source" in
        *.py) ;;
        *)
            if [ "$memcheck" = yes ] && ! grep -qx "$source" tests/known-memory-errors.txt; then
                if ! timeout 60 valgrind --quiet --error-exitcode=99 "$@" < "$input" > /dev/null 2> build/valgrind.log; then
                    failed=$((failed + 1)); echo "FAILED  $source (memory errors under Valgrind)"
                    head -20 build/valgrind.log | sed 's/^/        | /'
                    continue
                fi
            fi ;;
    esac
    passed=$((passed + 1)); echo "ok      $source"
done

echo
echo "$passed programs passed, $failed failed, $skipped skipped."
[ "$failed" -eq 0 ]
