#!/bin/sh
# Builds the RSA program in C, gives it each public key and ciphertext of tests/cases/ and compares what it
# prints with tests/expected/. Each case is a line "n e c"; the program prints the message. The work in
# javascript/ checks rsa.js against the same expected files.
#
#   sh tests/run-tests.sh            check
#   sh tests/run-tests.sh --record   write the expected files from what the program prints now
set -u
cd "$(dirname "$0")/.."
record=no
[ "${1:-}" = --record ] && record=yes
mkdir -p build
passed=0 failed=0

check() { # name, description, command...
    name=$1 desc=$2; shift 2
    "$@" > "build/$name.txt" 2>&1
    if [ "$record" = yes ]; then
        cp "build/$name.txt" "tests/expected/$name.txt"
        echo "recorded $name"
    elif diff -u "tests/expected/$name.txt" "build/$name.txt" > build/diff.txt; then
        passed=$((passed + 1)); echo "ok      $name: $desc"
    else
        failed=$((failed + 1)); echo "FAILED  $name: $desc"; sed 's/^/        | /' build/diff.txt
    fi
}

# The warnings of the program, without their line numbers, so that a change of layout does not show.
build() {
    make -s -B build/rsa > /dev/null 2> build/rsa.log
    status=$?
    sed -n 's/^\([^:]*\):[0-9]*:[0-9]*: \(warning\|error\): /\1: \2: /p' build/rsa.log
    echo "exit $status"
}

# Each case under UndefinedBehaviorSanitizer, which stops the program at the first signed overflow or division
# by zero: one line per case that stops, with the error and without its line number.
undefined() {
    make -s -B build/rsa-ubsan > /dev/null 2> build/rsa-ubsan.log || { echo "the build failed"; return; }
    for input in tests/cases/*.in; do
        timeout "$limit" build/rsa-ubsan < "$input" > /dev/null 2> build/ubsan.txt
        sed -n "s/^[^:]*:[0-9]*:[0-9]*: runtime error: /$(basename "$input" .in): /p" build/ubsan.txt
    done
}

# A case that runs past this many seconds is stopped, and its check shows exit 124.
limit=60

check build "builds with gcc -Wall -Wextra -Wpedantic" build
check format "rsa.c follows the .clang-format of the repository" clang-format --dry-run --Werror rsa.c
check memcheck "the textbook case reads and writes only memory it owns, under Memcheck" sh -c '
    valgrind -q --error-exitcode=1 --leak-check=full build/rsa < tests/cases/textbook.in > /dev/null; echo "exit $?"'
check undefined "no case overflows an int or divides by zero, under UndefinedBehaviorSanitizer" undefined
for input in tests/cases/*.in; do
    name=$(basename "$input" .in)
    check "$name" "the message of the ciphertext in tests/cases/$name.in" \
        sh -c "timeout $limit build/rsa < $input; echo \"exit \$?\""
done

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
