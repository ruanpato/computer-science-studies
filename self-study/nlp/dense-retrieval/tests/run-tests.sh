#!/bin/sh
# Checks the search with vectors: the format and the lint of ruff, then the tests of tests/ with unittest: the exact search
# against loops and scikit-learn, the search in groups, the joined scores, the decoder, the judging of answers, and the
# terminal interface from end to end, all on invented texts. The tests that read the published models or the collection run
# only when those have been fetched. Each check passes when its command exits with 0, and shows what the command printed when
# it fails.
set -u
cd "$(dirname "$0")/.."
mkdir -p build
passed=0 failed=0
# Most of the work is small: more threads would only wait for each other, above all on a busy machine.
export OMP_NUM_THREADS="${OMP_NUM_THREADS:-2}"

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
check unit "the tests of tests/: searches, tokens, the decoder, answers with their passages and the interface" \
    python -m unittest discover --start-directory tests --verbose
skipped=$(grep -c "skipped '" build/unit.txt)
[ "$skipped" -gt 0 ] &&
    echo "        $skipped tests were skipped: they need files that have not been fetched (see README.md)"

echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
