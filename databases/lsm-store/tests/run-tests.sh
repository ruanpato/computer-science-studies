#!/bin/sh
# Runs the test programs that make built in build/, with AddressSanitizer and UBSan.
#
#   sh tests/run-tests.sh
set -u
cd "$(dirname "$0")/.."
temporary=$(mktemp -d) || exit 1
trap 'rm -rf "$temporary"' EXIT
failed=0

run() { # description, command...
    description=$1
    shift
    if "$@" > "$temporary/out" 2>&1; then
        [ -z "$description" ] && cat "$temporary/out" || echo "ok      $description"
    else
        failed=1
        cat "$temporary/out"
        echo "FAILED  $*"
    fi
}

for unit in parts files store crash damage; do
    run "" "build/checked/${unit}_test"
done
if command -v clang-format > /dev/null; then
    run "the code follows the .clang-format of the repository" \
        clang-format --dry-run --Werror src/*.c src/*.h tests/*.c tests/*.h
fi
[ "$failed" -eq 0 ] && echo "All the tests passed."
exit "$failed"
