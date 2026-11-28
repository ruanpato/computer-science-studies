#!/bin/sh
# Runs the cases of tests/check_pages.py against the web service, each from a new database, and, when no
# case is named, the style check of tests/check_style.sh and the end-to-end test of tests/end_to_end.py.
# Run it in the services network.
#
#   sh tests/run-tests.sh [<case>...]
set -u
cd "$(dirname "$0")/.."
status=0
python3 tests/check_pages.py "$@" || status=1
if [ $# -eq 0 ]; then
    sh tests/check_style.sh || status=1
    python3 tests/end_to_end.py || status=1
fi
exit "$status"
