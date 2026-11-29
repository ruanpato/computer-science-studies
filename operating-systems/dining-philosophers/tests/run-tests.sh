#!/bin/sh
# Builds philosopher.c and philosopher_states.c with the Makefile, runs them and compares what they print
# with tests/expected/.
# The names are drawn at random and the threads print in any order: each check keeps what does not
# change, such as the sorted lines without the names and the counts of each kind of line.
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

# The warnings of a program, without their line numbers, so that a change of layout does not show.
build() { # program
    make -s -B "build/$1" > /dev/null 2> "build/$1.log"
    status=$?
    sed -n 's/^\([^:]*\):[0-9]*:[0-9]*: \(warning\|error\): /\1: \2: /p' "build/$1.log"
    echo "exit $status"
}

check build-philosopher "builds with gcc -Wall -Wextra -Wpedantic" build philosopher
check build-philosopher_states "builds with gcc -Wall -Wextra -Wpedantic" build philosopher_states
check format "the C files follow the .clang-format of the repository" \
    clang-format --dry-run --Werror philosopher.c philosopher_states.c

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
    make -s build/philosopher-asan > /dev/null
    printf "2\n" | build/philosopher-asan > build/philosopher-asan.out 2>&1
    echo "$(grep -c "ERROR: AddressSanitizer\|runtime error" build/philosopher-asan.out) sanitizer reports"'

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
