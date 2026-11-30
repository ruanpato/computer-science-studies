#!/bin/sh
# Checks the REST API in Flask and its SQL and compares what they print with tests/expected/. The API is run
# with the Python packages of the python image and the PostgreSQL service of compose.yaml.
#
#   sh tests/run-tests.sh            check
#   sh tests/run-tests.sh --record   write the expected files from what the programs print now
set -u
cd "$(dirname "$0")/.."

# The local, throwaway credentials of compose.yaml.
export PGHOST="${PGHOST:-postgres}" PGUSER="${PGUSER:-study}" PGPASSWORD="${PGPASSWORD:-study-local-only}"
export PGDATABASE="${PGDATABASE:-study}"
# The tables of the API live in a schema of their own, which tests/load_sql.py makes.
export PGOPTIONS="-c client_min_messages=warning -c search_path=flask_restful_api"
record=no
[ "${1:-}" = --record ] && record=yes
mkdir -p build
passed=0 failed=0

check() { # name, description, command...
    name=$1 desc=$2; shift 2
    "$@" > "build/$name.txt" 2>&1
    if [ "$record" = yes ]; then
        cp "build/$name.txt" "tests/expected/$name.txt"
        echo "recorded $name"
    elif diff -u "tests/expected/$name.txt" "build/$name.txt" > build/diff.txt; then
        passed=$((passed + 1)); echo "ok      $name: $desc"
    else
        failed=$((failed + 1)); echo "FAILED  $name: $desc"; sed 's/^/        | /' build/diff.txt
    fi
}

# Runs a command; shows its output, the last line of an error and the exit status.
run_command() { # command...
    "$@" < /dev/null > build/output.txt 2> build/error.txt
    status=$?
    cat build/output.txt
    [ -s build/error.txt ] && echo "error: $(tail -n 1 build/error.txt)"
    echo "exit $status"
}

check format "the Python files follow ruff format" ruff format --check .
check lint "the Python files pass ruff check with the settings of ruff.toml" ruff check --quiet .
check imports "each module of the API loads, or the error that stops it" run_command python tests/imports.py
check hello "the get and post methods of the Hello resource" run_command python tests/hello.py
check client "the application of run.py answers GET and POST on /api/Hello" run_command python tests/client.py
check sql "the schema and the sample data load into PostgreSQL, and the queries of select.sql run" \
    run_command python tests/load_sql.py
check people "the person helper lists the sample people and adds two, against PostgreSQL" \
    run_command python tests/people.py

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
