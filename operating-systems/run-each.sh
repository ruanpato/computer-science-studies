#!/bin/sh
# Builds every program of the area with the threads library into build/, then runs each program three
# times and checks that every run finishes within 30 seconds, that is, without a deadlock. The exit status
# is not checked: some programs end with 1 on purpose. trabalho2 runs until it is stopped; it runs for
# sixteen seconds and passes when each of the five philosophers ate during that time.
set -u
cd "$(dirname "$0")"
mkdir -p build
export TERM="${TERM:-dumb}"
passed=0 failed=0

for src in assignment-1/deadlock.c assignment-2/philosopher.c assignment-2/trabalho2.c \
           assignment-3/increment_with_mutex_semaphore.c assignment-3/increment_with_mutex_variables.c \
           assignment-4/trabalho4.c assignment-5/trabalho5.c; do
    if gcc -std=gnu11 -Wall -Wextra -o "build/$(basename "$src" .c)" "$src" -lpthread -lm 2> build/warnings.log; then
        passed=$((passed + 1)); echo "ok      builds $src ($(grep -c 'warning:' build/warnings.log) warnings)"
    else
        failed=$((failed + 1)); echo "FAILED  builds $src"; sed 's/^/        | /' build/warnings.log
    fi
done

finishes() { # program, input, arguments...
    program=$1 input=$2; shift 2
    for run in 1 2 3; do
        printf '%b' "$input" | timeout 30 "build/$program" "$@" > build/run.log 2>&1
        if [ $? -eq 124 ]; then
            failed=$((failed + 1)); echo "FAILED  $program $* did not finish on run $run"; return
        fi
    done
    passed=$((passed + 1)); echo "ok      $program $* finished three times"
}

finishes deadlock ''
finishes philosopher '5\n'
finishes increment_with_mutex_semaphore ''
finishes increment_with_mutex_variables ''
finishes trabalho4 '' 10 4 1000
finishes trabalho5 '' 4 10

timeout 16 stdbuf -oL build/trabalho2 > build/run.log 2>&1
eaters=$(grep -o 'Philosopher [0-9] is Eating' build/run.log | sort -u | wc -l)
if [ "$eaters" -eq 5 ]; then
    passed=$((passed + 1)); echo "ok      trabalho2 kept going: all five philosophers ate in sixteen seconds"
else
    failed=$((failed + 1)); echo "FAILED  trabalho2: only $eaters of five philosophers ate in sixteen seconds"
fi

echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
