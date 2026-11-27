#!/bin/sh
# Runs every test of one work of the area, with the web service up: the format check, the validation, and
# the page test with its snapshots. It goes on after a failure, so that one run shows them all.
#
#   sh tests/test-work.sh <work>      for example: sh tests/test-work.sh forms-and-php
set -u
cd "$(dirname "$0")/.."
if [ $# -ne 1 ] || [ ! -d "$1" ]; then
    echo "usage: sh tests/test-work.sh <work>, with <work> a folder of this area" >&2
    exit 2
fi
status=0
sh tests/check_style.sh "$1" || status=1
sh tests/validate.sh "$1" || status=1
python3 tests/check_pages.py --work "$1" || status=1
exit "$status"
