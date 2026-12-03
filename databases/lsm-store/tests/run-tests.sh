#!/bin/sh
# Runs the tests that make built in build/: the test programs, the reader in Python, the recorded sessions, with the
# ordinary program, with the one that has AddressSanitizer and UBSan and under Valgrind, the measurement and the demo.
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

# A session says in its first lines the options of the program and whether some of its commands fail.
session() { # name, program...
    name=$1
    shift
    input=tests/sessions/$name.txt
    rm -rf "$temporary/store"
    # shellcheck disable=SC2046 # the options are words
    (cd "$temporary" && "$@" $(sed -n 's/^# options: //p' "$OLDPWD/$input") store) < "$input" > "$temporary/out" 2>&1
    status=$?
    expected=0
    : > "$temporary/diff"
    grep -q '^# fails$' "$input" && expected=1
    if [ "$record" = yes ]; then
        cp "$temporary/out" "tests/sessions/$name.expected"
        echo "recorded $name, exit status $status"
    elif [ "$status" -eq "$expected" ] && diff -u "tests/sessions/$name.expected" "$temporary/out" > "$temporary/diff"; then
        echo "ok      $how, $name: $(sed -n '/^# options/d; /^# fails/d; s/^# //p' "$input" | head -n 1)"
    else
        failed=1
        echo "FAILED  $how, $name: exit status $status instead of $expected, or another output"
        cat "$temporary/diff"
    fi
}

sessions() { # how, program...
    how=$1
    shift
    for input in tests/sessions/*.txt; do
        session "$(basename "$input" .txt)" "$@"
    done
}

if [ "$record" = yes ]; then
    sessions record "$PWD/build/lsm"
    exit 0
fi

for unit in parts files store crash damage; do
    run "" "build/checked/${unit}_test"
done
for program in build/lsm build/checked/lsm; do
    run "" python3 tests/format_test.py "$program"
    sessions "$program" "$PWD/$program"
done
if command -v valgrind > /dev/null; then
    sessions valgrind valgrind -q --error-exitcode=99 --leak-check=full "$PWD/build/lsm"
fi
if command -v clang-format > /dev/null; then
    run "the code follows the .clang-format of the repository" \
        clang-format --dry-run --Werror lsm.c lsm_costs.c src/*.c src/*.h tests/*.c tests/*.h
fi
run "the costs are measured in a small size, and what they promise holds" build/lsm_costs --small
run "the demo plays to the end, and each step prints what it says" sh demo.sh

[ "$failed" -eq 0 ] && echo "All the tests passed."
exit "$failed"
