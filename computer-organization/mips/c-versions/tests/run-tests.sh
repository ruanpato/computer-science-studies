#!/bin/sh
# Builds the C versions of the MIPS programs with gcc and compares what they print with tests/expected/:
# the largest value and the index of the smallest of a recorded vector, and a minesweeper game with the
# clock fixed at 0 by tests/fixed_time.c, so that the field is always the same, also under Valgrind.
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

check build "both programs build with gcc -Wall -Wextra -Wpedantic" sh -c '
    gcc -Wall -Wextra -Wpedantic -o build/largest-and-smallest largest_and_smallest.c &&
    gcc -Wall -Wextra -Wpedantic -o build/minesweeper minesweeper.c &&
    gcc -Wall -Wextra -Wpedantic -shared -fPIC -o build/fixed_time.so tests/fixed_time.c'
check format "the C files follow the .clang-format of the repository" \
    clang-format --dry-run --Werror largest_and_smallest.c minesweeper.c tests/fixed_time.c
check largest-and-smallest "the largest value and the index of the smallest of six values" \
    sh -c 'build/largest-and-smallest < tests/input/largest-and-smallest.in'
check minesweeper-all-cells "a 5x5 game that opens the cells in order until a bomb" \
    sh -c 'LD_PRELOAD=build/fixed_time.so timeout 5 build/minesweeper < tests/input/minesweeper-all-cells.in; echo "exit $?"'
check minesweeper-valgrind "the same game reads no uninitialised memory, under Valgrind" \
    sh -c 'LD_PRELOAD=build/fixed_time.so valgrind -q --error-exitcode=1 build/minesweeper \
        < tests/input/minesweeper-all-cells.in > /dev/null; echo "exit $?"'

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
