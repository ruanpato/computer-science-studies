#!/bin/sh
# Runs the recorded sessions on the command line and compares what it prints, on both outputs, and how it ends. Each file
# tests/sessions/<name>.session has, in order:
#   # what the session demonstrates, in one sentence
#   $ the arguments of graphdb
#   what it prints
#   exit <code>
# The graphs that the sessions ask about have labels that start with Session, and are removed in the end.
#
#   sh tests/run_sessions.sh            compare
#   sh tests/run_sessions.sh --record   write the output and the code from what the program does now
set -u
cd "$(dirname "$0")/.."
record=${1:-}
passed=0 failed=0
samples=../../algorithms-and-data-structures/graphs/shortest-paths/graphs
graphs="$samples/bread-round.graph $samples/wizard-errands.graph $samples/goblin-market.graph"
actual=$(mktemp)
export NO_COLOR=1 COLUMNS=120

# shellcheck disable=SC2086 # the names of the files have no spaces
trap 'python3 -m graphdb remove $graphs --prefix Session > /dev/null; rm -f "$actual"' EXIT
# shellcheck disable=SC2086
python3 -m graphdb load $graphs --prefix Session > /dev/null || exit 1

for session in tests/sessions/*.session; do
    arguments=$(sed -n '2s/^\$ *//p' "$session")
    {
        sed -n '1,2p' "$session"
        # shellcheck disable=SC2086 # the arguments have no spaces or quotes inside them
        python3 -m graphdb $arguments 2>&1
        echo "exit $?"
    } > "$actual"
    if [ "$record" = --record ]; then
        cp "$actual" "$session"
    elif ! cmp -s "$session" "$actual"; then
        failed=$((failed + 1))
        echo "FAILED  $session: $(sed -n '1s/^# //p' "$session")"
        diff -u "$session" "$actual" | sed '1,2d; s/^/        | /' | head -20
        continue
    fi
    passed=$((passed + 1))
done

echo "sessions: $passed passed, $failed failed."
[ "$failed" -eq 0 ]
