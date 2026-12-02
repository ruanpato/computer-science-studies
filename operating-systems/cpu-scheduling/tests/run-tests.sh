#!/bin/sh
# Checks the simulator: the format of the sources and the unit tests, with and without the sanitizers.
# `make test` builds everything first.
set -u
cd "$(dirname "$0")/.."
mkdir -p build
passed=0 failed=0

pass() { passed=$((passed + 1)); echo "ok      $1: $2"; }
fail() { failed=$((failed + 1)); echo "FAILED  $1: $2"; sed 's/^/        | /' "$3"; }

# A command that must succeed; its output is shown only when it fails.
succeed() { # name, description, command...
    name=$1 desc=$2
    shift 2
    if "$@" > "build/$name.txt" 2>&1; then
        pass "$name" "$desc"
    else
        fail "$name" "$desc" "build/$name.txt"
    fi
}

succeed format "the C files follow the .clang-format of the repository" \
    clang-format --dry-run --Werror ./*.c ./*.h tests/*.c tests/*.h
succeed unit "schedules solved by hand, ties, the simulator of ticks and the properties" build/unit_tests
succeed unit-checked "the same tests with AddressSanitizer and UndefinedBehaviorSanitizer" \
    build/unit_tests-checked

echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
