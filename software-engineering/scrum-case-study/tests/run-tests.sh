#!/bin/sh
# Checks the case study: the format and the lint of ruff, then the tests of tests/ with unittest, which compute the
# figures from project.toml and look for them in the documents, in both languages. Each check passes when its command
# exits with 0, and shows what the command printed when it fails.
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
check documents "the texts quote the data, and both languages say the same numbers" \
    python -m unittest discover --start-directory tests --verbose

echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
