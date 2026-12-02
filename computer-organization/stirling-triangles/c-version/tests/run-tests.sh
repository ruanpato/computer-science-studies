#!/bin/sh
# Checks the C programs: that the files follow the .clang-format of the repository; the unit tests, which
# compare each routine with a reference, also under Valgrind; each case of ../tests/cases.txt, whose output
# must be the one the RISC-V program gives, in ../tests/expected/; and the first rows against the published
# ones. ./run builds the programs with make before the tests.
set -u
cd "$(dirname "$0")/.."
mkdir -p build/out
passed=0 failed=0

check() { # name, description, expected file, command...
    name=$1 desc=$2 expected=$3
    shift 3
    "$@" >"build/out/$name.txt" 2>&1
    if diff -u "$expected" "build/out/$name.txt" >build/diff.txt; then
        passed=$((passed + 1))
        echo "ok      $name: $desc"
    else
        failed=$((failed + 1))
        echo "FAILED  $name: $desc"
        sed 's/^/        | /' build/diff.txt
    fi
}

run_case() { # case: the program reads ../tests/input/<case>.in; a status other than 0 ends the output
    "build/${1%%.*}" <"../tests/input/$1.in"
    status=$?
    [ "$status" -eq 0 ] || echo "(exit status $status)"
}

check format "the C files follow the .clang-format of the repository" tests/expected/format.txt sh -c '
    clang-format --dry-run --Werror *.c *.h programs/*.c tests/*.c && echo "formatted"'
check unit-tests "each routine agrees with published rows, enumerations and identities" \
    tests/expected/unit-tests.txt build/unit_tests
check valgrind "the unit tests read no uninitialised memory and leak nothing, under Valgrind" \
    tests/expected/valgrind.txt sh -c '
    valgrind -q --error-exitcode=1 --leak-check=full build/unit_tests >/dev/null; echo "exit $?"'

grep -v -e '^#' -e '^$' ../tests/cases.txt >build/cases.txt
while read -r case desc; do
    check "$case" "$desc" "../tests/expected/$case.txt" run_case "$case" </dev/null
done <build/cases.txt

check known-rows "the first six rows of both kinds are the published ones, by every program and method" \
    ../tests/expected/known-rows.txt sh ../tests/known-rows.sh build/out

echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
