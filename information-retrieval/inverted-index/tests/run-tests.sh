#!/bin/sh
# Checks the inverted index: the format and the lint of ruff, then the tests of tests/ with unittest: tokens,
# the stemmer (compared with NLTK on the sample rules), the codes, the index compared with a linear scan on
# random collections, the files on disk, the note and the terminal interface from end to end. None of them
# needs the fetched files; the tests that read the JurisTCU collection, the RSLP rules and the stopword list
# run only when those have been fetched. Each check passes when its command exits with 0, and shows what the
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
check unit "the tests of tests/: tokens, stems, codes, the index, its files, the note and the interface" \
    python -m unittest discover --start-directory tests --verbose
grep "^Ran \|skipped" build/unit.txt | sed 's/^/        /'

echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
