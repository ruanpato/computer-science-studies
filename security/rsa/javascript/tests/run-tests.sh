#!/bin/sh
# Runs the RSA program in JavaScript, rsa.js, on each public key and ciphertext of ../tests/cases/ and
# compares what it prints with tests/expected/. Each case is a line "n e c"; the program prints the message.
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

check format "the JavaScript files follow prettier, with the indentation of the .editorconfig of the repository" \
    prettier --check --log-level warn rsa.js eslint.config.js package.json
check lint "rsa.js passes the rules of eslint.config.js" eslint rsa.js eslint.config.js
for input in ../tests/cases/*.in; do
    name=$(basename "$input" .in)
    check "$name" "the message of the ciphertext in tests/cases/$name.in" sh -c "node rsa.js $input; echo \"exit \$?\""
done
check no-file "without a file, the program prints how to call it and exits with 2" sh -c 'node rsa.js; echo "exit $?"'

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
