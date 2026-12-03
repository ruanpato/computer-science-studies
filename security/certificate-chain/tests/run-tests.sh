#!/bin/sh
# Checks the test authority and the verifier: the format and the lint of ruff, then the unit tests of tests/, which make a
# fresh authority in a temporary folder and compare every verdict with openssl. Each check passes when its command exits with
# 0, and shows what the command printed when it fails.
set -u
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1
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

check format "the sources follow ruff format" ruff format --no-cache --check .
check lint "ruff check finds nothing" ruff check --no-cache .
check unit "the tests of tests/: DER, the fields, the signatures, the verdicts, the interface and the documents" \
    python -m unittest discover --start-directory tests --verbose

echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
