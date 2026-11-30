#!/bin/sh
# Gives the troop splitter each number of commanders of tests/cases/ and compares what it prints with
# tests/expected/. The program reads the troops of troops.in, in the folder where it runs, lists them, asks
# for the number of commanders and prints the share of the first commander and of each of the others.
#
# Each line of the output is shown with a | at its end, so that the spaces there can be seen. An error is
# shown by the last line of its traceback, which does not change when the program is edited.
#
#   sh tests/run-tests.sh            check
#   sh tests/run-tests.sh --record   write the expected files from what the program prints now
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

# Runs the program in a folder with one input; shows the end of each line, the last line of an error and
# the exit status.
run_case() { # folder, input
    (cd "$1" && python troops.py) < "$2" > build/output.txt 2> build/error.txt
    status=$?
    sed 's/$/|/' build/output.txt
    [ -s build/output.txt ] && [ -n "$(tail -c 1 build/output.txt)" ] && printf '
(no newline at the end)
'
    [ -s build/error.txt ] && echo "error: $(tail -n 1 build/error.txt)"
    echo "exit $status"
}

check format "troops.py follows ruff format" ruff format --check troops.py
check lint "troops.py passes ruff check with the settings of ruff.toml" ruff check --quiet troops.py
for input in tests/cases/*.in; do
    name=$(basename "$input" .in)
    check "$name" "the troops of troops.in shared by the commanders in tests/cases/$name.in" run_case . "$input"
done

# The same program in a folder whose troops.in is empty.
rm -rf build/empty && mkdir build/empty && cp troops.py build/empty/ && : > build/empty/troops.in
check empty-file "an empty troops.in, shared by three commanders" run_case build/empty tests/cases/commanders-3.in

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
