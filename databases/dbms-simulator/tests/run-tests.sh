#!/bin/sh
# Runs the tests that make built in build/: the test programs, the reader in Python, the recorded sessions, with the
# ordinary program and with the one that has AddressSanitizer and UBSan, the benchmark in a small size and the demo.
#
#   sh tests/run-tests.sh            check
#   sh tests/run-tests.sh --record   write the expected output of the sessions from what the program prints now
set -u
cd "$(dirname "$0")/.."
record=no
[ "${1:-}" = --record ] && record=yes
temporary=$(mktemp -d) || exit 1
trap 'rm -rf "$temporary"' EXIT
failed=0

run() { # description, command...
    description=$1
    shift
    if "$@" > "$temporary/out" 2>&1; then
        [ -z "$description" ] && cat "$temporary/out" || echo "ok      $description"
    else
        failed=1
        cat "$temporary/out"
        echo "FAILED  $*"
    fi
}

# A session says in its first lines the options of the program and whether some of its statements fail.
session() { # program, name
    input=tests/sessions/$2.sql
    rm -rf "$temporary/database"
    # shellcheck disable=SC2046 # the options are words
    "$1" $(sed -n 's/^-- options: //p' "$input") "$temporary/database" < "$input" > "$temporary/out" 2>&1
    status=$?
    expected=0
    : > "$temporary/diff"
    grep -q '^-- fails$' "$input" && expected=1
    if [ "$record" = yes ]; then
        cp "$temporary/out" "tests/sessions/$2.expected"
        echo "recorded $2, exit status $status"
    elif [ "$status" -eq "$expected" ] && diff -u "tests/sessions/$2.expected" "$temporary/out" > "$temporary/diff"; then
        echo "ok      $1, $2: $(sed -n '/^-- options/d; /^-- fails/d; s/^-- //p' "$input" | head -n 1)"
    else
        failed=1
        echo "FAILED  $1, $2: exit status $status instead of $expected, or another output"
        cat "$temporary/diff"
    fi
}

if [ "$record" = yes ]; then
    for input in tests/sessions/*.sql; do
        session build/dbms "$(basename "$input" .sql)"
    done
    exit 0
fi

for unit in pages sql tree table damage; do
    run "" "build/checked/${unit}_test"
done
for program in build/dbms build/checked/dbms; do
    run "" python3 tests/format_test.py "$program"
    for input in tests/sessions/*.sql; do
        session "$program" "$(basename "$input" .sql)"
    done
done
if command -v clang-format > /dev/null; then
    run "the code follows the .clang-format of the repository" \
        clang-format --dry-run --Werror dbms.c index_costs.c src/*.c src/*.h tests/*.c tests/*.h
fi
run "the costs are measured on small tables, and each one is what the structure promises" build/index_costs --small
run "the demo plays to the end, and each step prints what it says" sh demo.sh

[ "$failed" -eq 0 ] && echo "All the tests passed."
exit "$failed"
