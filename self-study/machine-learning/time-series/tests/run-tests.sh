#!/bin/sh
# Checks the time series work: the format and the lint of ruff, the unit tests of tests/ with unittest, among them the
# comparison with statsmodels and pandas, and the demonstration. It needs the postgres service, and creates and drops
# the databases test_time_series... and time_series_demo.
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
check demo "the demonstration plays to the end, and each scene is checked" python -m timeseries demo

grep -q "skipped=" build/unit.txt && echo "note    $(grep -o 'skipped=[0-9]*' build/unit.txt) tests: the public series was not fetched"
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
