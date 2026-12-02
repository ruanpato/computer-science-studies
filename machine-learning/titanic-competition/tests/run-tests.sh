#!/bin/sh
# Checks the Titanic work: the format and the lint of ruff, then the tests of tests/ with unittest: the
# reader of the lists, the features on hand-written passengers, the models and the reproducibility of the
# cross-validation, the submission file and its check, the log of submissions, the notebook and the
# terminal interface from end to end. None of them needs the competition files; the tests that read them
# run only when data/titanic/titanic.zip has been fetched. Each check passes when its command exits with 0,
# and shows what the command printed when it fails.
set -u
cd "$(dirname "$0")/.."
mkdir -p build
passed=0 failed=0

check() { # name, description, command...
    name=$1 desc=$2; shift 2
    if "$@" > "build/$name.txt" 2>&1; then
        passed=$((passed + 1)); echo "ok      $name: $desc"
    else
        failed=$((failed + 1)); echo "FAILED  $name: $desc"; sed 's/^/        | /' "build/$name.txt"
    fi
}

check format "the sources follow ruff format" ruff format --check .
check lint "ruff check finds nothing" ruff check .
check unit "the tests of tests/: lists, features, models, submissions, the log, the notebook and the interface" \
    python -m unittest discover --start-directory tests --verbose

echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
