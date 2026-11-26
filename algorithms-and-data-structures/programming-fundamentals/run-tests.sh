#!/bin/sh
# Runs each program on its input and compares what it prints with the recorded output. For a source file
# <path>, tests/<path>.in is the input (absent when the program reads nothing) and tests/<path>.expected the
# output. C and C++ programs run from build/ (run make first); Python scripts run with python3, and are
# skipped when it is not installed.
set -u
cd "$(dirname "$0")"
passed=0 failed=0 skipped=0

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
    if timeout 10 "$@" < "$input" > build/actual.out 2>&1 && cmp -s "$expected" build/actual.out; then
        passed=$((passed + 1)); echo "ok      $source"
    else
        failed=$((failed + 1)); echo "FAILED  $source"
        diff -u "$expected" build/actual.out | head -20 | sed 's/^/        | /'
    fi
done

echo
echo "$passed outputs matched, $failed did not, $skipped skipped."
[ "$failed" -eq 0 ]
