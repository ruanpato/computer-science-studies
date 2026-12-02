#!/bin/sh
# Runs the RISC-V programs in RARS, without its window, and compares what they print with tests/expected/:
# the unit tests of lib/, which also check the calling convention; each case of tests/cases.txt; the first
# rows against the published ones; the three methods against each other; and the table of counts that
# traces.sh takes from the memory traces.
#
#   sh tests/run-tests.sh            check
#   sh tests/run-tests.sh --record   write the expected files from what the programs print now
set -u
cd "$(dirname "$0")/.."
record=no
[ "${1:-}" = --record ] && record=yes
mkdir -p build/out
passed=0 failed=0

check() { # name, description, command...
    name=$1 desc=$2
    shift 2
    "$@" >"build/out/$name.txt" 2>&1
    if [ "$record" = yes ]; then
        cp "build/out/$name.txt" "tests/expected/$name.txt"
        echo "recorded $name"
    elif diff -u "tests/expected/$name.txt" "build/out/$name.txt" >build/diff.txt; then
        passed=$((passed + 1))
        echo "ok      $name: $desc"
    else
        failed=$((failed + 1))
        echo "FAILED  $name: $desc"
        sed 's/^/        | /' build/diff.txt
    fi
}

run_case() { # case: the program reads tests/input/<case>.in; a status other than 0 ends the output
    sh run-program.sh "${1%%.*}" <"tests/input/$1.in"
    status=$?
    [ "$status" -eq 0 ] || echo "(exit status $status)"
}

same_numbers() { # the rows that each method printed, without the line that names it and the count of calls
    for kind in first second; do
        for method in recursive memoised iterative; do
            grep ' |' "build/out/triangle.$kind-$method.txt" >"build/$method.rows"
            cmp build/recursive.rows "build/$method.rows" && echo "$kind kind, $method: the same numbers"
        done
    done
}

check unit-tests "each routine of lib/ returns what it should and keeps s0 to s11 and sp" sh -c '
    rars ae2 se3 me tests/unit_tests.s lib/*.s 2>build/unit-tests.err
    status=$?
    grep -v -x -e "" -e "Program terminated by calling exit" build/unit-tests.err
    [ "$status" -eq 0 ] || echo "(exit status $status)"'

grep -v -e '^#' -e '^$' tests/cases.txt >build/cases.txt
while read -r case desc; do
    check "$case" "$desc" run_case "$case" </dev/null
done <build/cases.txt

check known-rows "the first six rows of both kinds are the published ones, by every program and method" \
    sh tests/known-rows.sh build/out
check methods "the three methods print the same numbers" same_numbers
check counts "instructions, data accesses, stack and calls for 4, 8 and 12 rows, from the memory traces" \
    sh traces.sh

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
