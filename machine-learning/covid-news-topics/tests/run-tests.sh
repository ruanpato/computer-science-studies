#!/bin/sh
# Checks the topics: the format and the lint of ruff, then the tests of tests/ with unittest: the bigrams, the
# dictionary, the sampler on documents drawn from known topics, the coherence, the model, the map and the
# terminal interface from end to end. None of them needs the CBC collection; the tests that fit its topics run
# only when covid-news-preprocessing has written it into data/. Each check passes when its command exits with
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
check unit "the tests of tests/: bigrams, dictionary, sampler, coherence, model, map and interface" \
    python -m unittest discover --start-directory tests --verbose

echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
