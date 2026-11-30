#!/bin/sh
# Runs the RSA program in JavaScript, rsa.js, on each public key and ciphertext of ../tests/cases/ and
# compares what it prints with ../tests/expected/, the files that rsa.c is checked against, so that both
# programs give the same message for the same input. Each case is a line "n e c"; the program prints the
# message. The checks and the cases of this work alone, in tests/cases/, compare with tests/expected/.
#
#   sh tests/run-tests.sh            check
#   sh tests/run-tests.sh --record   write tests/expected/ from what the program prints now; the files of
#                                    the cases belong to the C work and are not written
set -u
cd "$(dirname "$0")/.."
record=no
[ "${1:-}" = --record ] && record=yes
mkdir -p build
passed=0 failed=0

check() { # name, description, command...; compares with $expected/<name>.txt
    name=$1 desc=$2; shift 2
    "$@" > "build/$name.txt" 2>&1
    if [ "$record" = yes ]; then
        [ "$expected" = tests/expected ] || return 0
        cp "build/$name.txt" "tests/expected/$name.txt"
        echo "recorded $name"
    elif diff -u "$expected/$name.txt" "build/$name.txt" > build/diff.txt; then
        passed=$((passed + 1)); echo "ok      $name: $desc"
    else
        failed=$((failed + 1)); echo "FAILED  $name: $desc"; sed 's/^/        | /' build/diff.txt
    fi
}

expected=tests/expected
check format "the JavaScript files follow prettier, with the indentation of the .editorconfig of the repository" \
    prettier --check --log-level warn rsa.js eslint.config.js package.json
check lint "rsa.js passes the rules of eslint.config.js" eslint rsa.js eslint.config.js
check no-file "without a file, the program prints how to call it and exits with 2" sh -c 'node rsa.js; echo "exit $?"'
check unreadable "a file that cannot be read stops the program with a message and exit status 1"     sh -c 'node rsa.js missing.in; echo "exit $?"'

expected=../tests/expected
for input in ../tests/cases/*.in; do
    name=$(basename "$input" .in)
    check "$name" "the message of tests/cases/$name.in, the same as rsa.c gives" sh -c "node rsa.js $input; echo \"exit \$?\""
done

# Cases of this work alone, with numbers that rsa.c does not read as int.
expected=tests/expected
for input in tests/cases/*.in; do
    name=$(basename "$input" .in)
    check "$name" "the message of javascript/tests/cases/$name.in" sh -c "node rsa.js $input; echo \"exit \$?\""
done

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
