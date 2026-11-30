#!/bin/sh
# Runs the news scraper on the pages of tests/pages/, written for these tests, and compares what it prints
# with tests/expected/. headlines.py reads a choice ("br", "help" and others), downloads the front pages of
# two news sites and prints the headlines it finds; tests/offline.py answers the downloads with the recorded
# pages. news.py only defines classes and a function that lists the sites.
#
# Each line of the output is shown with a | at its end, so that the spaces there can be seen, and the escape
# character of the colour codes as ^[. An error is shown by the last line of its traceback.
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

# Runs a command with one input; shows its output, the last line of an error and the exit status.
run_case() { # input, command...
    input=$1; shift
    "$@" < "$input" > build/output.txt 2> build/error.txt
    status=$?
    sed -e "s/$(printf '\033')/^[/g" -e 's/$/|/' build/output.txt
    [ -s build/output.txt ] && [ -n "$(tail -c 1 build/output.txt)" ] && printf '\n(no newline at the end)\n'
    [ -s build/error.txt ] && echo "error: $(tail -n 1 build/error.txt)"
    echo "exit $status"
}

check format "the Python files follow ruff format" ruff format --check .
check lint "the Python files pass ruff check with the settings of ruff.toml" ruff check --quiet .
for input in tests/cases/*.in; do
    name=$(basename "$input" .in)
    check "$name" "the headlines of the recorded pages for the choices in tests/cases/$name.in" \
        run_case "$input" python tests/offline.py headlines.py
done
check news "news.py runs and prints nothing" run_case /dev/null python news.py
check sites "the fields of the sites and news items of news.py" run_case /dev/null python tests/sites.py

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
