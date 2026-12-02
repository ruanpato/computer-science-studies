#!/bin/sh
# Checks the part-of-speech tagger: the format and the lint of ruff, then the tests of tests/ with unittest:
# Viterbi against every sequence of tags, the worked examples, the comparison with NLTK, the measures and the
# terminal interface from end to end on the sample text. The tests that read the treebank run only when it has
# been fetched. Each check passes when its command exits with 0, and shows what the command printed when it
# fails.
set -u
cd "$(dirname "$0")/.."
mkdir -p build
passed=0 failed=0
export OPENBLAS_NUM_THREADS="${OPENBLAS_NUM_THREADS:-1}"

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
check unit "the tests of tests/: every sequence of tags, worked examples, NLTK and the interface" \
    python -m unittest discover --start-directory tests --verbose
grep -q "skipped 'the corpus was not fetched" build/unit.txt &&
    echo "        the tests on the treebank were skipped: it has not been fetched (see README.md)"

echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
