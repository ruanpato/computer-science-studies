#!/bin/sh
# Runs each solution on recorded inputs and compares what it prints with the recorded output. For a source
# file <path>, each tests/<path>/<case>.in is an input and tests/<path>/<case>.expected the output; a C++
# source runs from build/ (run make first) and a Python one with python3. When Valgrind is installed, each
# case of a C++ solution also runs under it and fails on any memory error or leak, except for the sources
# listed in tests/known-memory-errors.txt. What a case prints goes to a temporary folder made by mktemp,
# not to build/.
#
# Each case may run for CASE_TIMEOUT seconds, 60 by default, and for twice that under Valgrind. A case that
# runs past the limit fails and runs once more, and its line says how that second run went: a quick second
# run points to a machine that stalled, a second timeout to a program that does not end. A case that takes
# more than a quarter of the limit shows its time, and the summary names the slowest case.
#
#   sh run-tests.sh                    compare
#   sh run-tests.sh --record           write the .expected files from the current solutions
#   CASE_TIMEOUT=120 sh run-tests.sh   compare, with a limit of 120 seconds for each case
set -u
cd "$(dirname "$0")"
record=no
[ "${1:-}" = --record ] && record=yes
limit=${CASE_TIMEOUT:-60}
case "$limit" in
    '' | *[!0-9]* | 0 | 0*) echo "CASE_TIMEOUT must be a whole number of seconds, such as 60, not '$limit'." >&2; exit 2 ;;
esac
passed=0 failed=0
slowest= slowest_ms=-1
memcheck=no
command -v valgrind > /dev/null 2>&1 && memcheck=yes
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT

# Milliseconds since the epoch, or nothing where date has no %N, as on macOS without GNU coreutils.
now_ms() {
    ns=$(date +%s%N 2> /dev/null)
    case "$ns" in '' | *[!0-9]*) ;; *) echo $((ns / 1000000)) ;; esac
}

# Runs the command on the input of the case under the limit, and sets status and elapsed, the time in
# milliseconds (empty when date cannot tell).
run_case() { # command...
    start=$(now_ms)
    status=0
    timeout "$limit" "$@" < "$input" > "$scratch/actual.out" 2> /dev/null || status=$?
    end=$(now_ms)
    elapsed=
    [ -n "$start" ] && [ -n "$end" ] && elapsed=$((end - start))
}

seconds() { # milliseconds
    printf '%d.%02d s' $(($1 / 1000)) $(($1 % 1000 / 10))
}

for input in $(find tests -name '*.in' | LC_ALL=C sort); do
    case_path=${input#tests/}
    source=${case_path%/*}
    expected=${input%.in}.expected
    case "$source" in
        *.py) set -- python3 "$source" ;;
        *) set -- "build/${source%.*}" ;;
    esac
    run_case "$@"
    if [ "$status" -eq 124 ]; then
        run_case "$@"
        if [ "$status" -eq 124 ]; then
            why="a second run also passed it: the program does not end"
        elif [ -n "$elapsed" ]; then
            why="a second run took $(seconds "$elapsed"): the machine stalled; run the test again or raise CASE_TIMEOUT"
        else
            why="a second run ended in time: the machine stalled; run the test again or raise CASE_TIMEOUT"
        fi
        failed=$((failed + 1)); echo "FAILED  ${case_path%.in} (ran past the limit of $limit s; $why)"
        continue
    fi
    if [ "$status" -ne 0 ]; then
        failed=$((failed + 1)); echo "FAILED  ${case_path%.in} (exit $status)"
        continue
    fi
    if [ "$record" = yes ]; then
        cp "$scratch/actual.out" "$expected"
    elif ! cmp -s "$expected" "$scratch/actual.out"; then
        failed=$((failed + 1)); echo "FAILED  ${case_path%.in}"
        diff -u "$expected" "$scratch/actual.out" | head -20 | sed 's/^/        | /'
        continue
    fi
    if [ "$memcheck" = yes ] && [ "$1" != python3 ] && ! grep -qx "$source" tests/known-memory-errors.txt; then
        status=0
        timeout $((limit * 2)) valgrind --quiet --leak-check=full --error-exitcode=99 "$@" < "$input" \
            > /dev/null 2> "$scratch/valgrind.log" || status=$?
        if [ "$status" -eq 124 ]; then
            failed=$((failed + 1))
            echo "FAILED  ${case_path%.in} (ran past the limit of $((limit * 2)) s under Valgrind; raise CASE_TIMEOUT)"
            continue
        elif [ "$status" -ne 0 ]; then
            failed=$((failed + 1)); echo "FAILED  ${case_path%.in} (memory errors under Valgrind)"
            head -20 "$scratch/valgrind.log" | sed 's/^/        | /'
            continue
        fi
    fi
    note=
    if [ -n "$elapsed" ]; then
        [ "$elapsed" -gt "$slowest_ms" ] && slowest_ms=$elapsed slowest=${case_path%.in}
        [ "$elapsed" -gt $((limit * 250)) ] && note=" ($(seconds "$elapsed"), more than a quarter of the limit)"
    fi
    passed=$((passed + 1)); echo "ok      ${case_path%.in}$note"
done

echo
echo "$passed cases passed, $failed failed."
[ -n "$slowest" ] && echo "The slowest case to pass was $slowest, in $(seconds "$slowest_ms"); the limit is $limit s."
[ "$failed" -eq 0 ]
