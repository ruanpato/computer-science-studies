#!/bin/sh
# Checks the tokenizer: the format and the lint of ruff, then the tests of tests/ with unittest: the pieces, the
# merges worked out by hand, the two trainings, the round trip, the file format, the comparison with the saved
# results of the reference library and the terminal interface from end to end. The tests that read the corpus are
# skipped when it has not been fetched. Each check passes when its command exits with 0, and shows what the
# command printed when it fails.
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
check unit "the tests of tests/: hand values, both trainings, round trips, the file, the reference and the interface" \
    python -m unittest discover --start-directory tests --verbose
if grep -q "skipped=" build/unit.txt; then
    echo "        the tests of the corpus were skipped; from the root of the repository, fetch it with"
    echo "        uv run tools/fetch_dataset.py ud-portuguese-bosque ud-portuguese-bosque-test"
fi

echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
