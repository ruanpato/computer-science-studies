#!/bin/sh
# Runs every check of the documentation, with the web service up: the format and the lint of the scripts, the documents
# against each other, the tests of those checks, and the test cases against the system, compared with the recorded results.
# It goes on after a failure, so that one run shows them all.
set -u
cd "$(dirname "$0")/.."
status=0
prettier --check package.json eslint.config.js scripts tests || status=1
eslint . && echo "eslint finds nothing in the scripts and in the tests" || status=1
echo
node scripts/check.js || status=1
echo
node --test --test-reporter=spec "tests/*.test.js" || status=1
echo
node scripts/run-cases.js --expected || status=1
exit "$status"
