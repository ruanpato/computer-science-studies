#!/bin/sh
# Runs the test programs that make built in build/, which have AddressSanitizer and UBSan.
set -u
cd "$(dirname "$0")/.."
failed=0

for unit in pages tree table damage; do
    "build/checked/${unit}_test" || failed=1
done
if command -v clang-format > /dev/null; then
    clang-format --dry-run --Werror dbms.c src/*.c src/*.h tests/*.c tests/*.h || failed=1
fi

[ "$failed" -eq 0 ] && echo "All the tests passed."
exit "$failed"
