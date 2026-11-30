#!/bin/sh
# Checks the web version of the binomial calculator: the format, the lint, the markup and the stylesheet of
# its sources, then the tests of tests/ with the test runner of Node.js, and the shared cases of the three
# versions with ../tests/compare.py. The build of work.toml runs before it. Each check passes when its
# command exits with 0, and shows what the command printed when it fails.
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
    prettier --check --log-level warn package.json tsconfig.json .htmlvalidate.json eslint.config.js \
    public src scripts tests/*.js
check lint "eslint finds nothing with the rules of eslint.config.js" eslint .
check types "tsc finds no error in src/ in strict mode" tsc -p tsconfig.json --noEmit
check html "public/index.html follows html-validate:standard" html-validate public/index.html
check css "public/style.css is valid CSS" csstree-validator public/style.css
check unit "the tests of tests/: the distribution against exact arithmetic, the form, the chart and the page" \
    node --test --test-reporter=spec "tests/*.test.js"
check shared-cases "the web version gives the exact values of ../tests/cases.tsv and of a sweep" \
    python3 ../tests/compare.py --versions web

echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
