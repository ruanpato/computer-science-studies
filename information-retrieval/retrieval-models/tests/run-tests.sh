#!/bin/sh
# Checks the retrieval models: the format and the lint of ruff, then the tests of tests/ with unittest: Boolean
# expressions compared with sets on random collections, scores worked out by hand and compared with matrices,
# metrics worked out by hand and compared with scikit-learn, the experiment, the search prompt, the note and
# the terminal interface from end to end. None of them needs the fetched files; the test on JurisTCU runs only
# when they have been fetched. ptindex has to be in PYTHONPATH. Each check passes when its command exits with
# 0, and shows what the command printed when it fails.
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
check unit "the tests of tests/: the models, the metrics, the experiment, the prompt, the note and the interface" \
    python -m unittest discover --start-directory tests --verbose
grep "^Ran \|skipped" build/unit.txt | sed 's/^/        /'

echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
