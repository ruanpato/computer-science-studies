#!/bin/sh
# Runs every test of one work of the area, after build.sh: the recorded cases, the unit tests and the
# format check. It goes on after a failure, so that one run shows them all, and fails if any of them failed.
#
#   sh test-work.sh <work>      for example: sh test-work.sh store-system
set -u
cd "$(dirname "$0")"
if [ $# -ne 1 ] || [ ! -d "$1" ]; then
    echo "usage: sh test-work.sh <work>, with <work> a folder of this area" >&2
    exit 2
fi
status=0
sh run-tests.sh "$1" || status=1
sh run-unit-tests.sh "$1" || status=1
sh check-format.sh "$1" || status=1
exit "$status"
