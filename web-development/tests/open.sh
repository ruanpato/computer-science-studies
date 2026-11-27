#!/bin/sh
# Checks that the pages of one work load from the web service, and prints the address of each one on this
# machine, where the service publishes the repository on port 8080.
#
#   sh tests/open.sh <work>      for example: sh tests/open.sh forms-and-php
set -u
cd "$(dirname "$0")/.."
if [ $# -ne 1 ] || [ ! -d "$1" ]; then
    echo "usage: sh tests/open.sh <work>, with <work> a folder of this area" >&2
    exit 2
fi
if ! python3 tests/check_pages.py --work "$1" > /dev/null; then
    python3 tests/check_pages.py --work "$1"
    exit 1
fi
echo "The pages of $1 are served; open them in a browser:"
for page in $(find "$1" -name '*.html' | LC_ALL=C sort); do
    echo "  http://127.0.0.1:8080/web-development/$page"
done
echo "./run --stop-services stops the web service."
