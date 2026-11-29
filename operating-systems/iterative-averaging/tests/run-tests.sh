#!/bin/sh
# Builds iterative_averaging.c with the Makefile, runs it on a few arrays and compares what it
# prints with tests/expected/.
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

check build-iterative_averaging "builds with gcc -Wall -Wextra -Wpedantic" build iterative_averaging
check format "the C files follow the .clang-format of the repository" \
    clang-format --dry-run --Werror iterative_averaging.c

check averaging-one-iteration "two cells, one thread, one iteration" build/iterative_averaging 2 1 1
check averaging-two-iterations "two cells, one thread, two iterations" build/iterative_averaging 2 1 2
check averaging-ten-cells "ten cells, four threads, a thousand iterations" build/iterative_averaging 10 4 1000
check averaging-missing-arguments "fewer than three arguments" build/iterative_averaging
check averaging-memcheck "two cells, one thread, one iteration read no uninitialised value, under Memcheck" sh -c '
    valgrind --log-file=build/averaging.memcheck build/iterative_averaging 2 1 1 > /dev/null
    sed -n "s/^==[0-9]*== ERROR SUMMARY: \([0-9]*\) errors.*/\1 errors/p" build/averaging.memcheck'

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
