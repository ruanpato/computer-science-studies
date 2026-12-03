#!/bin/sh
# Checks the shell: the format of the sources, the parser on its own, the same lines in sh and in conch, the
# processes and the descriptors, a session at a pseudoterminal, the sessions of the README, and the demo. `make test`
# builds everything first. All but the demo run the programs built with AddressSanitizer and
# UndefinedBehaviorSanitizer.
#
#   sh tests/run-tests.sh
set -u
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1
mkdir -p build
passed=0 failed=0

# A command that must succeed; its output is shown only when it fails.
check() { # name, what it shows, command...
    name=$1 what=$2
    shift 2
    if "$@" > "build/$name.txt" 2>&1; then
        passed=$((passed + 1))
        echo "ok      $name: $what"
    else
        failed=$((failed + 1))
        echo "FAILED  $name: $what"
        sed 's/^/        | /' "build/$name.txt"
    fi
}

check format "the C files follow the .clang-format of the repository" \
    clang-format --dry-run --Werror ./*.c ./*.h tests/*.c
check unit "the parser and the words, with what is refused" build/unit_tests
check same-as-sh "the cases of same-as-sh.txt and 300 random scripts do the same in sh" \
    python3 tests/test_same_as_sh.py
check processes "no descriptor, zombie or long line gets in the way" python3 tests/test_processes.py
check terminal "Ctrl-C, Ctrl-Z, Ctrl-D and the jobs, at a pseudoterminal" python3 tests/test_terminal.py
check documents "the sessions of the README and of the concept note print what they say" \
    python3 tests/test_documents.py
check demo "the demo plays to its end" python3 demo.py

echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
