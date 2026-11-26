#!/bin/sh
# Runs every solution that has a recorded output and compares what it prints with that output.
# A recorded output out/<problem>out<n> goes with the input in/<problem>in<n>; a problem that reads
# nothing has no input file. The solution of a problem is the source whose name starts with its number.
# When Valgrind is installed, each case also runs under it and fails on any memory error or leak, except
# for the problems listed in known-memory-errors.txt. Run it after make.
set -u
passed=0 failed=0
memcheck=no
command -v valgrind > /dev/null 2>&1 && memcheck=yes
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
    if ! timeout 5 "$program" < "$input" | diff -u "$expected" - > /tmp/check-outputs.diff 2>&1; then
        failed=$((failed + 1)); echo "FAILED  $problem (case $case_id)"; sed 's/^/        | /' /tmp/check-outputs.diff
        continue
    fi
    if [ "$memcheck" = yes ] && ! grep -qx "$problem" known-memory-errors.txt; then
        if ! timeout 60 valgrind --quiet --leak-check=full --error-exitcode=99 "$program" < "$input" \
                > /dev/null 2> /tmp/check-outputs.valgrind; then
            failed=$((failed + 1)); echo "FAILED  $problem (case $case_id, memory errors under Valgrind)"
            head -20 /tmp/check-outputs.valgrind | sed 's/^/        | /'
            continue
        fi
    fi
    passed=$((passed + 1)); echo "ok      $problem (case $case_id)"
done
echo
echo "$passed outputs matched, $failed did not."
[ "$failed" -eq 0 ]
