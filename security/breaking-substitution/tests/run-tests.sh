#!/bin/sh
# Checks the work: the format and the lint of ruff, then the tests of tests/ with unittest: the counts, the model
# against the letter model of self-study/nlp/ngram-models, the gains of each exchange, the share of letters
# decrypted correctly for long texts, and the interface. The tests of test_corpus.py need the Bosque corpus and
# are skipped without it. Each check passes when its command exits with 0, and shows what the command printed
# when it fails. UPDATE_EXPECTED=1 sh tests/run-tests.sh writes the files of tests/expected/ again.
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
check unit "the tests of tests/: the counts, the model, the attack and the interface" \
    python -m unittest discover --start-directory tests --verbose
grep -q "skipped" build/unit.txt && grep -h "skipped=" build/unit.txt | sed 's/^/        /' \
    && echo "        fetch the corpus to run them: uv run tools/fetch_dataset.py ud-portuguese-bosque"

echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
