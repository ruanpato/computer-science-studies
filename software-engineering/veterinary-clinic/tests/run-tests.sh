#!/bin/sh
# Runs the cases of tests/check_pages.py and, when no case is named, the end-to-end test of
# tests/end_to_end.py, against the web service, each from a new database. Run it in the services network.
#
#   sh tests/run-tests.sh [<case>...]
set -u
cd "$(dirname "$0")/.."
status=0
python3 tests/check_pages.py "$@" || status=1
if [ $# -eq 0 ]; then
    python3 tests/end_to_end.py || status=1
fi
exit "$status"
