#!/bin/sh
# Checks the model of the store: format and lint, the unit tests, then end-to-end runs of the command line whose
# output is compared with tests/expected/, and the demo. It needs the postgres service, and creates and drops
# the databases test_store_model and test_store_model_unit.
#
#   sh tests/run-tests.sh            check
#   sh tests/run-tests.sh --record   write the expected files from what the program prints now
set -u
cd "$(dirname "$0")/.."
record=no
[ "${1:-}" = --record ] && record=yes
mkdir -p build tests/expected
passed=0 failed=0
export NO_COLOR=1 PYTHONDONTWRITEBYTECODE=1 STORE_MODEL_DATABASE=test_store_model

pass() { passed=$((passed + 1)); echo "ok      $1: $2"; }
fail() { failed=$((failed + 1)); echo "FAILED  $1: $2"; }

# A command that must succeed; its output is shown only when it fails.
quiet() { # name, description, command...
    name=$1 desc=$2
    shift 2
    if "$@" > "build/$name.txt" 2>&1; then
        pass "$name" "$desc"
    else
        fail "$name" "$desc"
        sed 's/^/        | /' "build/$name.txt"
    fi
}

# A command whose standard output, standard error and exit status are compared with tests/expected/<name>.txt.
check() { # name, description, arguments of the program...
    name=$1 desc=$2
    shift 2
    python -m store_model "$@" > build/stdout.txt 2> build/stderr.txt
    status=$?
    {
        cat build/stdout.txt
        sed 's/^/stderr: /' build/stderr.txt
        echo "exit $status"
    } > "build/$name.txt"
    if [ "$record" = yes ]; then
        cp "build/$name.txt" "tests/expected/$name.txt"
        echo "recorded $name"
    elif diff -u "tests/expected/$name.txt" "build/$name.txt" > build/diff.txt; then
        pass "$name" "$desc"
    else
        fail "$name" "$desc"
        sed 's/^/        | /' build/diff.txt
    fi
}

if [ "$record" = no ]; then
    quiet format "the sources follow ruff format" ruff format --check .
    quiet lint "the sources pass ruff check with the settings of ruff.toml" ruff check --quiet .
    quiet unit "unit tests: the theory against the definitions, and the diagrams and the claims in PostgreSQL" \
        python -m unittest discover -s tests
fi

check diagram "both diagrams of both documents are the tables that PostgreSQL has" diagram
check diagram-wrong "the mistakes of a wrong diagram are found" diagram tests/wrong-model.md
check dependencies "no row is against what is claimed, and two rows are against each thing that is not" dependencies
check dependencies-sql "the query behind each answer" dependencies --sql address
check forms "the candidate keys and the normal form of each table" forms
check decompose "the splits, what they lose, and the rows joined back" decompose
check anomalies "a list in a column, the three anomalies, and the price of BCNF" anomalies
check error-table "a table that does not exist" forms warehouse
[ "$record" = yes ] || quiet demo "the demo plays to the end, and each step prints what it says" sh demo.sh
python -c 'from store_model import database; database.drop("test_store_model")' || failed=$((failed + 1))
[ "$record" = yes ] && exit 0

echo "$passed passed, $failed failed"
[ "$failed" -eq 0 ]
