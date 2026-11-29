#!/bin/sh
# Builds the two programs that take turns with the Makefile, runs them and compares what they print with
# tests/expected/.
# The threads take turns, so their hundred lines come in a fixed order.
#
#   sh tests/run-tests.sh            check
#   sh tests/run-tests.sh --record   write the expected files from what the programs print now
set -u
cd "$(dirname "$0")/.."
record=no
[ "${1:-}" = --record ] && record=yes
mkdir -p build
export TERM="${TERM:-dumb}"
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

# The warnings of a program, without their line numbers, so that a change of layout does not show.
build() { # program
    make -s -B "build/$1" > /dev/null 2> "build/$1.log"
    status=$?
    sed -n 's/^\([^:]*\):[0-9]*:[0-9]*: \(warning\|error\): /\1: \2: /p' "build/$1.log"
    echo "exit $status"
}

check build-increment_with_mutex_semaphore "builds with gcc -Wall -Wextra -Wpedantic" build increment_with_mutex_semaphore
check build-increment_with_mutex_variables "builds with gcc -Wall -Wextra -Wpedantic" build increment_with_mutex_variables
check format "the C files follow the .clang-format of the repository" \
    clang-format --dry-run --Werror increment_with_mutex_semaphore.c increment_with_mutex_variables.c

check increment-semaphore "three threads take turns adding 1 up to 100, then the program exits with 1" sh -c '
    timeout 30 build/increment_with_mutex_semaphore; echo "exit $?"'
check increment-semaphore-helgrind "the turns are read and written without a data race, under Helgrind with fair scheduling" sh -c '
    valgrind --tool=helgrind --fair-sched=yes --log-file=build/increment.helgrind build/increment_with_mutex_semaphore > /dev/null
    echo "$(grep -c "Possible data race" build/increment.helgrind) possible data races"'
check increment-variables "the same turns with a condition variable" sh -c '
    timeout 30 build/increment_with_mutex_variables; echo "exit $?"'

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
