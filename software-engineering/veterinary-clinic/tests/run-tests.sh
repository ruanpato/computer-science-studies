#!/bin/sh
# Runs the cases of tests/check_pages.py against the web service, each from a new database. Run it in the
# services network.
#
#   sh tests/run-tests.sh [<case>...]
set -u
cd "$(dirname "$0")/.."
python3 tests/check_pages.py "$@"
