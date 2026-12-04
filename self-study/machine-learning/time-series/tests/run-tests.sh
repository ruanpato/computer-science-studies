#!/bin/sh
# Checks the time series work: the format and the lint of ruff, and the unit tests of tests/ with unittest, among them the
# comparison with statsmodels and pandas. It needs the postgres service, and creates and drops the databases
# test_time_series...
set -u
cd "$(dirname "$0")/.."
mkdir -p build
passed=0 failed=0
export NO_COLOR=1 PYTHONDONTWRITEBYTECODE=1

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
check unit "the tests of tests/: worked examples, statsmodels, the database against pandas, and no look at the future" \
    python -m unittest discover --start-directory tests --verbose

echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
