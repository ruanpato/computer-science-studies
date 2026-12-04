#!/bin/sh
# Checks the headline search: the format and the lint of ruff, then the tests of tests/ with unittest: the output
# of the scraper read back, the collection, the ranking of fixed queries on the invented headlines, the unfinished
# words compared with a linear scan, the measures, the search while typing with and without a terminal, the
# numbers of the READMEs and of the note, and every command from end to end. None of them uses the network. The
# tests with all the rules of RSLP run only when they have been fetched. ptindex and retrieval have to be in
# PYTHONPATH. Each check passes when its command exits with 0, and shows what the command printed when it fails.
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
check unit "the tests of tests/: captures, collection, ranking, typing, measures, documents and commands" \
    python -m unittest discover --start-directory tests --verbose
grep "^Ran \|skipped" build/unit.txt | sed 's/^/        /'

echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
