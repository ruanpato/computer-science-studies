#!/bin/sh
# Checks the sources of the site: the format, the lint, the markup and the stylesheet of the front page, and then the
# tests of tests/ with the test runner of Node.js. Each check passes when its command exits with 0, and shows what the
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
    prettier --check --log-level warn package.json .htmlvalidate.json eslint.config.js site.js \
    index.html index.pt-BR.html style.css tests/*.js
check lint "eslint finds nothing with the rules of eslint.config.js" eslint .
check html "both front pages follow html-validate:standard" html-validate index.html index.pt-BR.html
check css "style.css is valid CSS" csstree-validator style.css
check site "the import map of the bus stop, the check of a site, and front pages that say the same thing" \
    node --test --test-reporter=spec tests/site.test.js

echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
