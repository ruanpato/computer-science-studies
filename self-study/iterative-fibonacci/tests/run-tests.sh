#!/bin/sh
# Gives the iterative Fibonacci each count of tests/cases/ and compares what it prints with tests/expected/.
# The program reads a count n and prints the first n numbers of the sequence on one line.
#
# Each line of the output is shown with a | at its end, so that the spaces there can be seen, and a last
# line says when the output does not end with a newline.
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

# Runs the program on one input; shows the end of each line, the last line of an error and the exit status.
run_case() { # input
    python iterative_fibonacci.py < "$1" > build/output.txt 2> build/error.txt
    status=$?
    sed 's/$/|/' build/output.txt
    [ -s build/output.txt ] && [ -n "$(tail -c 1 build/output.txt)" ] && printf '
(no newline at the end)
'
    [ -s build/error.txt ] && echo "error: $(tail -n 1 build/error.txt)"
    echo "exit $status"
}

check format "iterative_fibonacci.py follows ruff format" ruff format --check iterative_fibonacci.py
check lint "iterative_fibonacci.py passes ruff check with the settings of ruff.toml" ruff check --quiet iterative_fibonacci.py
for input in tests/cases/*.in; do
    name=$(basename "$input" .in)
    check "$name" "the numbers printed for the count in tests/cases/$name.in" run_case "$input"
done

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
