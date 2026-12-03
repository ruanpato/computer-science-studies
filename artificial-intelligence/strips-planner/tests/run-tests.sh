#!/bin/sh
# Checks the planner: format and lint, and the unit tests (the actions against the schemas tried one by one, the plans
# against every sequence of actions, the estimates against the true distances, every mistake of the files).
set -u
cd "$(dirname "$0")/.."
mkdir -p build
passed=0 failed=0
export NO_COLOR=1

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

quiet format "the sources follow ruff format" ruff format --check .
quiet lint "the sources pass ruff check with the settings of ruff.toml" ruff check --quiet .
quiet unit "unit tests: actions, plans and estimates agree with searches that know no shortcut" \
    python -m unittest discover -s tests

echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
