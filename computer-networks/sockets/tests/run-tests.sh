#!/bin/sh
# Runs every test of the work: the style of the C files, the unit tests and the tests between processes, with the
# programs built with AddressSanitizer and UBSan and then with the ordinary ones. Needs `make all checked` first.
#
#   sh tests/run-tests.sh              every test
#   sh tests/run-tests.sh PATTERN      only the tests between processes whose name has the pattern
set -eu
cd "$(dirname "$0")/.."
[ $# -eq 0 ] || exec python3 tests/test_integration.py -v -k "$1"

clang-format --dry-run --Werror src/*.c src/*.h tests/*.c
echo "ok      the C files follow the .clang-format of the repository"
echo
for build in build/checked build; do
    echo "== $build: unit tests"
    "$build/unit_tests"
    echo
    echo "== $build: tests between processes"
    BUILD=$build python3 tests/test_integration.py -v 2>&1
    echo
done
echo "Every test passed."
