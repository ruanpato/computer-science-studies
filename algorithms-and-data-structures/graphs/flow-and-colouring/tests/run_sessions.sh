#!/bin/sh
# Runs the recorded sessions on the command line program and compares what it prints, on both outputs, and how it
# ends. Each file tests/sessions/<name>.session has, in order:
#   # what the session demonstrates, in one sentence
#   $ the arguments of flow_and_colouring
#   what it prints
#   exit <code>
#
#   sh tests/run_sessions.sh <program>            compare
#   sh tests/run_sessions.sh <program> --record   write the output and the code from what the program does now
set -u
cd "$(dirname "$0")/.."
program=$1
record=${2:-}
passed=0 failed=0

for session in tests/sessions/*.session; do
    arguments=$(sed -n '2s/^\$ *//p' "$session")
    {
        sed -n '1,2p' "$session"
        # The arguments have no spaces or quotes inside them, so the shell can split them.
        "$program" $arguments 2>&1
        echo "exit $?"
    } > build/actual.session
    if [ "$record" = --record ]; then
        cp build/actual.session "$session"
    elif ! cmp -s "$session" build/actual.session; then
        failed=$((failed + 1))
        echo "FAILED  $session: $(sed -n '1s/^# //p' "$session")"
        diff -u "$session" build/actual.session | sed '1,2d; s/^/        | /' | head -20
        continue
    fi
    passed=$((passed + 1))
done

echo "sessions of $program: $passed passed, $failed failed."
[ "$failed" -eq 0 ]
