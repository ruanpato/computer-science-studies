#!/bin/sh
# Runs every check of the screens, with the web service up: the checks that the works of the area share, the format
# and the lint of the tests, and the tests that open the pages in Chromium. It goes on after a failure, so that one
# run shows them all.
set -u
cd "$(dirname "$0")/.."
status=0
sh ../tests/test-work.sh front-end-project || status=1
echo
prettier --check package.json .htmlvalidate.json eslint.config.js scripts tests || status=1
eslint . && echo "eslint finds nothing in the tests and in the demonstration" || status=1
node --test --test-reporter=spec tests/pages.test.js || status=1
exit "$status"
