#!/bin/sh
# Checks the visualiser: the format and the lint of its sources, and then the tests of tests/ with the test runner of
# Node.js. The build of work.toml runs before it. Each check passes when its command exits with 0, and shows what the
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

check format "the sources follow prettier, with the indentation of the .editorconfig of the repository" \
    prettier --check --log-level warn package.json tsconfig.json eslint.config.js src tests/*.js
check lint "eslint finds nothing with the rules of eslint.config.js, which refuse innerHTML" eslint .
check types "tsc finds no error in src/ in strict mode" tsc -p tsconfig.json --noEmit
check toolkit "the page reads, runs and converts every automaton of the recorded answers as the toolkit does" \
    node --test --test-reporter=spec tests/toolkit.test.js
check layout "no state, arrow or label of the drawings is on top of another, and a drawing is always the same" \
    node --test --test-reporter=spec tests/layout.test.js

echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
