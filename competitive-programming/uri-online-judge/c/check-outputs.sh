#!/bin/sh
# Runs every solution that has a recorded output and compares what it prints with that output.
# A recorded output out/<problem>out<n> goes with the input in/<problem>in<n>; a problem that reads
# nothing has no input file. The solution of a problem is the source whose name starts with its number.
# Run it after make.
set -u
passed=0 failed=0
for expected in out/*out*; do
    [ -e "$expected" ] || continue
    name=${expected#out/}
    problem=${name%%out*}
    case_id=${name##*out}
    program=$(ls build/"$problem"* 2>/dev/null | head -n 1)
    input=in/${problem}in${case_id}
    [ -e "$input" ] || input=/dev/null
    if [ -z "$program" ]; then
        failed=$((failed + 1)); echo "FAILED  $problem: no solution was built"; continue
    fi
    if timeout 5 "$program" < "$input" | diff -u "$expected" - > /tmp/check-outputs.diff 2>&1; then
        passed=$((passed + 1)); echo "ok      $problem (case $case_id)"
    else
        failed=$((failed + 1)); echo "FAILED  $problem (case $case_id)"; sed 's/^/        | /' /tmp/check-outputs.diff
    fi
done
echo
echo "$passed outputs matched, $failed did not."
[ "$failed" -eq 0 ]
