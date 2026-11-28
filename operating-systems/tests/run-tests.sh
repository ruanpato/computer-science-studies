#!/bin/sh
# Builds every program of the area with gcc and the threads library into build/, runs each one and compares
# what it prints with tests/expected/. The programs run threads, so the order of their lines and the
# thread ids change from run to run: each check keeps what does not change, such as the sorted lines
# without the ids, the counts of each kind of line, and the exit status.
#
#   sh tests/run-tests.sh            check
#   sh tests/run-tests.sh --record   write the expected files from what the programs print now
set -u
cd "$(dirname "$0")/.."
record=no
[ "${1:-}" = --record ] && record=yes
mkdir -p build
export TERM="${TERM:-dumb}"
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

# The warnings of each program, without their line numbers, so that a change of layout does not show.
build() { # source
    out="build/$(basename "$1" .c)"
    gcc -std=gnu11 -Wall -Wextra -Wpedantic -o "$out" "$1" -lpthread -lm 2> "$out.log"
    status=$?
    sed -n 's/^\([^:]*\):[0-9]*:[0-9]*: \(warning\|error\): /\1: \2: /p' "$out.log"
    echo "exit $status"
}

for src in deadlock-avoidance/deadlock.c dining-philosophers/philosopher.c dining-philosophers/philosopher_states.c \
           taking-turns/increment_with_mutex_semaphore.c taking-turns/increment_with_mutex_variables.c \
           iterative-averaging/iterative_averaging.c sleeping-barber/sleeping_barber.c; do
    check "build-$(basename "$src" .c)" "builds with gcc -Wall -Wextra -Wpedantic" build "$src"
done
check format "the C files follow the .clang-format of the repository" clang-format --dry-run --Werror \
    deadlock-avoidance/deadlock.c dining-philosophers/philosopher.c dining-philosophers/philosopher_states.c \
    taking-turns/increment_with_mutex_semaphore.c taking-turns/increment_with_mutex_variables.c \
    iterative-averaging/iterative_averaging.c sleeping-barber/sleeping_barber.c

check deadlock "both threads get both mutexes, one after the other, and main returns 1" sh -c '
    timeout 30 build/deadlock > build/deadlock.out; status=$?
    sed -E "s/ID[0-9]+/ID<thread>/" build/deadlock.out | sort; echo "exit $status"'
check deadlock-helgrind "no thread unlocks a mutex it does not hold, under Helgrind with fair scheduling" sh -c '
    valgrind --tool=helgrind --fair-sched=yes --log-file=build/deadlock.helgrind build/deadlock > /dev/null
    echo "$(grep -c "unlocked a not-locked lock" build/deadlock.helgrind) unlocks of a mutex that was not locked"'

# The names are drawn at random and the lines come in any order: keep each tag with the id, sorted.
philosophers() { # input
    printf '%b' "$1" | timeout 60 build/philosopher > build/philosopher.out; status=$?
    sed -E 's/^-> //; s/^(\[[A-Z]+\] +[-@#]) \{([0-9]+)\} .* (IS THINKING|IS EATING|HAS FINISHED EATING)$/\1 {\2} \3/' \
        build/philosopher.out | grep -v 'PHILOSOPHERS EATING' | sort
    n=$(grep -c 'IS THINKING' build/philosopher.out)
    most=$(sed -n 's/.*PHILOSOPHERS EATING AT SAME TIME: //p' build/philosopher.out)
    [ "$most" -ge 1 ] && [ "$most" -le $((n / 2)) ] && echo "at most $((n / 2)) ate at the same time" ||
        echo "$most ate at the same time"
    echo "exit $status"
}
check philosopher-5 "five philosophers each think, eat and finish once" philosophers '5\n'
check philosopher-retry "an amount below 2 is asked again" philosophers '1\n2\n'
check philosopher-helgrind "five philosophers share their counters without a data race, under Helgrind" sh -c '
    printf "5\n" | valgrind --tool=helgrind --log-file=build/philosopher.helgrind build/philosopher > /dev/null
    echo "$(grep -c "Possible data race" build/philosopher.helgrind) possible data races"'
check philosopher-asan "shuffling the names copies no string onto itself, under AddressSanitizer" sh -c '
    gcc -std=gnu11 -g -fsanitize=address,undefined -o build/philosopher-asan dining-philosophers/philosopher.c -lpthread
    printf "2\n" | build/philosopher-asan > build/philosopher-asan.out 2>&1
    echo "$(grep -c "ERROR: AddressSanitizer\|runtime error" build/philosopher-asan.out) sanitizer reports"'

check increment-semaphore "three threads take turns adding 1 up to 100, then the program exits with 1" sh -c '
    timeout 30 build/increment_with_mutex_semaphore; echo "exit $?"'
check increment-semaphore-helgrind "the turns are read and written without a data race, under Helgrind with fair scheduling" sh -c '
    valgrind --tool=helgrind --fair-sched=yes --log-file=build/increment.helgrind build/increment_with_mutex_semaphore > /dev/null
    echo "$(grep -c "Possible data race" build/increment.helgrind) possible data races"'
check increment-variables "the same turns with a condition variable" sh -c '
    timeout 30 build/increment_with_mutex_variables; echo "exit $?"'

check averaging-one-iteration "two cells, one thread, one iteration" build/iterative_averaging 2 1 1
check averaging-two-iterations "two cells, one thread, two iterations" build/iterative_averaging 2 1 2
check averaging-ten-cells "ten cells, four threads, a thousand iterations" build/iterative_averaging 10 4 1000
check averaging-missing-arguments "fewer than three arguments" build/iterative_averaging
check averaging-memcheck "two cells, one thread, one iteration read no uninitialised value, under Memcheck" sh -c '
    valgrind --log-file=build/averaging.memcheck build/iterative_averaging 2 1 1 > /dev/null
    sed -n "s/^==[0-9]*== ERROR SUMMARY: \([0-9]*\) errors.*/\1 errors/p" build/averaging.memcheck'

# Who sits and who leaves depends on the random service times: count the kinds of line instead.
barber() { # arguments...
    timeout 60 build/sleeping_barber "$@" > build/sleeping_barber.out; status=$?
    sat=$(grep -c 'is waiting\.' build/sleeping_barber.out)
    left=$(grep -c 'A Customer left\.' build/sleeping_barber.out)
    served=$(grep -c 'Customer was served\.' build/sleeping_barber.out)
    reported=$(sed -n 's/^Number of customers that were forced to leave: //p' build/sleeping_barber.out)
    echo "customers who sat or left: $((sat + left))"
    [ "$served" -eq "$sat" ] && echo "every customer who sat was served" || echo "$sat sat and $served were served"
    [ "$reported" = "$left" ] && echo "the count of those who left matches" || echo "$left left, $reported reported"
    grep -o "^Average customers' waiting time: " build/sleeping_barber.out
    echo "exit $status"
}
check barber "four chairs and ten customers: each customer sits and is served, or leaves" barber 4 10
check barber-helgrind "four chairs and ten customers share the counters without a data race, under Helgrind" sh -c '
    valgrind --tool=helgrind --log-file=build/barber.helgrind build/sleeping_barber 4 10 > /dev/null
    echo "$(grep -c "Possible data race" build/barber.helgrind) possible data races"'
check barber-same-count "as many chairs as customers" sh -c 'build/sleeping_barber 5 5; echo "exit $?"'
check barber-one-argument "only the number of chairs: the program says which arguments it needs" sh -c '
    build/sleeping_barber 4 2> /dev/null; echo "exit $?"'

# philosopher_states runs until it is stopped: it runs for sixteen seconds, and the log, printed with the
# states locked, shows who ate and whether two neighbours ever ate at the same time.
check dining-forever "the five philosophers keep going, each one eats, and no two neighbours eat together" sh -c '
    timeout 16 stdbuf -oL build/philosopher_states > build/philosopher_states.out 2>&1
    sed "s/\x1b\[[0-9;]*m//g" build/philosopher_states.out | awk "
        / is eating\$/ { p = \$2; ate[p] = 1; eating[p] = 1
                         if (eating[(p + 3) % 5 + 1] || eating[p % 5 + 1]) together = 1 }
        / puts down forks / { eating[\$2] = 0 }
        END { n = 0; for (p in ate) n++; print n \" philosophers ate\"
              print together ? \"two neighbours ate at the same time\" : \"no two neighbours ate at the same time\" }"'

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
